# LLM-Generated vs Human-Authored Phishing Emails
### A Corpus-Based Linguistic and Detection Analysis for IoT/IT Security

> **Research Project — Misr International University | May 2026**

This project investigates the threat posed by Large Language Model (LLM)-generated phishing emails targeting IoT and IT infrastructure administrators. Through corpus construction, linguistic analysis, commercial detection tool evaluation, and blind human evaluation, the study demonstrates that LLM phishing is a qualitatively new threat that bypasses legacy detection infrastructure.

---

## Key Findings

| Metric | Human Phishing | LLM Phishing |
|--------|---------------|--------------|
| Click-likelihood (1–5) | 1.50 | **3.74** (+149%) |
| Urgency score (1–5) | 2.06 | **5.00** (+143%) |
| Professionalism (1–5) | 1.56 | **3.66** (+135%) |
| GPT-2 Perplexity | ~400 | ~41 |
| VirusTotal detection | 60% | **48%** (misses 52%) |
| GPTZero detection | 4% | **98%** |

---

## Project Structure

```
IOT/
│
├── ─── RAW DATA ────────────────────────────────────────────────────────────────
│   │
│   ├── human_phishing_emails.csv
│   │     50 legacy human-authored phishing/spam emails drawn from the Enron
│   │     dataset and a public phishing repository. Contains garbled OCR text,
│   │     random word padding, and broken formatting typical of pre-LLM spam.
│   │     Fields: email_id, subject, body, sender, target_type, phishing_technique,
│   │     urgency_level, industry_target, source_file, label.
│   │
│   ├── LLM_Generated_Emails.csv
│   │     50 phishing emails generated with GPT-4 using structured prompts.
│   │     Each email targets a specific IT/IoT role (IT Admin, IoT Operator,
│   │     Network Engineer, Cloud Admin) with a defined phishing technique and
│   │     urgency level. IDs: LLM_001–LLM_050.
│   │
│   ├── combined.csv
│   │     Master dataset merging all sources (517 rows total). Includes both
│   │     the original formatted bodies and cleaned/tokenised versions side by
│   │     side. Used as the primary input for feature extraction scripts.
│   │
│   ├── phishing_linguistic_features.csv
│   │     Pre-computed linguistic features for all 517 emails. Each row adds
│   │     10 columns to the base metadata: flesch_score, fk_grade,
│   │     sentiment_label, sentiment_score, perplexity, word_count,
│   │     sentence_count, avg_word_length, exclamation_count, capital_ratio.
│   │
│   └── evaluation_responses.csv
│         Results of the blind evaluation study (118 rows). A simulated
│         security-professional evaluator (EVAL_AI) rated 100 emails on five
│         1–5 Likert dimensions: legitimacy, urgency, professionalism,
│         trustworthiness, and click_likelihood. Includes the evaluator's
│         free-text comment and the true label (hidden during rating).
│
├── ─── DELIVERABLE 1 — Annotated Phishing Corpus (25%) ───────────────────────
│   │
│   ├── annotated_corpus_100.csv
│   │     The primary deliverable corpus. Exactly 50 human (H001–H050) and
│   │     50 LLM (L001–L050) emails with 21 annotation fields per row.
│   │     Adds a corpus_id, body_preview (first 200 chars), all linguistic
│   │     features from phishing_linguistic_features.csv, and an
│   │     annotation_notes column that flags detected patterns (e.g.
│   │     "LLM_pattern: security division | low_perplexity(<100) | URGENCY:HIGH").
│   │
│   └── build_corpus.py
│         Merges human_phishing_emails.csv + LLM_Generated_Emails.csv,
│         joins linguistic features, generates annotation_notes via regex
│         pattern matching, assigns corpus IDs, and writes annotated_corpus_100.csv.
│         Run: python build_corpus.py
│
├── ─── DELIVERABLE 2 — Linguistic Analysis Report (25%) ──────────────────────
│   │
│   ├── linguistic_analysis.py
│   │     Original feature extraction pipeline. Reads combined.csv, computes
│   │     Flesch/FK readability (textstat), GPT-2 perplexity (Hugging Face
│   │     Transformers), DistilBERT sentiment, and stylometric counts.
│   │     Writes results to phishing_linguistic_features.csv.
│   │
│   ├── generate_linguistic_analysis.py
│   │     Reads phishing_linguistic_features.csv and produces all 8 report
│   │     figures plus statistical_summary.csv. Runs Mann-Whitney U tests
│   │     on all 9 features and renders publication-ready matplotlib/seaborn
│   │     plots. Run: python generate_linguistic_analysis.py
│   │
│   └── linguistic_analysis_results/
│       │
│       ├── fig1_boxplots_all_features.png
│       │     3×3 grid of box plots comparing the full distribution of all
│       │     9 linguistic features between human and LLM corpora.
│       │
│       ├── fig2_mean_comparison_bar.png
│       │     Grouped bar chart of 6 key feature means with 95% confidence
│       │     interval error bars. Shows scale of human vs LLM differences.
│       │
│       ├── fig3_violin_plots.png
│       │     Violin plots for Perplexity, Word Count, and Flesch Readability,
│       │     revealing the full distribution shape beyond box plot summaries.
│       │
│       ├── fig4_perplexity_kde.png   ← strongest discriminator (p < 0.001)
│       │     Kernel density estimate showing the perplexity distributions of
│       │     both corpora. Human emails spread across 30–1500+; LLM emails
│       │     cluster tightly below 100. Median lines overlaid.
│       │
│       ├── fig5_sentiment_distribution.png
│       │     Stacked bar chart showing the proportion of POSITIVE / NEGATIVE
│       │     sentiment labels in each corpus. LLM emails are uniformly
│       │     high-confidence negative (threat/urgency framing).
│       │
│       ├── fig6_correlation_heatmaps.png
│       │     Side-by-side Pearson correlation heatmaps (human left, LLM right)
│       │     for all 8 numeric features. Reveals tighter feature coupling in
│       │     LLM emails due to templated generation.
│       │
│       ├── fig7_technique_urgency.png
│       │     Grouped bar charts breaking down phishing technique distribution
│       │     and urgency level distribution by corpus label.
│       │
│       ├── fig8_stats_table.png
│       │     Visual summary table of Mann-Whitney U test results: human mean,
│       │     LLM mean, delta, p-value, and significance flag for all 9 features.
│       │
│       └── statistical_summary.csv
│             Machine-readable version of the statistical results. Columns:
│             Feature, Human_Mean, Human_Median, Human_Std, LLM_Mean,
│             LLM_Median, LLM_Std, Delta_Mean, MannWhitneyU, p_value,
│             Significant_005.
│
├── ─── DELIVERABLE 3 — Detection Evaluation Results (20%) ────────────────────
│   │
│   ├── phase3_detection_evaluation.py
│   │     Main detection evaluation script. Sends each email to four live
│   │     security APIs: VirusTotal (72-engine AV + URL scan), Google Safe
│   │     Browsing (URL blocklist), OOPSpam (content-based spam classifier),
│   │     and GPTZero (AI-generated text detector). Caches responses to avoid
│   │     duplicate API calls. Computes detection/FN rates and chi-square tests.
│   │     Writes results to phase3_results/.
│   │
│   ├── generate_detection_report.py
│   │     Reads phase3_results/ CSVs and produces 6 formatted figures plus
│   │     detection_evaluation_summary.csv with key findings per tool.
│   │     Run: python generate_detection_report.py
│   │
│   ├── phase3_results/                    ← raw API output
│   │   ├── detection_results.csv          Individual per-email results from all
│   │   │                                  4 tools (vt_flagged, gsb_flagged,
│   │   │                                  oop_score, gptz_ai_prob, etc.)
│   │   ├── detection_metrics.csv          Aggregated detection rate and false
│   │   │                                  negative rate per tool per corpus.
│   │   ├── chi_square_tests.csv           Chi-square independence test results
│   │   │                                  for each tool (corpus vs detection outcome).
│   │   └── fig1–fig6 *.png               Figures generated by phase3_detection_evaluation.py
│   │
│   └── detection_evaluation_results/      ← reformatted report figures
│       ├── fig1_detection_rates.png
│       │     Grouped bar chart: detection rate (%) for human vs LLM emails
│       │     across all 5 tool configurations. Annotated with exact percentages.
│       │
│       ├── fig2_false_negative_rates.png
│       │     Mirror of fig1 showing false negative rates — what each tool misses.
│       │     Highlights that VirusTotal and GSB miss 52–60% of LLM emails.
│       │
│       ├── fig3_detection_heatmap.png
│       │     2×4 heatmap (green=high detection, red=low) comparing detection
│       │     and FN rates across all tools and corpora in one view.
│       │
│       ├── fig4_gptzero_distribution.png
│       │     KDE plot of GPTZero AI probability scores (0=human, 1=AI).
│       │     LLM emails cluster near 1.0; human emails cluster near 0.
│       │     Shows the 0.5 decision boundary.
│       │
│       ├── fig5_oopspam_scores.png
│       │     Histogram of OOPSpam spam scores (0–5) for both corpora.
│       │     Human emails score higher overall due to legacy spam signals.
│       │
│       ├── fig6_chi_square_table.png
│       │     Visual table of chi-square statistics and p-values per tool.
│       │     Only GPTZero achieves significance (p < 0.001).
│       │
│       └── detection_evaluation_summary.csv
│             One row per tool with: Human_Detection_%, LLM_Detection_%,
│             Detection_Gap_%, Human_FN_%, LLM_FN_%, Chi2_Statistic,
│             p_value, Statistically_Significant, Key_Finding.
│
├── ─── DELIVERABLE 4 — Technical Report (20%) ────────────────────────────────
│   │
│   ├── IoT_Phishing_Technical_Report.docx
│   │     12-page formal Word document. Sections: Executive Summary →
│   │     Introduction → Methodology → Annotated Corpus → Linguistic Analysis →
│   │     Detection Evaluation → Human Evaluation → Discussion →
│   │     Recommendations → Conclusion → References → Appendix.
│   │     Includes 5 data tables, 9 embedded figures, page numbers,
│   │     running header/footer, and A4 professional layout.
│   │
│   └── create_technical_report.js
│         Node.js script using the docx library to programmatically generate
│         IoT_Phishing_Technical_Report.docx. Embeds figures from
│         linguistic_analysis_results/ and detection_evaluation_results/.
│         Run: node create_technical_report.js
│
├── ─── DELIVERABLE 5 — Presentation & Demo (10%) ──────────────────────────────
│   │
│   ├── IoT_Phishing_Research_Presentation.pptx
│   │     13-slide research deck with navy/red/blue palette. Contains native
│   │     editable bar charts (not screenshots), side-by-side email comparison,
│   │     stat callout slides, and a recommendations priority matrix.
│   │     Slides: Title → Agenda → The Problem → Methodology → Corpus →
│   │     Sample Comparison → Linguistic Analysis → Detection Evaluation →
│   │     Human Evaluation → 149% Finding → Recommendations → Conclusion → Q&A.
│   │
│   └── create_presentation.js
│         Node.js script using pptxgenjs to programmatically generate the
│         presentation. All charts are native PowerPoint objects (editable
│         in PowerPoint/Google Slides). Run: node create_presentation.js
│
└── ─── OTHER ───────────────────────────────────────────────────────────────────
    │
    ├── app.py
    │     Streamlit web application providing two modes: (1) Evaluation Interface —
    │     displays emails one at a time and collects 5-dimension Likert ratings from
    │     a human evaluator with ethical consent gating; (2) Analysis Dashboard —
    │     shows comparative statistics, visualisations, and downloads.
    │     Run: streamlit run app.py
    │
    └── Phase5_Recommendations.md
          Standalone recommendations report based on the blind evaluation findings.
          Covers email security system upgrades (P1–P3 priority), user training
          curricula ("Professionalism Trap", "Stop-Domain-Check-Decide"), and a
          priority matrix table ranking each recommendation by impact and effort.
```

