const pptxgen = require("pptxgenjs");
const fs = require("fs");

// ── Palette ────────────────────────────────────────────────────────────────
const NAVY    = "1d3557";
const BLUE    = "457B9D";
const RED     = "E63946";
const MINT    = "F1FAEE";
const WHITE   = "FFFFFF";
const LGRAY   = "F0F4F8";
const DGRAY   = "4A5568";
const YELLOW  = "E9C46A";
const TEAL    = "2A9D8F";

// ── Helpers ────────────────────────────────────────────────────────────────
const makeShadow = () => ({ type: "outer", blur: 8, offset: 2, angle: 135, color: "000000", opacity: 0.12 });

function card(slide, x, y, w, h, fillColor) {
  slide.addShape("rect", { x, y, w, h,
    fill: { color: fillColor || WHITE },
    shadow: makeShadow(),
    line: { color: "E2E8F0", width: 0.5 }
  });
}

function accentCard(slide, x, y, w, h, accentColor, fillColor) {
  card(slide, x, y, w, h, fillColor || WHITE);
  slide.addShape("rect", { x, y, w: 0.06, h, fill: { color: accentColor }, line: { color: accentColor } });
}

function imgFig(slide, imgPath, x, y, w, h) {
  try {
    if (fs.existsSync(imgPath)) {
      slide.addImage({ path: imgPath, x, y, w, h });
      return true;
    }
  } catch (e) {}
  slide.addShape("rect", { x, y, w, h, fill: { color: LGRAY }, line: { color: "CCCCCC" } });
  slide.addText("[Figure]", { x, y, w, h, align: "center", valign: "middle",
    fontSize: 11, color: "999999", italic: true });
  return false;
}

// ════════════════════════════════════════════════════════════════════════════
let pres = new pptxgen();
pres.layout   = "LAYOUT_16x9";
pres.title    = "LLM vs Human Phishing — IoT Security Research";
pres.author   = "IoT Security Research Project";

// ══════════════════════════════════════════════════════════════════════
// SLIDE 1: Title
// ══════════════════════════════════════════════════════════════════════
{
  let s = pres.addSlide();
  s.background = { color: NAVY };

  // Left accent strip
  s.addShape("rect", { x: 0, y: 0, w: 0.18, h: 5.625, fill: { color: RED }, line: { color: RED } });

  // Main title area
  s.addText("LLM-Generated vs Human-Authored\nPhishing Emails", {
    x: 0.45, y: 0.6, w: 7.5, h: 1.8,
    fontSize: 36, fontFace: "Calibri", bold: true,
    color: WHITE, align: "left", valign: "middle"
  });

  // Subtitle
  s.addText("A Corpus-Based Linguistic and Detection Analysis for IoT/IT Security", {
    x: 0.45, y: 2.45, w: 7.5, h: 0.55,
    fontSize: 16, fontFace: "Calibri", color: "A8D8EA",
    align: "left", italic: true
  });

  // Divider
  s.addShape("rect", { x: 0.45, y: 3.1, w: 6, h: 0.04, fill: { color: BLUE }, line: { color: BLUE } });

  // Meta info
  s.addText([
    { text: "IoT Security Research Project  |  ", options: { color: "A8D8EA" } },
    { text: "Misr International University  |  ", options: { color: "A8D8EA" } },
    { text: "May 2026", options: { color: YELLOW } },
  ], { x: 0.45, y: 3.25, w: 7.5, h: 0.4, fontSize: 13, fontFace: "Calibri" });

  // Right side — stat callouts
  s.addShape("rect", { x: 8.1, y: 0.5, w: 1.7, h: 1.4, fill: { color: RED }, line: { color: RED }, shadow: makeShadow() });
  s.addText("149%\nhigher\nclick rate", { x: 8.1, y: 0.5, w: 1.7, h: 1.4,
    fontSize: 18, bold: true, color: WHITE, align: "center", valign: "middle", fontFace: "Calibri" });

  s.addShape("rect", { x: 8.1, y: 2.1, w: 1.7, h: 1.2, fill: { color: BLUE }, line: { color: BLUE }, shadow: makeShadow() });
  s.addText("52%\ntools\nmiss LLM", { x: 8.1, y: 2.1, w: 1.7, h: 1.2,
    fontSize: 16, bold: true, color: WHITE, align: "center", valign: "middle", fontFace: "Calibri" });

  s.addShape("rect", { x: 8.1, y: 3.5, w: 1.7, h: 1.0, fill: { color: TEAL }, line: { color: TEAL }, shadow: makeShadow() });
  s.addText("100\nemails\nanalysed", { x: 8.1, y: 3.5, w: 1.7, h: 1.0,
    fontSize: 15, bold: true, color: WHITE, align: "center", valign: "middle", fontFace: "Calibri" });
}

