# VKAT — Verifiable Keyboard-Accessibility Testing

**Evidence-Based Detection, Retest Verification, and a Labelled Fault Benchmark**

*MCA Minor Project — Department of Computer Science & Engineering, Tezpur University (2025–2026)*  
**Author:** Jitendra Yadav | **Supervisor:** Dr. Ramesh Vatambeti

---

## Overview

**VKAT** is a local, automated keyboard-accessibility testing and verification tool powered by Python and Playwright (Chromium). Unlike static DOM checkers (such as `axe-core` or Lighthouse) that never dispatch keyboard events, VKAT simulates real keyboard navigation (`Tab`, `Shift+Tab`, `Escape`, `Enter`), captures visual and DOM evidence, detects WCAG 2.1/2.2 barriers, and verifies whether developer fixes actually resolved an issue upon retesting.

### Key Capabilities

1. **Dynamic Tab-Walk Engine (`TabWalker`)** — Drives Chromium via keyboard, records `document.activeElement`, bounding boxes, computed CSS styles, occlusion checks, and paired unfocused/focused screenshot crops.
2. **Four WCAG Analyzers:**
   - **Keyboard Trap Detection (WCAG 2.1.2):** Detects focus cycles, probes `Shift+Tab` and `Escape`, and filters out accessible dialogs and full-page wrap-arounds.
   - **Focus Visibility (WCAG 2.4.7):** Dual-signal verification combining computed CSS (`outline`, `box-shadow`), Pillow pixel-difference analysis, and occlusion checks, with a `NEEDS REVIEW` state for borderline cases.
   - **Skip-Link Verification (WCAG 2.4.1):** Verifies early skip links and validates that pressing `Enter` actually shifts focus to the target container.
   - **Focus Order Triage (WCAG 2.4.3):** Compares 2D visual layout geometry against Tab sequence with confidence scoring.
3. **Retest Verification Engine (`RetestComparator`)** — Uses stable semantic element fingerprinting (`tag`, `role`, `accessible_name`, `id`, `dom_path`) to classify issues across code edits as `FIXED`, `STILL_PRESENT`, `NEW`, or `REGRESSED`.
4. **24-Case Ground-Truth Benchmark & `axe-core` Comparison** — 12 deliberate faults paired with 12 "good twin" controls achieving 100% Precision, Recall, and F1-Score, compared against `axe-core`.
5. **Interactive Web Dashboard & Visual Reports** — Includes a local web UI (`vkat ui`), standalone HTML evidence reports, CLI commands, and CSV/JSON exports.

---

## Quick Start

### 1. Setup Environment
```bash
python -m venv .venv
# On Windows (cmd.exe):
.venv\Scripts\activate.bat
# On Windows (PowerShell):
.\.venv\Scripts\Activate.ps1

pip install -r requirements.txt
pip install -e .
playwright install chromium
```

### 2. CLI Usage
```bash
# Scan a webpage
vkat scan "https://example.com" --steps 35

# Retest a modified page against a baseline run
vkat retest "https://example.com/fixed" --baseline <RUN_ID>

# Launch the interactive web dashboard
vkat ui

# Run the 24-case ground-truth benchmark and generate chart
vkat benchmark --chart

# Compare VKAT vs axe-core on dynamic keyboard faults
vkat benchmark --compare-axe

# Export findings to CSV or JSON
vkat export --format csv --output reports/issues_export.csv
```

---

## Project Structure

- `src/vkat/core/` — Playwright browser manager, `TabWalker` simulation engine, and stable element fingerprinting
- `src/vkat/analyzers/` — Keyboard Trap, Focus Visibility, Skip-Link, and Focus Order analyzers
- `src/vkat/retest/` — Baseline vs. retest comparison engine
- `src/vkat/storage/` — SQLite persistence layer (`runs`, `trace_steps`, `issues`, `retest_results`)
- `src/vkat/reporting/` — Standalone Jinja2 HTML visual report generator
- `src/vkat/ui/` — Local HTTP server and interactive single-page web dashboard
- `benchmarks/` — 24 ground-truth HTML test pages, `ground_truth.json`, evaluation runner, and `axe-core` comparison
- `PROJECT_REPORT.md` / `PROJECT_REPORT.docx` / `PRESENTATION.pptx` — Academic report and defense slides
