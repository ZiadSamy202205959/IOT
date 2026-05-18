"""
Generates detection evaluation figures and formatted summary CSV.
Output: detection_evaluation_results/
"""

import os
import pandas as pd
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import matplotlib.patches as mpatches
import seaborn as sns

OUT_DIR = "detection_evaluation_results"
os.makedirs(OUT_DIR, exist_ok=True)

plt.rcParams.update({"font.family": "DejaVu Sans", "font.size": 11})

# ── Load existing results ──────────────────────────────────────────────────
metrics_df   = pd.read_csv("phase3_results/detection_metrics.csv")
chi_df       = pd.read_csv("phase3_results/chi_square_tests.csv")
det_df       = pd.read_csv("phase3_results/detection_results.csv")

# Palette
TOOL_COLORS  = {
    "VirusTotal":        "#E63946",
    "Google Safe Browsing": "#457B9D",
    "OOPSpam":           "#2a9d8f",
    "GPTZero (AI)":      "#e9c46a",
    "Any Commercial":    "#6d6875",
}
CORPUS_COLORS = {"HUMAN": "#E63946", "LLM": "#457B9D"}

# ── FIG 1: Detection Rates — grouped bar ──────────────────────────────────
tools    = ["VirusTotal", "Google Safe Browsing", "OOPSpam", "GPTZero (AI)", "Any Commercial"]
hum_det  = metrics_df[metrics_df["Corpus"] == "HUMAN"].set_index("Tool")["Detection Rate"]
llm_det  = metrics_df[metrics_df["Corpus"] == "LLM"].set_index("Tool")["Detection Rate"]

x = np.arange(len(tools))
w = 0.35
fig, ax = plt.subplots(figsize=(13, 6))
bars_h = ax.bar(x - w/2, [hum_det[t]*100 for t in tools], w,
                label="Human Phishing", color=CORPUS_COLORS["HUMAN"], alpha=0.85)
bars_l = ax.bar(x + w/2, [llm_det[t]*100 for t in tools], w,
                label="LLM-Generated", color=CORPUS_COLORS["LLM"], alpha=0.85)

for bar in bars_h:
    ax.text(bar.get_x() + bar.get_width()/2, bar.get_height() + 1,
            f"{bar.get_height():.0f}%", ha="center", va="bottom", fontsize=9.5)
for bar in bars_l:
    ax.text(bar.get_x() + bar.get_width()/2, bar.get_height() + 1,
            f"{bar.get_height():.0f}%", ha="center", va="bottom", fontsize=9.5)

ax.set_xticks(x)
ax.set_xticklabels(tools, fontsize=10)
ax.set_ylabel("Detection Rate (%)", fontsize=11)
ax.set_ylim(0, 115)
ax.set_title("Detection Rates by Security Tool: Human vs LLM Phishing", fontsize=13, fontweight="bold")
ax.legend(fontsize=11)
ax.axhline(50, color="gray", linestyle=":", alpha=0.6, label="50% baseline")
ax.grid(axis="y", linestyle="--", alpha=0.4)
plt.tight_layout()
fig.savefig(f"{OUT_DIR}/fig1_detection_rates.png", dpi=150, bbox_inches="tight")
plt.close(fig)
print("Saved fig1_detection_rates.png")


# ── FIG 2: False Negative Rates ───────────────────────────────────────────
hum_fn = metrics_df[metrics_df["Corpus"] == "HUMAN"].set_index("Tool")["FN Rate"]
llm_fn = metrics_df[metrics_df["Corpus"] == "LLM"].set_index("Tool")["FN Rate"]

fig, ax = plt.subplots(figsize=(13, 6))
bars_h = ax.bar(x - w/2, [hum_fn[t]*100 for t in tools], w,
                label="Human Phishing", color=CORPUS_COLORS["HUMAN"], alpha=0.85)
bars_l = ax.bar(x + w/2, [llm_fn[t]*100 for t in tools], w,
                label="LLM-Generated", color=CORPUS_COLORS["LLM"], alpha=0.85)

for bar in list(bars_h) + list(bars_l):
    ax.text(bar.get_x() + bar.get_width()/2, bar.get_height() + 1,
            f"{bar.get_height():.0f}%", ha="center", va="bottom", fontsize=9.5)

