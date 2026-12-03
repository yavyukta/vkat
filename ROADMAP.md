# Verifiable Keyboard-Accessibility Testing (VKAT)
## Solo Developer Execution Roadmap & Architecture Plan

**Project Title:** Verifiable Keyboard-Accessibility Testing: Evidence-Based Detection, Retest Verification and a Labelled Fault Benchmark  
**Context:** MCA Minor Project (Dept. of CSE, Tezpur University, 2026)  
**Developer:** Jitendra Yadav (Solo Project Execution)  
**Project Guide:** Ramesh Vatambeti  

---

## 1. Solo Execution Strategy: The Vertical Slice Approach

When working solo, attempting to build the entire engine first while postponing benchmarks, reporting, and evaluation creates a bottleneck at the end. Instead, we use an **incremental vertical slice strategy**:

```
[ Phase 1: Foundation (Weeks 1-2) ]
  ├── Playwright crawler & Tab-walk trace recorder
  ├── Minimal SQLite persistence
  └── Project scaffolding & CLI runner

[ Phase 2: First End-to-End Vertical Slice (Weeks 3-4) ]
  ├── Detector 1: Keyboard Trap + Modal cycle handling
  ├── Stable Element Fingerprint (for retests)
  ├── Minimal HTML report with screenshots
  └── First 10 Benchmark pages (Traps + Good twins)

[ Phase 3: Detection Expansion (Weeks 5-7) ]
  ├── Detector 2: Focus Visibility (Computed style + Pixel diff)
  ├── Detector 3: Skip-Link verification
  ├── Detector 4: Uncertainty-aware Focus Order triage
  └── Benchmark pages scaled to ~35 pages

[ Phase 4: Retest Engine & Benchmarks (Weeks 8-9) ]
  ├── Retest Comparator (Fixed, Present, New, Regressed)
  ├── Finalize remaining benchmark pages (total 40-50 pages)
  └── Axe-core integration for baseline comparison

[ Phase 5: Evaluation & Metrics (Weeks 10-11) ]
  ├── Automated benchmark test runner
  ├── Evaluation scripts: Precision, Recall, F1-scores
  └── Matplotlib charts & comparison tables for the thesis

[ Phase 6: Report, Slides & Submission (Week 12) ]
  ├── Minor project documentation / dissertation
  ├── Presentation deck & live demo preparation
  └── Final code clean up and repository tagging
```

---

## 2. Streamlined Project Directory Structure

```text
vkat-project/
├── benchmarks/                       # Labelled benchmark test cases
│   ├── ground_truth.json             # Ground-truth labels & metadata
│   ├── pages/                        # Self-contained HTML test pages
│   │   ├── traps/                    # Bad trap vs accessible modal
│   │   ├── focus_visibility/         # No outline vs custom focus ring
│   │   ├── skip_links/               # Broken/missing vs working skip-links
│   │   └── focus_order/              # Illogical tab index vs reading order
│   └── evaluation/
│       ├── run_benchmark.py          # Benchmark runner (VKAT + axe-core)
│       └── metrics.py                # Computes Precision, Recall, F1 + plots
│
├── src/vkat/
│   ├── __init__.py
│   ├── cli.py                        # `vkat scan`, `vkat retest`, `vkat benchmark`
│   │
│   ├── core/                         # Browser & trace recorder
│   │   ├── browser.py                # Playwright Chromium manager
│   │   ├── walker.py                 # Tab, Shift+Tab, Escape simulation
│   │   └── fingerprint.py            # Stable element identifier for retests
│   │
│   ├── analyzers/                    # The 4 detection checks
│   │   ├── base.py                   # Base class for analyzers
│   │   ├── trap.py                   # Keyboard trap detection
│   │   ├── visibility.py             # Focus visibility (style + pixel diff)
│   │   ├── skip_link.py              # Skip link locator & activation
│   │   └── focus_order.py            # Visual reading order vs tab sequence
│   │
│   ├── storage/                      # SQLite persistence (PostgreSQL-ready)
│   │   ├── db.py                     # SQLite connection & schema creation
│   │   └── repository.py             # Save runs, steps, and issues
│   │
│   ├── retest/                       # Retest verification
│   │   └── comparator.py             # Classifies: Fixed, Still Present, New, Regressed
│   │
│   └── reporting/                    # HTML reports
│       ├── generator.py              # HTML output builder
│       └── template.html             # Clean Jinja2 template with visual diffs
│
├── tests/                            # Unit tests
├── requirements.txt
└── README.md
```

---

## 3. Solo Weekly Action Plan

### **Weeks 1 – 2: Project Scaffold & Tab-Walk Engine**
- Set up Python virtual environment (`playwright`, `pillow`, `jinja2`, `pandas`, `matplotlib`, `pytest`).
- Implement `browser.py` & `walker.py`:
  - Open a URL in Chromium.
  - Sequentially send `Tab` keypresses with configurable limits and delay.
  - Track `document.activeElement`, tag name, accessible name/role, bounding box coordinates `(x, y, w, h)`, and current URL/hash.
