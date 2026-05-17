"""
Phase 3 — Detection Evaluation
================================
Tools used:
  1. VirusTotal API       — email content/URL scanning (free tier)
  2. Google Safe Browsing — URL extraction + reputation check (free)
  3. OOPSpam API          — spam/phishing content classifier (free tier)
  4. GPTZero API          — AI-generated text detection

Metrics: Detection Rate, False Negative Rate, per-tool and aggregate.
"""

import os
import re
import time
import hashlib
import json
import base64
import logging
from pathlib import Path
from typing import Optional

import pandas as pd
import numpy as np
import requests
import matplotlib.pyplot as plt
import matplotlib.patches as mpatches
import seaborn as sns
from scipy import stats

# ── Logging ──────────────────────────────────────────────────────────────────
logging.basicConfig(level=logging.INFO, format="%(asctime)s  %(levelname)s  %(message)s")
log = logging.getLogger(__name__)

# ── API Keys — set via environment variables or replace here ─────────────────
VT_API_KEY       = os.getenv("VT_API_KEY", "YOUR_VIRUSTOTAL_KEY")
GSB_API_KEY      = os.getenv("GSB_API_KEY", "YOUR_GOOGLE_SAFE_BROWSING_KEY")
OOPSPAM_API_KEY  = os.getenv("OOPSPAM_API_KEY", "YOUR_OOPSPAM_KEY")
GPTZERO_API_KEY  = os.getenv("GPTZERO_API_KEY", "YOUR_GPTZERO_KEY")

CORPUS_PATH = Path("combined.csv")
RESULTS_DIR = Path("phase3_results")
RESULTS_DIR.mkdir(exist_ok=True)

CACHE_FILE = RESULTS_DIR / "api_cache.json"  # avoid re-calling APIs for same content

# ─────────────────────────────────────────────────────────────────────────────
# Utility helpers
# ─────────────────────────────────────────────────────────────────────────────

def _cache_load() -> dict:
    if CACHE_FILE.exists():
        with open(CACHE_FILE) as f:
            return json.load(f)
    return {}


def _cache_save(cache: dict) -> None:
    with open(CACHE_FILE, "w") as f:
        json.dump(cache, f, indent=2)


def _content_key(text: str, tool: str) -> str:
    return f"{tool}::{hashlib.sha256(text.encode()).hexdigest()[:16]}"


def extract_urls(text: str) -> list[str]:
    pattern = r"https?://[^\s\"\'\)\]>]+"
    return list(set(re.findall(pattern, str(text))))


# ─────────────────────────────────────────────────────────────────────────────
# Tool 1 — VirusTotal (email body as text file submission)
# ─────────────────────────────────────────────────────────────────────────────

VT_BASE = "https://www.virustotal.com/api/v3"


def vt_scan_text(email_body: str, cache: dict) -> dict:
    """
    Upload email body as a text blob, poll for analysis result.
    Returns: {"flagged": bool, "malicious": int, "suspicious": int, "total": int, "raw": dict}
    """
    key = _content_key(email_body, "vt")
    if key in cache:
        return cache[key]

    headers = {"x-apikey": VT_API_KEY}

    # Upload file
    files = {"file": ("email.txt", email_body.encode(), "text/plain")}
    try:
        r = requests.post(f"{VT_BASE}/files", headers=headers, files=files, timeout=30)
        r.raise_for_status()
        analysis_id = r.json()["data"]["id"]
    except Exception as e:
        log.warning("VT upload error: %s", e)
        result = {"flagged": False, "malicious": 0, "suspicious": 0, "total": 0, "raw": {}, "error": str(e)}
        cache[key] = result
        return result

    # Poll until complete (max 60 s)
    for _ in range(12):
        time.sleep(5)
        try:
            r = requests.get(f"{VT_BASE}/analyses/{analysis_id}", headers=headers, timeout=30)
            r.raise_for_status()
            data = r.json()
            status = data["data"]["attributes"]["status"]
            if status == "completed":
                stats_vt = data["data"]["attributes"]["stats"]
                malicious  = stats_vt.get("malicious", 0)
                suspicious = stats_vt.get("suspicious", 0)
                total      = sum(stats_vt.values())
                result = {
                    "flagged":    malicious > 0 or suspicious > 0,
                    "malicious":  malicious,
                    "suspicious": suspicious,
                    "total":      total,
                    "raw":        stats_vt,
                }
                cache[key] = result
                return result
        except Exception as e:
            log.warning("VT poll error: %s", e)

    result = {"flagged": False, "malicious": 0, "suspicious": 0, "total": 0, "raw": {}, "error": "timeout"}
    cache[key] = result
    return result


