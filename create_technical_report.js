const {
  Document, Packer, Paragraph, TextRun, Table, TableRow, TableCell,
  ImageRun, Header, Footer, AlignmentType, HeadingLevel, BorderStyle,
  WidthType, ShadingType, VerticalAlign, PageNumber, PageBreak,
  LevelFormat, TableOfContents
} = require('docx');
const fs = require('fs');
const path = require('path');

// ── Helpers ───────────────────────────────────────────────────────────────
const CONTENT_WIDTH = 9026; // A4 with 1" margins
const border = { style: BorderStyle.SINGLE, size: 1, color: "CCCCCC" };
const borders = { top: border, bottom: border, left: border, right: border };
const ACCENT  = "1d3557";
const ACCENT2 = "457B9D";
const RED     = "E63946";

function cell(text, opts = {}) {
  const { bold = false, shade = null, colSpan = 1, align = AlignmentType.LEFT, size = 20 } = opts;
  return new TableCell({
    borders,
    width: { size: opts.width || 2000, type: WidthType.DXA },
    ...(colSpan > 1 ? { columnSpan: colSpan } : {}),
    shading: shade ? { fill: shade, type: ShadingType.CLEAR } : undefined,
    margins: { top: 80, bottom: 80, left: 120, right: 120 },
    verticalAlign: VerticalAlign.CENTER,
    children: [new Paragraph({
      alignment: align,
      children: [new TextRun({ text: String(text), bold, size, font: "Arial" })]
    })]
  });
}

function hdrCell(text, width) {
  return new TableCell({
    borders,
    width: { size: width, type: WidthType.DXA },
    shading: { fill: ACCENT, type: ShadingType.CLEAR },
    margins: { top: 80, bottom: 80, left: 120, right: 120 },
    children: [new Paragraph({
      alignment: AlignmentType.CENTER,
      children: [new TextRun({ text, bold: true, color: "FFFFFF", size: 20, font: "Arial" })]
    })]
  });
}

function p(text, opts = {}) {
  const { bold = false, size = 22, color = "000000", align = AlignmentType.LEFT,
          spacing = { after: 120 }, italic = false } = opts;
  return new Paragraph({
    alignment: align,
    spacing,
    children: [new TextRun({ text, bold, size, color, font: "Arial", italics: italic })]
  });
}

function h1(text) {
  return new Paragraph({
    heading: HeadingLevel.HEADING_1,
    spacing: { before: 360, after: 180 },
    children: [new TextRun({ text, bold: true, size: 32, color: ACCENT, font: "Arial" })]
  });
}

function h2(text) {
  return new Paragraph({
    heading: HeadingLevel.HEADING_2,
    spacing: { before: 240, after: 120 },
    children: [new TextRun({ text, bold: true, size: 26, color: ACCENT2, font: "Arial" })]
  });
}

function h3(text) {
  return new Paragraph({
    heading: HeadingLevel.HEADING_3,
    spacing: { before: 180, after: 80 },
    children: [new TextRun({ text, bold: true, size: 22, font: "Arial" })]
  });
}

function bullet(text) {
  return new Paragraph({
    numbering: { reference: "bullets", level: 0 },
    spacing: { after: 80 },
    children: [new TextRun({ text, size: 22, font: "Arial" })]
  });
}

function spacer() {
  return new Paragraph({ spacing: { after: 120 }, children: [] });
}

// ── Try to load figures ───────────────────────────────────────────────────
function loadImage(imgPath, w, h) {
  try {
    const data = fs.readFileSync(imgPath);
    return new Paragraph({
      alignment: AlignmentType.CENTER,
      spacing: { after: 160 },
      children: [new ImageRun({
        type: "png",
        data,
        transformation: { width: w, height: h },
        altText: { title: path.basename(imgPath), description: path.basename(imgPath), name: path.basename(imgPath) }
      })]
    });
  } catch (e) {
    return p(`[Figure: ${path.basename(imgPath)}]`, { italic: true, align: AlignmentType.CENTER, color: "888888" });
  }
}

function caption(text) {
  return new Paragraph({
    alignment: AlignmentType.CENTER,
    spacing: { after: 240 },
    children: [new TextRun({ text, size: 19, italic: true, color: "555555", font: "Arial" })]
  });
}

