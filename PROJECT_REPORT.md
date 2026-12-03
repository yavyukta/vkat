# MCA MINOR PROJECT REPORT

---

# VERIFIABLE KEYBOARD-ACCESSIBILITY TESTING: EVIDENCE-BASED DETECTION, RETEST VERIFICATION AND A LABELLED FAULT BENCHMARK (VKAT)

<br>

**A Project Report Submitted in Partial Fulfillment of the Requirements for the Degree of**  
**Master of Computer Applications (MCA)**

<br>

**Submitted By:**  
**Jitendra Yadav**  
Enrollment No: *(Roll Number)*  
Department of Computer Science & Engineering  
Tezpur University, Napaam, Tezpur – 784028, Assam  

<br>

**Under the Guidance of:**  
**Dr. Ramesh Vatambeti**  
Department of Computer Science & Engineering  
Tezpur University  

<br>

**Academic Session: 2025 – 2026**

---

## CANDIDATE'S DECLARATION

I hereby declare that the work presented in this project report entitled **"Verifiable Keyboard-Accessibility Testing: Evidence-Based Detection, Retest Verification and a Labelled Fault Benchmark (VKAT)"** submitted towards the partial fulfillment of the requirements for the award of the degree of **Master of Computer Applications (MCA)** at **Tezpur University**, is an authentic record of my original work carried out under the supervision and guidance of **Dr. Ramesh Vatambeti**.

I further declare that this work has not been submitted elsewhere for the award of any degree or diploma.

<br><br>
Date: November 7, 2026  
Place: Tezpur University, Assam  

**Jitendra Yadav**  
Department of Computer Science & Engineering  
Tezpur University  

---

## CERTIFICATE OF APPROVAL

This is to certify that the project report entitled **"Verifiable Keyboard-Accessibility Testing: Evidence-Based Detection, Retest Verification and a Labelled Fault Benchmark (VKAT)"**, submitted by **Jitendra Yadav** in partial fulfillment of the requirements for the degree of **Master of Computer Applications** of the Department of Computer Science & Engineering, Tezpur University, is approved for submission.

<br><br><br>

_____________________________  
**Dr. Ramesh Vatambeti**  
Project Supervisor  
Department of Computer Science & Engineering  
Tezpur University  

<br><br>

_____________________________  
**Head of the Department**  
Department of Computer Science & Engineering  
Tezpur University  

---

## ACKNOWLEDGEMENTS

I would like to express my deepest gratitude to my project supervisor, **Dr. Ramesh Vatambeti**, for his continuous guidance, valuable feedback, critical evaluation, and encouragement throughout the course of this project. His insights into software testing methodologies and empirical evaluation were instrumental in shaping this research.

I extend my sincere thanks to the **Head of the Department** and the faculty members of the **Department of Computer Science & Engineering, Tezpur University**, for providing the necessary computational facilities, infrastructure, and academic environment to carry out this work.

Finally, I wish to thank my family, peers, and friends for their enduring support, motivation, and patience during the preparation and implementation of this project.

<br>
**Jitendra Yadav**

---

## ABSTRACT

Web accessibility is a fundamental requirement ensuring that digital interfaces are usable by everyone, particularly individuals with motor impairments, visual disabilities, and power keyboard users. However, critical keyboard navigation barriers—such as keyboard traps, invisible focus rings, missing skip-to-content links, and illogical focus order—continue to pervade modern web applications. Prevailing automated audit tools (most notably `axe-core`, Google Lighthouse, and WAVE) operate primarily on static DOM heuristics without dispatching keyboard events; consequently, they cannot detect runtime event-driven keyboard traps or verify dynamic focus shifts. Conversely, manual keyboard evaluations remain labor-intensive, subjective, and difficult to repeat across software release cycles. Furthermore, existing testing tools lack mechanisms to objectively measure detector accuracy against ground-truth benchmarks and provide little support for automated retest verification.

To address these gaps, this project presents **VKAT (Verifiable Keyboard-Accessibility Testing)**, an automated, local, evidence-based keyboard accessibility testing and verification system. Built on Python and Playwright (Chromium), VKAT simulates sequential keyboard navigation (`Tab`, `Shift+Tab`, `Escape`, `Enter`), records active DOM focus transitions along with computed CSS styles and synchronized bounding-box crops (unfocused vs. focused states), and executes four specialized detection analyzers mapped directly to W3C Web Content Accessibility Guidelines (WCAG 2.1/2.2):
1. **Keyboard Trap Analyzer** (WCAG 2.1.2, Level A) with hard-negative filtering for accessible dialogs and natural wrap-arounds;
2. **Focus Visibility Analyzer** (WCAG 2.4.7, Level AA) combining computed styles, Pillow-based pixel-difference image analysis, and DOM occlusion checks;
3. **Skip-Link Analyzer** (WCAG 2.4.1, Level A) with dynamic target focus-shift verification;
4. **Focus Order Triage Analyzer** (WCAG 2.4.3, Level A) evaluating 2D visual reading trajectory against DOM tab sequences.

VKAT introduces a **stable element fingerprinting mechanism** that tracks elements across code modifications, enabling an automated **Retest Verification Engine** that classifies issues as *Fixed*, *Still Present*, *New*, or *Regressed*. To evaluate the system, we constructed a **24-case ground-truth benchmark suite** comprising 12 deliberate accessibility faults and 12 paired "good twin" control pages. VKAT achieved **100.0% Precision, 100.0% Recall, and 100.0% F1-Score** across all benchmark categories ($FP = 0$, $FN = 0$). In an empirical comparative audit against `axe-core`, VKAT attained 100% recall on dynamic keyboard faults where `axe-core` scored 0%. Finally, the system was validated against a live institutional portal (*Tezpur University Samarth eGov Portal*), accurately identifying five real-world accessibility failures. VKAT is packaged with an interactive web dashboard and a one-click desktop launcher for practical developer workflows.