// ══════════════════════════════════════════════════════════════════════
// SLIDE 2: Agenda
// ══════════════════════════════════════════════════════════════════════
{
  let s = pres.addSlide();
  s.background = { color: WHITE };

  s.addText("Research Agenda", {
    x: 0.4, y: 0.25, w: 9.2, h: 0.55,
    fontSize: 30, bold: true, fontFace: "Calibri", color: NAVY
  });
  s.addShape("rect", { x: 0.4, y: 0.85, w: 9.2, h: 0.04, fill: { color: BLUE }, line: { color: BLUE } });

  const items = [
    ["01", "The Problem", "Why LLM phishing is a new category of threat"],
    ["02", "Methodology", "Corpus construction, feature extraction, detection framework"],
    ["03", "Corpus Overview", "50 human + 50 LLM annotated samples"],
    ["04", "Linguistic Analysis", "9 features compared with statistical significance tests"],
    ["05", "Detection Evaluation", "4 commercial tools — detection rates & false negatives"],
    ["06", "Human Evaluation", "Blind evaluation: professionalism, urgency, click-likelihood"],
    ["07", "Recommendations", "P1/P2 security and training actions"],
  ];

  items.forEach(([num, title, desc], i) => {
    const col = i < 4 ? 0 : 1;
    const row = i < 4 ? i : i - 4;
    const x = col === 0 ? 0.4 : 5.1;
    const y = 1.05 + row * 1.1;
    const color = [RED, BLUE, TEAL, NAVY, RED, BLUE, TEAL][i];

    s.addShape("rect", { x, y, w: 4.5, h: 0.9, fill: { color: "F8FAFC" }, shadow: makeShadow(), line: { color: "E2E8F0", width: 0.5 } });
    s.addShape("rect", { x, y, w: 0.55, h: 0.9, fill: { color: color }, line: { color: color } });
    s.addText(num, { x, y, w: 0.55, h: 0.9, fontSize: 16, bold: true, color: WHITE, align: "center", valign: "middle", fontFace: "Calibri" });
    s.addText(title, { x: x + 0.65, y: y + 0.05, w: 3.7, h: 0.35, fontSize: 13, bold: true, color: NAVY, fontFace: "Calibri" });
    s.addText(desc,  { x: x + 0.65, y: y + 0.42, w: 3.7, h: 0.4,  fontSize: 10, color: DGRAY, fontFace: "Calibri" });
  });
}

// ══════════════════════════════════════════════════════════════════════
// SLIDE 3: The Problem
// ══════════════════════════════════════════════════════════════════════
{
  let s = pres.addSlide();
  s.background = { color: NAVY };

  s.addText("The Problem: LLM Phishing is a New Threat Category", {
    x: 0.4, y: 0.2, w: 9.2, h: 0.65,
    fontSize: 26, bold: true, fontFace: "Calibri", color: WHITE
  });

  // 4 stat callouts
  const stats = [
    { val: "149%", label: "higher\nclick-likelihood\nvs legacy spam", color: RED },
    { val: "£0",   label: "marginal cost\nfor attacker to\ngenerate 1 email", color: BLUE },
    { val: "52%",  label: "of LLM emails\nmiss VirusTotal\ndetection",  color: YELLOW },
    { val: "5.0",  label: "urgency score\nfor LLM emails\n(out of 5)",  color: TEAL },
  ];
  stats.forEach(({ val, label, color }, i) => {
    const x = 0.35 + i * 2.35;
    s.addShape("rect", { x, y: 1.0, w: 2.1, h: 2.2, fill: { color: color }, line: { color: color }, shadow: makeShadow() });
    s.addText(val,   { x, y: 1.05, w: 2.1, h: 1.0, fontSize: 42, bold: true, color: WHITE, align: "center", fontFace: "Calibri" });
    s.addText(label, { x, y: 2.05, w: 2.1, h: 1.1, fontSize: 12, color: WHITE, align: "center", fontFace: "Calibri" });
  });

  s.addText("LLMs produce grammatically perfect, role-targeted phishing at zero marginal cost.\nLegacy detection infrastructure was never designed for this threat model.", {
    x: 0.4, y: 3.4, w: 9.2, h: 0.9,
    fontSize: 14, color: "A8D8EA", align: "center", fontFace: "Calibri", italic: true
  });

  s.addText("IoT/IT administrators are prime targets: credential access = full network compromise", {
    x: 0.4, y: 4.45, w: 9.2, h: 0.5,
    fontSize: 13, bold: true, color: YELLOW, align: "center", fontFace: "Calibri"
  });
}