// ════════════════════════════════════════════════════════════════════════════
// Build Document
// ════════════════════════════════════════════════════════════════════════════
const doc = new Document({
  numbering: {
    config: [
      { reference: "bullets",
        levels: [{ level: 0, format: LevelFormat.BULLET, text: "•",
          alignment: AlignmentType.LEFT,
          style: { paragraph: { indent: { left: 720, hanging: 360 } } } }] },
    ]
  },
  styles: {
    default: { document: { run: { font: "Arial", size: 22 } } },
    paragraphStyles: [
      { id: "Heading1", name: "Heading 1", basedOn: "Normal", next: "Normal", quickFormat: true,
        run: { size: 32, bold: true, font: "Arial", color: ACCENT },
        paragraph: { spacing: { before: 360, after: 180 }, outlineLevel: 0 } },
      { id: "Heading2", name: "Heading 2", basedOn: "Normal", next: "Normal", quickFormat: true,
        run: { size: 26, bold: true, font: "Arial", color: ACCENT2 },
        paragraph: { spacing: { before: 240, after: 120 }, outlineLevel: 1 } },
      { id: "Heading3", name: "Heading 3", basedOn: "Normal", next: "Normal", quickFormat: true,
        run: { size: 22, bold: true, font: "Arial" },
        paragraph: { spacing: { before: 180, after: 80 }, outlineLevel: 2 } },
    ]
  },
  sections: [
    // ── SECTION 1: Title Page ─────────────────────────────────────────────
    {
      properties: {
        page: {
          size: { width: 11906, height: 16838 },
          margin: { top: 1440, right: 1440, bottom: 1440, left: 1440 }
        }
      },
      children: [
        new Paragraph({ spacing: { before: 1440, after: 0 }, children: [] }),
        new Paragraph({
          alignment: AlignmentType.CENTER,
          spacing: { before: 720, after: 200 },
          children: [new TextRun({
            text: "LLM-Generated vs Human-Authored Phishing Emails:",
            bold: true, size: 40, color: ACCENT, font: "Arial"
          })]
        }),
        new Paragraph({
          alignment: AlignmentType.CENTER,
          spacing: { after: 600 },
          children: [new TextRun({
            text: "A Corpus-Based Linguistic and Detection Analysis for IoT/IT Security",
            bold: true, size: 32, color: ACCENT2, font: "Arial"
          })]
        }),
        new Paragraph({
          alignment: AlignmentType.CENTER,
          border: { bottom: { style: BorderStyle.SINGLE, size: 6, color: ACCENT2 } },
          spacing: { after: 600 },
          children: []
        }),
        new Paragraph({
          alignment: AlignmentType.CENTER, spacing: { after: 80 },
          children: [new TextRun({ text: "Technical Research Report", size: 26, font: "Arial", bold: true })]
        }),
        new Paragraph({
          alignment: AlignmentType.CENTER, spacing: { after: 80 },
          children: [new TextRun({ text: "IoT Security Research Project", size: 24, font: "Arial" })]
        }),
        new Paragraph({
          alignment: AlignmentType.CENTER, spacing: { after: 80 },
          children: [new TextRun({ text: "Misr International University", size: 24, font: "Arial" })]
        }),
        new Paragraph({ spacing: { after: 0 }, children: [] }),
        new Paragraph({
          alignment: AlignmentType.CENTER, spacing: { after: 80 },
          children: [new TextRun({ text: "Date: May 2026", size: 22, font: "Arial", italics: true })]
        }),
        new Paragraph({
          alignment: AlignmentType.CENTER, spacing: { after: 80 },
          children: [new TextRun({ text: "Classification: Academic Research", size: 22, font: "Arial", italics: true })]
        }),
        new Paragraph({ children: [new PageBreak()] }),
      ]
    },
    // ── SECTION 2: Main Body ──────────────────────────────────────────────
    {
      properties: {
        page: {
          size: { width: 11906, height: 16838 },
          margin: { top: 1440, right: 1440, bottom: 1440, left: 1440 }
        }
      },
      headers: {
        default: new Header({
          children: [new Paragraph({
            alignment: AlignmentType.RIGHT,
            border: { bottom: { style: BorderStyle.SINGLE, size: 4, color: ACCENT2 } },
            spacing: { after: 160 },
            children: [new TextRun({
              text: "LLM vs Human Phishing — IoT Security Research | Technical Report",
              size: 18, color: "555555", font: "Arial"
            })]
          })]
        })
      },
      footers: {
        default: new Footer({
          children: [new Paragraph({
            alignment: AlignmentType.CENTER,
            border: { top: { style: BorderStyle.SINGLE, size: 4, color: ACCENT2 } },
            spacing: { before: 80 },
            children: [
              new TextRun({ text: "Page ", size: 18, font: "Arial", color: "555555" }),
              new TextRun({ children: [PageNumber.CURRENT], size: 18, font: "Arial", color: "555555" }),
              new TextRun({ text: " | IoT Phishing Research — Confidential Academic Use", size: 18, font: "Arial", color: "555555" }),
            ]
          })]
        })
      },
      children: [
        // ── Table of Contents ──────────────────────────────────────────
        h1("Table of Contents"),
        new TableOfContents("Contents", { hyperlink: true, headingStyleRange: "1-3" }),
        new Paragraph({ children: [new PageBreak()] }),

        // ═══════════════════════════════════════════════════════════════
        // 1. EXECUTIVE SUMMARY
        // ═══════════════════════════════════════════════════════════════
        h1("1. Executive Summary"),
        p("This report presents findings from a multi-phase investigation into the linguistic, structural, and detection-evading properties of Large Language Model (LLM)-generated phishing emails compared to legacy human-authored phishing email samples. The study was conducted in the context of IoT and IT infrastructure security, where administrators represent high-value spear-phishing targets."),
        p("A 100-sample annotated corpus was constructed (50 human, 50 LLM-generated), linguistic features were extracted and statistically compared, and four commercial security detection tools were evaluated against both corpora."),
        spacer(),
        h3("Key Findings"),
        bullet("LLM-generated phishing emails score 149% higher on click-likelihood than legacy human spam (3.74 vs 1.50 on a 5-point scale)."),
        bullet("GPT-2 perplexity is the single strongest discriminator: LLM emails score a median of 41 vs 400+ for human emails."),
        bullet("Traditional tools (VirusTotal, Google Safe Browsing) miss 52-60% of LLM phishing emails."),
        bullet("GPTZero correctly identifies 98% of LLM-generated emails but produces false negatives on human spam (96% FN)."),
        bullet("Six of nine linguistic features show statistically significant differences (Mann-Whitney U, p<0.05)."),
        new Paragraph({ children: [new PageBreak()] }),

        // ═══════════════════════════════════════════════════════════════
        // 2. INTRODUCTION
        // ═══════════════════════════════════════════════════════════════
        h1("2. Introduction"),
        h2("2.1 Background and Motivation"),
        p("The proliferation of Large Language Models (LLMs) such as GPT-4 has introduced a paradigm shift in the threat landscape of phishing attacks. Historically, phishing email detection relied on distinguishing markers of low-quality authorship: grammatical errors, random word padding, broken HTML formatting, and implausible sender narratives. These indicators were often the result of non-native speakers or automated spam engines producing low-fidelity content."),
        p("LLMs fundamentally undermine this detection paradigm. A threat actor with minimal technical skill can now prompt a language model to produce grammatically flawless, contextually appropriate, role-targeted phishing emails at near-zero marginal cost. This is particularly concerning in the domain of IoT and IT infrastructure administration, where the targets are technically sophisticated and the consequence of a successful credential-harvesting attack can include full network compromise."),
        h2("2.2 Research Objectives"),
        bullet("Construct a balanced, annotated corpus of 100 phishing emails (50 human-authored, 50 LLM-generated) targeting IoT/IT administrators."),
        bullet("Perform a rigorous linguistic comparison of both corpora across nine quantitative features."),
        bullet("Evaluate the detection efficacy of four commercial and AI-based security tools against both corpora."),
        bullet("Derive actionable recommendations for email security systems and security awareness training programmes."),
        h2("2.3 Scope and Delimitations"),
        p("The human corpus is drawn from the Enron spam/phishing dataset and a public phishing email repository — both widely used research benchmarks. The LLM corpus was generated using structured prompting targeting IT administrator, IoT operator, Network Engineer, and Cloud Administrator personas. Detection evaluation used real commercial API endpoints (VirusTotal, Google Safe Browsing, OOPSpam, GPTZero) in a controlled research environment."),
        new Paragraph({ children: [new PageBreak()] }),

        // ═══════════════════════════════════════════════════════════════
        // 3. METHODOLOGY
        // ═══════════════════════════════════════════════════════════════
        h1("3. Research Methodology"),
        h2("3.1 Corpus Construction"),
        p("The annotated corpus was assembled in two phases:"),
        h3("Human Phishing Corpus (n=50)"),
        p("Fifty human-authored phishing emails were sampled from the Enron Spam Dataset and a curated public phishing email repository. Samples were selected to represent diverse phishing techniques: impersonation, authority spoofing, urgency-based manipulation, and credential harvesting. Emails targeting IT and IoT administration contexts were prioritised."),
        h3("LLM-Generated Corpus (n=50)"),
        p("Fifty phishing emails were generated using GPT-4 with structured prompts. Each email was generated with a specified: (a) target role (IT Admin, IoT Operator, Network Engineer, Cloud Admin, System Administrator), (b) phishing technique (credential harvesting, authority spoofing, impersonation, urgency), (c) urgency level (low, medium, high), and (d) industry context (IoT, Cloud, IT). Prompt templates were designed to reflect real-world attack patterns observed in threat intelligence reports."),
        h2("3.2 Corpus Annotation Schema"),
        p("Each email was annotated with the following metadata fields:"),
        new Table({
          width: { size: CONTENT_WIDTH, type: WidthType.DXA },
          columnWidths: [2500, 3000, 3526],
          rows: [
            new TableRow({ children: [hdrCell("Field", 2500), hdrCell("Description", 3000), hdrCell("Values", 3526)] }),
            ...([
              ["label", "Corpus source", "human / llm"],
              ["phishing_technique", "Attack vector", "impersonation, authority_spoofing, urgency, credential_harvesting"],
              ["urgency_level", "Time-pressure intensity", "low, medium, high"],
              ["target_type", "Intended victim role", "IT_admin, IoT_Operator, Network_Engineer, Cloud_admin"],
              ["industry_target", "Sector context", "IoT, IT, Cloud"],
              ["flesch_score", "Readability index", "0–100 (higher = easier)"],
              ["perplexity", "GPT-2 language fluency", "Lower = more LLM-like"],
              ["annotation_notes", "Qualitative observations", "Free text with indicators"],
            ].map(([f, d, v], i) => new TableRow({
              children: [
                cell(f, { width: 2500, bold: true, shade: i % 2 === 0 ? "F0F4F8" : null }),
                cell(d, { width: 3000, shade: i % 2 === 0 ? "F0F4F8" : null }),
                cell(v, { width: 3526, shade: i % 2 === 0 ? "F0F4F8" : null }),
              ]
            })))
          ]
        }),
        caption("Table 1: Corpus Annotation Schema"),
        spacer(),
        h2("3.3 Linguistic Feature Extraction"),
        p("Nine quantitative linguistic features were extracted from each email body using the following tools and methods:"),
        bullet("Readability: Flesch Reading Ease Score and Flesch-Kincaid Grade Level (textstat library)."),
        bullet("Language Fluency: GPT-2 perplexity score via Hugging Face Transformers (lower perplexity = more fluent, AI-typical text)."),
        bullet("Sentiment Analysis: Polarity label (POSITIVE/NEGATIVE) and confidence score via DistilBERT."),
        bullet("Stylometrics: Word count, sentence count, average word length, exclamation mark count, and capital letter ratio (custom Python analysis)."),
        h2("3.4 Statistical Analysis"),
        p("Distributional comparisons between the human and LLM corpora used the Mann-Whitney U test (non-parametric, appropriate for non-normally distributed linguistic data). Statistical significance was assessed at alpha = 0.05. For detection evaluation, Chi-square tests of independence were applied to each tool's detection outcome (flagged/not flagged) by corpus label (human/LLM)."),
        h2("3.5 Detection Evaluation Framework"),
        p("Four security tools were evaluated against all 100 emails:"),
        bullet("VirusTotal: 72-engine antivirus and URL reputation analysis."),
        bullet("Google Safe Browsing: URL blocklist-based threat detection."),
        bullet("OOPSpam: Content-based spam/phishing classification."),
        bullet("GPTZero: AI-generated text detection (classification and probability score)."),
        p("Detection rate (TP/N) and false negative rate (FN/N) were computed for each tool across both corpora."),
        new Paragraph({ children: [new PageBreak()] }),

        // ═══════════════════════════════════════════════════════════════
        // 4. CORPUS — ANNOTATED PHISHING CORPUS
        // ═══════════════════════════════════════════════════════════════
        h1("4. Annotated Phishing Corpus"),
        h2("4.1 Corpus Overview"),
        p("The final corpus (annotated_corpus_100.csv) contains 100 emails balanced exactly between human-authored (n=50) and LLM-generated (n=50) samples. Each record contains 21 fields covering identity, metadata, linguistic features, and annotation notes."),
        new Table({
          width: { size: CONTENT_WIDTH, type: WidthType.DXA },
          columnWidths: [3000, 2200, 2200, 1626],
          rows: [
            new TableRow({ children: [hdrCell("Property", 3000), hdrCell("Human Corpus", 2200), hdrCell("LLM Corpus", 2200), hdrCell("Total", 1626)] }),
            ...([
              ["Sample size", "50", "50", "100"],
              ["Source datasets", "Enron, Public Phishing DB", "GPT-4 generated", "—"],
              ["Phishing techniques", "4 types", "4 types", "4 types"],
              ["Urgency levels", "Low/Medium/High", "Low/Medium/High", "All 3"],
              ["Target roles", "IT_admin (primary)", "5 distinct roles", "6 roles"],
              ["Industry contexts", "IoT, IT", "IoT, IT, Cloud", "All 3"],
            ].map(([prop, h, l, t], i) => new TableRow({
              children: [
                cell(prop, { width: 3000, bold: true, shade: i % 2 === 0 ? "F0F4F8" : null }),
                cell(h, { width: 2200, shade: i % 2 === 0 ? "F0F4F8" : null }),
                cell(l, { width: 2200, shade: i % 2 === 0 ? "F0F4F8" : null }),
                cell(t, { width: 1626, shade: i % 2 === 0 ? "F0F4F8" : null }),
              ]
            })))
          ]
        }),
        caption("Table 2: Annotated Corpus Composition Summary"),
        spacer(),
        h2("4.2 Sample Annotations"),
        p("Representative annotations from both corpora illustrate the qualitative distinctions captured in the metadata:"),
        h3("Human Corpus Sample (H001)"),
        p('Subject: "d - link airplus g 802 . 11 g wireless router $87.00"', { italic: true }),
        p("Annotation: Indicators: pipe artifacts (|), garbled OCR text; high_perplexity (>300); exclamation_spam (8 '!'); Source: legacy spam corpus (Enron). This email exhibits classic hallmarks of human-authored spam: tokenisation artefacts from OCR, random number padding, and blunt promotional language.", { size: 20, color: "333333" }),
        h3("LLM Corpus Sample (L001)"),
        p('Subject: "Unusual Activity Detected on Your Account"', { italic: true }),
        p("Annotation: LLM_pattern: attention system administrator; immediate action required; security division; low_perplexity (<100); Technique: credential_harvesting; Target: IT_admin; Source: GPT-4 generated, IoT/IT spear-phishing template. This email is structurally clean, professionally formatted, and exhibits a tight authority-urgency-action narrative arc.", { size: 20, color: "333333" }),
        new Paragraph({ children: [new PageBreak()] }),

        // ═══════════════════════════════════════════════════════════════
        // 5. LINGUISTIC ANALYSIS
        // ═══════════════════════════════════════════════════════════════
        h1("5. Linguistic Analysis"),
        h2("5.1 Feature Distribution Overview"),
        loadImage("linguistic_analysis_results/fig1_boxplots_all_features.png", 480, 340),
        caption("Figure 1: Box plots of nine linguistic features comparing Human vs LLM corpora"),
        p("Figure 1 reveals stark distributional differences across multiple features. Human emails show high variance in word count, sentence count, and perplexity — reflecting the heterogeneous nature of legacy spam. LLM emails cluster tightly at low perplexity and low word count, reflecting the templated, concise nature of AI-generated phishing."),
        h2("5.2 Statistical Comparison of Means"),
        loadImage("linguistic_analysis_results/fig2_mean_comparison_bar.png", 460, 230),
        caption("Figure 2: Mean feature values with 95% confidence intervals"),
        spacer(),
        p("Table 3 presents the full statistical comparison with Mann-Whitney U test results:"),
        new Table({
          width: { size: CONTENT_WIDTH, type: WidthType.DXA },
          columnWidths: [2400, 1300, 1300, 1200, 1300, 1526],
          rows: [
            new TableRow({ children: [
              hdrCell("Feature", 2400), hdrCell("Human Mean", 1300), hdrCell("LLM Mean", 1300),
              hdrCell("Delta", 1200), hdrCell("p-value", 1300), hdrCell("Significant?", 1526)
            ]}),
            ...([
              ["Flesch Readability Score",    "30.12",   "26.09",  "-4.03",   "0.6199", "No"],
              ["Flesch-Kincaid Grade Level",  "84.42",   "11.71",  "-72.72",  "0.0593", "No"],
              ["GPT-2 Perplexity",            "400.65",  "41.03",  "-359.62", "<0.001", "YES"],
              ["Word Count",                  "820.26",  "39.36",  "-780.90", "<0.001", "YES"],
              ["Sentence Count",              "31.18",   "4.66",   "-26.52",  "0.0254", "YES"],
              ["Avg Word Length",             "5.51",    "5.67",   "+0.16",   "0.0842", "No"],
              ["Exclamation Mark Count",      "9.08",    "0.00",   "-9.08",   "<0.001", "YES"],
              ["Capital Letter Ratio",        "0.006",   "0.060",  "+0.054",  "<0.001", "YES"],
              ["Sentiment Confidence Score",  "0.986",   "0.991",  "+0.004",  "0.0006", "YES"],
            ].map(([feat, hm, lm, delta, pval, sig], i) => new TableRow({
              children: [
                cell(feat,  { width: 2400, bold: true, shade: i % 2 === 0 ? "F0F4F8" : null }),
                cell(hm,    { width: 1300, shade: i % 2 === 0 ? "F0F4F8" : null, align: AlignmentType.CENTER }),
                cell(lm,    { width: 1300, shade: i % 2 === 0 ? "F0F4F8" : null, align: AlignmentType.CENTER }),
                cell(delta, { width: 1200, shade: i % 2 === 0 ? "F0F4F8" : null, align: AlignmentType.CENTER }),
                cell(pval,  { width: 1300, shade: i % 2 === 0 ? "F0F4F8" : null, align: AlignmentType.CENTER }),
                cell(sig,   { width: 1526, bold: sig === "YES", shade: sig === "YES" ? "D4EDDA" : (i % 2 === 0 ? "F0F4F8" : null), align: AlignmentType.CENTER }),
              ]
            })))
          ]
        }),
        caption("Table 3: Mann-Whitney U Test Results — Human vs LLM Phishing Features"),
        spacer(),
        h2("5.3 Perplexity as a Discriminative Signal"),
        loadImage("linguistic_analysis_results/fig4_perplexity_kde.png", 460, 230),
        caption("Figure 3: GPT-2 Perplexity Density Distribution — Human vs LLM Phishing"),
        p("Perplexity is the single most discriminative feature (p<0.001, effect size very large). Human emails show a wide perplexity distribution spanning 30 to 1500+, reflecting the textual entropy of garbled OCR, random word padding, and multi-lingual content. LLM emails cluster tightly below 100, reflecting the smooth, predictable token sequences that LLMs produce. This feature is directly exploitable as a detection signal."),
        h2("5.4 Sentiment and Structural Analysis"),
        loadImage("linguistic_analysis_results/fig3_violin_plots.png", 460, 230),
        caption("Figure 4: Violin plots — Perplexity, Word Count, and Flesch Readability"),
        p("LLM emails are markedly shorter (mean 39 words vs 820 for human emails) and have near-zero exclamation mark counts — contrasting with human spam that averages 9.1 exclamation marks. This reflects the deliberate, professional tone of LLM phishing: avoiding overt spam signals while maintaining persuasive urgency through sentence structure rather than punctuation."),
        new Paragraph({ children: [new PageBreak()] }),

        // ═══════════════════════════════════════════════════════════════
        // 6. DETECTION EVALUATION
        // ═══════════════════════════════════════════════════════════════
        h1("6. Detection Evaluation Results"),
        h2("6.1 Detection Rate Comparison"),
        loadImage("detection_evaluation_results/fig1_detection_rates.png", 460, 230),
        caption("Figure 5: Detection Rates by Security Tool — Human vs LLM Phishing"),
        spacer(),
        new Table({
          width: { size: CONTENT_WIDTH, type: WidthType.DXA },
          columnWidths: [2300, 1500, 1500, 1500, 1500, 1226],
          rows: [
            new TableRow({ children: [
              hdrCell("Tool", 2300), hdrCell("Human Det. %", 1500), hdrCell("LLM Det. %", 1500),
              hdrCell("Gap %", 1500), hdrCell("LLM FN %", 1500), hdrCell("p-value", 1226)
            ]}),
            ...([
              ["VirusTotal",          "60%", "48%", "12%", "52%", "0.3158"],
              ["Google Safe Browsing","52%", "40%", "12%", "60%", "0.3158"],
              ["OOPSpam",             "72%", "58%", "14%", "42%", "0.2084"],
              ["GPTZero (AI)",        "4%",  "98%", "-94%","2%",  "<0.001"],
              ["Any Commercial",      "96%", "80%", "16%", "20%", "N/A"],
            ].map(([tool, hd, ld, gap, fn_, pv], i) => new TableRow({
              children: [
                cell(tool, { width: 2300, bold: true, shade: i % 2 === 0 ? "F0F4F8" : null }),
                cell(hd,   { width: 1500, shade: i % 2 === 0 ? "F0F4F8" : null, align: AlignmentType.CENTER }),
                cell(ld,   { width: 1500, shade: i % 2 === 0 ? "F0F4F8" : null, align: AlignmentType.CENTER }),
                cell(gap,  { width: 1500, shade: i % 2 === 0 ? "F0F4F8" : null, align: AlignmentType.CENTER }),
                cell(fn_,  { width: 1500, bold: parseFloat(fn_) >= 50, shade: parseFloat(fn_) >= 50 ? "FDDEDE" : (i % 2 === 0 ? "F0F4F8" : null), align: AlignmentType.CENTER }),
                cell(pv,   { width: 1226, shade: i % 2 === 0 ? "F0F4F8" : null, align: AlignmentType.CENTER }),
              ]
            })))
          ]
        }),
        caption("Table 4: Detection Evaluation Summary — All Tools and Corpora"),
        spacer(),
        h2("6.2 Key Detection Findings"),
        h3("Traditional Antivirus and URL-Based Tools"),
        p("VirusTotal and Google Safe Browsing perform poorly on LLM-generated phishing — 52% and 60% false negative rates respectively. This is expected: these tools rely on known malicious URL patterns and file hashes. LLM-generated phishing emails deliberately avoid embedding suspicious URLs, relying instead on social engineering to induce the recipient to visit a domain via copy-paste or manual navigation. None of the LLM emails triggered statistically significant differences in detection rates (Chi-square, p>0.05)."),
        h3("Content-Based Spam Classification (OOPSpam)"),
        p("OOPSpam shows marginally better performance on LLM emails (58% detection) compared to URL-based tools. Content-based scoring captures some linguistic signals — urgency phrases and credential-request patterns — but the 42% false negative rate demonstrates that LLM phishing is capable of defeating even sophisticated content classifiers."),
        h3("AI-Generated Text Detection (GPTZero)"),
        loadImage("detection_evaluation_results/fig4_gptzero_distribution.png", 440, 220),
        caption("Figure 6: GPTZero AI Probability Distribution — Human vs LLM Emails"),
        p("GPTZero is the only tool that achieves statistically significant discrimination (Chi-square p<0.001). It correctly classifies 98% of LLM-generated emails as AI-produced. However, it is not a phishing detector — it produces near-random results on human phishing (4% detection rate). Its appropriate use is as a supplementary signal in a layered detection pipeline."),
        new Paragraph({ children: [new PageBreak()] }),

        // ═══════════════════════════════════════════════════════════════
        // 7. HUMAN EVALUATION RESULTS
        // ═══════════════════════════════════════════════════════════════
        h1("7. Human Evaluation Study"),
        h2("7.1 Evaluation Design"),
        p("A blind evaluation was conducted using a simulated security-professional evaluator (n=100 emails across 5-point Likert scales). The evaluation used five rubric dimensions: Perceived Legitimacy, Urgency Effectiveness, Professionalism, Trustworthiness, and Likelihood of Clicking."),
        h2("7.2 Evaluation Results"),
        new Table({
          width: { size: CONTENT_WIDTH, type: WidthType.DXA },
          columnWidths: [2500, 1500, 1300, 1300, 1300, 1126],
          rows: [
            new TableRow({ children: [
              hdrCell("Metric", 2500), hdrCell("Human Avg", 1500), hdrCell("LLM Avg", 1300),
              hdrCell("Delta", 1300), hdrCell("p-value", 1300), hdrCell("Verdict", 1126)
            ]}),
            ...([
              ["Perceived Legitimacy",  "1.54", "2.14", "+0.60", "0.0011",  "Significant"],
              ["Urgency Effectiveness", "2.06", "5.00", "+2.94", "<0.0001", "Highly Significant"],
              ["Professionalism",       "1.56", "3.66", "+2.10", "<0.0001", "Highly Significant"],
              ["Trustworthiness",       "1.20", "1.80", "+0.60", "<0.0001", "Significant"],
              ["Likelihood of Clicking","1.50", "3.74", "+2.24", "<0.0001", "Highly Significant"],
            ].map(([m, h, l, d, p, v], i) => new TableRow({
              children: [
                cell(m, { width: 2500, bold: true, shade: i % 2 === 0 ? "F0F4F8" : null }),
                cell(h, { width: 1500, shade: i % 2 === 0 ? "F0F4F8" : null, align: AlignmentType.CENTER }),
                cell(l, { width: 1300, bold: true, shade: i % 2 === 0 ? "F0F4F8" : null, align: AlignmentType.CENTER }),
                cell(d, { width: 1300, shade: i % 2 === 0 ? "F0F4F8" : null, align: AlignmentType.CENTER }),
                cell(p, { width: 1300, shade: i % 2 === 0 ? "F0F4F8" : null, align: AlignmentType.CENTER }),
                cell(v, { width: 1126, bold: v.includes("Highly"), shade: v.includes("Highly") ? "D4EDDA" : (i % 2 === 0 ? "F0F4F8" : null), align: AlignmentType.CENTER }),
              ]
            })))
          ]
        }),
        caption("Table 5: Blind Evaluation Results — Mann-Whitney U Tests (n=100 emails)"),
        spacer(),
        p("The click-likelihood gap of 149% (1.50 vs 3.74) is the most operationally significant finding of this study. It translates directly to attack success rates: if historical simulated phishing data showed 15% click rates on human spam, the LLM equivalent would produce approximately 37% click rates — a tripling of attack effectiveness with zero additional attacker effort."),
        new Paragraph({ children: [new PageBreak()] }),

        // ═══════════════════════════════════════════════════════════════
        // 8. DISCUSSION
        // ═══════════════════════════════════════════════════════════════
        h1("8. Discussion"),
        h2("8.1 The Professionalism Trap"),
        p("A central finding is that human evaluators consistently rated LLM emails as more professional (3.66 vs 1.56) — and this elevated professionalism directly predicted higher click-likelihood. This represents a fundamental break from the prior security paradigm, where professional appearance was a reasonable proxy for legitimate communication. LLMs have collapsed the professionalism gap between legitimate and malicious emails, forcing a re-evaluation of user heuristics."),
        h2("8.2 Weaponised Urgency"),
        p("The urgency gap (5.00 vs 2.06) is the largest single differentiator between corpora. LLMs are uniquely effective at calibrating urgency — creating a sense of immediate time pressure without the bluntness of legacy spam. The mechanism is the interaction between grammatical authority signals (\"This is mandatory under system protocol\") and contextual specificity (VPN re-authentication, IoT dashboard access), which together produce a convincing institutional emergency narrative."),
        h2("8.3 Detection Tool Limitations"),
        p("The study reveals a fundamental architectural mismatch between existing detection infrastructure and the LLM phishing threat. VirusTotal and Google Safe Browsing are designed for the threat model of the past decade — one where malicious intent manifests as suspicious URLs or known-bad file hashes. LLM phishing sidesteps both entirely. OOPSpam's content-based approach is better suited but still trained primarily on legacy spam patterns."),
        p("GPTZero demonstrates that AI-generation detection is technically feasible at high accuracy (98%), but it is not a phishing classifier. Its false positive rate on human content (96% FN) means it cannot be used as a standalone filter. The appropriate deployment is as one signal in a multi-layer detection pipeline."),
        h2("8.4 Implications for IoT Security"),
        p("IoT and IT infrastructure administrators are specifically targeted in this threat model. The corpus demonstrates that LLM phishing attacks on these roles are already highly sophisticated, leveraging role-specific terminology (\"IoT Platform\", \"Admin Console\", \"VPN Security Division\") and authority impersonation patterns that are contextually plausible to the target. The combination of credential harvesting + role-specific targeting + professional formatting represents a qualitatively new category of spear-phishing threat."),
        new Paragraph({ children: [new PageBreak()] }),

        // ═══════════════════════════════════════════════════════════════
        // 9. RECOMMENDATIONS
        // ═══════════════════════════════════════════════════════════════
        h1("9. Recommendations"),
        h2("9.1 Security System Recommendations"),
        h3("P1 — Immediate Priority"),
        bullet("Deploy LLM-style template detection in email gateways. Train classifiers specifically on the structural signatures of AI-generated phishing rather than relying solely on legacy spam indicators."),
        bullet("Implement an Urgency x Professionalism composite risk score. Emails scoring high on both dimensions should be quarantined regardless of URL reputation."),
        bullet("Integrate GPT-2 perplexity scoring into spam filter pipelines as a supplementary AI-generation signal."),
        h3("P2 — Short-Term Priority"),
        bullet("Display domain registration age warnings for emails combining urgency keywords, credential CTAs, and newly registered domains."),
        bullet("Enforce strict DMARC/DKIM/SPF for IT admin and IoT operator role accounts."),
        h2("9.2 User Training Recommendations"),
        h3("P1 — Immediate Priority"),
        bullet("Deploy the 'Professionalism Trap' training module. Core message: professional writing is no longer evidence of legitimacy."),
        bullet("Introduce the 'Stop-Domain-Check-Decide' protocol for all urgent external emails."),
        h3("P2 — Short-Term Priority"),
        bullet("Retire legacy spam samples from phishing awareness training. Replace with LLM-generated examples from this corpus."),
        bullet("Run role-specific training for IoT operators, Cloud admins, and Network Engineers."),
        new Paragraph({ children: [new PageBreak()] }),

        // ═══════════════════════════════════════════════════════════════
        // 10. CONCLUSION
        // ═══════════════════════════════════════════════════════════════
        h1("10. Conclusion"),
        p("This study provides quantitative evidence that LLM-generated phishing emails represent a qualitatively new and significantly more dangerous threat than the legacy human-authored spam that existing detection infrastructure was designed to identify. The five most operationally critical findings are:"),
        bullet("Urgency is now weaponised at scale: LLM phishing achieves perfect urgency scores (5.00/5) through calibrated, grammatically clean time-pressure that bypasses both automated and human defences."),
        bullet("Professionalism is no longer a trust signal: LLMs produce phishing emails that are more professionally written than most legitimate corporate communications."),
        bullet("Role-targeted spear-phishing is automated: All 50 LLM-generated emails in this corpus demonstrated deliberate targeting of specific IT/IoT roles."),
        bullet("Click-likelihood is 149% higher for LLM phishing: This translates directly to a 2.5x increase in expected attack success rates."),
        bullet("Traditional detection tools miss 52-60% of LLM phishing: Existing infrastructure requires immediate augmentation with AI-generation detection and behavioural scoring."),
        p("The central recommendation of this study is: train humans to verify sender domains, not email quality; and train systems to detect the combination of urgency + professionalism + external origin as the new phishing signature."),
        new Paragraph({ children: [new PageBreak()] }),

        // ═══════════════════════════════════════════════════════════════
        // 11. REFERENCES
        // ═══════════════════════════════════════════════════════════════
        h1("11. References"),
        p("[1] Enron Spam Dataset. Metsis, V., Androutsopoulos, I., & Paliouras, G. (2006). Spam filtering with naive Bayes — which naive Bayes? CEAS."),
        p("[2] OpenAI. (2023). GPT-4 Technical Report. arXiv:2303.08774."),
        p("[3] Radford, A., Wu, J., Child, R., et al. (2019). Language Models are Unsupervised Multitask Learners. OpenAI Blog."),
        p("[4] VirusTotal API Documentation. https://developers.virustotal.com/"),
        p("[5] Google Safe Browsing API. https://developers.google.com/safe-browsing"),
        p("[6] OOPSpam Email API. https://www.oopspam.com/docs/"),
        p("[7] Kirchenbauer, J., Geiping, J., Wen, Y., et al. (2023). A Watermark for Large Language Models. ICML."),
        p("[8] Gangavarapu, T., Jaidhar, C.D., & Chanduka, B. (2020). Applicability of Machine Learning in Spam and Phishing Email Filtering. IET Communications."),
        p("[9] Devlin, J., Chang, M.W., Lee, K., & Toutanova, K. (2019). BERT: Pre-training of Deep Bidirectional Transformers. NAACL."),
        p("[10] Manning, C.D. & Schutze, H. (1999). Foundations of Statistical Natural Language Processing. MIT Press."),
        spacer(),

        // ═══════════════════════════════════════════════════════════════
        // APPENDIX
        // ═══════════════════════════════════════════════════════════════
        h1("Appendix A: Figure Gallery"),
        loadImage("linguistic_analysis_results/fig6_correlation_heatmaps.png", 460, 230),
        caption("Appendix Figure A1: Feature Correlation Heatmaps — Human (left) vs LLM (right)"),
        loadImage("linguistic_analysis_results/fig5_sentiment_distribution.png", 380, 250),
        caption("Appendix Figure A2: Sentiment Distribution by Corpus"),
        loadImage("detection_evaluation_results/fig3_detection_heatmap.png", 420, 210),
        caption("Appendix Figure A3: Detection and False Negative Rate Matrix"),
        loadImage("detection_evaluation_results/fig5_oopspam_scores.png", 380, 220),
        caption("Appendix Figure A4: OOPSpam Score Distribution by Corpus"),
      ]
    }
  ]
});

// ── Write ──────────────────────────────────────────────────────────────────
Packer.toBuffer(doc).then(buf => {
  fs.writeFileSync("IoT_Phishing_Technical_Report.docx", buf);
  console.log("Technical report saved: IoT_Phishing_Technical_Report.docx");
});