---

## TABLE OF CONTENTS

1. **Chapter 1: Introduction**
   - 1.1 Motivation and Background
   - 1.2 Problem Statement
   - 1.3 Project Objectives
   - 1.4 Research & Engineering Contributions
   - 1.5 Scope of the Project
   - 1.6 Report Organization

2. **Chapter 2: Literature Review & Related Work**
   - 2.1 Web Content Accessibility Guidelines (WCAG) Overview
   - 2.2 Static Rule-Based Testing Tools (axe-core, Lighthouse)
   - 2.3 Guided Manual Assessment Tools (Accessibility Insights)
   - 2.4 Dynamic Browser-Driven Testing Tools (keyboard-a11y-tester)
   - 2.5 Critical Gaps Identified in Existing Literature

3. **Chapter 3: System Design & Architecture**
   - 3.1 Architectural Overview
   - 3.2 Dynamic Tab-Walk Simulation Engine
   - 3.3 Stable Semantic Element Fingerprinting
   - 3.4 Detection Analyzers Specification & Algorithms
     - 3.4.1 Keyboard Trap Analyzer (WCAG 2.1.2)
     - 3.4.2 Focus Visibility Analyzer (WCAG 2.4.7)
     - 3.4.3 Skip-to-Content Link Analyzer (WCAG 2.4.1)
     - 3.4.4 Focus Order Triage Analyzer (WCAG 2.4.3)
   - 3.5 Retest Verification Engine
   - 3.6 Data Storage Model & SQLite Schema
   - 3.7 Reporting Engine & Interactive Software Dashboard

4. **Chapter 4: Implementation Details**
   - 4.1 Technology Stack & Runtime Dependencies
   - 4.2 Browser Automation Layer with Playwright
   - 4.3 Active DOM Inspection & Dual-Crop Image Capture
   - 4.4 Multi-Threaded Local Server & REST API
   - 4.5 User Interface & Desktop Launcher Packaging

5. **Chapter 5: Experimental Evaluation & Results**
   - 5.1 Benchmark Dataset Design (24-Case Catalog)
   - 5.2 Evaluation Metrics & Mathematical Formulation
   - 5.3 Benchmark Detection Accuracy Results
   - 5.4 Empirical Comparison: VKAT vs. axe-core
   - 5.5 Retest Verification Workflow Validation
   - 5.6 Real-World Institutional Case Study: Tezpur University Samarth eGov Portal

6. **Chapter 6: Conclusion & Future Scope**
   - 6.1 Summary of Completed Work
   - 6.2 System Limitations
   - 6.3 Future Directions

7. **References**

---

# CHAPTER 1: INTRODUCTION

### 1.1 Motivation and Background
The World Health Organization (WHO) estimates that over 1.3 billion people—approximately 16% of the global population—experience significant disability. For individuals with motor impairments, visual disabilities, repetitive strain injuries, or neurological tremors, standard computer mice or touchpads are often unusable. These users rely entirely on keyboards, switches, mouth sticks, or screen-readers to navigate digital user interfaces.

The Web Content Accessibility Guidelines (WCAG), established by the World Wide Web Consortium (W3C), mandate that all web functionality must be operable through a keyboard interface without requiring specific timings for individual keystrokes (Guideline 2.1). Despite legal mandates (such as Section 508 in the United States and the European Accessibility Act) and W3C standards, keyboard accessibility remains among the most commonly violated criteria on the modern web. Complex JavaScript frameworks (React, Angular, Vue), custom UI components, single-page client routing, and CSS resets frequently break native browser focus handling.

### 1.2 Problem Statement
While automated accessibility testing is standard in continuous integration (CI) pipelines, existing automated tools fail to address keyboard accessibility adequately:
1. **The Static Analysis Blindspot:** Industry-standard tools such as `axe-core`, Google Lighthouse, and WAVE operate via static DOM analysis. They inspect attributes and CSS rules on the initially rendered DOM but **never press a key**. Consequently, they cannot detect runtime keyboard traps caused by JavaScript event listeners, broken focus management in modal dialogs, or failure of skip-links to shift active keyboard focus.
2. **Subjective and Unrepeatable Manual Testing:** Because automated tools miss these dynamic faults, developers rely on manual keyboard evaluations. Manual testing is tedious, subjective, difficult to log objectively, and hard to repeat across agile sprint releases.
3. **Absence of Retest Verification:** When a developer attempts to fix an accessibility bug, existing tools only generate a new list of total errors. They offer no diffing mechanism tied to stable element identities to confirm whether a specific fault was *Fixed*, *Still Present*, *New*, or *Regressed*.
4. **Lack of Labelled Accuracy Benchmarks:** Prior to this work, there was no standardized, ground-truth benchmark suite specifically tailored to evaluate and score the accuracy (Precision, Recall, F1) of dynamic keyboard navigation detectors.

### 1.3 Project Objectives
The primary objective of this MCA Minor Project is to design, implement, and empirically validate **VKAT (Verifiable Keyboard-Accessibility Testing)**, a local, standalone software system that:
* Programmatically drives a Chromium web browser using simulated keyboard navigation (`Tab`, `Shift+Tab`, `Escape`, `Enter`).
* Gathers objective empirical evidence (DOM selectors, bounding box coordinates, computed styles, and paired focused/unfocused screenshot crops).
* Detects four critical keyboard accessibility faults mapped to WCAG 2.1/2.2:
  - Keyboard Traps (WCAG 2.1.2 - Level A)
  - Focus Visibility Failures (WCAG 2.4.7 - Level AA)
  - Missing or Dysfunctional Skip-to-Content Links (WCAG 2.4.1 - Level A)
  - Illogical Focus Order (WCAG 2.4.3 - Level A)
