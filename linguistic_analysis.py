import pandas as pd
import textstat
import torch
import math
from transformers import pipeline, GPT2LMHeadModel, GPT2Tokenizer
import os
import re

# Set random seed for reproducibility
torch.manual_seed(42)

input_file = "combined.csv"
output_file = "phishing_linguistic_features.csv"

# Load dataset safely
df = pd.read_csv(input_file, encoding='utf-8')
df.fillna("unknown", inplace=True)

# Initialize models
print("Loading Sentiment Pipeline...")
sentiment_pipeline = pipeline("sentiment-analysis", model="distilbert-base-uncased-finetuned-sst-2-english", device=-1)

print("Loading GPT-2 for Perplexity...")
model_id = "gpt2"
tokenizer = GPT2Tokenizer.from_pretrained(model_id)
model = GPT2LMHeadModel.from_pretrained(model_id)
model.eval()

# Function to calculate perplexity
def calculate_perplexity(text):
    if not text or text == "unknown":
        return 0.0
    
    encodings = tokenizer(text, return_tensors="pt", truncation=True, max_length=512)
    max_length = model.config.n_positions
    stride = 512

    seq_len = encodings.input_ids.size(1)

    nlls = []
    prev_end_loc = 0
    for begin_loc in range(0, seq_len, stride):
        end_loc = min(begin_loc + max_length, seq_len)
        trg_len = end_loc - prev_end_loc  # may be different from stride on last loop
        input_ids = encodings.input_ids[:, begin_loc:end_loc]
        target_ids = input_ids.clone()
        target_ids[:, :-trg_len] = -100

        with torch.no_grad():
            outputs = model(input_ids, labels=target_ids)
            # loss is calculated using CrossEntropyLoss which averages over input tokens.
            # Multiply it with trg_len to get the numerator part of the perplexity formula.
            neg_log_likelihood = outputs.loss * trg_len

        nlls.append(neg_log_likelihood)

        prev_end_loc = end_loc
        if end_loc == seq_len:
            break

    if not nlls:
        return 0.0
        
    ppl = torch.exp(torch.stack(nlls).sum() / end_loc)
    # Check if NaN or Inf
    if torch.isnan(ppl) or torch.isinf(ppl):
        return 0.0
    return ppl.item()

# Process data
new_rows = []

for idx, row in df.iterrows():
    body = str(row['body'])
    if body == "unknown" or len(body.strip()) == 0:
        flesch_score = 0.0
        fk_grade = 0.0
        sentiment_label = "NEUTRAL"
        sentiment_score = 0.0
        perplexity = 0.0
        word_count = 0
        sentence_count = 0
        avg_word_length = 0.0
        exclamation_count = 0
        capital_ratio = 0.0
    else:
        # A) Readability
        flesch_score = textstat.flesch_reading_ease(body)
        fk_grade = textstat.flesch_kincaid_grade(body)
        
        # B) Sentiment
        # truncate for sentiment analysis to avoid index out of range
        truncated_body = body[:2000]
        try:
            sent_res = sentiment_pipeline(truncated_body, truncation=True, max_length=512)[0]
            sentiment_label = sent_res['label']
            sentiment_score = sent_res['score']
        except Exception as e:
            sentiment_label = "NEUTRAL"
            sentiment_score = 0.0
            
        # C) Perplexity
        try:
            perplexity = calculate_perplexity(body)
        except Exception as e:
            perplexity = 0.0
            
        # D) Stylometric
        words = re.findall(r'\b\w+\b', body)
        word_count = len(words)
        sentence_count = textstat.sentence_count(body)
        if sentence_count == 0: sentence_count = 1
        
        avg_word_length = sum(len(w) for w in words) / word_count if word_count > 0 else 0.0
        exclamation_count = body.count('!')
        
        letters = [c for c in body if c.isalpha()]
        capitals = [c for c in letters if c.isupper()]
        capital_ratio = len(capitals) / len(letters) if len(letters) > 0 else 0.0

    # Assign new features
    row['flesch_score'] = flesch_score
    row['fk_grade'] = fk_grade
    row['sentiment_label'] = sentiment_label
    row['sentiment_score'] = sentiment_score
    row['perplexity'] = perplexity
    row['word_count'] = word_count
    row['sentence_count'] = sentence_count
    row['avg_word_length'] = avg_word_length
    row['exclamation_count'] = exclamation_count
    row['capital_ratio'] = capital_ratio
    
    new_rows.append(row)
    if (idx + 1) % 10 == 0:
        print(f"Processed {idx + 1} / {len(df)} emails")

out_df = pd.DataFrame(new_rows)
out_df.to_csv(output_file, index=False, encoding='utf-8')
print(f"Extraction complete. Saved to {output_file}")