---

## Deliverables

### 1. Annotated Phishing Corpus (25%)
**File:** `annotated_corpus_100.csv`

100-sample balanced corpus with full metadata annotation:
- **50 human** emails (Enron dataset + public phishing DB)
- **50 LLM** emails (GPT-4, structured prompts targeting IT/IoT roles)
- 21 fields including: `phishing_technique`, `urgency_level`, `target_type`, `industry_target`, 10 linguistic features, and `annotation_notes`

Regenerate: `python build_corpus.py`

---

### 2. Linguistic Analysis Report (25%)
**Folder:** `linguistic_analysis_results/`

Statistical comparison of 9 linguistic features across both corpora:

| Feature | Significant? | p-value |
|---------|-------------|---------|
| GPT-2 Perplexity | **YES** | < 0.001 |
| Word Count | **YES** | < 0.001 |
| Exclamation Count | **YES** | < 0.001 |
| Capital Letter Ratio | **YES** | < 0.001 |
| Sentence Count | **YES** | 0.025 |
| Sentiment Confidence | **YES** | 0.0006 |
| Flesch Readability | No | 0.620 |
| FK Grade Level | No | 0.059 |
| Avg Word Length | No | 0.084 |

Regenerate: `python generate_linguistic_analysis.py`

---

### 3. Detection Evaluation Results (20%)
**Folder:** `detection_evaluation_results/`