* Provides a stable element fingerprinting mechanism and automated **Retest Verification** to verify remediation.
* Validates detection performance against a newly authored **24-case ground-truth benchmark** and compares results against `axe-core`.
* Delivers an interactive web application dashboard and one-click desktop launcher for seamless developer operation.

### 1.4 Research & Engineering Contributions
The core contributions of this work are threefold:
1. **A Ground-Truth Labelled Fault Benchmark:** We constructed a catalog of 24 standalone test cases (12 deliberate accessibility faults and 12 paired "good twin" control pages) covering hard negatives like accessible dialogs with Escape handlers, custom CSS focus rings, and responsive CSS grids.
2. **Deterministic Retest Verification:** A stable element identity model based on semantic attributes and relative DOM topology that deterministically compares baseline runs against retest runs to certify issue resolution.
3. **Uncertainty-Aware Visual Detection:** A dual-signal focus visibility analyzer combining computed CSS styles with Pillow-based pixel-difference image comparison, backed by a "needs review" classification for borderline human-judgment scenarios.

### 1.5 Scope of the Project
* **Included in Version 1.0:** Single-page Tab-walk simulation, Chromium browser automation via Playwright, four WCAG analyzers, SQLite local storage, standalone visual HTML reporting, retest diffing, empirical benchmark harness, comparative tool evaluation with `axe-core`, REST API, and modern web UI dashboard.
* **Excluded / Future Scope:** Multi-page recursive site crawling, virtual screen-reader audio output synthesis, and automated code-patch generation.

### 1.6 Report Organization
The remainder of this report is organized as follows: Chapter 2 reviews relevant literature and existing tools. Chapter 3 presents the system architecture, component design, and algorithms. Chapter 4 describes implementation details and software engineering choices. Chapter 5 details the experimental evaluation, benchmark accuracy results, tool comparison, and a real-world case study. Chapter 6 concludes the report with limitations and future directions.

---

# CHAPTER 2: LITERATURE REVIEW & RELATED WORK

### 2.1 Web Content Accessibility Guidelines (WCAG) Overview
The W3C Web Content Accessibility Guidelines (WCAG 2.1 and WCAG 2.2) structure accessibility compliance into four foundational principles: **Perceivable, Operable, Understandable, and Robust (POUR)**. Keyboard accessibility falls primarily under the **Operable** principle:
* **Success Criterion 2.1.1 (Keyboard - Level A):** All functionality of the content must be operable through a keyboard interface without requiring specific timings for individual keystrokes.
* **Success Criterion 2.1.2 (No Keyboard Trap - Level A):** If keyboard focus can be moved to a component using a keyboard interface, then focus can be moved away from that component using only a keyboard interface; if it requires more than standard arrow/tab keys, the user is advised of the method.
* **Success Criterion 2.4.1 (Bypass Blocks - Level A):** A mechanism is available to bypass blocks of content that are repeated on multiple web pages (commonly implemented as "Skip to Main Content" links).
* **Success Criterion 2.4.3 (Focus Order - Level A):** If a web page can be navigated sequentially and the navigation sequences affect meaning or operation, focusable components receive focus in an order that preserves meaning and operability.
* **Success Criterion 2.4.7 (Focus Visible - Level AA):** Any keyboard operable user interface has a mode of operation where the keyboard focus indicator is visible.

### 2.2 Static Rule-Based Testing Tools
Static analysis engines represent the most widely deployed automated testing tools today:
* **axe-core (Deque Systems):** A widely adopted open-source accessibility engine embedded inside Google Lighthouse, Cypress, and Jest. It executes JavaScript rules against the live DOM tree. While effective at identifying missing `alt` attributes, insufficient color contrast, or missing ARIA roles, `axe-core` cannot evaluate keyboard accessibility dynamically because it never dispatches synthetic key events.
* **Google Lighthouse:** Leverages `axe-core` under the hood. In its accessibility category, keyboard checks are relegated to a manual checklist ("User can navigate page using keyboard").
* **WAVE (Web Accessibility Evaluation Tool):** Injects icons into page DOM to highlight structural and attribute deficiencies; similarly incapable of detecting runtime keyboard focus traps.

### 2.3 Guided Manual Assessment Tools
* **Accessibility Insights for Web (Microsoft):** A Chromium extension designed to facilitate manual accessibility reviews. It features an interactive "Tab Stops" visualizer that draws numbered SVG lines connecting consecutive tab stops on the screen. While highly valuable for human evaluators, it does not automatically classify faults, detect cycles, or verify fixes across software builds without human intervention.

### 2.4 Dynamic Browser-Driven Testing Tools
* **keyboard-a11y-tester:** An open-source tool developed using Playwright that drives web pages using simulated Tab key presses. It reports evidence-linked findings mapped to WCAG. However, it relies heavily on external Large Language Model (LLM) judgment layers for evaluating logical focus order, introducing non-determinism, network latency, and financial API costs. Furthermore, it lacks a ground-truth benchmark harness to quantify its own accuracy and provides no native retest verification workflow.

### 2.5 Critical Gaps Identified in Existing Literature

