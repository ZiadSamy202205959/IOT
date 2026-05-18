"""
Linguistic Analysis Report Generator
Produces all figures + a summary stats CSV for the Linguistic Analysis Report deliverable.
Output folder: linguistic_analysis_results/
"""

import os
import warnings
import pandas as pd
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import matplotlib.patches as mpatches
import seaborn as sns
from scipy import stats

warnings.filterwarnings("ignore")

OUT_DIR = "linguistic_analysis_results"
os.makedirs(OUT_DIR, exist_ok=True)

# ── Palette ───────────────────────────────────────────────────────────────────
COLORS  = {"human": "#E63946", "llm": "#457B9D"}
LABELS  = {"human": "Human Phishing", "llm": "LLM-Generated"}
plt.rcParams.update({"font.family": "DejaVu Sans", "font.size": 11})

# ── Load data ─────────────────────────────────────────────────────────────────
df = pd.read_csv("phishing_linguistic_features.csv")
df = df[df["label"].isin(["human", "llm"])].copy()

# Clean: clip extreme perplexity values for visualisation only
df["perplexity_clipped"] = df["perplexity"].clip(upper=1500)
# Clip negative Flesch scores
df["flesch_clipped"] = df["flesch_score"].clip(lower=0)

human = df[df["label"] == "human"]
llm   = df[df["label"] == "llm"]

print(f"Dataset: {len(human)} human, {len(llm)} LLM emails")

# ── Feature definitions ───────────────────────────────────────────────────────
FEATURES = {
    "flesch_clipped":      "Flesch Readability Score",
    "fk_grade":            "Flesch-Kincaid Grade Level",
    "perplexity_clipped":  "GPT-2 Perplexity (capped 1500)",
    "word_count":          "Word Count",
    "sentence_count":      "Sentence Count",
    "avg_word_length":     "Avg Word Length (chars)",
    "exclamation_count":   "Exclamation Mark Count",
    "capital_ratio":       "Capital Letter Ratio",
    "sentiment_score":     "Sentiment Confidence Score",
}


# ════════════════════════════════════════════════════════════════════════════
# FIG 1: Box plots — 9 features side-by-side
# ════════════════════════════════════════════════════════════════════════════
fig, axes = plt.subplots(3, 3, figsize=(15, 11))
fig.suptitle("Linguistic Feature Distributions: Human vs LLM Phishing Emails",
             fontsize=14, fontweight="bold", y=1.01)

for ax, (col, title) in zip(axes.flat, FEATURES.items()):
    data_h = human[col].dropna()
    data_l = llm[col].dropna()
    bp = ax.boxplot(
        [data_h, data_l],
        patch_artist=True,
        medianprops=dict(color="black", linewidth=2),
        widths=0.5,
    )
    for patch, color in zip(bp["boxes"], [COLORS["human"], COLORS["llm"]]):
        patch.set_facecolor(color)
        patch.set_alpha(0.75)
    ax.set_xticks([1, 2])
    ax.set_xticklabels(["Human", "LLM"], fontsize=10)
    ax.set_title(title, fontsize=10, fontweight="bold")
    ax.set_ylabel("Value", fontsize=9)
    ax.grid(axis="y", linestyle="--", alpha=0.5)

plt.tight_layout()
fig.savefig(f"{OUT_DIR}/fig1_boxplots_all_features.png", dpi=150, bbox_inches="tight")
plt.close(fig)
print("Saved fig1_boxplots_all_features.png")


# ════════════════════════════════════════════════════════════════════════════
# FIG 2: Mean comparison bar chart with 95% CI error bars
# ════════════════════════════════════════════════════════════════════════════
FEAT_SUBSET = {
    "flesch_clipped":     "Flesch Score",
    "fk_grade":           "FK Grade",
    "perplexity_clipped": "Perplexity",
    "word_count":         "Word Count",
    "avg_word_length":    "Avg Word Len",
    "exclamation_count":  "Exclamation !",
}

x  = np.arange(len(FEAT_SUBSET))
w  = 0.35
fig, ax = plt.subplots(figsize=(13, 6))

