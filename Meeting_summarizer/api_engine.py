import os
import torch
import whisperx
from fastapi import FastAPI, UploadFile, File
from transformers import AutoTokenizer, AutoModelForSeq2SeqLM
from whisperx.diarize import DiarizationPipeline
from pydantic import BaseModel

# --- CONFIGURATION ---
HF_TOKEN = os.getenv("HUGGINGFACE_TOKEN", "your_token_goes_in_env_file") # <--- PASTE TOKEN HERE
MODEL_PATH = "./final_dasum_super_model"
DEVICE = "cuda" if torch.cuda.is_available() else "cpu"

app = FastAPI(title="Meeting Summarizer API")

# Global variables to hold our models in memory
whisper_model = None
diarize_model = None
bart_tokenizer = None
bart_model = None

# --- STARTUP: LOAD MODELS INTO GPU ---
@app.on_event("startup")
async def load_models():
    global whisper_model, diarize_model, bart_tokenizer, bart_model
    print("[*] Booting up the AI Engine. Please wait...")
    
    # 1. Load WhisperX for Speech-to-Text (using 'base' for speed, you can change to 'large-v2' later)
    print("    -> Loading WhisperX...")
    whisper_model = whisperx.load_model("base", DEVICE, compute_type="float16")
    
    # 2. Load Pyannote for Speaker Diarization
    print("    -> Loading Speaker Diarizer...")
    diarize_model = DiarizationPipeline(token=HF_TOKEN, device=DEVICE)
    
    # 3. Load Your Custom Super-Model
    print("    -> Loading DASum Super-Model...")
    bart_tokenizer = AutoTokenizer.from_pretrained(MODEL_PATH)
    bart_model = AutoModelForSeq2SeqLM.from_pretrained(MODEL_PATH).to(DEVICE)
    
    print("[*] Engine is Online and ready for audio!")

# --- THE MAIN ENDPOINT ---
@app.post("/process-meeting")
async def process_meeting(file: UploadFile = File(...)):
    print(f"\n[*] Received audio file: {file.filename}")
    
    # 1. Save uploaded file temporarily
    temp_file_path = f"temp_{file.filename}"
    with open(temp_file_path, "wb") as buffer:
        buffer.write(await file.read())
        
    try:
        # 2. Transcription
        print("    -> Transcribing audio...")
        audio = whisperx.load_audio(temp_file_path)
        result = whisper_model.transcribe(audio, batch_size=8)
        
        # 3. Diarization (Who spoke when)
        print("    -> Assigning speakers...")
        diarize_segments = diarize_model(audio)
        result = whisperx.assign_word_speakers(diarize_segments, result)
        
        # 4. Format for our DASum Model
        print("    -> Formatting transcript...")
        formatted_transcript = ""
        for segment in result["segments"]:
            speaker = segment.get("speaker", "SPEAKER_UNKNOWN")
            text = segment.get("text", "").strip()
            formatted_transcript += f"<{speaker}> {text} "
            
        print("Formatted Transcript preview:", formatted_transcript[:100], "...")

        # 5. Summarization
        print("    -> Generating summary...")
        instruction = "Summarize meeting outcomes, decisions, and action items for this query: "
        query = "Summarize the key discussions and decisions of this meeting."
        input_text = f"{instruction} {query} context: {formatted_transcript}"
        
        inputs = bart_tokenizer(input_text, max_length=1024, truncation=True, return_tensors="pt").to(DEVICE)
        
        with torch.no_grad():
            summary_ids = bart_model.generate(
                inputs["input_ids"],
                num_beams=4,
                max_length=200,
                min_length=20,
                repetition_penalty=2.0
            )
        
        summary = bart_tokenizer.decode(summary_ids[0], skip_special_tokens=True)
        
        # Return the final JSON payload
        return {
            "status": "success",
            "filename": file.filename,
            "raw_transcript": formatted_transcript,
            "summary": summary
        }

    except Exception as e:
        return {"status": "error", "message": str(e)}
        
    finally:
        # Clean up the temp audio file
        if os.path.exists(temp_file_path):
            os.remove(temp_file_path)