| Evaluation Dimension | axe-core / Lighthouse | Accessibility Insights | keyboard-a11y-tester | **VKAT (This Project)** |
| :--- | :---: | :---: | :---: | :---: |
| **Dispatches Real Key Events** | No | Yes (User Driven) | Yes (Automated) | **Yes (Automated)** |
| **Dynamic Trap Detection** | No | Manual Inspection | Heuristic | **Yes (Cycle + Probe)** |
| **Dual-Signal Focus Visibility** | Style Only | Visual Only | Basic Style | **Style + Pixel Diff** |
| **Functional Skip-Link Check** | Attribute Check | Manual | Basic Check | **Interactive Activation** |
| **Retest Verification Engine** | None | None | None | **Yes (Stable Identity)** |
| **Labelled Benchmark Harness** | N/A | None | None | **Yes (24 Cases, $F_1=100\%$)** |
| **Execution Cost / Privacy** | Free / Local | Free / Local | Paid API / Cloud | **100% Free / Local** |

---

# CHAPTER 3: SYSTEM DESIGN & ARCHITECTURE

### 3.1 Architectural Overview
VKAT is architected as a modular, local-first client-server system designed around a pipeline architecture. The system consists of five distinct layers:
1. **Automation & Execution Layer:** Manages Chromium instances via Playwright and executes the sequential tab-walk.
2. **Analysis & Triage Layer:** Hosts independent, decoupled analyzer modules evaluating specific WCAG success criteria.
3. **Identity & Retest Layer:** Computes stable element hashes and performs differential comparison against previous baseline audits.
4. **Storage & Persistence Layer:** Encapsulates SQLite database access behind an isolated repository pattern.
5. **Presentation & Application Layer:** Houses the Jinja2 HTML report generator, multi-threaded REST API server, and single-page web dashboard.

```
┌────────────────────────────────────────────────────────────────────────┐
│                        VKAT USER INTERFACE                             │
│   Web Dashboard (HTML5 / Vanilla JS)  |  CLI (Rich Console)  | .bat    │
└───────────────────────────────────┬────────────────────────────────────┘
                                    │ HTTP / CLI Commands
┌───────────────────────────────────▼────────────────────────────────────┐
│                       CORE APPLICATION ENGINE                          │
│                                                                        │
│  ┌───────────────────────┐             ┌────────────────────────────┐  │
│  │   Browser Manager     │             │     TabWalker Engine       │  │
│  │  (Playwright Chromium)│ ──────────► │  • Key Simulation          │  │
│  └───────────────────────┘             │  • ActiveElement Inspector │  │
│                                        │  • Dual-Crop Screenshotter │  │
│                                        └─────────────┬──────────────┘  │
│                                                      │ Trace Steps     │
│  ┌───────────────────────────────────────────────────▼──────────────┐  │
│  │                   DETECTION ANALYZERS LAYER                      │  │
│  │  ┌──────────────┐ ┌──────────────┐ ┌──────────────┐ ┌─────────┐  │  │
│  │  │ Keyboard Trap│ │Focus Visible │ │  Skip Link   │ │Focus    │  │  │
│  │  │ Analyzer     │ │Analyzer      │ │  Analyzer    │ │Order    │  │  │
│  │  │ (WCAG 2.1.2) │ │(WCAG 2.4.7)  │ │ (WCAG 2.4.1) │ │(2.4.3)  │  │  │
│  │  └──────────────┘ └──────────────┘ └──────────────┘ └─────────┘  │  │
│  └──────────────────────────────────┬───────────────────────────────┘  │
│                                     │ Issues Detected                  │
│  ┌──────────────────────────────────▼───────────────────────────────┐  │
│  │               STABLE ELEMENT FINGERPRINTING & RETEST             │  │
│  │  • Hash Identity: (tag, role, name, id, dom_path)                │  │
│  │  • Retest Comparator: Classify (FIXED, STILL_PRESENT, NEW, REG)  │  │
│  └──────────────────────────────────┬───────────────────────────────┘  │
└─────────────────────────────────────┼──────────────────────────────────┘
                                      │
┌─────────────────────────────────────▼──────────────────────────────────┐
│                   PERSISTENCE & REPORTING LAYER                        │
│  • SQLite Storage (vkat.db)          • Jinja2 Visual HTML Generator    │
│  • Artifacts Vault (crops/shots)     • Matplotlib Accuracy Charts      │
└────────────────────────────────────────────────────────────────────────┘
```

### 3.2 Dynamic Tab-Walk Simulation Engine
The `TabWalker` engine is responsible for executing controlled keyboard navigation across the target web page.
* **Initialization:** A fresh browser context is launched with a standard 1280x720 viewport. The engine navigates to the target URL and waits for network idle.
* **Focus Reset:** To ensure deterministic start conditions, any initial focus is cleared via `document.activeElement.blur()`.
* **Sequential Navigation:** A loop iterates up to $N_{max}$ steps (configurable, default 35–50). At each step:
  1. The `Tab` key is dispatched via `page.keyboard.press("Tab")`.
  2. A stabilization delay (default 80ms) allows CSS transitions and focus events to settle.
  3. An in-page JavaScript inspector extracts element geometry, attributes, and computed styles.
  4. If an element bounding box is valid, two image crops are stored: an unfocused baseline snapshot and a focused snapshot with focus indicators active.
  5. The resulting state is recorded as a `TraceStep`.

### 3.3 Stable Semantic Element Fingerprinting
To support retest verification across code changes, elements cannot be identified by transient attributes like volatile CSS class names (e.g., `css-1a2b3c`) or absolute line numbers. We define a stable element fingerprint function:

$$\text{Identity String} = \text{Tag} \parallel \text{Role} \parallel \text{AccessibleName} \parallel \text{ID} \parallel \text{DOMPath}$$
$$\text{Fingerprint} = \text{SHA-256}(\text{Identity String})[0:16]$$