for i, (col, label) in enumerate(FEAT_SUBSET.items()):
    h_vals = human[col].dropna()
    l_vals = llm[col].dropna()
    h_mean, h_se = h_vals.mean(), h_vals.sem() * 1.96
    l_mean, l_se = l_vals.mean(), l_vals.sem() * 1.96

    ax.bar(x[i] - w/2, h_mean, w, color=COLORS["human"], alpha=0.8,
           yerr=h_se, capsize=5, error_kw=dict(elinewidth=1.5))
    ax.bar(x[i] + w/2, l_mean, w, color=COLORS["llm"],   alpha=0.8,
           yerr=l_se, capsize=5, error_kw=dict(elinewidth=1.5))

ax.set_xticks(x)
ax.set_xticklabels(list(FEAT_SUBSET.values()), fontsize=11)
ax.set_ylabel("Mean Value (± 95% CI)", fontsize=11)
ax.set_title("Mean Feature Comparison: Human vs LLM Phishing Emails", fontsize=13, fontweight="bold")
ax.legend(handles=[
    mpatches.Patch(color=COLORS["human"], alpha=0.8, label="Human Phishing"),
    mpatches.Patch(color=COLORS["llm"],   alpha=0.8, label="LLM-Generated"),
], fontsize=11)
ax.grid(axis="y", linestyle="--", alpha=0.5)
plt.tight_layout()
fig.savefig(f"{OUT_DIR}/fig2_mean_comparison_bar.png", dpi=150, bbox_inches="tight")
plt.close(fig)
print("Saved fig2_mean_comparison_bar.png")


# ════════════════════════════════════════════════════════════════════════════
# FIG 3: Violin plots — Perplexity, Word Count, Flesch
# ════════════════════════════════════════════════════════════════════════════
VIO_FEATS = {
    "perplexity_clipped": "GPT-2 Perplexity (capped)",
    "word_count":         "Word Count",
    "flesch_clipped":     "Flesch Readability",
}
fig, axes = plt.subplots(1, 3, figsize=(14, 6))
fig.suptitle("Feature Distribution Shape: Human vs LLM", fontsize=13, fontweight="bold")

for ax, (col, title) in zip(axes, VIO_FEATS.items()):
    plot_df = df[["label", col]].dropna()
    plot_df = plot_df[plot_df["label"].isin(["human", "llm"])]
    sns.violinplot(
        data=plot_df, x="label", y=col, ax=ax,
        palette={"human": COLORS["human"], "llm": COLORS["llm"]},
        inner="box", linewidth=1.2,
    )
    ax.set_title(title, fontsize=11, fontweight="bold")
    ax.set_xlabel("")
    ax.set_xticklabels(["Human", "LLM"], fontsize=11)
    ax.set_ylabel("Value", fontsize=10)
    ax.grid(axis="y", linestyle="--", alpha=0.4)

plt.tight_layout()
fig.savefig(f"{OUT_DIR}/fig3_violin_plots.png", dpi=150, bbox_inches="tight")
plt.close(fig)
print("Saved fig3_violin_plots.png")


# ════════════════════════════════════════════════════════════════════════════
# FIG 4: Perplexity KDE (density) — the strongest discriminator
# ════════════════════════════════════════════════════════════════════════════
fig, ax = plt.subplots(figsize=(10, 5))
human["perplexity_clipped"].plot.kde(ax=ax, color=COLORS["human"],
                                     linewidth=2.5, label="Human Phishing")
llm["perplexity_clipped"].plot.kde(  ax=ax, color=COLORS["llm"],
                                     linewidth=2.5, label="LLM-Generated")
ax.axvline(human["perplexity_clipped"].median(), color=COLORS["human"],
           linestyle="--", alpha=0.7, label=f"Human median={human['perplexity_clipped'].median():.0f}")
ax.axvline(llm["perplexity_clipped"].median(),   color=COLORS["llm"],
           linestyle="--", alpha=0.7, label=f"LLM median={llm['perplexity_clipped'].median():.0f}")
ax.set_xlabel("GPT-2 Perplexity Score (lower = more fluent / AI-like)", fontsize=11)
ax.set_ylabel("Density", fontsize=11)
ax.set_title("Perplexity Distribution: Human vs LLM Phishing Emails", fontsize=13, fontweight="bold")
ax.legend(fontsize=10)
ax.grid(linestyle="--", alpha=0.4)
ax.set_xlim(left=0)
plt.tight_layout()
fig.savefig(f"{OUT_DIR}/fig4_perplexity_kde.png", dpi=150, bbox_inches="tight")
plt.close(fig)
print("Saved fig4_perplexity_kde.png")