ax.set_xticks(x)
ax.set_xticklabels(tools, fontsize=10)
ax.set_ylabel("False Negative Rate (%)", fontsize=11)
ax.set_ylim(0, 115)
ax.set_title("False Negative Rates: What Each Tool Misses", fontsize=13, fontweight="bold")
ax.legend(fontsize=11)
ax.grid(axis="y", linestyle="--", alpha=0.4)
plt.tight_layout()
fig.savefig(f"{OUT_DIR}/fig2_false_negative_rates.png", dpi=150, bbox_inches="tight")
plt.close(fig)
print("Saved fig2_false_negative_rates.png")


# ── FIG 3: Heatmap — detection rate matrix ────────────────────────────────
pivot_data = {
    "Tool": tools,
    "Human Detection (%)": [hum_det[t]*100 for t in tools],
    "LLM Detection (%)":   [llm_det[t]*100 for t in tools],
    "Human FN (%)":        [hum_fn[t]*100 for t in tools],
    "LLM FN (%)":          [llm_fn[t]*100 for t in tools],
}
hm_df = pd.DataFrame(pivot_data).set_index("Tool")

fig, ax = plt.subplots(figsize=(10, 5))
sns.heatmap(
    hm_df, annot=True, fmt=".0f", ax=ax,
    cmap="RdYlGn", vmin=0, vmax=100,
    linewidths=0.5, linecolor="white",
    annot_kws={"size": 11, "fontweight": "bold"},
    cbar_kws={"label": "Rate (%)"},
)
ax.set_title("Detection & False Negative Rate Matrix", fontsize=13, fontweight="bold")
ax.set_xticklabels(ax.get_xticklabels(), rotation=20, ha="right")
ax.set_yticklabels(ax.get_yticklabels(), rotation=0)
plt.tight_layout()
fig.savefig(f"{OUT_DIR}/fig3_detection_heatmap.png", dpi=150, bbox_inches="tight")
plt.close(fig)
print("Saved fig3_detection_heatmap.png")


# ── FIG 4: GPTZero AI probability distribution ────────────────────────────
if "gptz_ai_prob" in det_df.columns:
    fig, ax = plt.subplots(figsize=(10, 5))
    det_df[det_df["label"] == "human"]["gptz_ai_prob"].plot.kde(
        ax=ax, color=CORPUS_COLORS["HUMAN"], linewidth=2.5, label="Human Phishing")
    det_df[det_df["label"] == "llm"]["gptz_ai_prob"].plot.kde(
        ax=ax, color=CORPUS_COLORS["LLM"],   linewidth=2.5, label="LLM-Generated")
    ax.axvline(0.5, color="black", linestyle="--", alpha=0.7, label="0.5 decision boundary")
    ax.set_xlabel("GPTZero AI Probability Score (0=human, 1=AI)", fontsize=11)
    ax.set_ylabel("Density", fontsize=11)
    ax.set_title("GPTZero AI Probability Distribution by Corpus", fontsize=13, fontweight="bold")
    ax.legend(fontsize=10)
    ax.set_xlim(0, 1)
    ax.grid(linestyle="--", alpha=0.4)
    plt.tight_layout()
    fig.savefig(f"{OUT_DIR}/fig4_gptzero_distribution.png", dpi=150, bbox_inches="tight")
    plt.close(fig)
    print("Saved fig4_gptzero_distribution.png")


# ── FIG 5: OOPSpam score comparison ──────────────────────────────────────
if "oop_score" in det_df.columns:
    fig, ax = plt.subplots(figsize=(9, 5))
    oop_h = det_df[det_df["label"] == "human"]["oop_score"].dropna()
    oop_l = det_df[det_df["label"] == "llm"]["oop_score"].dropna()
    ax.hist(oop_h, bins=range(0, 7), alpha=0.7, color=CORPUS_COLORS["HUMAN"],
            label="Human Phishing", rwidth=0.8, align="left")
    ax.hist(oop_l, bins=range(0, 7), alpha=0.7, color=CORPUS_COLORS["LLM"],
            label="LLM-Generated", rwidth=0.8, align="mid")
    ax.set_xlabel("OOPSpam Score (higher = more likely spam)", fontsize=11)
    ax.set_ylabel("Email Count", fontsize=11)
    ax.set_title("OOPSpam Score Distribution by Corpus", fontsize=13, fontweight="bold")
    ax.legend(fontsize=10)
    ax.grid(axis="y", linestyle="--", alpha=0.4)
    plt.tight_layout()
    fig.savefig(f"{OUT_DIR}/fig5_oopspam_scores.png", dpi=150, bbox_inches="tight")
    plt.close(fig)
    print("Saved fig5_oopspam_scores.png")