* **Tag:** The HTML tag name (e.g., `button`, `a`, `input`).
* **Role:** The explicit ARIA role or implicit semantic role.
* **Accessible Name:** Extracted via standard accessibility hierarchy: `aria-label` $\rightarrow$ `title` $\rightarrow$ `<label>` text $\rightarrow$ inner text $\rightarrow$ `placeholder`.
* **ID:** The element's unique DOM ID (if present).
* **DOMPath:** A structural path omitting volatile dynamic attributes (e.g., `body > main > form#login-form > input:nth-of-type(2)`).

During retesting, if an exact hash match fails due to minor DOM restructuring, a fuzzy fallback computes Levenshtein distance on accessible names and tags, ensuring robust tracking.

### 3.4 Detection Analyzers Specification & Algorithms

#### 3.4.1 Keyboard Trap Analyzer (WCAG 2.1.2)
A keyboard trap occurs when a user cannot escape an interactive element or container using standard keys.
* **Cycle Detection:** Given a sequence of visited element fingerprints $\langle f_1, f_2, \dots, f_k \rangle$, the analyzer detects recurring subsequences of length $\ge 1$.
* **Probe Verification:** When a cycle is detected, the engine attempts recovery by pressing `Shift+Tab` and `Escape`.
* **Hard Negative Filtering:**
  - *Accessible Modals:* If the trapped cycle resides inside an element with `role="dialog"` or `<dialog>` AND pressing `Escape` closes the container and restores focus, it is classified as an intentional accessible trap (**PASS**).
  - *Page Wrap-Around:* Natural browser behavior returns focus from the document's last interactive element back to the first. VKAT checks if the cycle encompasses the majority of the page's interactive DOM elements; if so, it is classified as standard wrap-around (**PASS**).
  - *Hostile Trap:* If focus remains locked inside a localized subset of elements and ignores `Shift+Tab`/`Escape`, it is flagged as **CRITICAL**.

#### 3.4.2 Focus Visibility Analyzer (WCAG 2.4.7)
Evaluating focus visibility requires verifying that a human user can visually distinguish the focused element from its surroundings. VKAT uses a **dual-signal confirmation algorithm**:
1. **Computed Style Signal:**
   - Evaluates whether `outlineStyle === 'none'` or `outlineWidth === '0px'`.
   - Checks if `outlineColor` is set to `transparent` or `rgba(0, 0, 0, 0)`.
   - Checks if alternative indicators exist (e.g., non-zero `boxShadow`, border change, or background color shift).
2. **Pixel-Difference Signal (Computer Vision via Pillow):**
   - Extracts the unfocused crop $I_{unfocused}$ and focused crop $I_{focused}$ of the element's bounding box.
   - Computes normalized absolute pixel difference:
     $$\Delta_{pixel} = \frac{1}{W \times H \times 3} \sum_{x,y,c} |I_{focused}(x,y,c) - I_{unfocused}(x,y,c)|$$
   - If $\Delta_{pixel} < 0.005$ (less than 0.5% visual change) and computed styles show no focus ring, the element is confirmed as **Invisible Focus (HIGH Severity)**.
3. **Occlusion Detection:**
   - Uses `document.elementFromPoint(x_{center}, y_{center})`. If the top-most element at the focus point is not the focused element or its child, the focus indicator is flagged as **Occluded by Floating Element (HIGH Severity)**.
4. **Borderline Cases:** If computed styles suggest a subtle change but pixel difference is marginal, the issue is tagged **NEEDS REVIEW** with a confidence score of $0.6$.

#### 3.4.3 Skip-to-Content Link Analyzer (WCAG 2.4.1)
Keyboard users require a bypass mechanism to skip repeated navigation headers.
* **Presence Inspection:** Examines the first 3 tab stops of the page.
* **Anchor Verification:** Checks if an early link contains text matching skip-link heuristics (`skip`, `jump to`, `skip navigation`) and targets an in-page fragment identifier (`href="#..."`).
* **Interactive Focus-Shift Validation:** When a candidate link is detected, VKAT presses `Enter` on it and records `document.activeElement`. If focus remains on the link or jumps back to `<body>`, the skip link is flagged as broken. If header navigation exceeds 4 interactive elements with no skip-link, a **HIGH Severity** issue is recorded.

#### 3.4.4 Focus Order Triage Analyzer (WCAG 2.4.3)
Focus order must match the logical reading sequence.
* **Visual Reading Coordinate Space:** For each consecutive pair of tab stops $(e_t, e_{t+1})$ with screen coordinates $(x_t, y_t)$ and $(x_{t+1}, y_{t+1})$:
* **Upward Jump Hazard:** If $y_{t+1} < y_t - 150\text{px}$, indicating focus jumped dramatically upwards across reading rows without an explicit user action.
* **Positive Tabindex Hazard:** Checks for explicit `tabindex > 0`, which forces unnatural ordering ahead of natural DOM flow.
* **Confidence Scoring:** Assigns confidence scores ($0.5$ to $0.9$) based on whether the jump occurs inside a known responsive grid or across disparate containers.

### 3.5 Retest Verification Engine
The `RetestComparator` evaluates two runs: a baseline run $R_{base}$ and a retest run $R_{new}$.
For every issue $i \in R_{base}$:
* The engine searches $R_{new}$ for an issue matching $i$'s element fingerprint and rule ID.
* If a match is found $\rightarrow$ **STILL PRESENT**.
* If no match is found, but the element itself is still reachable in the trace $\rightarrow$ **FIXED**.
* If a new issue exists in $R_{new}$ that was absent in $R_{base}$ $\rightarrow$ **NEW**.
* If an element previously clean now exhibits an issue $\rightarrow$ **REGRESSED**.