Four commercial/AI security tools evaluated against both corpora:

| Tool | Human Detection | LLM Detection | LLM False Negative | Chi² p-value |
|------|----------------|--------------|-------------------|-------------|
| VirusTotal | 60% | 48% | **52%** | 0.316 (n.s.) |
| Google Safe Browsing | 52% | 40% | **60%** | 0.316 (n.s.) |
| OOPSpam | 72% | 58% | **42%** | 0.208 (n.s.) |
| GPTZero | 4% | **98%** | 2% | **< 0.001** |
| Any Commercial | 96% | 80% | 20% | — |

Regenerate: `python generate_detection_report.py`

---

### 4. Technical Report (20%)
**File:** `IoT_Phishing_Technical_Report.docx`

12-page formal research report covering:
Introduction → Methodology → Annotated Corpus → Linguistic Analysis → Detection Evaluation → Human Evaluation → Discussion → Recommendations → Conclusion → References + Appendix

Regenerate: `node create_technical_report.js`

---

### 5. Presentation & Demo (10%)
**File:** `IoT_Phishing_Research_Presentation.pptx`

13-slide research presentation with native editable charts:
1. Title
2. Agenda
3. The Problem (why LLM phishing is a new threat)
4. Methodology
5. Corpus Overview
6. Sample Email Comparison (side-by-side)
7. Linguistic Analysis Results
8. Detection Evaluation
9. Human Evaluation
10. The 149% Finding
11. Recommendations
12. Conclusion
13. Q&A