# ── FIG 6: Chi-square test summary table ──────────────────────────────────
fig, ax = plt.subplots(figsize=(10, 3))
ax.axis("off")
col_headers = ["Tool", "Chi-Square Stat", "p-value", "Significant (p<0.05)"]
table_data  = [
    [
        row["Tool"],
        f"{row['chi2']:.4f}",
        f"{row['p_value']:.6f}" if row['p_value'] >= 0.0001 else "< 0.0001",
        "YES" if row["significant (p<0.05)"] else "NO",
    ]
    for _, row in chi_df.iterrows()
]

tbl = ax.table(cellText=table_data, colLabels=col_headers, loc="center", cellLoc="center")
tbl.auto_set_font_size(False)
tbl.set_fontsize(10)
tbl.scale(1.3, 2.0)

for (row, col), cell in tbl.get_celld().items():
    if row == 0:
        cell.set_facecolor("#1d3557")
        cell.set_text_props(color="white", fontweight="bold")
    elif table_data[row-1][-1] == "YES":
        cell.set_facecolor("#a8dadc" if row % 2 == 0 else "#caf0f8")
    else:
        cell.set_facecolor("#f1faee" if row % 2 == 0 else "#ffffff")

ax.set_title("Chi-Square Independence Tests: Detection by Corpus", fontsize=12, fontweight="bold", pad=15)
plt.tight_layout()
fig.savefig(f"{OUT_DIR}/fig6_chi_square_table.png", dpi=150, bbox_inches="tight")
plt.close(fig)
print("Saved fig6_chi_square_table.png")


# ── Formatted detection summary CSV ──────────────────────────────────────
summary = []
for tool in tools:
    hd = hum_det.get(tool, 0)
    ld = llm_det.get(tool, 0)
    hf = hum_fn.get(tool, 0)
    lf = llm_fn.get(tool, 0)
    chi_row = chi_df[chi_df["Tool"] == tool]
    chi_val = chi_row["chi2"].values[0] if len(chi_row) else "N/A"
    p_val   = chi_row["p_value"].values[0] if len(chi_row) else "N/A"
    sig     = chi_row["significant (p<0.05)"].values[0] if len(chi_row) else "N/A"
    summary.append({
        "Tool":                    tool,
        "Human_Detection_%":       round(hd * 100, 1),
        "LLM_Detection_%":         round(ld * 100, 1),
        "Detection_Gap_%":         round((hd - ld) * 100, 1),
        "Human_FN_%":              round(hf * 100, 1),
        "LLM_FN_%":                round(lf * 100, 1),
        "Chi2_Statistic":          chi_val,
        "p_value":                 p_val,
        "Statistically_Significant": sig,
        "Key_Finding": (
            "GPTZero detects AI-generated text with 98% accuracy (LLM). Legacy tools underperform on LLM." if tool == "GPTZero (AI)"
            else "Traditional antivirus misses 52% of LLM phishing." if tool == "VirusTotal"
            else "URL-based detection misses 60% of LLM emails (no malicious URLs in templates)." if tool == "Google Safe Browsing"
            else "Content-based scoring catches 58% of LLM phishing; better than URL tools." if tool == "OOPSpam"
            else "Ensemble of commercial tools catches 80% of LLM but still misses 20%."
        ),
    })

summary_df = pd.DataFrame(summary)
summary_df.to_csv(f"{OUT_DIR}/detection_evaluation_summary.csv", index=False)
print(f"\nDetection Summary:")
print(summary_df[["Tool", "Human_Detection_%", "LLM_Detection_%", "Detection_Gap_%", "Statistically_Significant"]].to_string(index=False))
print(f"\nAll detection outputs saved to: {OUT_DIR}/")