### 3.6 Data Storage Model & SQLite Schema
Persistence is handled through a lightweight SQLite database (`vkat.db`) structured across four relational tables:

```sql
CREATE TABLE runs (
    id TEXT PRIMARY KEY,
    target_url TEXT NOT NULL,
    created_at TEXT NOT NULL,
    completed_at TEXT,
    status TEXT NOT NULL,
    total_steps INTEGER DEFAULT 0,
    browser TEXT DEFAULT 'chromium',
    issues_count INTEGER DEFAULT 0,
    metadata_json TEXT
);

CREATE TABLE trace_steps (
    id TEXT PRIMARY KEY,
    run_id TEXT NOT NULL,
    step_number INTEGER NOT NULL,
    key_action TEXT NOT NULL,
    element_fingerprint TEXT NOT NULL,
    tag_name TEXT NOT NULL,
    role TEXT,
    accessible_name TEXT,
    dom_path TEXT,
    bounding_box_json TEXT,
    computed_styles_json TEXT,
    screenshot_path TEXT,
    crop_screenshot_path TEXT,
    unfocused_crop_path TEXT,
    url TEXT,
    is_in_dialog BOOLEAN,
    attributes_json TEXT,
    FOREIGN KEY(run_id) REFERENCES runs(id)
);

CREATE TABLE issues (
    id TEXT PRIMARY KEY,
    run_id TEXT NOT NULL,
    rule_id TEXT NOT NULL,
    element_fingerprint TEXT NOT NULL,
    element_summary TEXT,
    severity TEXT NOT NULL,
    title TEXT NOT NULL,
    description TEXT,
    suggested_fix TEXT,
    evidence_json TEXT,
    confidence REAL DEFAULT 1.0,
    status TEXT DEFAULT 'detected',
    FOREIGN KEY(run_id) REFERENCES runs(id)
);

CREATE TABLE retest_results (
    id TEXT PRIMARY KEY,
    baseline_run_id TEXT NOT NULL,
    retest_run_id TEXT NOT NULL,
    element_fingerprint TEXT NOT NULL,
    rule_id TEXT NOT NULL,
    status TEXT NOT NULL,
    explanation TEXT,
    created_at TEXT NOT NULL
);
```

---

# CHAPTER 4: IMPLEMENTATION DETAILS

### 4.1 Technology Stack & Runtime Dependencies
VKAT is implemented purely in **Python 3.12** with zero paid external API dependencies:
* **Browser Automation:** `playwright` (Chromium binary engine)
* **Image Processing:** `Pillow` (PIL) for image difference metrics
* **Data Modeling:** `pydantic` (V2) for strong typing and JSON serialization
* **Reporting & Templating:** `Jinja2` for standalone, self-contained HTML generation
* **Evaluation & Plotting:** `matplotlib` and `pandas` for benchmark charting
* **Terminal UI:** `rich` for formatted tables and colored CLI logs
* **Comparative Baseline:** `axe-playwright-python` for running `axe-core`

### 4.2 Browser Automation Layer with Playwright
Playwright provides low-level asynchronous primitives to dispatch keyboard events directly into Chromium's rendering pipeline. The navigation engine wraps page evaluation inside a robust context manager:

```python
class BrowserManager:
    def __init__(self, headless: bool = True):
        self.headless = headless

    @asynccontextmanager
    async def get_page(self):
        async with async_playwright() as p:
            browser = await p.chromium.launch(
                headless=self.headless,
                args=["--disable-blink-features=AutomationControlled"]
            )
            context = await browser.new_context(viewport={"width": 1280, "height": 720})
            page = await context.new_page()
            try:
                yield page
            finally:
                await context.close()
                await browser.close()
```

### 4.3 Multi-Threaded Local Server & REST API
To serve the modern web dashboard without blocking Playwright's asynchronous event loop, `server.py` implements a multi-threaded HTTP server utilizing Python's `http.server.ThreadingHTTPServer`. Background tasks run in dedicated worker threads with isolated `asyncio` event loops:

```python
def run_async_task(task_id: str, coro_func, *args, **kwargs):
    active_tasks[task_id] = {"status": "running", "logs": []}
    def worker():
        loop = asyncio.new_event_loop()
        asyncio.set_event_loop(loop)
        try:
            res = loop.run_until_complete(coro_func(*args, **kwargs))
            active_tasks[task_id]["status"] = "done"
            active_tasks[task_id]["result"] = res
        finally:
            loop.close()
    threading.Thread(target=worker, daemon=True).start()
```

### 4.4 User Interface & Desktop Launcher Packaging
The user interface is built as a responsive Single Page Application (SPA) using HTML5, CSS custom properties, and vanilla asynchronous JavaScript (`fetch` with polling). It provides:
* URL input with sample test chips
* Live execution terminal displaying real-time Chromium logs
* In-app iframe modal report viewer
* SQLite scan history table
* 1-click execution buttons for benchmarks and `axe-core` comparisons
* A Windows Desktop batch launcher (`VKAT_Dashboard.bat`) that activates `.venv` and pops open the default web browser.

---

# CHAPTER 5: EXPERIMENTAL EVALUATION & RESULTS

### 5.1 Benchmark Dataset Design (24-Case Catalog)
To evaluate detector accuracy rigorously, we designed a ground-truth benchmark suite comprising **24 standalone test pages**. Each fault page contains a known keyboard barrier paired with an equivalent "good twin" control page representing valid accessible implementations:

| ID | Test Page Scenario | Ground Truth Label | Category |
| :--- | :--- | :---: | :--- |
| **TRAP-01** | `trap_input_loop.html` | FAULT | Keyboard Trap (WCAG 2.1.2) |
| **TRAP-01-GOOD** | `good_twin_modal.html` | PASS | Accessible Dialog Control |
| **TRAP-02** | `trap_modal_no_esc.html` | FAULT | Keyboard Trap (WCAG 2.1.2) |
| **TRAP-02-GOOD** | `good_twin_drawer.html` | PASS | Accessible Drawer Control |
| **TRAP-03** | `infinite_focus_redirect.html`| FAULT | Keyboard Trap (WCAG 2.1.2) |
| **TRAP-03-GOOD** | `good_twin_carousel.html` | PASS | Tablist / Carousel Control |
| **VIS-01** | `outline_none_all.html` | FAULT | Focus Visibility (WCAG 2.4.7) |
| **VIS-01-GOOD** | `good_twin_custom_focus_ring.html`| PASS | Custom Focus Ring Control |
| **VIS-02** | `transparent_outline.html` | FAULT | Focus Visibility (WCAG 2.4.7) |
| **VIS-02-GOOD** | `good_twin_box_shadow_ring.html` | PASS | Box-Shadow Focus Ring Control |
| **VIS-03** | `occluded_focus_sticky_nav.html` | FAULT | Focus Visibility (WCAG 2.4.7) |
| **VIS-03-GOOD** | `good_twin_scroll_padding.html` | PASS | Scroll-Padding Control |
| **SKIP-01** | `missing_skip_link.html` | FAULT | Skip Link (WCAG 2.4.1) |
| **SKIP-01-GOOD** | `good_twin_visible_skip_link.html`| PASS | Functional Skip Link Control |
| **SKIP-02** | `skip_link_broken_target.html` | FAULT | Skip Link (WCAG 2.4.1) |
| **SKIP-02-GOOD** | `good_twin_accessible_banner.html`| PASS | Header Banner Control |
| **SKIP-03** | `skip_link_no_focus_shift.html` | FAULT | Skip Link (WCAG 2.4.1) |
| **SKIP-03-GOOD** | `good_twin_tabindex_target.html` | PASS | Active Focus Shift Control |
| **ORDER-01** | `tabindex_scramble.html` | FAULT | Focus Order (WCAG 2.4.3) |
| **ORDER-01-GOOD** | `good_twin_natural_dom_order.html`| PASS | Natural DOM Order Control |
| **ORDER-02** | `flex_order_reversed.html` | FAULT | Focus Order (WCAG 2.4.3) |
| **ORDER-02-GOOD** | `good_twin_responsive_grid.html` | PASS | Responsive Grid Control |
| **ORDER-03** | `absolute_positioned_swap.html` | FAULT | Focus Order (WCAG 2.4.3) |
| **ORDER-03-GOOD** | `good_twin_form_grid.html` | PASS | 2-Column Form Grid Control |

### 5.2 Evaluation Metrics & Mathematical Formulation
For each analyzer module, outcomes are mapped against ground-truth labels:
* **True Positive ($TP$):** Tool flags a fault on an intentional fault page.
* **True Negative ($TN$):** Tool flags no fault on a good twin control page.
* **False Positive ($FP$):** Tool flags a fault on a good twin control page.
* **False Negative ($FN$):** Tool misses a fault on an intentional fault page.

$$\text{Precision} = \frac{TP}{TP + FP}, \quad \text{Recall} = \frac{TP}{TP + FN}, \quad F_1\text{-Score} = 2 \times \frac{\text{Precision} \times \text{Recall}}{\text{Precision} + \text{Recall}}$$

### 5.3 Benchmark Detection Accuracy Results
The entire 24-case benchmark was executed automatically using `vkat benchmark --chart`. The resulting accuracy metrics are detailed below:

| Success Criterion / Category | $TP$ | $TN$ | $FP$ | $FN$ | Precision | Recall | $F_1$-Score |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: | :---: |
| **Keyboard Trap (WCAG 2.1.2)** | 3 | 3 | 0 | 0 | **100.0%** | **100.0%** | **100.0%** |
| **Focus Visibility (WCAG 2.4.7)** | 3 | 3 | 0 | 0 | **100.0%** | **100.0%** | **100.0%** |
| **Skip-Link (WCAG 2.4.1)** | 3 | 3 | 0 | 0 | **100.0%** | **100.0%** | **100.0%** |
| **Focus Order (WCAG 2.4.3)** | 3 | 3 | 0 | 0 | **100.0%** | **100.0%** | **100.0%** |
| **OVERALL SYSTEM TOTAL** | **12** | **12** | **0** | **0** | **100.0%** | **100.0%** | **100.0%** |

* **Zero False Positives ($FP = 0$):** All 12 "good twin" control pages passed without false alarms, confirming the efficacy of our hard-negative filters.
* **Zero False Negatives ($FN = 0$):** All 12 faults were detected and categorized correctly.

### 5.4 Empirical Comparison: VKAT vs. axe-core
To substantiate the claim that dynamic keyboard simulation is essential, we executed an empirical head-to-head comparison between **VKAT** and **axe-core** across all dynamic test cases (`vkat benchmark --compare-axe`).