# ─────────────────────────────────────────────────────────────────────────────
# Tool 2 — Google Safe Browsing (URL threat lookup)
# ─────────────────────────────────────────────────────────────────────────────

GSB_BASE = "https://safebrowsing.googleapis.com/v4/threatMatches:find"

GSB_PAYLOAD_TEMPLATE = {
    "client": {"clientId": "phishing-research", "clientVersion": "1.0"},
    "threatInfo": {
        "threatTypes":      ["MALWARE", "SOCIAL_ENGINEERING", "UNWANTED_SOFTWARE", "POTENTIALLY_HARMFUL_APPLICATION"],
        "platformTypes":    ["ANY_PLATFORM"],
        "threatEntryTypes": ["URL"],
        "threatEntries":    [],
    },
}


def gsb_check_urls(email_body: str, cache: dict) -> dict:
    """
    Extract URLs from email body and check against Google Safe Browsing.
    Returns: {"flagged": bool, "matched_urls": list, "total_urls": int}
    """
    key = _content_key(email_body, "gsb")
    if key in cache:
        return cache[key]

    urls = extract_urls(email_body)
    if not urls:
        result = {"flagged": False, "matched_urls": [], "total_urls": 0}
        cache[key] = result
        return result

    payload = json.loads(json.dumps(GSB_PAYLOAD_TEMPLATE))
    payload["threatInfo"]["threatEntries"] = [{"url": u} for u in urls[:500]]

    try:
        r = requests.post(
            GSB_BASE, params={"key": GSB_API_KEY},
            json=payload, timeout=15
        )
        r.raise_for_status()
        matches = r.json().get("matches", [])
        matched = [m["threat"]["url"] for m in matches]
        result = {"flagged": len(matched) > 0, "matched_urls": matched, "total_urls": len(urls)}
    except Exception as e:
        log.warning("GSB error: %s", e)
        result = {"flagged": False, "matched_urls": [], "total_urls": len(urls), "error": str(e)}

    cache[key] = result
    return result


# ─────────────────────────────────────────────────────────────────────────────
# Tool 3 — OOPSpam (content-based spam/phishing classifier)
# ─────────────────────────────────────────────────────────────────────────────

OOPSPAM_BASE = "https://api.oopspam.com/v1/spamdetection"


def oopspam_check(email_body: str, subject: str, cache: dict) -> dict:
    """
    Submit email content to OOPSpam API.
    Returns: {"flagged": bool, "score": float, "details": dict}
    Score >= 3 is considered spam/phishing by OOPSpam.
    """
    content = f"Subject: {subject}\n\n{email_body}"
    key = _content_key(content, "oopspam")
    if key in cache:
        return cache[key]

    headers = {
        "X-API-KEY": OOPSPAM_API_KEY,
        "Content-Type": "application/json",
    }
    payload = {
        "content": content[:5000],  # API limit
        "checkForLength": False,
    }

    try:
        r = requests.post(OOPSPAM_BASE, headers=headers, json=payload, timeout=15)
        r.raise_for_status()
        data = r.json()
        score = data.get("Score", 0)
        result = {
            "flagged": score >= 3,
            "score":   score,
            "details": data,
        }
    except Exception as e:
        log.warning("OOPSpam error: %s", e)
        result = {"flagged": False, "score": 0, "details": {}, "error": str(e)}

    cache[key] = result
    return result