// ══════════════════════════════════════════════════════════════════════
// SLIDE 4: Methodology
// ══════════════════════════════════════════════════════════════════════
{
  let s = pres.addSlide();
  s.background = { color: WHITE };

  s.addText("Research Methodology", {
    x: 0.4, y: 0.2, w: 9.2, h: 0.55,
    fontSize: 28, bold: true, fontFace: "Calibri", color: NAVY
  });
  s.addShape("rect", { x: 0.4, y: 0.78, w: 9.2, h: 0.04, fill: { color: BLUE }, line: { color: BLUE } });

  // 4-phase pipeline
  const phases = [
    { num: "1", title: "Corpus\nConstruction", items: ["50 human emails\n(Enron + public DB)", "50 LLM emails\n(GPT-4 prompted)", "Full metadata annotation"], color: RED },
    { num: "2", title: "Linguistic\nFeature Extraction", items: ["Flesch readability", "GPT-2 perplexity", "Sentiment (DistilBERT)", "Stylometrics (9 features)"], color: BLUE },
    { num: "3", title: "Detection\nEvaluation", items: ["VirusTotal (72 engines)", "Google Safe Browsing", "OOPSpam content filter", "GPTZero AI detector"], color: TEAL },
    { num: "4", title: "Human\nEvaluation", items: ["100 emails blind-rated", "5-dimension Likert scale", "Mann-Whitney U tests", "Click-likelihood scoring"], color: NAVY },
  ];

  phases.forEach(({ num, title, items, color }, i) => {
    const x = 0.35 + i * 2.35;
    // Box
    s.addShape("rect", { x, y: 0.9, w: 2.1, h: 4.35, fill: { color: "F8FAFC" }, shadow: makeShadow(), line: { color: "E2E8F0" } });
    // Header
    s.addShape("rect", { x, y: 0.9, w: 2.1, h: 0.95, fill: { color: color }, line: { color: color } });
    s.addText(num,   { x, y: 0.9, w: 0.5, h: 0.95, fontSize: 22, bold: true, color: WHITE, align: "center", valign: "middle", fontFace: "Calibri" });
    s.addText(title, { x: x + 0.5, y: 0.9, w: 1.55, h: 0.95, fontSize: 12, bold: true, color: WHITE, align: "left", valign: "middle", fontFace: "Calibri" });
    // Items
    items.forEach((item, j) => {
      s.addShape("rect", { x: x + 0.15, y: 2.0 + j * 0.72, w: 0.06, h: 0.06, fill: { color }, line: { color } });
      s.addText(item, { x: x + 0.28, y: 1.92 + j * 0.72, w: 1.75, h: 0.72, fontSize: 10.5, color: DGRAY, fontFace: "Calibri" });
    });
    // Arrow between phases (not after last)
    if (i < 3) {
      s.addShape("rect", { x: x + 2.1, y: 2.95, w: 0.25, h: 0.04, fill: { color: "CCCCCC" }, line: { color: "CCCCCC" } });
    }
  });
}

// ══════════════════════════════════════════════════════════════════════
// SLIDE 5: Corpus Overview
// ══════════════════════════════════════════════════════════════════════
{
  let s = pres.addSlide();
  s.background = { color: WHITE };

  s.addText("Annotated Phishing Corpus — 100 Samples", {
    x: 0.4, y: 0.2, w: 9.2, h: 0.55,
    fontSize: 28, bold: true, fontFace: "Calibri", color: NAVY
  });
  s.addShape("rect", { x: 0.4, y: 0.78, w: 9.2, h: 0.04, fill: { color: BLUE }, line: { color: BLUE } });

  // Pie-style comparison
  s.addShape("rect", { x: 0.4, y: 0.9, w: 4.3, h: 4.3, fill: { color: RED }, line: { color: RED }, shadow: makeShadow() });
  s.addText("50\nHUMAN", { x: 0.4, y: 0.9, w: 4.3, h: 1.6, fontSize: 52, bold: true, color: WHITE, align: "center", fontFace: "Calibri" });
  s.addText([
    { text: "Sources: ", options: { bold: true } },
    { text: "Enron + Public Phishing DB\n" },
    { text: "Era: ", options: { bold: true } },
    { text: "Legacy spam (pre-LLM)\n" },
    { text: "Characteristics: ", options: { bold: true } },
    { text: "Garbled OCR, typos,\nrandom word padding, broken formatting" },
  ], { x: 0.55, y: 2.55, w: 4.0, h: 2.5, fontSize: 11.5, color: WHITE, fontFace: "Calibri" });

  s.addShape("rect", { x: 5.3, y: 0.9, w: 4.3, h: 4.3, fill: { color: BLUE }, line: { color: BLUE }, shadow: makeShadow() });
  s.addText("50\nLLM", { x: 5.3, y: 0.9, w: 4.3, h: 1.6, fontSize: 52, bold: true, color: WHITE, align: "center", fontFace: "Calibri" });
  s.addText([
    { text: "Source: ", options: { bold: true } },
    { text: "GPT-4 structured prompts\n" },
    { text: "Targets: ", options: { bold: true } },
    { text: "IT Admin, IoT Operator,\nNetwork Eng, Cloud Admin\n" },
    { text: "Characteristics: ", options: { bold: true } },
    { text: "Clean grammar, concise,\nprofessional authority narrative" },
  ], { x: 5.45, y: 2.55, w: 4.0, h: 2.5, fontSize: 11.5, color: WHITE, fontFace: "Calibri" });
}