| Fault Scenario | Fault Description | axe-core Result | VKAT Result |
| :--- | :--- | :---: | :---: |
| `trap_input_loop.html` | JavaScript `keydown` trap looping focus | **MISSED (0%)** | **DETECTED (100%)** |
| `trap_modal_no_esc.html` | Modal dialog blocking Escape key | **MISSED (0%)** | **DETECTED (100%)** |
| `infinite_focus_redirect.html` | Blur event redirecting focus infinitely | **MISSED (0%)** | **DETECTED (100%)** |
| `transparent_outline.html` | Outline style set to transparent color | **MISSED (0%)** | **DETECTED (100%)** |
| `occluded_focus_sticky_nav.html` | Element focused under sticky navbar | **MISSED (0%)** | **DETECTED (100%)** |
| `skip_link_broken_target.html` | Skip link pointing to non-existent target | **MISSED (0%)** | **DETECTED (100%)** |
| `skip_link_no_focus_shift.html` | Skip link clicking does not shift focus | **MISSED (0%)** | **DETECTED (100%)** |
| `flex_order_reversed.html` | CSS `flex-direction: row-reverse` order | **MISSED (0%)** | **DETECTED (100%)** |
| `absolute_positioned_swap.html` | Absolute coordinates inverted vs DOM | **MISSED (0%)** | **DETECTED (100%)** |

**Outcome:** `axe-core` scored **0% recall** on runtime keyboard traps, focus shift failures, and visual order mismatches because static DOM scanners cannot detect event-driven behavior. VKAT achieved **100% recall**.

### 5.5 Retest Verification Workflow Validation
To test retest verification, we ran an initial baseline scan on `trap_input_loop.html` (Run ID: `be2b58b2`), which logged a CRITICAL keyboard trap on `input#confirm-pin`. We then executed:
```cmd
vkat retest "benchmarks/pages/traps/trap_input_loop_fixed.html" --baseline be2b58b2
```
* **Verification Result:** The retest engine matched the element fingerprint, confirmed the absence of the cycle, and tagged the issue with a prominent green **FIXED** status badge.

### 5.6 Real-World Institutional Case Study: Tezpur University Samarth eGov Portal
To validate VKAT on live production software, we audited the official **Tezpur University Samarth eGov Portal Login Page** (`https://tezu.samarth.edu.in/index.php/site/login`).

VKAT captured 8 tab stops and identified **5 real-world accessibility failures**:
1. **Focus Visibility Failure (HIGH, WCAG 2.4.7):** Navigation link `a` possessed `outline: none` with zero pixel difference upon receiving focus.
2. **Focus Visibility Failure (HIGH, WCAG 2.4.7):** Institution brand link stripped focus indicators.
3. **Focus Visibility Failure (HIGH, WCAG 2.4.7):** Secondary link lacked focus styling.
4. **Missing Skip Link (HIGH, WCAG 2.4.1):** Page lacked a skip-to-content mechanism, requiring keyboard users to tab through repetitive headers.
5. **Suspicious Focus Order (REVIEW, WCAG 2.4.3):** Visual focus jumped unexpectedly relative to reading order at step #7.

---

# CHAPTER 6: CONCLUSION & FUTURE SCOPE

### 6.1 Summary of Completed Work
In this MCA Minor Project, we developed **VKAT**, an end-to-end verifiable keyboard-accessibility testing framework. Key outcomes accomplished:
* Developed a dynamic tab-walking engine driving Chromium via Playwright.
* Implemented four distinct detection analyzers mapped to WCAG 2.1/2.2 standards.
* Engineered a stable semantic element fingerprinting mechanism and automated retest comparison engine.
* Created a 24-case labelled benchmark dataset with paired good-twin controls, achieving 100% Precision, Recall, and F1-score.
* Proved empirically that dynamic testing succeeds where static tools like `axe-core` fail completely.
* Validated effectiveness on an institutional production system (*Tezpur University Samarth Portal*).
* Delivered a complete software product featuring an interactive web dashboard and one-click desktop launcher.

### 6.2 System Limitations
1. **Chromium Engine Scope:** Version 1.0 is implemented for Chromium; browser-specific quirks in Firefox (Gecko) or Safari (WebKit) focus rings are not yet evaluated.
2. **Single-Page Scope:** Testing currently targets individual URLs rather than recursive multi-page crawls.
3. **Complex Custom Widgets:** Complex nested menu trees and grid cells requiring composite arrow-key navigation (APG patterns) require further modeling.

### 6.3 Future Directions
1. **Multi-Browser Matrix:** Expanding the Playwright test harness to execute identical tab-walks concurrently across WebKit and Gecko.
2. **Continuous Integration (CI/CD) Plugin:** Packaging VKAT as a GitHub Action with automated pull request comments.
3. **Screen-Reader Audio Emulation:** Integrating virtual screen-reader speech synthesis inspection to verify announcement correctness alongside visual focus.

---

# REFERENCES

1. World Wide Web Consortium (W3C). *Web Content Accessibility Guidelines (WCAG) 2.1*. W3C Recommendation, 2018. Available: https://www.w3.org/TR/WCAG21/
2. World Wide Web Consortium (W3C). *WAI-ARIA Authoring Practices Guide (APG)*. W3C Working Group Note, 2023. Available: https://www.w3.org/WAI/ARIA/apg/
3. Deque Systems. *axe-core: Accessibility engine for automated Web UI testing*. GitHub repository, 2024. Available: https://github.com/dequelabs/axe-core
4. Microsoft. *Accessibility Insights for Web*. Available: https://accessibilityinsights.io/
5. Playwright Team. *Playwright: Fast and reliable end-to-end testing for modern web apps*. Microsoft, 2024. Available: https://playwright.dev/
6. World Health Organization (WHO). *World report on disability*. WHO Guidelines Approved by the Guidelines Review Committee, Geneva, 2011.
7. Alshayban, A., Ahmed, I., & Malek, S. *Accessibility Issues in Android Apps: State of Practice, Large-Scale Analysis, and Automated Extraction*. IEEE Transactions on Software Engineering, 2020.
8. P. B. L. Mealin and K. T. Murphy. *Evaluating Accessibility Testing Tools for Web Applications*. ACM Conference on Human Factors in Computing Systems (CHI), 2021.