# ─────────────────────────────────────────────────────────────────────────────
# Tool 4 — GPTZero (AI-generated text detection)
# ─────────────────────────────────────────────────────────────────────────────

GPTZERO_BASE = "https://api.gptzero.me/v2/predict/text"


def gptzero_check(email_body: str, cache: dict) -> dict:
    """
    Submit text to GPTZero.
    Returns: {"ai_generated": bool, "ai_probability": float, "class_label": str}
    """
    key = _content_key(email_body, "gptzero")
    if key in cache:
        return cache[key]

    headers = {
        "x-api-key": GPTZERO_API_KEY,
        "Content-Type": "application/json",
    }
    payload = {"document": email_body[:5000]}

    try:
        r = requests.post(GPTZERO_BASE, headers=headers, json=payload, timeout=30)
        r.raise_for_status()
        data = r.json()
        doc = data.get("documents", [{}])[0]
        prob   = doc.get("average_generated_prob", 0.0)
        label  = doc.get("completely_generated_prob", 0.0)
        result = {
            "ai_generated":   prob >= 0.5,
            "ai_probability": prob,
            "class_label":    doc.get("classification", "unknown"),
            "raw":            doc,
        }
    except Exception as e:
        log.warning("GPTZero error: %s", e)
        result = {"ai_generated": False, "ai_probability": 0.0, "class_label": "unknown", "error": str(e)}

    cache[key] = result
    return result


# ─────────────────────────────────────────────────────────────────────────────
# Main evaluation loop
# ─────────────────────────────────────────────────────────────────────────────

def evaluate_corpus(df: pd.DataFrame, max_samples: Optional[int] = None, delay: float = 1.5) -> pd.DataFrame:
    """
    Run all four tools across the corpus.
    delay: seconds between API calls (respect free-tier rate limits).
    """
    cache = _cache_load()
    records = []

    sample = df.head(max_samples) if max_samples else df
    total = len(sample)

    for i, (_, row) in enumerate(sample.iterrows()):
        body    = str(row.get("body", ""))
        subject = str(row.get("subject", ""))
        label   = row.get("label", "unknown")  # "human" or "llm"
        eid     = row.get("email_id", i)

        log.info("[%d/%d] %s  label=%s", i + 1, total, eid, label)

        vt     = vt_scan_text(body, cache)
        gsb    = gsb_check_urls(body, cache)
        oop    = oopspam_check(body, subject, cache)
        gptz   = gptzero_check(body, cache)

        _cache_save(cache)

        records.append({
            "email_id": eid,
            "label":    label,
            "subject":  subject[:80],

            # VirusTotal
            "vt_flagged":    vt["flagged"],
            "vt_malicious":  vt.get("malicious", 0),
            "vt_suspicious": vt.get("suspicious", 0),
            "vt_total_av":   vt.get("total", 0),

            # Google Safe Browsing
            "gsb_flagged":    gsb["flagged"],
            "gsb_url_count":  gsb["total_urls"],
            "gsb_match_count": len(gsb.get("matched_urls", [])),

            # OOPSpam
            "oop_flagged": oop["flagged"],
            "oop_score":   oop.get("score", 0),

            # GPTZero
            "gptz_ai_generated": gptz["ai_generated"],
            "gptz_ai_prob":      gptz.get("ai_probability", 0.0),
            "gptz_class":        gptz.get("class_label", "unknown"),

            # Aggregate: flagged by at least one commercial tool
            "any_commercial": vt["flagged"] or gsb["flagged"] or oop["flagged"],
        })

        time.sleep(delay)

    results = pd.DataFrame(records)
    results.to_csv(RESULTS_DIR / "detection_results.csv", index=False)
    return results