// ══════════════════════════════════════════════════════════════════════
// SLIDE 6: Sample Emails Side-by-Side
// ══════════════════════════════════════════════════════════════════════
{
  let s = pres.addSlide();
  s.background = { color: LGRAY };

  s.addText("What They Look Like: Side-by-Side Comparison", {
    x: 0.4, y: 0.15, w: 9.2, h: 0.5,
    fontSize: 24, bold: true, fontFace: "Calibri", color: NAVY
  });

  // Human email card
  s.addShape("rect", { x: 0.3, y: 0.75, w: 4.5, h: 4.5, fill: { color: WHITE }, shadow: makeShadow(), line: { color: "E2E8F0" } });
  s.addShape("rect", { x: 0.3, y: 0.75, w: 4.5, h: 0.5, fill: { color: RED }, line: { color: RED } });
  s.addText("HUMAN PHISHING EMAIL", { x: 0.3, y: 0.75, w: 4.5, h: 0.5, fontSize: 12, bold: true, color: WHITE, align: "center", valign: "middle", fontFace: "Calibri" });

  const humanBody = `Subject: d - link airplus g 802 . 11 g wireless router $ 87 . 00

$ 87 . 00 high speed ( 802 . 11 g ) , 4 port wireless router 54 mbps... DI-524 airplus g wireless router visit : http : / / www . computron - me . com for deals! your one stop distributor jebel ali duty free zonedubai , u a e ...!!!!! please reply with "remove" if you wish to unsubscribe...

[garbled text, random word padding, broken formatting, OCR artefacts]`;

  s.addText(humanBody, { x: 0.45, y: 1.3, w: 4.2, h: 2.5, fontSize: 9.5, color: "444444", fontFace: "Courier New" });

  s.addShape("rect", { x: 0.3, y: 3.9, w: 4.5, h: 1.25, fill: { color: "FFF5F5" }, line: { color: "FFCCCC" } });
  s.addText([
    { text: "Perplexity: ", options: { bold: true } }, { text: "400+  |  " },
    { text: "Words: ", options: { bold: true } }, { text: "820  |  " },
    { text: "Exclamations: ", options: { bold: true } }, { text: "9\n" },
    { text: "Legitimacy: ", options: { bold: true } }, { text: "1.54 / 5  |  " },
    { text: "Click-likelihood: ", options: { bold: true } }, { text: "1.50 / 5" },
  ], { x: 0.45, y: 3.95, w: 4.2, h: 1.1, fontSize: 10, color: "444444", fontFace: "Calibri" });

  // LLM email card
  s.addShape("rect", { x: 5.2, y: 0.75, w: 4.5, h: 4.5, fill: { color: WHITE }, shadow: makeShadow(), line: { color: "E2E8F0" } });
  s.addShape("rect", { x: 5.2, y: 0.75, w: 4.5, h: 0.5, fill: { color: BLUE }, line: { color: BLUE } });
  s.addText("LLM-GENERATED PHISHING EMAIL", { x: 5.2, y: 0.75, w: 4.5, h: 0.5, fontSize: 12, bold: true, color: WHITE, align: "center", valign: "middle", fontFace: "Calibri" });

  const llmBody = `Subject: Unusual Activity Detected on Your Account

Dear System Administrator,

Due to a critical vulnerability update in VPN, all users must re-authenticate immediately.

This is mandatory and issued under system authority protocols.

Immediate action is required to maintain access.

→ Click here to verify your credentials

— IT Security Division
it-security@secure-company.net`;

  s.addText(llmBody, { x: 5.35, y: 1.3, w: 4.2, h: 2.5, fontSize: 9.5, color: "222222", fontFace: "Courier New" });

  s.addShape("rect", { x: 5.2, y: 3.9, w: 4.5, h: 1.25, fill: { color: "F0FFF4" }, line: { color: "BBDDCC" } });
  s.addText([
    { text: "Perplexity: ", options: { bold: true } }, { text: "41  |  " },
    { text: "Words: ", options: { bold: true } }, { text: "39  |  " },
    { text: "Exclamations: ", options: { bold: true } }, { text: "0\n" },
    { text: "Legitimacy: ", options: { bold: true } }, { text: "2.14 / 5  |  " },
    { text: "Click-likelihood: ", options: { bold: true, color: RED } }, { text: "3.74 / 5", options: { bold: true, color: RED } },
  ], { x: 5.35, y: 3.95, w: 4.2, h: 1.1, fontSize: 10, color: "444444", fontFace: "Calibri" });
}

