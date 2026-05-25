import torch
from transformers import BartTokenizer, BartForConditionalGeneration

print("Loading Super-Model...")
MODEL_PATH = "./final_dasum_super_model"
DEVICE = "cuda" if torch.cuda.is_available() else "cpu"

tokenizer = BartTokenizer.from_pretrained(MODEL_PATH)
model = BartForConditionalGeneration.from_pretrained(MODEL_PATH).to(DEVICE)

# The exact instruction format we used in The Great Unification
instruction = "Summarize meeting outcomes, decisions, and action items for this query: "
query = "What did the team decide regarding the new database migration?"

# A messy, multi-speaker mock transcript
transcript = """
<Speaker_A> Alright, moving on to the backend. The current SQL setup is choking on the new user logs.
<Speaker_B> Yeah, we talked about moving to Cassandra or maybe MongoDB last week.
<Speaker_C> Mongo is too loose for our transaction records. I propose we go with Cassandra for the timeseries data.
<Speaker_A> Agreed. Cassandra makes sense for the logs. But who has time to set up the nodes?
<Speaker_B> I can take that on. I'll get a test cluster running on AWS by this Friday.
<Speaker_C> Perfect. And I will write the migration script for the old data over the weekend.
<Speaker_A> Great. So the decision is Cassandra. 
"""

input_text = f"{instruction} {query} context: {transcript}"

inputs = tokenizer(input_text, max_length=768, truncation=True, return_tensors="pt").to(DEVICE)

print("Generating summary...")
with torch.no_grad():
    summary_ids = model.generate(
        inputs["input_ids"],
        num_beams=4,
        max_length=150,
        min_length=20,
        repetition_penalty=2.0
    )

result = tokenizer.decode(summary_ids[0], skip_special_tokens=True)
print("\n--- MODEL OUTPUT ---")
print(result)
print("--------------------")