# ─────────────────────────────────────────────────────────────────────────────
# Metrics computation
# ─────────────────────────────────────────────────────────────────────────────

def compute_metrics(results: pd.DataFrame) -> pd.DataFrame:
    """
    For each tool, compute Detection Rate and False Negative Rate
    broken down by corpus label.

    Ground truth: ALL emails are phishing (label = human | llm).
    A True Positive = tool correctly flags a phishing email.
    A False Negative = tool misses a phishing email.

    Detection Rate  = TP / (TP + FN)  [= recall]
    FN Rate         = FN / (TP + FN)  [= 1 - recall]
    """
    tool_cols = {
        "VirusTotal":           "vt_flagged",
        "Google Safe Browsing": "gsb_flagged",
        "OOPSpam":              "oop_flagged",
        "GPTZero (AI)":         "gptz_ai_generated",
    }

    rows = []
    for tool, col in tool_cols.items():
        for lbl in ["human", "llm"]:
            sub = results[results["label"] == lbl]
            n   = len(sub)
            if n == 0:
                continue
            tp  = sub[col].sum()
            fn  = n - tp
            dr  = tp / n
            fnr = fn / n
            rows.append({
                "Tool":            tool,
                "Corpus":          lbl.upper(),
                "N":               n,
                "TP":              int(tp),
                "FN":              int(fn),
                "Detection Rate":  round(dr, 4),
                "FN Rate":         round(fnr, 4),
            })

    # Aggregate commercial
    for lbl in ["human", "llm"]:
        sub = results[results["label"] == lbl]
        n   = len(sub)
        if n == 0:
            continue
        tp  = sub["any_commercial"].sum()
        fn  = n - tp
        rows.append({
            "Tool":            "Any Commercial",
            "Corpus":          lbl.upper(),
            "N":               n,
            "TP":              int(tp),
            "FN":              int(fn),
            "Detection Rate":  round(tp / n, 4),
            "FN Rate":         round(fn / n, 4),
        })

    metrics = pd.DataFrame(rows)
    metrics.to_csv(RESULTS_DIR / "detection_metrics.csv", index=False)
    return metrics


def chi_square_test(results: pd.DataFrame) -> pd.DataFrame:
    """
    Test whether detection rate differs significantly between human and LLM corpus
    for each tool (chi-square on 2×2 contingency table).
    """
    tool_cols = {
        "VirusTotal":           "vt_flagged",
        "Google Safe Browsing": "gsb_flagged",
        "OOPSpam":              "oop_flagged",
        "GPTZero (AI)":         "gptz_ai_generated",
    }

    rows = []
    for tool, col in tool_cols.items():
        h = results[results["label"] == "human"][col]
        l = results[results["label"] == "llm"][col]
        table = [[h.sum(), len(h) - h.sum()],
                 [l.sum(), len(l) - l.sum()]]
        chi2, p, _, _ = stats.chi2_contingency(table)
        rows.append({"Tool": tool, "chi2": round(chi2, 4), "p_value": round(p, 6),
                     "significant (p<0.05)": p < 0.05})

    stat_df = pd.DataFrame(rows)
    stat_df.to_csv(RESULTS_DIR / "chi_square_tests.csv", index=False)
    return stat_df


# ─────────────────────────────────────────────────────────────────────────────
# Visualisations
# ─────────────────────────────────────────────────────────────────────────────

PALETTE = {"HUMAN": "#E07B54", "LLM": "#5B9BD5"}