- Set up SQLite schema with 3 core tables: `runs`, `traces`, `issues`.
- **Milestone 1:** Running `python -m vkat.cli scan http://example.com` drives the browser by keyboard and logs all tab stops into SQLite.

---

### **Weeks 3 – 4: First Complete Slice (Trap Detector + Retest + Report)**
- Implement `analyzers/trap.py`:
  - Cycle detection in focus sequence.
  - Check escape paths using `Shift+Tab` and `Escape`.
  - Exclude valid ARIA dialogs (`role="dialog"`, `aria-modal="true"`).
- Implement `core/fingerprint.py`:
  - Generates a deterministic hash for elements using `(tag, role, id, accessible_name, dom_path)`.
- Build minimal HTML report generator with Jinja2 showing detected issues and element screenshots.
- Implement basic retest comparator: run 1 vs run 2 diff.
- Create first 10 benchmark HTML pages (5 trap faults + 5 good twins).
- **Milestone 2:** You can test a trap page, fix the HTML, retest, and generate an HTML report proving the bug was `Fixed`.

---

### **Weeks 5 – 7: Remaining 3 Detectors & Benchmark Expansion**
- **Week 5: Focus Visibility (`analyzers/visibility.py`)**
  - Capture bounding box screenshot before focus vs during focus.
  - Pixel diff comparison (flagging if pixel difference < threshold).
  - Computed CSS fallback check (`outline`, `box-shadow`, `border`, `color/background`).
  - Flag ambiguous cases as `"Needs Review"`.
- **Week 6: Skip-Link Detection (`analyzers/skip_link.py`)**
  - Checks if one of the first 3 tab stops is a skip-link pointing to `#main` or target anchor.
  - Simulates `Enter` key on the link and verifies focus shifts to the target.
- **Week 7: Focus-Order Triage (`analyzers/focus_order.py`)**
  - Sort bounding boxes into visual 2D reading order (top-down, left-to-right).
  - Detect substantial backward/diagonal coordinate jumps.
  - Assign uncertainty label: `Pass`, `Suspicious` (with confidence level), or `Undetermined`.
- Author ~25 additional benchmark HTML pages covering these 3 fault types.
- **Milestone 3:** All 4 detection modules functional and tested against 35+ benchmark test cases.

---

### **Weeks 8 – 9: Full Benchmark Suite & Retest Polish**
- Scale benchmark pages to the target 40–50 pages with corresponding ground-truth metadata in `ground_truth.json`.
- Add baseline comparison tool: integrate `axe-core` via Playwright to run on the exact same pages.
- Polish the Retest engine to handle dynamic pages and class renames gracefully.
- Enhance HTML report with side-by-side retest verification badges (`Fixed`, `Still Present`, `New`, `Regressed`).
- **Milestone 4:** Complete benchmark dataset ready with both VKAT and axe-core baseline runners operational.

---

### **Weeks 10 – 11: Evaluation, Metrics & Thesis Visuals**
- Implement `benchmarks/evaluation/metrics.py`:
  - Run VKAT and axe-core on all 40–50 benchmark pages.
  - Compute True Positives ($TP$), False Positives ($FP$), False Negatives ($FN$).
  - Calculate Precision, Recall, and F1-score for each fault type:
    $$\text{Precision} = \frac{TP}{TP + FP}, \quad \text{Recall} = \frac{TP}{TP + FN}, \quad F_1 = \frac{2 \cdot P \cdot R}{P + R}$$
  - Generate comparison bar charts, confusion matrices, and Markdown summary tables for your report.
- **Milestone 5:** All empirical evaluation data and graphs generated and ready for your project report.

---

### **Week 12: Project Report, Presentation & Code Submission**
- Write the MCA Minor Project Report per Tezpur University guidelines.
- Prepare presentation slides with live demo walkthrough (Detect $\to$ Fix $\to$ Retest $\to$ Benchmark results).
- Final code clean up, unit tests, and README documentation.

---

## 4. Key Solo Efficiency Guidelines

1. **Keep dependencies standard:** Use standard Python libraries (`playwright`, `sqlite3`, `pillow`, `jinja2`, `pandas`, `matplotlib`). Avoid complex external frameworks or servers.
2. **Reuse benchmark templates:** The benchmark pages are small, isolated HTML/CSS files. You don't need a full frontend framework—plain HTML files served locally with `http.server` or opened directly via `file://` URLs are fast and completely reproducible.
3. **Automate everything via CLI:** A simple CLI like `vkat scan`, `vkat retest`, and `vkat benchmark` will make testing and demonstrating effortless during your viva.
