import json
import re
import os
import subprocess
import base64
import pygments
from pygments.lexers import PythonLexer
from pygments.formatters import HtmlFormatter

formatter = HtmlFormatter(style="friendly", nowrap=True)
pygments_css = HtmlFormatter(style="friendly").get_style_defs(".highlight")

def highlight_code(code_str):
    return pygments.highlight(code_str, PythonLexer(), formatter)

def escape_html(text):
    return (
        text.replace("&", "&amp;")
        .replace("<", "&lt;")
        .replace(">", "&gt;")
        .replace('"', "&quot;")
        .replace("'", "&#39;")
    )

def get_text_output(val):
    if isinstance(val, list):
        return "".join(val)
    return str(val)

def extract_cell_output(cell):
    text_chunks = []
    images = []
    for out in cell.get("outputs", []):
        if "text" in out:
            t = get_text_output(out["text"])
            text_chunks.append(t)
        elif "data" in out:
            data = out["data"]
            if "text/plain" in data:
                text_chunks.append(get_text_output(data["text/plain"]))
            if "image/png" in data:
                images.append(data["image/png"])
    return "\n".join(text_chunks).strip(), images

def format_markdown(text):
    lines = text.strip().split("\n")
    html_lines = []
    in_list = False
    for line in lines:
        line_s = line.strip()
        if not line_s:
            if in_list:
                html_lines.append("</ul>")
                in_list = False
            continue
        if line_s.startswith("- ") or line_s.startswith("• "):
            if not in_list:
                html_lines.append('<ul class="q-list">')
                in_list = True
            content = escape_html(line_s[2:].strip())
            content = re.sub(r'\*\*(.*?)\*\*', r'<strong>\1</strong>', content)
            content = re.sub(r'`(.*?)`', r'<code>\1</code>', content)
            html_lines.append(f"<li>{content}</li>")
        elif re.match(r'^\d+\.\s', line_s):
            if not in_list:
                html_lines.append('<ol class="q-list">')
                in_list = True
            m = re.match(r'^\d+\.\s*(.*)', line_s)
            content = escape_html(m.group(1).strip())
            content = re.sub(r'\*\*(.*?)\*\*', r'<strong>\1</strong>', content)
            content = re.sub(r'`(.*?)`', r'<code>\1</code>', content)
            html_lines.append(f"<li>{content}</li>")
        else:
            if in_list:
                html_lines.append("</ul>" if "ul" in html_lines[-1] else "</ol>")
                in_list = False
            content = escape_html(line_s)
            content = re.sub(r'\*\*(.*?)\*\*', r'<strong>\1</strong>', content)
            content = re.sub(r'`(.*?)`', r'<code>\1</code>', content)
            html_lines.append(f"<p>{content}</p>")
    if in_list:
        html_lines.append("</ul>")
    return "\n".join(html_lines)

# Load notebooks
with open("executed_mod1.json") as f:
    nb1 = json.load(f)
with open("executed_mod2.json") as f:
    nb2 = json.load(f)
with open("executed_mod3.json") as f:
    nb3 = json.load(f)
with open("executed_mod4.json") as f:
    nb4 = json.load(f)

print("Loaded 4 executed notebooks successfully")