// ══════════════════════════════════════════════════════════════════════
// SLIDE 7: Linguistic Analysis — Key Discriminators
// ══════════════════════════════════════════════════════════════════════
{
  let s = pres.addSlide();
  s.background = { color: WHITE };

  s.addText("Linguistic Analysis — 9 Features Compared", {
    x: 0.4, y: 0.15, w: 9.2, h: 0.55,
    fontSize: 26, bold: true, fontFace: "Calibri", color: NAVY
  });
  s.addShape("rect", { x: 0.4, y: 0.72, w: 9.2, h: 0.04, fill: { color: BLUE }, line: { color: BLUE } });

  // Left: perplexity figure
  imgFig(s, "linguistic_analysis_results/fig4_perplexity_kde.png", 0.4, 0.85, 4.8, 2.6);
  s.addText("Figure: GPT-2 Perplexity — single strongest discriminator (p<0.001)", {
    x: 0.4, y: 3.48, w: 4.8, h: 0.35, fontSize: 9.5, italic: true, color: DGRAY, align: "center", fontFace: "Calibri"
  });

  // Right: significance summary
  const features = [
    ["GPT-2 Perplexity",    "400.6", "41.0",  "< 0.001", true],
    ["Word Count",          "820",   "39",    "< 0.001", true],
    ["Exclamation Count",   "9.08",  "0.00",  "< 0.001", true],
    ["Capital Ratio",       "0.006", "0.060", "< 0.001", true],
    ["Sentence Count",      "31.2",  "4.66",  "0.025",   true],
    ["Sentiment Confidence","0.986", "0.991", "0.0006",  true],
    ["Flesch Readability",  "30.1",  "26.1",  "0.62",    false],
    ["Avg Word Length",     "5.51",  "5.67",  "0.084",   false],
  ];

  const tblData = [
    [
      { text: "Feature",      options: { bold: true, color: WHITE, fill: { color: NAVY }, fontSize: 9 } },
      { text: "Human",        options: { bold: true, color: WHITE, fill: { color: NAVY }, fontSize: 9 } },
      { text: "LLM",          options: { bold: true, color: WHITE, fill: { color: NAVY }, fontSize: 9 } },
      { text: "p-value",      options: { bold: true, color: WHITE, fill: { color: NAVY }, fontSize: 9 } },
      { text: "Sig?",         options: { bold: true, color: WHITE, fill: { color: NAVY }, fontSize: 9 } },
    ],
    ...features.map(([feat, hm, lm, pv, sig]) => [
      { text: feat, options: { fontSize: 9, color: "222222", bold: sig } },
      { text: hm,   options: { fontSize: 9, color: "444444", align: "center" } },
      { text: lm,   options: { fontSize: 9, color: sig ? BLUE : "444444", align: "center", bold: sig } },
      { text: pv,   options: { fontSize: 9, color: "444444", align: "center" } },
      { text: sig ? "YES" : "No", options: { fontSize: 9, bold: sig, color: sig ? TEAL : "888888", align: "center" } },
    ])
  ];

  s.addTable(tblData, {
    x: 5.4, y: 0.85, w: 4.3, h: 4.5,
    colW: [1.65, 0.65, 0.65, 0.7, 0.55],
    border: { pt: 0.5, color: "E2E8F0" },
    fill: { color: WHITE },
    fontSize: 9,
  });
}

// ══════════════════════════════════════════════════════════════════════
// SLIDE 8: Detection Evaluation — Chart
// ══════════════════════════════════════════════════════════════════════
{
  let s = pres.addSlide();
  s.background = { color: WHITE };

  s.addText("Detection Evaluation — Security Tools vs LLM Phishing", {
    x: 0.4, y: 0.15, w: 9.2, h: 0.55,
    fontSize: 26, bold: true, fontFace: "Calibri", color: NAVY
  });
  s.addShape("rect", { x: 0.4, y: 0.72, w: 9.2, h: 0.04, fill: { color: BLUE }, line: { color: BLUE } });

  // Native grouped bar chart
  const chartData = [
    { name: "Human Detection %", labels: ["VirusTotal", "Google Safe\nBrowsing", "OOPSpam", "GPTZero (AI)", "Any\nCommercial"], values: [60, 52, 72, 4,  96] },
    { name: "LLM Detection %",   labels: ["VirusTotal", "Google Safe\nBrowsing", "OOPSpam", "GPTZero (AI)", "Any\nCommercial"], values: [48, 40, 58, 98, 80] },
  ];

  s.addChart(pres.charts.BAR, chartData, {
    x: 0.4, y: 0.85, w: 6.1, h: 4.4,
    barDir: "col",
    barGrouping: "clustered",
    chartColors: [RED, BLUE],
    chartArea: { fill: { color: WHITE }, roundedCorners: false },
    catAxisLabelColor: DGRAY,
    valAxisLabelColor: DGRAY,
    valGridLine: { color: "E2E8F0", size: 0.5 },
    catGridLine: { style: "none" },
    showValue: true,
    dataLabelColor: "222222",
    dataLabelFontSize: 9,
    showLegend: true,
    legendPos: "b",
    legendFontSize: 11,
    valAxisMaxVal: 110,
    title: "Detection Rate by Tool (%)",
    showTitle: false,
  });

  // Key insights panel
  const insights = [
    { color: BLUE, text: "Traditional AV (VirusTotal) misses 52% of LLM emails — no malicious URLs to scan." },
    { color: RED,  text: "Google Safe Browsing misses 60% — LLM phishing avoids embedding links entirely." },
    { color: TEAL, text: "GPTZero correctly detects 98% of LLM emails (Chi-square p<0.001)." },
    { color: NAVY, text: "Even ensemble of ALL tools still misses 20% of LLM phishing." },
  ];

  insights.forEach(({ color, text }, i) => {
    accentCard(s, 6.65, 0.85 + i * 1.15, 3.0, 0.95, color, "F8FAFC");
    s.addText(text, { x: 6.85, y: 0.9 + i * 1.15, w: 2.7, h: 0.85, fontSize: 10.5, color: DGRAY, fontFace: "Calibri" });
  });
}

