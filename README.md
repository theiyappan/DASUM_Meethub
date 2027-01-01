# DASum MeetHub

DASum turns meeting audio into a speaker-labelled transcript and a short summary. Record a browser tab with the Chrome extension or upload a file to the dashboard, and the result is saved for later.

The project accompanies the paper *DASum: An Applied Microservice Architecture for Dialogue-Act-Enhanced Meeting Summarization*, published in the Journal of Taiyuan University of Technology.

## How it works

```mermaid
flowchart LR
    A[Chrome extension] --> C[Spring Boot API]
    B[React dashboard] --> C
    C --> D[FastAPI AI engine]
    D --> C
    C --> E[(MySQL)]
```

For each recording, the AI engine:

1. Transcribes the audio with WhisperX.
2. Identifies who spoke when with Pyannote.
3. Summarizes the labelled transcript with a fine-tuned BART model.

The Spring Boot service stores the transcript and summary in MySQL, and the dashboard lists them.

## Components

| Folder | Role | Built with |
| --- | --- | --- |
| `Meeting_summarizer/` | Transcription, speaker labels, summaries and model training | Python, FastAPI, PyTorch, Transformers |
| `meeting_springboot/` | REST API and storage | Java 17, Spring Boot, JPA |
| `meeting_dashboard/` | Uploads and meeting history | React, Vite, Tailwind CSS |
| `meeting_extension/` | Records audio from a browser tab | Chrome Manifest V3 |

`Meeting_summarizer/version 1/` holds the earlier research prototype.

## Requirements

- An NVIDIA GPU with CUDA. At least 6 GB of memory is recommended.
- Python 3.10 or later, and FFmpeg
- JDK 17 or later, and Maven
- Node.js 18 or later
- MySQL 8
- A [Hugging Face token](https://huggingface.co/settings/tokens), with the Pyannote model terms accepted on your account

The fine-tuned model isn't in this repository because of its size. Train it as described [below](#training-the-model), or place an existing copy in `Meeting_summarizer/final_dasum_super_model/`.

## Setup

Start the services in this order.

### 1. Database

```sql
CREATE DATABASE meeting_summarizer_db;
```

### 2. AI engine (port 8000)

```sh
git clone https://github.com/theiyappan/DASUM_Meethub.git
cd DASUM_Meethub/Meeting_summarizer
python -m venv venv
source venv/bin/activate       # Windows: venv\Scripts\activate
pip install -r requirements.txt --extra-index-url https://download.pytorch.org/whl/cu124
export HUGGINGFACE_TOKEN=your_token   # PowerShell: $env:HUGGINGFACE_TOKEN = "your_token"
uvicorn api_engine:app --port 8000
```

The first start downloads the WhisperX and Pyannote models, so it can take several minutes.

### 3. Backend (port 8080)

Supply your MySQL password as an environment variable instead of saving it in `application.properties`:

```sh
cd meeting_springboot
export SPRING_DATASOURCE_PASSWORD=your_password   # PowerShell: $env:SPRING_DATASOURCE_PASSWORD = "your_password"
mvn spring-boot:run
```

### 4. Dashboard (port 5173)

```sh
cd meeting_dashboard
npm install
npm run dev
```

### 5. Chrome extension

Open `chrome://extensions`, turn on **Developer mode**, click **Load unpacked** and select `meeting_extension/`.

## API

| Method | Endpoint | Purpose |
| --- | --- | --- |
| `POST` | `/api/meetings/upload` | Upload audio as the form field `file` (50 MB limit) |
| `GET` | `/api/meetings` | List saved meetings |

A saved meeting looks like this:

```json
{
  "id": 1,
  "filename": "standup.webm",
  "rawTranscript": "<SPEAKER_00> Let's move the release to Friday. ",
  "summary": "The team agreed to move the release to Friday.",
  "createdAt": "2026-05-25T12:30:00"
}
```

## Training the model

The summarizer starts from `facebook/bart-large-cnn` and is trained on a combined set of public data: QMSum, AMI, DialogSum, MeetingBank and ELITR.

1. Download the datasets and set `BASE_DIR` in `unifier.py`.
2. Run `python unifier.py` to merge them into one format.
3. Run `python unified_train.py` to train and save the model. The settings are tuned for a 6 GB GPU.

## Limitations

- Long meetings are cut off, because the summarizer reads at most 1,024 tokens.
- The API has no authentication, so run it only on a trusted machine.

## Team

Balaji Sekar, Devasena C A S and Iyappan N, mentored by Dr. P. Sharon Femi.