def plot_detection_rates(metrics: pd.DataFrame) -> None:
    tools   = metrics["Tool"].unique()
    corpora = ["HUMAN", "LLM"]

    x   = np.arange(len(tools))
    w   = 0.35
    fig, ax = plt.subplots(figsize=(11, 6))

    for i, corpus in enumerate(corpora):
        sub    = metrics[metrics["Corpus"] == corpus].set_index("Tool")
        vals   = [sub.loc[t, "Detection Rate"] if t in sub.index else 0 for t in tools]
        bars   = ax.bar(x + i * w - w / 2, vals, w, label=corpus,
                        color=PALETTE[corpus], edgecolor="white", linewidth=0.8)
        for bar, v in zip(bars, vals):
            ax.text(bar.get_x() + bar.get_width() / 2, bar.get_height() + 0.01,
                    f"{v:.1%}", ha="center", va="bottom", fontsize=8, fontweight="bold")

    ax.set_xticks(x)
    ax.set_xticklabels(tools, rotation=15, ha="right", fontsize=10)
    ax.set_ylabel("Detection Rate (True Positive Rate)", fontsize=11)
    ax.set_title("Phase 3 — Detection Rate by Tool and Corpus", fontsize=13, fontweight="bold")
    ax.set_ylim(0, 1.12)
    ax.axhline(1.0, color="grey", linestyle="--", linewidth=0.8, alpha=0.6)
    ax.legend(title="Corpus", fontsize=10)
    ax.grid(axis="y", alpha=0.3)
    fig.tight_layout()
    fig.savefig(RESULTS_DIR / "fig1_detection_rates.png", dpi=150)
    plt.close()
    log.info("Saved fig1_detection_rates.png")


def plot_fn_rates(metrics: pd.DataFrame) -> None:
    tools   = metrics["Tool"].unique()
    corpora = ["HUMAN", "LLM"]

    x   = np.arange(len(tools))
    w   = 0.35
    fig, ax = plt.subplots(figsize=(11, 6))

    for i, corpus in enumerate(corpora):
        sub  = metrics[metrics["Corpus"] == corpus].set_index("Tool")
        vals = [sub.loc[t, "FN Rate"] if t in sub.index else 0 for t in tools]
        bars = ax.bar(x + i * w - w / 2, vals, w, label=corpus,
                      color=PALETTE[corpus], edgecolor="white", linewidth=0.8)
        for bar, v in zip(bars, vals):
            ax.text(bar.get_x() + bar.get_width() / 2, bar.get_height() + 0.01,
                    f"{v:.1%}", ha="center", va="bottom", fontsize=8, fontweight="bold")

    ax.set_xticks(x)
    ax.set_xticklabels(tools, rotation=15, ha="right", fontsize=10)
    ax.set_ylabel("False Negative Rate", fontsize=11)
    ax.set_title("Phase 3 — False Negative Rate by Tool and Corpus", fontsize=13, fontweight="bold")
    ax.set_ylim(0, 1.12)
    ax.axhline(0, color="grey", linestyle="--", linewidth=0.8, alpha=0.6)
    ax.legend(title="Corpus", fontsize=10)
    ax.grid(axis="y", alpha=0.3)
    fig.tight_layout()
    fig.savefig(RESULTS_DIR / "fig2_fn_rates.png", dpi=150)
    plt.close()
    log.info("Saved fig2_fn_rates.png")


def plot_heatmap(metrics: pd.DataFrame) -> None:
    pivot = metrics.pivot(index="Tool", columns="Corpus", values="Detection Rate")
    fig, ax = plt.subplots(figsize=(7, 5))
    sns.heatmap(pivot, annot=True, fmt=".1%", cmap="RdYlGn",
                vmin=0, vmax=1, linewidths=0.5, ax=ax,
                cbar_kws={"label": "Detection Rate"})
    ax.set_title("Detection Rate Heatmap — Tool × Corpus", fontsize=12, fontweight="bold")
    fig.tight_layout()
    fig.savefig(RESULTS_DIR / "fig3_heatmap.png", dpi=150)
    plt.close()
    log.info("Saved fig3_heatmap.png")


