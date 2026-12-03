import re
from pathlib import Path
from docx import Document
from docx.shared import Inches, Pt, RGBColor
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.enum.table import WD_TABLE_ALIGNMENT, WD_ALIGN_VERTICAL
from docx.oxml import OxmlElement, parse_xml
from docx.oxml.ns import nsdecls, qn

def set_cell_background(cell, fill_hex):
    tcPr = cell._tc.get_or_add_tcPr()
    shd = parse_xml(f'<w:shd {nsdecls("w")} w:fill="{fill_hex}"/>')
    tcPr.append(shd)

def set_cell_margins(cell, top=100, bottom=100, left=150, right=150):
    tcPr = cell._tc.get_or_add_tcPr()
    tcMar = parse_xml(f'''
        <w:tcMar {nsdecls("w")}>
            <w:top w:w="{top}" w:type="dxa"/>
            <w:bottom w:w="{bottom}" w:type="dxa"/>
            <w:left w:w="{left}" w:type="dxa"/>
            <w:right w:w="{right}" w:type="dxa"/>
        </w:tcMar>
    ''')
    tcPr.append(tcMar)

def create_report_docx():
    doc = Document()

    # Page Margins (Standard academic: 1.25 in left, 1 in right, top, bottom)
    for section in doc.sections:
        section.top_margin = Inches(1.0)
        section.bottom_margin = Inches(1.0)
        section.left_margin = Inches(1.25)
        section.right_margin = Inches(1.0)

    # Base Normal Style (Times New Roman, 12pt, 1.35 line spacing)
    style_normal = doc.styles['Normal']
    font = style_normal.font
    font.name = 'Times New Roman'
    font.size = Pt(12)
    font.color.rgb = RGBColor(30, 30, 30)
    style_normal.paragraph_format.line_spacing = 1.35
    style_normal.paragraph_format.space_after = Pt(6)

    md_content = Path("PROJECT_REPORT.md").read_text(encoding="utf-8")
    lines = md_content.splitlines()

    i = 0
    in_table = False
    table_lines = []

    while i < len(lines):
        line = lines[i].rstrip()

        # Check for Markdown Table lines
        if line.startswith("|") and line.endswith("|"):
            table_lines.append(line)
            i += 1
            continue
        elif table_lines:
            # Render accumulated table
            render_markdown_table(doc, table_lines)
            table_lines = []

        # Separator / Page breaks
        if line == "---":
            # Add page break if followed by major heading
            if i + 1 < len(lines) and (lines[i+1].startswith("# ") or lines[i+1].startswith("## ")):
                doc.add_page_break()
            i += 1
            continue

        # Headings
        if line.startswith("# "):
            text = line[2:].strip()
            p = doc.add_paragraph()
            p.alignment = WD_ALIGN_PARAGRAPH.CENTER
            p.paragraph_format.space_before = Pt(18)
            p.paragraph_format.space_after = Pt(12)
            run = p.add_run(text)
            run.font.name = 'Times New Roman'
            run.font.size = Pt(16)
            run.bold = True
            run.font.color.rgb = RGBColor(15, 23, 42)
            i += 1
            continue

        if line.startswith("## "):
            text = line[3:].strip()
            p = doc.add_paragraph()
            p.paragraph_format.space_before = Pt(14)
            p.paragraph_format.space_after = Pt(6)
            run = p.add_run(text)
            run.font.name = 'Times New Roman'
            run.font.size = Pt(14)
            run.bold = True
            run.font.color.rgb = RGBColor(30, 41, 59)
            i += 1
            continue

        if line.startswith("### "):
            text = line[4:].strip()
            p = doc.add_paragraph()
            p.paragraph_format.space_before = Pt(12)
            p.paragraph_format.space_after = Pt(4)
            run = p.add_run(text)
            run.font.name = 'Times New Roman'
            run.font.size = Pt(12.5)
            run.bold = True
            run.font.color.rgb = RGBColor(51, 65, 85)
            i += 1
            continue

        if line.startswith("#### "):
            text = line[5:].strip()
            p = doc.add_paragraph()
            p.paragraph_format.space_before = Pt(8)
            p.paragraph_format.space_after = Pt(2)
            run = p.add_run(text)
            run.font.name = 'Times New Roman'
            run.font.size = Pt(12)
            run.bold = True
            run.italic = True
            i += 1
            continue

        # Bullet lists
        if line.startswith("* ") or line.startswith("- "):
            text = line[2:].strip()
            p = doc.add_paragraph(style='List Bullet')
            p.paragraph_format.space_after = Pt(3)
            p.paragraph_format.line_spacing = 1.25
            add_formatted_runs(p, text)
            i += 1
            continue

        # Numbered lists
        num_match = re.match(r"^(\d+)\.\s+(.*)", line)
        if num_match:
            text = num_match.group(2).strip()
            p = doc.add_paragraph(style='List Number')
            p.paragraph_format.space_after = Pt(3)
            p.paragraph_format.line_spacing = 1.25
            add_formatted_runs(p, text)
            i += 1
            continue

        # Code block
        if line.startswith("```"):
            code_lines = []
            i += 1
            while i < len(lines) and not lines[i].startswith("```"):
                code_lines.append(lines[i])
                i += 1
            code_text = "\n".join(code_lines)
            p = doc.add_paragraph()
            p.paragraph_format.space_before = Pt(6)
            p.paragraph_format.space_after = Pt(6)
            run = p.add_run(code_text)
            run.font.name = 'Courier New'
            run.font.size = Pt(9.5)
            run.font.color.rgb = RGBColor(20, 20, 20)
            i += 1
            continue

        # Skip empty lines
        if not line.strip():
            i += 1
            continue

        # Standard Paragraph
        p = doc.add_paragraph()
        p.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY
        add_formatted_runs(p, line)
        i += 1

    # End of file: render any trailing table
    if table_lines:
        render_markdown_table(doc, table_lines)

    # Insert Evaluation Charts into Chapter 5 if available
    eval_chart = Path("reports/evaluation_metrics.png")
    axe_chart = Path("reports/tool_comparison.png")

    if eval_chart.exists() or axe_chart.exists():
        doc.add_page_break()
        p = doc.add_paragraph()
        p.alignment = WD_ALIGN_PARAGRAPH.CENTER
        run = p.add_run("RESEARCH EVALUATION CHARTS & ARTIFACTS")
        run.bold = True
        run.font.size = Pt(14)

        if eval_chart.exists():
            p_img = doc.add_paragraph()
            p_img.alignment = WD_ALIGN_PARAGRAPH.CENTER
            p_img.paragraph_format.space_before = Pt(12)
            doc.add_picture(str(eval_chart.resolve()), width=Inches(5.8))
            p_cap = doc.add_paragraph()
            p_cap.alignment = WD_ALIGN_PARAGRAPH.CENTER
            run_cap = p_cap.add_run("Figure 5.1: VKAT Benchmark Accuracy Evaluation across WCAG Success Criteria.")
            run_cap.italic = True
            run_cap.font.size = Pt(10.5)

        if axe_chart.exists():
            p_img = doc.add_paragraph()
            p_img.alignment = WD_ALIGN_PARAGRAPH.CENTER
            p_img.paragraph_format.space_before = Pt(18)
            doc.add_picture(str(axe_chart.resolve()), width=Inches(5.8))
            p_cap = doc.add_paragraph()
            p_cap.alignment = WD_ALIGN_PARAGRAPH.CENTER
            run_cap = p_cap.add_run("Figure 5.2: Empirical Detection Comparison — VKAT vs. axe-core on Dynamic Keyboard Faults.")
            run_cap.italic = True
            run_cap.font.size = Pt(10.5)

    out_file = Path("PROJECT_REPORT.docx")
    doc.save(str(out_file))
    print(f"Successfully created: {out_file.resolve()}")