# ════════════════════════════════════════════════════════════════════════════
# FIG 5: Sentiment label distribution — stacked bar
# ════════════════════════════════════════════════════════════════════════════
sent_counts = (
    df.groupby(["label", "sentiment_label"])
    .size()
    .reset_index(name="count")
)
sent_pivot = sent_counts.pivot(index="label", columns="sentiment_label", values="count").fillna(0)
sent_pct = sent_pivot.div(sent_pivot.sum(axis=1), axis=0) * 100

fig, ax = plt.subplots(figsize=(8, 5))
sent_pct.loc[["human", "llm"]].plot(
    kind="bar", stacked=True, ax=ax,
    color=["#2a9d8f", "#e9c46a", "#e76f51"][:len(sent_pct.columns)],
    alpha=0.85, edgecolor="white",
)
ax.set_xticklabels(["Human Phishing", "LLM-Generated"], rotation=0, fontsize=11)
ax.set_ylabel("Proportion (%)", fontsize=11)
ax.set_title("Sentiment Label Distribution by Corpus", fontsize=13, fontweight="bold")
ax.legend(title="Sentiment", bbox_to_anchor=(1.02, 1), loc="upper left")
ax.set_ylim(0, 110)
ax.grid(axis="y", linestyle="--", alpha=0.4)
plt.tight_layout()
fig.savefig(f"{OUT_DIR}/fig5_sentiment_distribution.png", dpi=150, bbox_inches="tight")
plt.close(fig)
print("Saved fig5_sentiment_distribution.png")


# ════════════════════════════════════════════════════════════════════════════
# FIG 6: Correlation heatmap (LLM only — tighter feature relationships)
# ════════════════════════════════════════════════════════════════════════════
CORR_COLS = [
    "flesch_clipped", "fk_grade", "perplexity_clipped",
    "word_count", "sentence_count", "avg_word_length",
    "exclamation_count", "sentiment_score",
]
CORR_LABELS = [
    "Flesch", "FK Grade", "Perplexity", "Word Count",
    "Sent Count", "Avg Word Len", "Excl. Count", "Sentiment",
]

fig, axes = plt.subplots(1, 2, figsize=(16, 7))
for ax, (subset, title) in zip(axes, [(human, "Human"), (llm, "LLM")]):
    corr = subset[CORR_COLS].corr()
    corr.columns = CORR_LABELS
    corr.index   = CORR_LABELS
    mask = np.triu(np.ones_like(corr, dtype=bool), k=1)
    sns.heatmap(
        corr, ax=ax, annot=True, fmt=".2f",
        cmap="RdYlGn", vmin=-1, vmax=1,
        linewidths=0.5, linecolor="white",
        annot_kws={"size": 8},
    )
    ax.set_title(f"Feature Correlations — {title} Emails", fontsize=12, fontweight="bold")
    ax.tick_params(axis="x", rotation=45, labelsize=9)
    ax.tick_params(axis="y", rotation=0,  labelsize=9)

plt.tight_layout()
fig.savefig(f"{OUT_DIR}/fig6_correlation_heatmaps.png", dpi=150, bbox_inches="tight")
plt.close(fig)
print("Saved fig6_correlation_heatmaps.png")


