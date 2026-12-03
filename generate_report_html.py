import markdown_it
from pathlib import Path

md_text = Path("PROJECT_REPORT.md").read_text(encoding="utf-8")
md = markdown_it.MarkdownIt("commonmark").enable("table")
html_content = md.render(md_text)

template = """<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="UTF-8">
<title>MCA Minor Project Report - Jitendra Yadav (VKAT)</title>
<style>
  @page {
    size: A4;
    margin: 2.5cm 2cm 2.5cm 2.5cm;
  }
  body {
    font-family: 'Times New Roman', Times, serif;
    font-size: 12pt;
    line-height: 1.6;
    color: #111;
    max-width: 860px;
    margin: 0 auto;
    padding: 40px 20px;
    background: #fff;
  }
  h1 { font-size: 18pt; text-align: center; text-transform: uppercase; margin-top: 40px; margin-bottom: 20px; }
  h2 { font-size: 15pt; margin-top: 30px; border-bottom: 1px solid #ccc; padding-bottom: 4px; }
  h3 { font-size: 13pt; margin-top: 20px; }
  h4 { font-size: 12pt; font-style: italic; }
  p { margin-bottom: 12px; text-align: justify; }
  table { width: 100%; border-collapse: collapse; margin: 20px 0; font-size: 10.5pt; }
  th, td { border: 1px solid #444; padding: 8px 10px; text-align: left; }
  th { background-color: #f2f2f2; font-weight: bold; }
  pre, code { font-family: 'Courier New', monospace; font-size: 10pt; background: #f8f9fa; }
  pre { padding: 12px; border: 1px solid #ddd; overflow-x: auto; }
  hr { border: 0; border-top: 1px solid #999; margin: 30px 0; }
  ul, ol { margin-left: 25px; margin-bottom: 15px; }
  li { margin-bottom: 6px; }
  .title-page { text-align: center; page-break-after: always; padding-top: 40px; }
  @media print {
    body { padding: 0; max-width: 100%; }
    .page-break { page-break-before: always; }
  }
</style>
</head>
<body>
""" + html_content + """
</body>
</html>
"""

output_path = Path("reports/PROJECT_REPORT.html")
output_path.write_text(template, encoding="utf-8")
print(f"Generated printable report at: {output_path.resolve()}")