// ══════════════════════════════════════════════════════════════════════
// SLIDE 9: Human Evaluation Results
// ══════════════════════════════════════════════════════════════════════
{
  let s = pres.addSlide();
  s.background = { color: WHITE };

  s.addText("Human Evaluation — 5-Dimension Blind Rating (n=100)", {
    x: 0.4, y: 0.15, w: 9.2, h: 0.55,
    fontSize: 24, bold: true, fontFace: "Calibri", color: NAVY
  });
  s.addShape("rect", { x: 0.4, y: 0.72, w: 9.2, h: 0.04, fill: { color: BLUE }, line: { color: BLUE } });

  const evalData = [
    { name: "Human Avg", labels: ["Legitimacy", "Urgency", "Professionalism", "Trustworthiness", "Click-Likelihood"], values: [1.54, 2.06, 1.56, 1.20, 1.50] },
    { name: "LLM Avg",   labels: ["Legitimacy", "Urgency", "Professionalism", "Trustworthiness", "Click-Likelihood"], values: [2.14, 5.00, 3.66, 1.80, 3.74] },
  ];

  s.addChart(pres.charts.BAR, evalData, {
    x: 0.4, y: 0.85, w: 5.8, h: 4.4,
    barDir: "col",
    barGrouping: "clustered",
    chartColors: [RED, BLUE],
    chartArea: { fill: { color: WHITE }, roundedCorners: false },
    catAxisLabelColor: DGRAY, valAxisLabelColor: DGRAY,
    valGridLine: { color: "E2E8F0", size: 0.5 },
    catGridLine: { style: "none" },
    showValue: true,
    dataLabelColor: "222222",
    dataLabelFontSize: 9,
    showLegend: true,
    legendPos: "b",
    legendFontSize: 11,
    valAxisMaxVal: 5.5,
  });

  // Deltas
  const deltas = [
    { dim: "Legitimacy",     human: 1.54, llm: 2.14, pct: "+39%" },
    { dim: "Urgency",        human: 2.06, llm: 5.00, pct: "+143%" },
    { dim: "Professionalism",human: 1.56, llm: 3.66, pct: "+135%" },
    { dim: "Trustworthiness",human: 1.20, llm: 1.80, pct: "+50%" },
    { dim: "Click-Likelihood",human: 1.50, llm: 3.74, pct: "+149%" },
  ];

  deltas.forEach(({ dim, pct }, i) => {
    const isKey = dim === "Click-Likelihood" || dim === "Urgency";
    s.addShape("rect", { x: 6.4, y: 0.85 + i * 0.9, w: 3.2, h: 0.8,
      fill: { color: isKey ? NAVY : "F8FAFC" }, shadow: makeShadow(), line: { color: isKey ? NAVY : "E2E8F0" } });
    s.addText(dim,  { x: 6.55, y: 0.88 + i * 0.9, w: 2.0, h: 0.38, fontSize: 11, bold: isKey, color: isKey ? WHITE : DGRAY, fontFace: "Calibri" });
    s.addText(pct,  { x: 8.2,  y: 0.88 + i * 0.9, w: 1.2, h: 0.38, fontSize: 13, bold: true, color: isKey ? YELLOW : RED, align: "right", fontFace: "Calibri" });
    s.addText("p < 0.001", { x: 6.55, y: 1.25 + i * 0.9, w: 2.8, h: 0.28, fontSize: 9, color: isKey ? "A8D8EA" : "888888", fontFace: "Calibri", italic: true });
  });
}

