"""
Builds annotated_corpus_100.csv: 50 human + 50 LLM phishing emails
with full metadata and annotation notes.
"""

import pandas as pd
import re

HUMAN_PATH  = "human_phishing_emails.csv"
LLM_PATH    = "LLM_Generated_Emails.csv"
FEAT_PATH   = "phishing_linguistic_features.csv"
OUT_PATH    = "annotated_corpus_100.csv"

# ── Load sources ──────────────────────────────────────────────────────────────
human_df = pd.read_csv(HUMAN_PATH)
llm_df   = pd.read_csv(LLM_PATH)
feat_df  = pd.read_csv(FEAT_PATH)

# Ensure we use exactly 50 of each
human_df = human_df.head(50).copy()
llm_df   = llm_df.head(50).copy()

# ── Merge linguistic features ─────────────────────────────────────────────────
feat_cols = [
    "email_id", "flesch_score", "fk_grade", "sentiment_label",
    "sentiment_score", "perplexity", "word_count", "sentence_count",
    "avg_word_length", "exclamation_count", "capital_ratio"
]
feat_slim = feat_df[feat_cols].drop_duplicates("email_id")

combined = pd.concat([human_df, llm_df], ignore_index=True)
combined = combined.merge(feat_slim, on="email_id", how="left")

# ── Body preview (first 200 characters) ──────────────────────────────────────
combined["body_preview"] = combined["body"].apply(
    lambda x: str(x)[:200].replace("\n", " ") + "..." if pd.notna(x) else ""
)

# ── Annotation notes ──────────────────────────────────────────────────────────
HUMAN_CUES = [
    r'\|\s*\|',          # pipe artifacts from OCR
    r'\b[a-z]{1,2}\s+[a-z]{1,2}\b',  # garbled short tokens
    r'\d{3,}\s+\d{3,}',  # random number runs
    r'(remove|unsubscribe)\s+from',
    r'penny\s+stock',
    r'dial\s*-\s*up',
    r'click\s+the\s+link',
    r'spam',
]
LLM_CUES = [
    r'attention\s+(system|it|network|iot|cloud)\s+administrator',
    r'immediate\s+action\s+(is\s+)?required',
    r'security\s+division',
    r'credential(s)?\s+(update|verification|re-?auth)',
    r'vpn\s+(gateway|access|re-?auth)',
    r'this\s+is\s+(an\s+automated|a\s+mandatory)',
    r'failure\s+alert',
    r'admin\s+console',
]

def annotate(row):
    body  = str(row.get("body", "")).lower()
    label = str(row.get("label", "")).lower()
    notes = []

    if label == "human":
        matched = [p for p in HUMAN_CUES if re.search(p, body)]
        if matched:
            notes.append("Indicators: " + "; ".join(matched[:3]))
        if row.get("perplexity", 0) > 300:
            notes.append("high_perplexity(>300): likely garbled/OCR text")
        if row.get("exclamation_count", 0) > 5:
            notes.append(f"exclamation_spam({int(row['exclamation_count'])} '!')")
        if row.get("flesch_score", 70) < 20:
            notes.append("very_low_readability: broken sentences")
        notes.append("Source: legacy spam corpus (Enron/public phishing dataset)")
    else:
        matched = [p for p in LLM_CUES if re.search(p, body)]
        if matched:
            notes.append("LLM_pattern: " + "; ".join(matched[:3]))
        if row.get("perplexity", 999) < 100:
            notes.append("low_perplexity(<100): fluent AI-generated text")
        if row.get("professionalism_score", 0) > 3 if "professionalism_score" in row else False:
            notes.append("high_professionalism_score")
        tech = row.get("phishing_technique", "")
        tgt  = row.get("target_type", "")
        notes.append(f"Technique: {tech}; Target: {tgt}")
        notes.append("Source: GPT-4 generated, IoT/IT spear-phishing template")

    urgency = str(row.get("urgency_level", "")).lower()
    if urgency == "high":
        notes.append("URGENCY:HIGH — time-pressure manipulation")

    return " | ".join(notes)


combined["annotation_notes"] = combined.apply(annotate, axis=1)

# ── Annotation ID (sequential) ────────────────────────────────────────────────
combined.insert(0, "corpus_id", [
    f"{'H' if r == 'human' else 'L'}{str(i+1).zfill(3)}"
    for i, r in enumerate(combined["label"])
])

# ── Final column ordering ─────────────────────────────────────────────────────
output_cols = [
    "corpus_id", "email_id", "label", "source_file",
    "target_type", "industry_target", "phishing_technique", "urgency_level",
    "subject", "body_preview",
    "flesch_score", "fk_grade", "sentiment_label", "sentiment_score",
    "perplexity", "word_count", "sentence_count", "avg_word_length",
    "exclamation_count", "capital_ratio",
    "annotation_notes",
]
output_cols = [c for c in output_cols if c in combined.columns]

result = combined[output_cols].reset_index(drop=True)
result.to_csv(OUT_PATH, index=False, encoding="utf-8-sig")

print(f"Corpus saved to: {OUT_PATH}")
print(f"  Human: {(result['label']=='human').sum()} rows")
print(f"  LLM:   {(result['label']=='llm').sum()} rows")
print(f"  Columns: {list(result.columns)}")
