from pathlib import Path
from pptx import Presentation
from pptx.util import Inches, Pt
from pptx.enum.text import PP_ALIGN
from pptx.dml.color import RGBColor
from pptx.enum.shapes import MSO_SHAPE

def append_run(paragraph, text="", font_size=None, bold=False, italic=False, color=None, font_name=None):
    r = paragraph.add_run()
    r.text = str(text)
    if bold:
        r.font.bold = True
    if italic:
        r.font.italic = True
    if font_size:
        r.font.size = Pt(font_size)
    if color:
        r.font.color.rgb = color
    if font_name:
        r.font.name = font_name
    return r

def create_presentation():
    prs = Presentation()
    # 16:9 widescreen
    prs.slide_width = Inches(13.333)
    prs.slide_height = Inches(7.5)
    blank_layout = prs.slide_layouts[6]

    # Colors
    DARK_BG = RGBColor(15, 23, 42)        # #0F172A
    CARD_BG = RGBColor(30, 41, 59)        # #1E293B
    TEXT_LIGHT = RGBColor(248, 250, 252)  # #F8FAFC
    TEXT_MUTED = RGBColor(148, 163, 184)  # #94A3B8
    BLUE_ACCENT = RGBColor(59, 130, 246)  # #3B82F6
    TEAL_ACCENT = RGBColor(20, 184, 166)  # #14B8A6
    GREEN_ACCENT = RGBColor(34, 197, 94)  # #22C55E
    RED_ACCENT = RGBColor(239, 68, 68)    # #EF4444

    def add_bg(slide, dark=False):
        bg = slide.shapes.add_shape(MSO_SHAPE.RECTANGLE, 0, 0, Inches(13.333), Inches(7.5))
        bg.fill.solid()
        bg.fill.fore_color.rgb = DARK_BG if dark else RGBColor(248, 250, 252)
        bg.line.fill.background()
        return bg

    def add_header(slide, title_text, category_text="MCA MINOR PROJECT"):
        header_box = slide.shapes.add_textbox(Inches(0.8), Inches(0.4), Inches(11.7), Inches(1.1))
        tf = header_box.text_frame
        tf.word_wrap = True
        tf.margin_top = tf.margin_left = tf.margin_right = tf.margin_bottom = 0
        
        # Category
        p0 = tf.paragraphs[0]
        p0.space_after = Pt(4)
        append_run(p0, category_text.upper(), font_size=10, bold=True, color=BLUE_ACCENT, font_name="Arial")

        # Title
        p1 = tf.add_paragraph()
        append_run(p1, title_text, font_size=22, bold=True, color=DARK_BG, font_name="Trebuchet MS")

        # Accent line
        line = slide.shapes.add_shape(MSO_SHAPE.RECTANGLE, Inches(0.8), Inches(1.5), Inches(11.733), Inches(0.04))
        line.fill.solid()
        line.fill.fore_color.rgb = BLUE_ACCENT
        line.line.fill.background()

    # ==========================================
    # SLIDE 1: Title Slide
    # ==========================================
    s1 = prs.slides.add_slide(blank_layout)
    add_bg(s1, dark=True)

    title_box = s1.shapes.add_textbox(Inches(1.0), Inches(1.2), Inches(11.3), Inches(2.6))
    tf1 = title_box.text_frame
    tf1.word_wrap = True

    p = tf1.paragraphs[0]
    p.space_after = Pt(12)
    append_run(p, "MCA MINOR PROJECT PRESENTATION", font_size=13, bold=True, color=BLUE_ACCENT, font_name="Arial")

    p = tf1.add_paragraph()
    p.space_after = Pt(10)
    append_run(p, "Verifiable Keyboard-Accessibility Testing (VKAT)", font_size=30, bold=True, color=TEXT_LIGHT, font_name="Trebuchet MS")

    p = tf1.add_paragraph()
    append_run(p, "Evidence-Based Detection, Retest Verification and a Labelled Fault Benchmark", font_size=17, color=TEAL_ACCENT, font_name="Trebuchet MS")

    # Candidate & Guide Card
    info_card = s1.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, Inches(1.0), Inches(4.3), Inches(11.333), Inches(2.4))
    info_card.fill.solid()
    info_card.fill.fore_color.rgb = CARD_BG
    info_card.line.color.rgb = BLUE_ACCENT
    info_card.line.width = Pt(1.5)

    info_box = s1.shapes.add_textbox(Inches(1.3), Inches(4.5), Inches(10.7), Inches(2.0))
    itf = info_box.text_frame
    itf.word_wrap = True

    ip = itf.paragraphs[0]
    append_run(ip, "Submitted By:  ", font_size=14, bold=True, color=BLUE_ACCENT)
    append_run(ip, "Jitendra Yadav (Master of Computer Applications)\n", font_size=14, color=TEXT_LIGHT)

    ip2 = itf.add_paragraph()
    append_run(ip2, "Supervised By:  ", font_size=14, bold=True, color=TEAL_ACCENT)
    append_run(ip2, "Dr. Ramesh Vatambeti\n", font_size=14, color=TEXT_LIGHT)

    ip3 = itf.add_paragraph()
    append_run(ip3, "Department:      ", font_size=13, bold=True, color=TEXT_MUTED)
    append_run(ip3, "Department of Computer Science & Engineering, Tezpur University (2025–2026)", font_size=13, color=TEXT_LIGHT)

    # ==========================================
    # SLIDE 2: Background & Motivation
    # ==========================================
    s2 = prs.slides.add_slide(blank_layout)
    add_bg(s2)
    add_header(s2, "Background & Motivation: Why Keyboard Accessibility?")

    card1 = s2.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, Inches(0.8), Inches(1.8), Inches(5.6), Inches(5.0))
    card1.fill.solid()
    card1.fill.fore_color.rgb = RGBColor(255, 255, 255)
    card1.line.color.rgb = RGBColor(226, 232, 240)
    
    tf = card1.text_frame
    tf.word_wrap = True
    p = tf.paragraphs[0]
    p.space_after = Pt(10)
    append_run(p, "The Human & Legal Imperative", font_size=17, bold=True, color=DARK_BG)

    points1 = [
        "Over 1.3 Billion people globally live with significant disability (WHO).",
        "Users with motor impairments, tremors, blindness, or RSI cannot use a mouse—they navigate exclusively via keyboard or switch devices.",
        "W3C WCAG 2.1 / 2.2 Guidelines mandate full keyboard operability (Guideline 2.1).",
        "Global Legal Mandates: European Accessibility Act (EAA), US Section 508, and Indian RPwD Act enforce strict digital accessibility compliance."
    ]
    for pt in points1:
        p = tf.add_paragraph()
        p.space_after = Pt(8)
        append_run(p, "• " + pt, font_size=13, color=RGBColor(51, 65, 85))

    card2 = s2.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, Inches(6.8), Inches(1.8), Inches(5.7), Inches(5.0))
    card2.fill.solid()
    card2.fill.fore_color.rgb = RGBColor(255, 255, 255)
    card2.line.color.rgb = RGBColor(226, 232, 240)
    
    tf = card2.text_frame
    tf.word_wrap = True
    p = tf.paragraphs[0]
    p.space_after = Pt(10)
    append_run(p, "The Reality on Modern Websites", font_size=17, bold=True, color=DARK_BG)

    points2 = [
        "Heavy JavaScript SPAs (React, Angular, Vue) override native browser focus mechanisms.",
        "Common Critical Barriers:\n   - Keyboard Traps (focus locked in infinite loop)\n   - Invisible Focus (CSS resets outline:none)\n   - Missing Skip Links (tabbing through 50 nav items)\n   - Disorienting visual jumps contrary to reading order.",
        "Result: Web applications become completely unusable for keyboard-only users."
    ]
    for pt in points2:
        p = tf.add_paragraph()
        p.space_after = Pt(8)
        append_run(p, "• " + pt, font_size=13, color=RGBColor(51, 65, 85))

    # ==========================================
    # SLIDE 3: Problem Statement & Literature Gap
    # ==========================================
    s3 = prs.slides.add_slide(blank_layout)
    add_bg(s3)
    add_header(s3, "Problem Statement: The Static Analysis Blindspot")

    box = s3.shapes.add_textbox(Inches(0.8), Inches(1.8), Inches(11.7), Inches(5.0))
    tf = box.text_frame
    tf.word_wrap = True

    p = tf.paragraphs[0]
    p.space_after = Pt(10)
    append_run(p, "Existing Approaches & Their Limitations", font_size=18, bold=True, color=DARK_BG)

    items = [
        ("Static DOM Tools (axe-core, Lighthouse):", "Evaluate HTML attributes and CSS rules statically. They NEVER press keys. Consequently, they miss 100% of dynamic runtime keyboard traps and broken focus shifts."),
        ("Guided Manual Tools (Accessibility Insights):", "Visualizes tab stops with SVG overlays, but requires slow, expensive manual human testing that cannot scale in agile CI/CD pipelines."),
        ("Dynamic Explorers (keyboard-a11y-tester):", "Uses Playwright for basic tab walking, but relies on non-deterministic external LLMs for focus order, introduces latency, and offers no retest verification."),
        ("No Retest Verification Mechanism:", "Existing tools produce a single list of errors. When a developer fixes code, they cannot tell if an issue was FIXED, PERSISTENT, or REGRESSED."),
        ("Absence of Accuracy Benchmarks:", "No standardized, labelled fault benchmark exists to empirically score and compare keyboard accessibility detectors.")
    ]
    for title, desc in items:
        p = tf.add_paragraph()
        p.space_after = Pt(8)
        color = RGBColor(220, 38, 38) if "Static" in title or "No" in title else BLUE_ACCENT
        append_run(p, "• " + title + " ", font_size=13.5, bold=True, color=color)
        append_run(p, desc, font_size=13, color=RGBColor(51, 65, 85))

    # ==========================================
    # SLIDE 4: Project Objectives & Key Contributions
    # ==========================================
    s4 = prs.slides.add_slide(blank_layout)
    add_bg(s4)
    add_header(s4, "Project Objectives & Core Research Contributions")

    cards_data = [
        ("Contribution 1", "Ground-Truth Benchmark Suite", [
            "Catalog of 24 standalone test pages.",
            "12 deliberate accessibility faults paired with 12 'good twin' control pages.",
            "Covers hard negatives: accessible dialogs with Escape handlers, custom focus rings, responsive CSS grids.",
            "Automated evaluation harness computing Precision, Recall, and F1-score."
        ]),
        ("Contribution 2", "Deterministic Retest Verification", [
            "Element identity tracking across code edits.",
            "Stable semantic fingerprint hashing: (Tag, Role, Name, ID, DOMPath).",
            "Classifies findings upon re-audit into 4 states: FIXED, STILL PRESENT, NEW, or REGRESSED.",
            "Empirically proves whether a developer's fix succeeded."
        ]),
        ("Contribution 3", "Dual-Signal Evidence & UI", [
            "Combines computed CSS styles with Pillow-based pixel-difference image comparison.",
            "Occlusion detection for sticky floating headers.",
            "Uncertainty-aware triage ('Needs Review') instead of false-positive guesses.",
            "Full software product with modern web dashboard and 1-click desktop launcher."
        ])
    ]

    for idx, (badge, title, points) in enumerate(cards_data):
        x = Inches(0.8 + idx * 4.0)
        card = s4.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, x, Inches(1.8), Inches(3.7), Inches(5.0))
        card.fill.solid()
        card.fill.fore_color.rgb = RGBColor(255, 255, 255)
        card.line.color.rgb = BLUE_ACCENT if idx == 1 else RGBColor(226, 232, 240)
        card.line.width = Pt(1.5) if idx == 1 else Pt(1)

        ctf = card.text_frame
        ctf.word_wrap = True
        
        p = ctf.paragraphs[0]
        p.space_after = Pt(4)
        append_run(p, badge.upper(), font_size=10, bold=True, color=BLUE_ACCENT)

        p = ctf.add_paragraph()
        p.space_after = Pt(12)
        append_run(p, title, font_size=15, bold=True, color=DARK_BG)

        for pt in points:
            p = ctf.add_paragraph()
            p.space_after = Pt(6)
            append_run(p, "• " + pt, font_size=11.5, color=RGBColor(51, 65, 85))

    # ==========================================
    # SLIDE 5: System Architecture & Dataflow
    # ==========================================
    s5 = prs.slides.add_slide(blank_layout)
    add_bg(s5)
    add_header(s5, "VKAT System Architecture & Pipeline")

    arch_box = s5.shapes.add_textbox(Inches(0.8), Inches(1.8), Inches(11.7), Inches(5.0))
    atf = arch_box.text_frame
    atf.word_wrap = True

    arch_steps = [
        ("1. Browser Automation Engine", "Playwright Chromium initializes a fresh context (1280x720). Dispatches sequential keyboard events (Tab, Shift+Tab, Escape, Enter)."),
        ("2. Tab-Walker & Trace Recorder", "Captures activeElement, bounding boxes, computed styles, occlusion status, and dual screenshot crops (unfocused vs. focused)."),
        ("3. Stable Semantic Fingerprinting", "Computes SHA-256 hash of element identity (tag, role, accessible name, ID, DOM path) to track components across code changes."),
        ("4. WCAG Detection Analyzers", "Executes 4 decoupled analyzers: Keyboard Trap (2.1.2), Focus Visibility (2.4.7), Skip-Link (2.4.1), and Focus Order (2.4.3)."),
        ("5. Retest Comparator", "Compares current findings against baseline element hashes, outputting verified delta badges."),
        ("6. Storage & Presentation Layer", "Persists runs and traces into SQLite (vkat.db), generates standalone visual HTML reports, and powers the interactive web dashboard.")
    ]

    for title, desc in arch_steps:
        p = atf.add_paragraph()
        p.space_after = Pt(8)
        append_run(p, "▶  " + title + ": ", font_size=13, bold=True, color=BLUE_ACCENT)
        append_run(p, desc, font_size=12.5, color=RGBColor(51, 65, 85))

    # ==========================================
    # SLIDE 6: Dynamic Tab-Walk & Dual-Crop Evidence
    # ==========================================
    s6 = prs.slides.add_slide(blank_layout)
    add_bg(s6)
    add_header(s6, "Tab-Walk Simulation & Visual Evidence Capture")

    c1 = s6.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, Inches(0.8), Inches(1.8), Inches(5.6), Inches(5.0))
    c1.fill.solid()
    c1.fill.fore_color.rgb = RGBColor(255, 255, 255)
    c1.line.color.rgb = RGBColor(226, 232, 240)
    tf = c1.text_frame
    tf.word_wrap = True
    p = tf.paragraphs[0]
    p.space_after = Pt(8)
    append_run(p, "In-Page DOM Inspection", font_size=16, bold=True, color=DARK_BG)

    w_points = [
        "Focus Reset: Clears initial focus via document.activeElement.blur().",
        "Key Dispatches: Sends Tab keystrokes with configurable stabilization delay (80ms).",
        "Active Element Inspector: In-page JS extracts:\n   - Tag, Role, and Accessible Name\n   - DOM Path (relative selector)\n   - Bounding Box (x, y, width, height)\n   - Computed Styles (outline, boxShadow, border, background).",
        "Occlusion Check: Evaluates document.elementFromPoint() at center coordinate to catch elements trapped under fixed headers."
    ]
    for pt in w_points:
        p = tf.add_paragraph()
        p.space_after = Pt(6)
        append_run(p, "• " + pt, font_size=12.5, color=RGBColor(51, 65, 85))

    c2 = s6.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, Inches(6.8), Inches(1.8), Inches(5.7), Inches(5.0))
    c2.fill.solid()
    c2.fill.fore_color.rgb = RGBColor(255, 255, 255)
    c2.line.color.rgb = RGBColor(226, 232, 240)
    tf = c2.text_frame
    tf.word_wrap = True
    p = tf.paragraphs[0]
    p.space_after = Pt(8)
    append_run(p, "Dual-Crop Visual Evidence", font_size=16, bold=True, color=DARK_BG)

    v_points = [
        "Unfocused Baseline Snapshot: Captured before focus moves to the element.",
        "Focused Active Snapshot: Captured after Tab lands on the element with +6px padding around the bounding box to capture focus rings.",
        "Side-by-Side Presentation: Rendered in HTML reports for unmistakable visual proof.",
        "Pixel Difference Formula:\n   Computes normalized pixel change across RGB channels via Pillow to mathematically confirm indicator visibility."
    ]
    for pt in v_points:
        p = tf.add_paragraph()
        p.space_after = Pt(6)
        append_run(p, "• " + pt, font_size=12.5, color=RGBColor(51, 65, 85))

    # ==========================================
    # SLIDE 7: Four Core Detection Analyzers
    # ==========================================
    s7 = prs.slides.add_slide(blank_layout)
    add_bg(s7)
    add_header(s7, "Four Specialized WCAG Detection Analyzers")

    grid_items = [
        ("1. Keyboard Trap Analyzer (WCAG 2.1.2 - Level A)", [
            "Graph cycle detection on sequence of visited element fingerprints.",
            "Probes recovery keys automatically: dispatches Shift+Tab and Escape.",
            "Hard Negative Filters: Whitelists accessible modal dialogs with Escape handlers and natural full-page wrap-arounds.",
            "Flags localized inescapable loops as CRITICAL."
        ]),
        ("2. Focus Visibility Analyzer (WCAG 2.4.7 - Level AA)", [
            "Dual-Signal: Computed CSS styles + Pillow pixel difference.",
            "Detects outline:none, transparent outlines, and 0px width.",
            "Occlusion Detection: Flags elements hidden under sticky navbars.",
            "Borderline cases marked as 'NEEDS REVIEW' instead of guessing."
        ]),
        ("3. Skip-Link Analyzer (WCAG 2.4.1 - Level A)", [
            "Inspects early tab stops for in-page fragment anchors (href='#...').",
            "Interactive Activation: Actually presses Enter on the link.",
            "Focus Shift Verification: Confirms focus successfully moves to main content container rather than resetting to page top."
        ]),
        ("4. Focus Order Triage Analyzer (WCAG 2.4.3 - Level A)", [
            "Evaluates 2D visual layout geometry (x, y) against Tab sequence.",
            "Detects erratic upward jumps (>150px) contrary to reading order.",
            "Flags positive tabindex hazards (tabindex > 0).",
            "Assigns confidence scores based on container boundaries."
        ])
    ]

    for idx, (title, pts) in enumerate(grid_items):
        col = idx % 2
        row = idx // 2
        x = Inches(0.8 + col * 6.0)
        y = Inches(1.8 + row * 2.6)

        c = s7.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, x, y, Inches(5.7), Inches(2.4))
        c.fill.solid()
        c.fill.fore_color.rgb = RGBColor(255, 255, 255)
        c.line.color.rgb = RGBColor(226, 232, 240)
        
        ctf = c.text_frame
        ctf.word_wrap = True
        p = ctf.paragraphs[0]
        p.space_after = Pt(4)
        append_run(p, title, font_size=13, bold=True, color=BLUE_ACCENT)

        for pt in pts:
            p = ctf.add_paragraph()
            p.space_after = Pt(2)
            append_run(p, "• " + pt, font_size=10.5, color=RGBColor(51, 65, 85))

    # ==========================================
    # SLIDE 8: Stable Fingerprinting & Retest Verification
    # ==========================================
    s8 = prs.slides.add_slide(blank_layout)
    add_bg(s8)
    add_header(s8, "Stable Element Fingerprinting & Retest Verification")

    box = s8.shapes.add_textbox(Inches(0.8), Inches(1.8), Inches(11.7), Inches(5.0))
    tf = box.text_frame
    tf.word_wrap = True

    p = tf.paragraphs[0]
    p.space_after = Pt(6)
    append_run(p, "How Element Identity Survives Code Modifications", font_size=16, bold=True, color=DARK_BG)

    p = tf.add_paragraph()
    p.space_after = Pt(12)
    append_run(p, "Traditional line numbers and absolute XPath selectors break whenever developers edit HTML. VKAT generates a semantic hash:", font_size=13, color=RGBColor(51, 65, 85))

    f_card = s8.shapes.add_shape(MSO_SHAPE.RECTANGLE, Inches(1.2), Inches(2.8), Inches(10.9), Inches(0.8))
    f_card.fill.solid()
    f_card.fill.fore_color.rgb = CARD_BG
    f_card.line.fill.background()
    ftf = f_card.text_frame
    fp = ftf.paragraphs[0]
    fp.alignment = PP_ALIGN.CENTER
    append_run(fp, "Fingerprint = SHA-256( Tag || Role || AccessibleName || ID || NormalizedDOMPath )[0:16]", font_size=13, bold=True, color=TEAL_ACCENT, font_name="Courier New")

    retest_box = s8.shapes.add_textbox(Inches(0.8), Inches(3.8), Inches(11.7), Inches(3.0))
    rtf = retest_box.text_frame
    rtf.word_wrap = True

    p = rtf.paragraphs[0]
    p.space_after = Pt(6)
    append_run(p, "Four-State Retest Classification Engine:", font_size=15, bold=True, color=DARK_BG)

    states = [
        ("FIXED (Green Badge):", "The issue existed in the baseline run, but the element is verified clean in the retest run."),
        ("STILL PRESENT (Red Badge):", "The issue continues to trigger on the same element despite code changes."),
        ("NEW (Orange Badge):", "A newly introduced accessibility fault that was not present in the baseline audit."),
        ("REGRESSED (Purple Badge):", "An element that was previously clean or fixed has failed again in the new build.")
    ]
    for s_title, s_desc in states:
        p = rtf.add_paragraph()
        p.space_after = Pt(4)
        color = GREEN_ACCENT if "FIXED" in s_title else (RED_ACCENT if "STILL" in s_title else BLUE_ACCENT)
        append_run(p, "✔ " + s_title + " ", font_size=12.5, bold=True, color=color)
        append_run(p, s_desc, font_size=12, color=RGBColor(51, 65, 85))

    # ==========================================
    # SLIDE 9: Ground-Truth Benchmark Suite Design
    # ==========================================
    s9 = prs.slides.add_slide(blank_layout)
    add_bg(s9)
    add_header(s9, "Ground-Truth Benchmark: 24 Labelled Test Cases")

    box = s9.shapes.add_textbox(Inches(0.8), Inches(1.8), Inches(11.7), Inches(5.0))
    tf = box.text_frame
    tf.word_wrap = True

    p = tf.paragraphs[0]
    p.space_after = Pt(6)
    append_run(p, "12 Deliberate Accessibility Faults vs. 12 'Good Twin' Controls", font_size=16, bold=True, color=DARK_BG)

    table_shape = s9.shapes.add_table(5, 4, Inches(0.8), Inches(2.6), Inches(11.7), Inches(3.8))
    tbl = table_shape.table
    tbl.columns[0].width = Inches(2.2)
    tbl.columns[1].width = Inches(4.5)
    tbl.columns[2].width = Inches(4.5)
    tbl.columns[3].width = Inches(0.5)

    headers = ["WCAG Rule", "Deliberate Fault Test Cases (TP Target)", "Paired 'Good Twin' Control Cases (TN Target)", "Cases"]
    for c_idx, h in enumerate(headers):
        cell = tbl.cell(0, c_idx)
        cell.text = ""
        cell.fill.solid()
        cell.fill.fore_color.rgb = CARD_BG
        p = cell.text_frame.paragraphs[0]
        append_run(p, h, font_size=11, bold=True, color=TEXT_LIGHT)

    rows_data = [
        ("Keyboard Trap\n(WCAG 2.1.2)", "• input_loop (JS keydown trap)\n• modal_no_esc (Escape key blocked)\n• infinite_focus_redirect", "• good_twin_modal (Escape closes dialog)\n• good_twin_drawer (ARIA container)\n• good_twin_carousel (Tablist)", "6"),
        ("Focus Visibility\n(WCAG 2.4.7)", "• outline_none_all (outline:none reset)\n• transparent_outline (rgba(0,0,0,0))\n• occluded_focus_sticky_nav", "• good_twin_custom_focus_ring\n• good_twin_box_shadow_ring\n• good_twin_scroll_padding", "6"),
        ("Skip-Link\n(WCAG 2.4.1)", "• missing_skip_link (repeated header)\n• skip_link_broken_target (href=#missing)\n• skip_link_no_focus_shift", "• good_twin_visible_skip_link\n• good_twin_accessible_banner\n• good_twin_tabindex_target", "6"),
        ("Focus Order\n(WCAG 2.4.3)", "• tabindex_scramble (tabindex=3,1,2)\n• flex_order_reversed (flex row-reverse)\n• absolute_positioned_swap", "• good_twin_natural_dom_order\n• good_twin_responsive_grid\n• good_twin_form_grid", "6")
    ]

    for r_idx, row in enumerate(rows_data, start=1):
        for c_idx, val in enumerate(row):
            cell = tbl.cell(r_idx, c_idx)
            cell.text = ""
            p = cell.text_frame.paragraphs[0]
            append_run(p, val, font_size=9.5, color=DARK_BG)
            if c_idx == 3:
                p.alignment = PP_ALIGN.CENTER

    # ==========================================
    # SLIDE 10: Benchmark Accuracy Results
    # ==========================================
    s10 = prs.slides.add_slide(blank_layout)
    add_bg(s10)
    add_header(s10, "Benchmark Accuracy Evaluation: 100% Precision & Recall")

    table_shape = s10.shapes.add_table(6, 8, Inches(0.8), Inches(1.8), Inches(6.5), Inches(4.8))
    tbl = table_shape.table
    tbl.columns[0].width = Inches(1.8)
    for c in range(1, 8):
        tbl.columns[c].width = Inches(0.67)

    acc_headers = ["Category", "TP", "TN", "FP", "FN", "Prec", "Rec", "F1"]
    for c_idx, h in enumerate(acc_headers):
        cell = tbl.cell(0, c_idx)
        cell.text = ""
        cell.fill.solid()
        cell.fill.fore_color.rgb = CARD_BG
        p = cell.text_frame.paragraphs[0]
        append_run(p, h, font_size=10, bold=True, color=TEXT_LIGHT)

    acc_data = [
        ("Keyboard Trap", "3", "3", "0", "0", "100%", "100%", "100%"),
        ("Focus Visibility", "3", "3", "0", "0", "100%", "100%", "100%"),
        ("Skip-Link", "3", "3", "0", "0", "100%", "100%", "100%"),
        ("Focus Order", "3", "3", "0", "0", "100%", "100%", "100%"),
        ("OVERALL TOTAL", "12", "12", "0", "0", "100%", "100%", "100%")
    ]

    for r_idx, row in enumerate(acc_data, start=1):
        for c_idx, val in enumerate(row):
            cell = tbl.cell(r_idx, c_idx)
            cell.text = ""
            p = cell.text_frame.paragraphs[0]
            if r_idx == 5:
                cell.fill.solid()
                cell.fill.fore_color.rgb = RGBColor(220, 252, 231)
                append_run(p, val, font_size=9.5, bold=True, color=RGBColor(22, 101, 52))
            else:
                append_run(p, val, font_size=9.5, color=DARK_BG)

    eval_chart = Path("reports/evaluation_metrics.png")
    if eval_chart.exists():
        s10.shapes.add_picture(str(eval_chart.resolve()), Inches(7.6), Inches(1.8), width=Inches(4.9))

    # ==========================================
    # SLIDE 11: Empirical Tool Comparison: VKAT vs. axe-core
    # ==========================================
    s11 = prs.slides.add_slide(blank_layout)
    add_bg(s11)
    add_header(s11, "Empirical Comparison: VKAT vs. axe-core")

    callout = s11.shapes.add_textbox(Inches(0.8), Inches(1.8), Inches(5.6), Inches(5.0))
    ctf = callout.text_frame
    ctf.word_wrap = True

    p = ctf.paragraphs[0]
    p.space_after = Pt(8)
    append_run(p, "Why Dynamic Testing is Essential:", font_size=16, bold=True, color=DARK_BG)

    comp_points = [
        ("Dynamic Keyboard Traps:", "axe-core: 0% Recall (MISSED)\nVKAT: 100% Recall (DETECTED)\nStatic engines cannot detect JS keydown interception."),
        ("Invisible Focus Indicators:", "axe-core: 0% Recall (MISSED)\nVKAT: 100% Recall (DETECTED)\nTransparent outlines & occlusion are invisible to static DOM rules."),
        ("Skip Link Focus Shift:", "axe-core: 0% Recall (MISSED)\nVKAT: 100% Recall (DETECTED)\nCannot verify if pressing Enter actually shifts focus."),
        ("Flex / Absolute Order Mismatch:", "axe-core: 0% Recall (MISSED)\nVKAT: 100% Recall (DETECTED)\nRequires 2D layout geometry vs. Tab order.")
    ]
    for h, desc in comp_points:
        p = ctf.add_paragraph()
        p.space_after = Pt(6)
        append_run(p, "• " + h + " ", font_size=11.5, bold=True, color=BLUE_ACCENT)
        append_run(p, desc, font_size=11, color=RGBColor(51, 65, 85))

    axe_chart = Path("reports/tool_comparison.png")
    if axe_chart.exists():
        s11.shapes.add_picture(str(axe_chart.resolve()), Inches(6.8), Inches(1.8), width=Inches(5.7))

    # ==========================================
    # SLIDE 12: Real-World Institutional Case Study
    # ==========================================
    s12 = prs.slides.add_slide(blank_layout)
    add_bg(s12)
    add_header(s12, "Real-World Case Study: Tezpur University Samarth Portal")

    card = s12.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, Inches(0.8), Inches(1.8), Inches(11.7), Inches(5.0))
    card.fill.solid()
    card.fill.fore_color.rgb = RGBColor(255, 255, 255)
    card.line.color.rgb = RGBColor(226, 232, 240)
    tf = card.text_frame
    tf.word_wrap = True

    p = tf.paragraphs[0]
    p.space_after = Pt(6)
    append_run(p, "Live Institutional Audit: tezu.samarth.edu.in/index.php/site/login", font_size=16, bold=True, color=DARK_BG)

    p = tf.add_paragraph()
    p.space_after = Pt(10)
    append_run(p, "To prove real-world efficacy, VKAT was run against Tezpur University's official student/faculty portal login page, capturing 8 tab stops and identifying 5 critical failures:", font_size=13, color=RGBColor(51, 65, 85))

    real_issues = [
        ("1. Focus Visibility (HIGH, WCAG 2.4.7):", "Main navigation link stripped outline with zero pixel difference upon focus."),
        ("2. Focus Visibility (HIGH, WCAG 2.4.7):", "Institution brand logo link had outline:none with no alternative visual indicator."),
        ("3. Focus Visibility (HIGH, WCAG 2.4.7):", "Secondary footer link lacked focus indicator."),
        ("4. Missing Skip-to-Content Link (HIGH, WCAG 2.4.1):", "Keyboard users are forced to tab through repeated navigation elements on every single visit."),
        ("5. Suspicious Focus Order (REVIEW, WCAG 2.4.3):", "Step #7 exhibited unexpected upward visual jump relative to logical reading order.")
    ]
    for h, desc in real_issues:
        p = tf.add_paragraph()
        p.space_after = Pt(6)
        color = RED_ACCENT if "HIGH" in h else BLUE_ACCENT
        append_run(p, "⚠ " + h + " ", font_size=12.5, bold=True, color=color)
        append_run(p, desc, font_size=12, color=RGBColor(51, 65, 85))

    # ==========================================
    # SLIDE 13: Software Packaging & Web UI Dashboard
    # ==========================================
    s13 = prs.slides.add_slide(blank_layout)
    add_bg(s13)
    add_header(s13, "Software Packaging: Interactive Web Dashboard & 1-Click Launch")

    box = s13.shapes.add_textbox(Inches(0.8), Inches(1.8), Inches(11.7), Inches(5.0))
    tf = box.text_frame
    tf.word_wrap = True

    p = tf.paragraphs[0]
    p.space_after = Pt(8)
    append_run(p, "Packaged as a Complete Local Developer Product", font_size=16, bold=True, color=DARK_BG)

    feat = [
        ("1-Click Desktop Launcher (VKAT_Dashboard.bat):", "Double-click from the Windows Desktop activates the virtual environment and automatically opens the dashboard at http://127.0.0.1:8765 in the default browser."),
        ("Live Interactive Scanner:", "Input URL, choose quick-test presets (Samarth Portal, Traps, Skip-Links), toggle live headed Chromium window, and watch real-time tab navigation."),
        ("Real-Time Execution Console:", "Streams live execution logs, element captures, and analyzer steps with zero browser lag."),
        ("In-App Visual Report Modal:", "Preview complete standalone visual reports (with unfocused/focused screenshot crops and CSS suggested fixes) without leaving the dashboard."),
        ("Retest & Benchmark Hubs:", "Trigger before-and-after retest verification and run the 24-case benchmark suite with 1 click.")
    ]
    for h, desc in feat:
        p = tf.add_paragraph()
        p.space_after = Pt(8)
        append_run(p, "✔  " + h + " ", font_size=12.5, bold=True, color=BLUE_ACCENT)
        append_run(p, desc, font_size=12, color=RGBColor(51, 65, 85))

    # ==========================================
    # SLIDE 14: Conclusion & Future Scope
    # ==========================================
    s14 = prs.slides.add_slide(blank_layout)
    add_bg(s14)
    add_header(s14, "Conclusion & Future Research Scope")

    c1 = s14.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, Inches(0.8), Inches(1.8), Inches(5.6), Inches(5.0))
    c1.fill.solid()
    c1.fill.fore_color.rgb = RGBColor(255, 255, 255)
    c1.line.color.rgb = RGBColor(226, 232, 240)
    tf = c1.text_frame
    tf.word_wrap = True
    p = tf.paragraphs[0]
    p.space_after = Pt(8)
    append_run(p, "Summary of Accomplishments", font_size=16, bold=True, color=DARK_BG)

    conc_points = [
        "Built a working, verifiable keyboard-accessibility testing system (VKAT).",
        "Overcame the static analysis blindspot of tools like axe-core and Lighthouse by dynamically pressing keys.",
        "Engineered 4 WCAG analyzers with dual-signal visual verification and hard-negative filtering.",
        "Created a stable element fingerprinting mechanism enabling automated retest diffing (Fixed, Still Present, New).",
        "Constructed a 24-case ground-truth benchmark achieving 100% Precision, Recall, and F1.",
        "Successfully audited a live institutional portal."
    ]
    for pt in conc_points:
        p = tf.add_paragraph()
        p.space_after = Pt(6)
        append_run(p, "• " + pt, font_size=12, color=RGBColor(51, 65, 85))

    c2 = s14.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, Inches(6.8), Inches(1.8), Inches(5.7), Inches(5.0))
    c2.fill.solid()
    c2.fill.fore_color.rgb = RGBColor(255, 255, 255)
    c2.line.color.rgb = RGBColor(226, 232, 240)
    tf = c2.text_frame
    tf.word_wrap = True
    p = tf.paragraphs[0]
    p.space_after = Pt(8)
    append_run(p, "Future Directions", font_size=16, bold=True, color=DARK_BG)

    fut_points = [
        "Cross-Browser Matrix: Expand testing to Firefox (Gecko) and Safari (WebKit) focus rendering.",
        "Automated CI/CD Integration: Package VKAT as a GitHub Action for pull request gating.",
        "Recursive Multi-Page Crawling: Support full domain site exploration.",
        "Screen-Reader Audio Emulation: Inspect virtual speech announcements alongside visual focus indicators."
    ]
    for pt in fut_points:
        p = tf.add_paragraph()
        p.space_after = Pt(6)
        append_run(p, "• " + pt, font_size=12, color=RGBColor(51, 65, 85))

    # ==========================================
    # SLIDE 15: Q&A / Thank You
    # ==========================================
    s15 = prs.slides.add_slide(blank_layout)
    add_bg(s15, dark=True)

    ty_box = s15.shapes.add_textbox(Inches(1.0), Inches(2.2), Inches(11.3), Inches(3.5))
    ttf = ty_box.text_frame
    ttf.word_wrap = True

    p = ttf.paragraphs[0]
    p.alignment = PP_ALIGN.CENTER
    p.space_after = Pt(14)
    append_run(p, "THANK YOU!", font_size=40, bold=True, color=TEXT_LIGHT, font_name="Trebuchet MS")

    p = ttf.add_paragraph()
    p.alignment = PP_ALIGN.CENTER
    p.space_after = Pt(20)
    append_run(p, "Questions & Discussion", font_size=22, color=TEAL_ACCENT, font_name="Trebuchet MS")

    p = ttf.add_paragraph()
    p.alignment = PP_ALIGN.CENTER
    append_run(p, "Jitendra Yadav | MCA Candidate | Dept. of CSE, Tezpur University\nSupervisor: Dr. Ramesh Vatambeti", font_size=14, color=TEXT_MUTED)

    out_pptx = Path("PRESENTATION.pptx")
    prs.save(str(out_pptx))
    print(f"Successfully generated: {out_pptx.resolve()}")

if __name__ == "__main__":
    create_presentation()