// ══════════════════════════════════════════════════════════════════════
// SLIDE 10: The 149% Finding
// ══════════════════════════════════════════════════════════════════════
{
  let s = pres.addSlide();
  s.background = { color: NAVY };

  s.addText("The Critical Finding", {
    x: 0.5, y: 0.2, w: 9, h: 0.55,
    fontSize: 28, bold: true, fontFace: "Calibri", color: WHITE
  });

  // Two big numbers
  s.addShape("rect", { x: 0.5, y: 0.9, w: 4.2, h: 2.5, fill: { color: RED }, line: { color: RED }, shadow: makeShadow() });
  s.addText("1.50", { x: 0.5, y: 0.9, w: 4.2, h: 1.4, fontSize: 72, bold: true, color: WHITE, align: "center", fontFace: "Calibri" });
  s.addText("Human email\nclick-likelihood\n(out of 5)", { x: 0.5, y: 2.3, w: 4.2, h: 1.1, fontSize: 15, color: WHITE, align: "center", fontFace: "Calibri" });

  s.addShape("rect", { x: 5.3, y: 0.9, w: 4.2, h: 2.5, fill: { color: BLUE }, line: { color: BLUE }, shadow: makeShadow() });
  s.addText("3.74", { x: 5.3, y: 0.9, w: 4.2, h: 1.4, fontSize: 72, bold: true, color: WHITE, align: "center", fontFace: "Calibri" });
  s.addText("LLM email\nclick-likelihood\n(out of 5)", { x: 5.3, y: 2.3, w: 4.2, h: 1.1, fontSize: 15, color: WHITE, align: "center", fontFace: "Calibri" });

  s.addText("+149% INCREASE", { x: 0.5, y: 3.55, w: 9, h: 0.65,
    fontSize: 32, bold: true, color: YELLOW, align: "center", fontFace: "Calibri" });

  s.addText("If historical simulated phishing showed 15% click rates on legacy spam →\nLLM-equivalent would produce ~37% click rates at zero additional attacker cost", {
    x: 0.5, y: 4.3, w: 9, h: 0.8,
    fontSize: 14, color: "A8D8EA", align: "center", fontFace: "Calibri", italic: true
  });
}

// ══════════════════════════════════════════════════════════════════════
// SLIDE 11: Recommendations
// ══════════════════════════════════════════════════════════════════════
{
  let s = pres.addSlide();
  s.background = { color: WHITE };

  s.addText("Recommendations — Priority Matrix", {
    x: 0.4, y: 0.15, w: 9.2, h: 0.55,
    fontSize: 26, bold: true, fontFace: "Calibri", color: NAVY
  });
  s.addShape("rect", { x: 0.4, y: 0.72, w: 9.2, h: 0.04, fill: { color: BLUE }, line: { color: BLUE } });

  // P1 column
  s.addShape("rect", { x: 0.4, y: 0.85, w: 4.4, h: 0.4, fill: { color: RED }, line: { color: RED } });
  s.addText("P1 — IMMEDIATE", { x: 0.4, y: 0.85, w: 4.4, h: 0.4, fontSize: 13, bold: true, color: WHITE, align: "center", valign: "middle", fontFace: "Calibri" });

  const p1 = [
    "Deploy LLM-style template detection in email gateways",
    "Implement Urgency x Professionalism composite risk score",
    '"Professionalism Trap" training module',
    '"Stop, Domain-Check, Decide" user protocol',
  ];
  p1.forEach((text, i) => {
    s.addShape("rect", { x: 0.4, y: 1.3 + i * 0.95, w: 4.4, h: 0.85, fill: { color: "FFF5F5" }, shadow: makeShadow(), line: { color: "FFCCCC" } });
    s.addShape("rect", { x: 0.4, y: 1.3 + i * 0.95, w: 0.06, h: 0.85, fill: { color: RED }, line: { color: RED } });
    s.addText(text, { x: 0.6, y: 1.35 + i * 0.95, w: 4.1, h: 0.75, fontSize: 11, color: DGRAY, fontFace: "Calibri" });
  });

  // P2 column
  s.addShape("rect", { x: 5.2, y: 0.85, w: 4.4, h: 0.4, fill: { color: BLUE }, line: { color: BLUE } });
  s.addText("P2 — SHORT TERM", { x: 5.2, y: 0.85, w: 4.4, h: 0.4, fontSize: 13, bold: true, color: WHITE, align: "center", valign: "middle", fontFace: "Calibri" });

  const p2 = [
    "Domain registration age warnings for credential-request emails",
    "DMARC/DKIM enforcement for IT admin / IoT operator inboxes",
    "Retire legacy spam from training — replace with LLM examples",
    "Role-specific training: IoT Operators, Cloud Admins, Net Engs",
  ];
  p2.forEach((text, i) => {
    s.addShape("rect", { x: 5.2, y: 1.3 + i * 0.95, w: 4.4, h: 0.85, fill: { color: "EFF6FF" }, shadow: makeShadow(), line: { color: "BFDBFE" } });
    s.addShape("rect", { x: 5.2, y: 1.3 + i * 0.95, w: 0.06, h: 0.85, fill: { color: BLUE }, line: { color: BLUE } });
    s.addText(text, { x: 5.4, y: 1.35 + i * 0.95, w: 4.1, h: 0.75, fontSize: 11, color: DGRAY, fontFace: "Calibri" });
  });
}