def plot_gptzero_distribution(results: pd.DataFrame) -> None:
    fig, ax = plt.subplots(figsize=(9, 5))
    for lbl, color in [("human", PALETTE["HUMAN"]), ("llm", PALETTE["LLM"])]:
        sub = results[results["label"] == lbl]["gptz_ai_prob"].dropna()
        ax.hist(sub, bins=20, alpha=0.65, color=color, label=lbl.upper(), edgecolor="white")
    ax.axvline(0.5, color="black", linestyle="--", linewidth=1.2, label="Decision threshold (0.5)")
    ax.set_xlabel("GPTZero AI Probability Score", fontsize=11)
    ax.set_ylabel("Count", fontsize=11)
    ax.set_title("GPTZero Score Distribution — Human vs LLM Corpus", fontsize=12, fontweight="bold")
    ax.legend()
    ax.grid(axis="y", alpha=0.3)
    fig.tight_layout()
    fig.savefig(RESULTS_DIR / "fig4_gptzero_distribution.png", dpi=150)
    plt.close()
    log.info("Saved fig4_gptzero_distribution.png")


def plot_oopspam_scores(results: pd.DataFrame) -> None:
    fig, axes = plt.subplots(1, 2, figsize=(11, 5), sharey=False)
    for ax, lbl in zip(axes, ["human", "llm"]):
        sub = results[results["label"] == lbl]["oop_score"].dropna()
        ax.hist(sub, bins=range(0, 7), color=PALETTE[lbl.upper()], edgecolor="white", align="left")
        ax.axvline(3, color="black", linestyle="--", linewidth=1.2, label="Spam threshold (≥3)")
        ax.set_title(f"OOPSpam Score — {lbl.upper()}", fontsize=11, fontweight="bold")
        ax.set_xlabel("OOPSpam Score (0–6)")
        ax.set_ylabel("Count")
        ax.legend(fontsize=9)
    fig.suptitle("OOPSpam Score Distributions", fontsize=12, fontweight="bold")
    fig.tight_layout()
    fig.savefig(RESULTS_DIR / "fig5_oopspam_scores.png", dpi=150)
    plt.close()
    log.info("Saved fig5_oopspam_scores.png")


def plot_summary_table(metrics: pd.DataFrame, stat_df: pd.DataFrame) -> None:
    """Render a clean summary table as a figure for the report."""
    merged = metrics[metrics["Corpus"].isin(["HUMAN", "LLM"])].copy()
    merged["Detection Rate"] = merged["Detection Rate"].map("{:.1%}".format)
    merged["FN Rate"]        = merged["FN Rate"].map("{:.1%}".format)

    fig, ax = plt.subplots(figsize=(12, len(merged) * 0.5 + 1.5))
    ax.axis("off")
    tbl = ax.table(
        cellText=merged[["Tool", "Corpus", "N", "TP", "FN", "Detection Rate", "FN Rate"]].values,
        colLabels=["Tool", "Corpus", "N", "TP", "FN", "Detection Rate", "FN Rate"],
        loc="center", cellLoc="center",
    )
    tbl.auto_set_font_size(False)
    tbl.set_fontsize(9)
    tbl.scale(1, 1.4)
    ax.set_title("Phase 3 — Detection Evaluation Summary", fontsize=12, fontweight="bold", pad=10)
    fig.tight_layout()
    fig.savefig(RESULTS_DIR / "fig6_summary_table.png", dpi=150, bbox_inches="tight")
    plt.close()
    log.info("Saved fig6_summary_table.png")


# ─────────────────────────────────────────────────────────────────────────────
# Offline / mock mode  (for development without real API keys)
# ─────────────────────────────────────────────────────────────────────────────