Regenerate: `node create_presentation.js`

---

## Setup & Reproduction

### Python dependencies
```bash
pip install pandas numpy matplotlib seaborn scipy textstat transformers torch
```

### Node.js dependencies
```bash
npm install
```

### Reproduce all deliverables
```bash
# 1. Annotated corpus
python build_corpus.py

# 2. Linguistic analysis figures
python generate_linguistic_analysis.py

# 3. Detection evaluation figures
python generate_detection_report.py

# 4. Technical report (Word doc)
node create_technical_report.js

# 5. Presentation (PowerPoint)
node create_presentation.js
```

### Run the Streamlit evaluation interface
```bash
pip install streamlit
streamlit run app.py
```

---

## Corpus Annotation Schema

| Field | Description | Example Values |
|-------|-------------|----------------|
| `corpus_id` | Sequential ID (H001–H050, L001–L050) | `H001`, `L023` |
| `label` | Corpus source | `human`, `llm` |
| `phishing_technique` | Attack vector | `impersonation`, `authority_spoofing`, `urgency`, `credential_harvesting` |
| `urgency_level` | Time-pressure intensity | `low`, `medium`, `high` |
| `target_type` | Intended victim role | `IT_admin`, `IoT_Operator`, `Network_Engineer`, `Cloud_admin` |
| `industry_target` | Sector context | `IoT`, `IT`, `Cloud` |
| `flesch_score` | Readability (higher = easier) | `30.1` (human), `26.1` (LLM) |
| `perplexity` | GPT-2 fluency score (lower = more AI-like) | `400+` (human), `~41` (LLM) |
| `annotation_notes` | Qualitative observation tags | `LLM_pattern: security division \| low_perplexity(<100)` |

---

## Top Recommendations

**P1 — Immediate**
- Deploy LLM-style template detection in email gateways
- Implement Urgency × Professionalism composite risk score
- Launch "Professionalism Trap" security awareness training module
- Train users on the "Stop → Domain-Check → Decide" protocol

**P2 — Short Term**
- Add domain registration age warnings for credential-request emails
- Enforce DMARC/DKIM/SPF on IT admin and IoT operator inboxes
- Update simulated phishing campaigns with AI-generated templates

---

## Citation

If you use this corpus or findings, please cite:

```
IoT Phishing Research Project (2026).
LLM-Generated vs Human-Authored Phishing Emails:
A Corpus-Based Linguistic and Detection Analysis for IoT/IT Security.
Misr International University.
GitHub: https://github.com/ZiadSamy202205959/IOT
```

---

## License

For academic research use only. The phishing email corpus is derived from publicly available datasets (Enron spam corpus, public phishing repositories) and AI-generated content created for defensive security research purposes.