# ════════════════════════════════════════════════════════════════════════════
# FIG 7: Urgency × Phishing technique breakdown (from corpus metadata)
# ════════════════════════════════════════════════════════════════════════════
try:
    corpus = pd.read_csv("annotated_corpus_100.csv")
    fig, axes = plt.subplots(1, 2, figsize=(14, 5))

    for ax, (grp_col, title) in zip(axes, [
        ("phishing_technique", "Phishing Technique Distribution"),
        ("urgency_level",      "Urgency Level Distribution"),
    ]):
        counts = (
            corpus.groupby(["label", grp_col])
            .size().reset_index(name="n")
        )
        pivot = counts.pivot(index=grp_col, columns="label", values="n").fillna(0)
        pivot[["human", "llm"]].plot(
            kind="bar", ax=ax, alpha=0.85,
            color=[COLORS["human"], COLORS["llm"]],
            edgecolor="white",
        )
        ax.set_title(title, fontsize=12, fontweight="bold")
        ax.set_xlabel("")
        ax.set_ylabel("Count", fontsize=10)
        ax.legend(["Human", "LLM"], fontsize=10)
        ax.tick_params(axis="x", rotation=30)
        ax.grid(axis="y", linestyle="--", alpha=0.4)

    plt.tight_layout()
    fig.savefig(f"{OUT_DIR}/fig7_technique_urgency.png", dpi=150, bbox_inches="tight")
    plt.close(fig)
    print("Saved fig7_technique_urgency.png")
except Exception as e:
    print(f"Skipping fig7: {e}")


# ════════════════════════════════════════════════════════════════════════════
# Statistical Summary Table (Mann-Whitney U tests)
# ════════════════════════════════════════════════════════════════════════════
stat_rows = []
for col, label in FEATURES.items():
    h_vals = human[col].dropna()
    l_vals = llm[col].dropna()
    if len(h_vals) < 3 or len(l_vals) < 3:
        continue
    u_stat, p_val = stats.mannwhitneyu(h_vals, l_vals, alternative="two-sided")
    stat_rows.append({
        "Feature":          label,
        "Human_Mean":       round(h_vals.mean(), 3),
        "Human_Median":     round(h_vals.median(), 3),
        "Human_Std":        round(h_vals.std(), 3),
        "LLM_Mean":         round(l_vals.mean(), 3),
        "LLM_Median":       round(l_vals.median(), 3),
        "LLM_Std":          round(l_vals.std(), 3),
        "Delta_Mean":       round(l_vals.mean() - h_vals.mean(), 3),
        "MannWhitneyU":     round(u_stat, 2),
        "p_value":          round(p_val, 6),
        "Significant_005":  "Yes" if p_val < 0.05 else "No",
    })

stats_df = pd.DataFrame(stat_rows)
stats_df.to_csv(f"{OUT_DIR}/statistical_summary.csv", index=False)
print(f"\nStatistical Summary:")
print(stats_df[["Feature", "Human_Mean", "LLM_Mean", "Delta_Mean", "p_value", "Significant_005"]].to_string(index=False))


# ════════════════════════════════════════════════════════════════════════════
# FIG 8: Statistical significance summary table (visual)
# ════════════════════════════════════════════════════════════════════════════
fig, ax = plt.subplots(figsize=(13, 5))
ax.axis("off")
col_headers = ["Feature", "Human Mean", "LLM Mean", "Delta", "p-value", "Sig?"]
table_data  = [
    [
        r["Feature"],
        f"{r['Human_Mean']:.2f}",
        f"{r['LLM_Mean']:.2f}",
        f"{r['Delta_Mean']:+.2f}",
        f"{r['p_value']:.4f}" if r["p_value"] >= 0.0001 else "< 0.0001",
        r["Significant_005"],
    ]
    for _, r in stats_df.iterrows()
]

tbl = ax.table(
    cellText=table_data, colLabels=col_headers,
    loc="center", cellLoc="center",
)
tbl.auto_set_font_size(False)
tbl.set_fontsize(9.5)
tbl.scale(1.2, 1.6)

for (row, col), cell in tbl.get_celld().items():
    if row == 0:
        cell.set_facecolor("#1d3557")
        cell.set_text_props(color="white", fontweight="bold")
    elif table_data[row - 1][-1] == "Yes":
        cell.set_facecolor("#a8dadc" if row % 2 == 0 else "#caf0f8")
    else:
        cell.set_facecolor("#f1faee" if row % 2 == 0 else "#ffffff")

ax.set_title(
    "Mann-Whitney U Test: Human vs LLM Linguistic Features",
    fontsize=12, fontweight="bold", pad=15,
)
plt.tight_layout()
fig.savefig(f"{OUT_DIR}/fig8_stats_table.png", dpi=150, bbox_inches="tight")
plt.close(fig)
print("Saved fig8_stats_table.png")

print(f"\nAll outputs saved to: {OUT_DIR}/")
