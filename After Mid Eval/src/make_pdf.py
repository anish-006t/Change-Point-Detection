"""Render a markdown file (e.g. FINAL_SUMMARY.md) to a styled A4 PDF.

Needs two extra packages (not in requirements.txt):  pip install weasyprint markdown-it-py
Usage (from the After Mid Eval folder):  python src/make_pdf.py FINAL_SUMMARY.md FINAL_SUMMARY.pdf
"""
import sys, os, re
from markdown_it import MarkdownIt
from weasyprint import HTML

src, out = sys.argv[1], sys.argv[2]
text = open(src, encoding="utf-8").read()
# the first H1 becomes the title block
m = re.match(r"#\s+(.+)\n", text)
title = m.group(1) if m else os.path.basename(src)
body_md = text[m.end():] if m else text
body = MarkdownIt("commonmark", {"html": True}).enable("table").render(body_md)
body = body.replace("<p><em>Figure", "<p class=\"caption\"><em>Figure")

CSS = """
@page { size: A4; margin: 20mm 17mm 20mm 17mm;
        @bottom-center { content: "Page " counter(page) " of " counter(pages);
                         font-family: 'Noto Sans', 'Liberation Sans', sans-serif; font-size: 8.5pt; color: #6b7280; }
        @top-right { content: "SDET · After Mid Eval · classical vs ML change-point detection";
                     font-family: 'Noto Sans', 'Liberation Sans', sans-serif; font-size: 8pt; color: #9ca3af; } }
@page :first { @top-right { content: none; } }
body { font-family: 'Noto Sans', 'Liberation Sans', sans-serif; font-size: 10pt; line-height: 1.45; color: #1f2937; }
.titleblock { border-bottom: 3px solid #2560C4; padding-bottom: 10pt; margin-bottom: 14pt; }
.titleblock h1 { font-size: 21pt; line-height: 1.2; color: #14213D; margin: 0 0 6pt 0; }
.titleblock p { margin: 0; color: #4b5563; font-size: 10pt; }
h2 { font-size: 15pt; color: #14213D; margin: 20pt 0 6pt 0; border-bottom: 1px solid #d1d5db; padding-bottom: 3pt;
     page-break-after: avoid; }
h3 { font-size: 12pt; color: #2560C4; margin: 14pt 0 4pt 0; page-break-after: avoid; }
p { margin: 5pt 0; }
ul, ol { margin: 4pt 0 6pt 0; padding-left: 18pt; }
li { margin: 2pt 0; }
code { font-family: 'Noto Sans Mono', 'Liberation Mono', monospace; font-size: 8.8pt; background: #f3f4f6;
       padding: 0 2pt; border-radius: 2pt; }
pre { background: #f3f4f6; padding: 6pt 8pt; border-radius: 4pt; font-size: 8.5pt; white-space: pre-wrap; }
pre code { background: none; padding: 0; }
table { border-collapse: collapse; width: 100%; margin: 6pt 0 10pt 0; font-size: 8.6pt; page-break-inside: auto; }
tr { page-break-inside: avoid; }
th { background: #14213D; color: #f9fafb; text-align: left; padding: 4pt 5pt; font-weight: 600; }
td { border-bottom: 1px solid #e5e7eb; padding: 3.5pt 5pt; vertical-align: top; }
tr:nth-child(even) td { background: #f9fafb; }
hr { border: none; border-top: 1px solid #e5e7eb; margin: 14pt 0; }
img { max-width: 100%; display: block; margin: 8pt auto 2pt auto; }
p.caption { font-size: 8.8pt; color: #4b5563; margin: 0 0 10pt 0; }
blockquote { border-left: 3px solid #2560C4; margin: 6pt 0; padding: 2pt 10pt; color: #374151; }
"""
html = f"""<!doctype html><html><head><meta charset="utf-8"><title>{title}</title><style>{CSS}</style></head>
<body><div class="titleblock"><h1>{title}</h1>
<p>SDET project · After Mid Eval phase · CIC-IDS-2017 · 28 November 2026</p></div>
{body}</body></html>"""
HTML(string=html, base_url=os.path.dirname(os.path.abspath(src))).write_pdf(out)
print("wrote", out)