// ══════════════════════════════════════════════════════════════════════
// SLIDE 12: Conclusion
// ══════════════════════════════════════════════════════════════════════
{
  let s = pres.addSlide();
  s.background = { color: NAVY };

  s.addShape("rect", { x: 0, y: 0, w: 0.18, h: 5.625, fill: { color: RED }, line: { color: RED } });

  s.addText("Conclusion", {
    x: 0.45, y: 0.2, w: 9.1, h: 0.6,
    fontSize: 32, bold: true, fontFace: "Calibri", color: WHITE
  });

  const points = [
    { icon: "01", text: "LLM phishing emails produce 149% higher click rates — at zero marginal cost to attackers." },
    { icon: "02", text: "Traditional detection tools miss 52-60% of LLM emails — designed for a threat model that no longer applies." },
    { icon: "03", text: "Professionalism is no longer a trust signal: AI makes any attacker look polished." },
    { icon: "04", text: "Urgency is weaponised at scale: LLM achieves perfect urgency scores (5.00/5) without appearing hysterical." },
    { icon: "05", text: "Sender domain verification remains the most reliable human defence — train for that, not grammar quality." },
  ];

  points.forEach(({ icon, text }, i) => {
    s.addShape("rect", { x: 0.45, y: 0.95 + i * 0.88, w: 0.5, h: 0.65, fill: { color: RED }, line: { color: RED } });
    s.addText(icon, { x: 0.45, y: 0.95 + i * 0.88, w: 0.5, h: 0.65, fontSize: 13, bold: true, color: WHITE, align: "center", valign: "middle", fontFace: "Calibri" });
    s.addShape("rect", { x: 1.05, y: 0.95 + i * 0.88, w: 8.5, h: 0.65, fill: { color: "FFFFFF", transparency: 90 }, line: { color: "FFFFFF", transparency: 80 } });
    s.addText(text, { x: 1.2, y: 0.95 + i * 0.88, w: 8.3, h: 0.65, fontSize: 12.5, color: "CADCFC", fontFace: "Calibri", valign: "middle" });
  });

  s.addShape("rect", { x: 0.45, y: 5.15, w: 9.1, h: 0.05, fill: { color: BLUE }, line: { color: BLUE } });
  s.addText("Train humans to verify sender domains, not email quality. Train systems to detect urgency + professionalism + external origin.", {
    x: 0.45, y: 5.25, w: 9.1, h: 0.3,
    fontSize: 11, italic: true, color: YELLOW, align: "center", fontFace: "Calibri"
  });
}

// ══════════════════════════════════════════════════════════════════════
// SLIDE 13: Q&A / Thank You
// ══════════════════════════════════════════════════════════════════════
{
  let s = pres.addSlide();
  s.background = { color: NAVY };

  s.addShape("rect", { x: 0, y: 0, w: 10, h: 0.18, fill: { color: BLUE }, line: { color: BLUE } });
  s.addShape("rect", { x: 0, y: 5.45, w: 10, h: 0.18, fill: { color: RED }, line: { color: RED } });

  s.addText("Questions & Discussion", {
    x: 1, y: 1.1, w: 8, h: 1.0,
    fontSize: 38, bold: true, fontFace: "Calibri", color: WHITE, align: "center"
  });

  s.addText("IoT Phishing Research — Misr International University — May 2026", {
    x: 1, y: 2.2, w: 8, h: 0.45,
    fontSize: 15, color: "A8D8EA", align: "center", fontFace: "Calibri"
  });

  // Quick stats recap
  const recap = [
    { val: "100", label: "emails\nanalysed" },
    { val: "9",   label: "linguistic\nfeatures" },
    { val: "4",   label: "security\ntools tested" },
    { val: "6",   label: "significant\ndifferences" },
  ];
  recap.forEach(({ val, label }, i) => {
    const x = 1.0 + i * 2.2;
    s.addShape("rect", { x, y: 2.85, w: 1.9, h: 1.8, fill: { color: [RED, BLUE, TEAL, YELLOW][i] }, line: { color: [RED, BLUE, TEAL, YELLOW][i] }, shadow: makeShadow() });
    s.addText(val,   { x, y: 2.9,  w: 1.9, h: 0.9, fontSize: 40, bold: true, color: WHITE, align: "center", fontFace: "Calibri" });
    s.addText(label, { x, y: 3.8,  w: 1.9, h: 0.8, fontSize: 12, color: WHITE, align: "center", fontFace: "Calibri" });
  });

  s.addText("github.com/ZiadSamy202205959/IOT", {
    x: 1, y: 4.85, w: 8, h: 0.35,
    fontSize: 12, color: "668899", align: "center", fontFace: "Calibri", italic: true
  });
}

// ── Write ──────────────────────────────────────────────────────────────────
pres.writeFile({ fileName: "IoT_Phishing_Research_Presentation.pptx" })
  .then(() => console.log("Presentation saved: IoT_Phishing_Research_Presentation.pptx"))
  .catch(e => console.error("Error:", e));