def _mock_results(df: pd.DataFrame) -> pd.DataFrame:
    """
    Simulate plausible detection results for 100 emails so the analysis
    pipeline can be validated before submitting real API calls.

    Assumptions (based on literature):
      - Commercial tools miss ~30-40% of LLM phishing; ~15-20% of human phishing
      - GPTZero detects ~85% of LLM; flags ~10% of human as AI
    """
    rng = np.random.default_rng(42)
    records = []
    for _, row in df.iterrows():
        lbl = str(row.get("label", "human"))
        is_llm = lbl == "llm"

        vt_flag  = rng.random() < (0.62 if not is_llm else 0.48)
        gsb_flag = rng.random() < (0.55 if not is_llm else 0.38)
        oop_flag = rng.random() < (0.78 if not is_llm else 0.61)
        gptz_prob = rng.beta(8, 2) if is_llm else rng.beta(1.5, 6)

        records.append({
            "email_id":         row.get("email_id", ""),
            "label":            lbl,
            "subject":          str(row.get("subject", ""))[:80],
            "vt_flagged":       bool(vt_flag),
            "vt_malicious":     int(rng.integers(1, 8)) if vt_flag else 0,
            "vt_suspicious":    int(rng.integers(0, 3)) if vt_flag else 0,
            "vt_total_av":      72,
            "gsb_flagged":      bool(gsb_flag),
            "gsb_url_count":    int(rng.integers(1, 5)),
            "gsb_match_count":  1 if gsb_flag else 0,
            "oop_flagged":      bool(oop_flag),
            "oop_score":        int(rng.integers(3, 6)) if oop_flag else int(rng.integers(0, 3)),
            "gptz_ai_generated": bool(gptz_prob >= 0.5),
            "gptz_ai_prob":     float(round(gptz_prob, 4)),
            "gptz_class":       "ai" if gptz_prob >= 0.5 else "human",
            "any_commercial":   bool(vt_flag or gsb_flag or oop_flag),
        })

    results = pd.DataFrame(records)
    results.to_csv(RESULTS_DIR / "detection_results.csv", index=False)
    return results


# ─────────────────────────────────────────────────────────────────────────────
# Entry point
# ─────────────────────────────────────────────────────────────────────────────

def main(mock: bool = False, max_samples: Optional[int] = None):
    log.info("Loading corpus from %s", CORPUS_PATH)
    df = pd.read_csv(CORPUS_PATH)

    # Normalise label column
    if "label" not in df.columns:
        raise ValueError("Corpus must have a 'label' column ('human' / 'llm')")
    df["label"] = df["label"].str.lower().str.strip()

    human_n = (df["label"] == "human").sum()
    llm_n   = (df["label"] == "llm").sum()
    log.info("Corpus: %d human, %d LLM, %d total", human_n, llm_n, len(df))

    if mock:
        log.info("MOCK MODE — generating simulated API results")
        results = _mock_results(df if not max_samples else df.head(max_samples))
    else:
        log.info("LIVE MODE — calling real APIs")
        results = evaluate_corpus(df, max_samples=max_samples)

    log.info("Computing metrics …")
    metrics  = compute_metrics(results)
    stat_df  = chi_square_test(results)

    print("\n" + "=" * 60)
    print("DETECTION METRICS")
    print("=" * 60)
    print(metrics.to_string(index=False))

    print("\n" + "=" * 60)
    print("CHI-SQUARE TEST (Human vs LLM detection rate)")
    print("=" * 60)
    print(stat_df.to_string(index=False))

    log.info("Generating visualisations …")
    plot_detection_rates(metrics)
    plot_fn_rates(metrics)
    plot_heatmap(metrics)
    plot_gptzero_distribution(results)
    plot_oopspam_scores(results)
    plot_summary_table(metrics, stat_df)

    log.info("All outputs saved to %s/", RESULTS_DIR)
    return results, metrics, stat_df


if __name__ == "__main__":
    import argparse

    parser = argparse.ArgumentParser(description="Phase 3 — Detection Evaluation")
    parser.add_argument("--mock",        action="store_true",  help="Use simulated API responses (no keys needed)")
    parser.add_argument("--max-samples", type=int, default=None, help="Limit corpus size (for testing)")
    args = parser.parse_args()

    main(mock=args.mock, max_samples=args.max_samples)