def add_formatted_runs(paragraph, text):
    """Parses basic Markdown inline formatting (bold, italic, code) into runs."""
    # Split text by bold (**...**) and inline code (`...`)
    tokens = re.split(r'(\*\*.*?\*\*|`.*?`)', text)
    for tok in tokens:
        if not tok:
            continue
        if tok.startswith("**") and tok.endswith("**"):
            run = paragraph.add_run(tok[2:-2])
            run.bold = True
        elif tok.startswith("`") and tok.endswith("`"):
            run = paragraph.add_run(tok[1:-1])
            run.font.name = 'Courier New'
            run.font.size = Pt(10.5)
            run.font.color.rgb = RGBColor(180, 40, 40)
        else:
            paragraph.add_run(tok)

def render_markdown_table(doc, lines):
    # Parse table rows
    rows = []
    for line in lines:
        # Skip markdown separator row |:---|:---|
        if re.match(r"^\|(\s*[-:]+\s*\|)+$", line):
            continue
        cells = [c.strip() for c in line.strip("|").split("|")]
        rows.append(cells)

    if not rows:
        return

    num_rows = len(rows)
    num_cols = max(len(r) for r in rows)

    table = doc.add_table(rows=num_rows, cols=num_cols)
    table.alignment = WD_TABLE_ALIGNMENT.CENTER
    table.autofit = True

    for r_idx, row_data in enumerate(rows):
        is_header = (r_idx == 0)
        row = table.rows[r_idx]
        for c_idx, cell_value in enumerate(row_data):
            if c_idx < num_cols:
                cell = row.cells[c_idx]
                cell.text = ""
                p = cell.paragraphs[0]
                p.paragraph_format.line_spacing = 1.15
                p.paragraph_format.space_after = Pt(2)
                p.paragraph_format.space_before = Pt(2)
                set_cell_margins(cell, top=80, bottom=80, left=120, right=120)

                if is_header:
                    set_cell_background(cell, "E2E8F0")
                    run = p.add_run(cell_value)
                    run.bold = True
                    run.font.size = Pt(10)
                else:
                    if r_idx % 2 == 1:
                        set_cell_background(cell, "F8FAFC")
                    add_formatted_runs(p, cell_value)
                    for r in p.runs:
                        r.font.size = Pt(9.5)

    doc.add_paragraph().paragraph_format.space_after = Pt(8)

if __name__ == "__main__":
    create_report_docx()
