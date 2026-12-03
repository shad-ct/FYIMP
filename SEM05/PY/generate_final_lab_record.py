import json
import re
import os
import subprocess
import time
import base64
import urllib.request
import websocket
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
        if not line_s or line_s.startswith("---") or line_s.startswith("#"):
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
                html_lines.append("</ul>")
                in_list = False
            content = escape_html(line_s)
            content = re.sub(r'\*\*(.*?)\*\*', r'<strong>\1</strong>', content)
            content = re.sub(r'`(.*?)`', r'<code>\1</code>', content)
            html_lines.append(f"<p>{content}</p>")
    if in_list:
        html_lines.append("</ul>")
    return "\n".join(html_lines)

# Load executed notebooks
with open("executed_mod1.json") as f:
    nb1 = json.load(f)
with open("executed_mod2.json") as f:
    nb2 = json.load(f)
with open("executed_mod3.json") as f:
    nb3 = json.load(f)
with open("executed_mod4.json") as f:
    nb4 = json.load(f)

# Define experiments metadata
experiments = [
    # Module 1
    {
        "num": 1,
        "module": "Module 1",
        "title": "Lists, Tuples & String Manipulations",
        "scope": "Q1 - Q8 (8 Programs)",
        "type": "single_step",
        "items": [(nb1['cells'][i], nb1['cells'][i+1]) for i in range(1, 17, 2)],
        "page": 2
    },
    {
        "num": 2,
        "module": "Module 1",
        "title": "Student Management System (Dictionaries)",
        "scope": "Q1 - Q6 (6 Programs)",
        "type": "single_step",
        "items": [(nb1['cells'][i], nb1['cells'][i+1]) for i in range(18, 30, 2)],
        "page": 5
    },
    {
        "num": 3,
        "module": "Module 1",
        "title": "Employee Management System (Dictionaries)",
        "scope": "Q1 - Q5 (5 Programs)",
        "type": "single_step",
        "items": [(nb1['cells'][i], nb1['cells'][i+1]) for i in range(31, 41, 2)],
        "page": 7
    },
    {
        "num": 4,
        "module": "Module 1",
        "title": "File Handling Operations & Text Processing",
        "scope": "Q1 - Q6 (6 Programs)",
        "type": "single_step",
        "items": [(nb1['cells'][i], nb1['cells'][i+1]) for i in range(42, 54, 2)],
        "page": 9
    },
    # Module 2
    {
        "num": 5,
        "module": "Module 2",
        "title": "Bayes' Theorem & Conditional Probability",
        "scope": "Q1 - Q2 (2 Problems)",
        "type": "single_step",
        "items": [(nb2['cells'][i], nb2['cells'][i+1]) for i in [3, 5]],
        "page": 17
    },
    {
        "num": 6,
        "module": "Module 2",
        "title": "Binomial Probability Distribution",
        "scope": "Q1 - Q3 (3 Problems)",
        "type": "single_step",
        "items": [(nb2['cells'][i], nb2['cells'][i+1]) for i in [8, 10, 12]],
        "page": 18
    },
    {
        "num": 7,
        "module": "Module 2",
        "title": "Continuous Uniform Probability Distribution",
        "scope": "Q1 - Q3 (3 Problems)",
        "type": "single_step",
        "items": [(nb2['cells'][i], nb2['cells'][i+1]) for i in [15, 17, 19]],
        "page": 20
    },
    {
        "num": 8,
        "module": "Module 2",
        "title": "Poisson Probability Distribution",
        "scope": "Q1 - Q3 (3 Problems)",
        "type": "single_step",
        "items": [(nb2['cells'][i], nb2['cells'][i+1]) for i in [22, 24, 26]],
        "page": 22
    },
    {
        "num": 9,
        "module": "Module 2",
        "title": "Descriptive Statistics (Mean, Var, Std Dev)",
        "scope": "Q1 - Q2 (2 Problems)",
        "type": "single_step",
        "items": [(nb2['cells'][i], nb2['cells'][i+1]) for i in [29, 31]],
        "page": 24
    },
    # Module 3
    {
        "num": 10,
        "module": "Module 3",
        "title": "User-Defined Functions & Utility Systems",
        "scope": "Q1 - Q5 (5 Functions)",
        "type": "single_step",
        "items": [(nb3['cells'][i], nb3['cells'][i+1]) for i in [2, 4, 6, 8, 10]],
        "page": 26
    },
    {
        "num": 11,
        "module": "Module 3",
        "title": "Student Academic Performance Visualisation",
        "scope": "Q1 (6 Steps & 4 Plots)",
        "type": "multi_step",
        "md_cell": nb3['cells'][13],
        "code_cells": nb3['cells'][14:20],
        "page": 32
    },
    {
        "num": 12,
        "module": "Module 3",
        "title": "Healthcare Clinical Data & Correlation Heatmap",
        "scope": "Q2 (9 Steps & 5 Plots)",
        "type": "multi_step",
        "md_cell": nb3['cells'][20],
        "code_cells": nb3['cells'][21:30],
        "page": 36
    },
    {
        "num": 13,
        "module": "Module 3",
        "title": "Daily Temperature Analysis with NumPy",
        "scope": "Q3 (3 Steps & 2 Plots)",
        "type": "multi_step",
        "md_cell": nb3['cells'][30],
        "code_cells": nb3['cells'][31:34],
        "page": 44
    },
    {
        "num": 14,
        "module": "Module 3",
        "title": "Matrix Operations & Linear Algebra (NumPy)",
        "scope": "Q4 (Matrix Math)",
        "type": "single_step",
        "items": [(nb3['cells'][34], nb3['cells'][35])],
        "page": 46
    },
    {
        "num": 15,
        "module": "Module 3",
        "title": "Random Array Generation & Filtering (NumPy)",
        "scope": "Q5 - Q6 (2 Programs)",
        "type": "single_step",
        "items": [(nb3['cells'][36], nb3['cells'][37]), (nb3['cells'][38], nb3['cells'][39])],
        "page": 48
    },
    {
        "num": 16,
        "module": "Module 3",
        "title": "Academic Dataset Cleaning and Preprocessing",
        "scope": "Tasks 1 - 15 (14 Steps)",
        "type": "multi_step",
        "md_cell": nb3['cells'][40],
        "code_cells": nb3['cells'][41:55],
        "page": 50
    },
    # Module 4
    {
        "num": 17,
        "module": "Module 4",
        "title": "Student Performance Exploratory Data Analysis",
        "scope": "Q1 (8 Steps & 5 Plots)",
        "type": "multi_step",
        "md_cell": nb4['cells'][1],
        "code_cells": nb4['cells'][2:10],
        "page": 57
    },
    {
        "num": 18,
        "module": "Module 4",
        "title": "Employee Compensation & Department Analytics",
        "scope": "Q2 (7 Steps & 5 Plots)",
        "type": "multi_step",
        "md_cell": nb4['cells'][10],
        "code_cells": nb4['cells'][11:18],
        "page": 63
    },
    {
        "num": 19,
        "module": "Module 4",
        "title": "Weather Data Correlation Matrix & Heatmap",
        "scope": "Q3 (4 Steps & 1 Plot)",
        "type": "multi_step",
        "md_cell": nb4['cells'][18],
        "code_cells": nb4['cells'][19:23],
        "page": 69
    },
    {
        "num": 20,
        "module": "Module 4",
        "title": "Sales Data Multi-Variable Correlation Analysis",
        "scope": "Q4 (4 Steps & 1 Plot)",
        "type": "multi_step",
        "md_cell": nb4['cells'][23],
        "code_cells": nb4['cells'][24:28],
        "page": 72
    },
    {
        "num": 21,
        "module": "Module 4",
        "title": "Iris Feature Correlation & Morphological Scatter",
        "scope": "Q5 (5 Steps & 2 Plots)",
        "type": "multi_step",
        "md_cell": nb4['cells'][28],
        "code_cells": nb4['cells'][29:34],
        "page": 75
    }
]

def clean_question_title(raw_title):
    t = raw_title.strip()
    t = re.sub(r'^##\s*', '', t)
    t = re.sub(r'^[Qq]\d+[\.:]\s*', '', t)
    return t.strip()

def extract_step_title(code_str, default_idx=1):
    lines = code_str.strip().split("\n")
    for l in lines:
        l_s = l.strip()
        if l_s.startswith("#"):
            cleaned = l_s.lstrip("#").strip()
            m = re.match(r'^(\d+)[\.:]\s*(.*)', cleaned)
            if m:
                return f"Step {m.group(1)}: {m.group(2).capitalize()}"
            return f"Step: {cleaned.capitalize()}"
    return f"Step {default_idx}: Dataset Setup & Execution"

def render_step(step_title, code_str, text_out, images):
    html = []
    html.append('<div class="question-step">')
    if step_title:
        html.append(f'<div class="step-header"><span class="step-badge">{escape_html(step_title)}</span></div>')
    
    highlighted = highlight_code(code_str)
    html.append('<div class="code-container">')
    html.append('<div class="code-header"><span class="lang-tag">&lt;/&gt; Python 3</span></div>')
    html.append(f'<pre class="code-block highlight"><code>{highlighted}</code></pre>')
    html.append('</div>')
    
    if text_out:
        html.append('<div class="output-block">')
        html.append('<div class="output-label">&#9656; Console Output</div>')
        html.append(f'<pre class="output-text"><code>{escape_html(text_out)}</code></pre>')
        html.append('</div>')
        
    for img_b64 in images:
        html.append('<div class="plot-box">')
        html.append(f'<img src="data:image/png;base64,{img_b64}" class="plot-img" alt="Visualisation Plot" />')
        html.append(f'<div class="plot-caption">Figure: Graphical Output ({escape_html(step_title or "Plot")})</div>')
        html.append('</div>')
        
    html.append('</div>')
    return "\n".join(html)

def generate_html(experiments_list):
    html = []
    html.append(f"""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8">
<title>Python Programming Laboratory Record</title>
<style>
@page {{
    size: A4 portrait;
    margin: 14mm 12mm 14mm 12mm;
}}
* {{
    box-sizing: border-box;
}}
body {{
    margin: 0;
    padding: 0;
    font-family: -apple-system, BlinkMacSystemFont, "Segoe UI", Roboto, "Helvetica Neue", Arial, sans-serif;
    color: #1e293b;
    font-size: 9.3pt;
    line-height: 1.45;
}}
.page-border {{
    position: fixed;
    top: -9mm;
    left: -7mm;
    right: -7mm;
    bottom: -9mm;
    border: 2px solid #1e3a8a;
    outline: 0.8px solid #1e3a8a;
    outline-offset: 3px;
    pointer-events: none;
    z-index: 9999;
}}
/* Index Page */
.index-page {{
    page-break-after: always;
    padding: 0 2px;
}}
.header-container {{
    text-align: center;
    border-bottom: 2px solid #1e3a8a;
    padding-bottom: 6px;
    margin-bottom: 8px;
}}
.college-title {{
    font-size: 11.5pt;
    font-weight: 800;
    color: #1e3a8a;
    letter-spacing: 0.8px;
    text-transform: uppercase;
}}
.sub-title {{
    font-size: 9.8pt;
    font-weight: 700;
    color: #0f172a;
    margin: 2px 0;
}}
.session-badge {{
    font-size: 7.8pt;
    font-weight: 600;
    color: #64748b;
    letter-spacing: 0.5px;
}}
.student-info-box {{
    background: #f8fafc;
    border: 1px solid #cbd5e1;
    border-radius: 4px;
    padding: 5px 10px;
    margin-bottom: 8px;
    font-size: 8pt;
}}
.info-row {{
    display: flex;
    justify-content: space-between;
}}
.index-heading {{
    background: #1e3a8a;
    color: #ffffff;
    font-size: 8.5pt;
    font-weight: 700;
    text-align: center;
    padding: 4px;
    letter-spacing: 0.8px;
    border-radius: 3px 3px 0 0;
}}
.index-table {{
    width: 100%;
    border-collapse: collapse;
    font-size: 7.3pt;
    line-height: 1.2;
}}
.index-table th {{
    background-color: #0f172a;
    color: #ffffff;
    padding: 4.5px 5px;
    text-align: left;
    font-weight: 600;
    border: 1px solid #334155;
}}
.index-table td {{
    padding: 3.5px 5px;
    border: 1px solid #cbd5e1;
    vertical-align: middle;
}}
.index-table tr:nth-child(even) {{
    background-color: #f8fafc;
}}
.index-footer {{
    margin-top: 10px;
    padding-top: 8px;
    border-top: 1px dashed #94a3b8;
    font-size: 8pt;
    font-weight: 600;
    color: #334155;
}}
.sign-block {{
    display: flex;
    justify-content: space-between;
}}

/* Module Banners */
.module-banner {{
    page-break-before: always;
    background: linear-gradient(135deg, #1e3a8a 0%, #1e40af 100%);
    color: #ffffff;
    padding: 14px 18px;
    border-radius: 5px;
    margin-bottom: 20px;
}}
.module-banner.first-module {{
    page-break-before: auto;
}}
.module-tag {{
    font-size: 8pt;
    text-transform: uppercase;
    letter-spacing: 1.5px;
    color: #93c5fd;
    font-weight: 700;
    margin-bottom: 2px;
}}
.module-title {{
    font-size: 13pt;
    font-weight: 800;
    margin: 0 0 4px 0;
}}
.module-desc {{
    font-size: 8.5pt;
    color: #e2e8f0;
    margin: 0;
}}

/* Experiment Header */
.exp-header-bar {{
    background: #f1f5f9;
    border-left: 4px solid #1e3a8a;
    padding: 7px 12px;
    margin-top: 16px;
    margin-bottom: 12px;
    border-radius: 0 4px 4px 0;
}}
.exp-num-badge {{
    font-size: 7.8pt;
    font-weight: 800;
    color: #1e3a8a;
    letter-spacing: 0.8px;
    text-transform: uppercase;
}}
.exp-title-text {{
    font-size: 10.8pt;
    font-weight: 700;
    color: #0f172a;
    margin-top: 2px;
}}

/* Question Card */
.question-card {{
    border: 1px solid #e2e8f0;
    border-radius: 5px;
    background: #ffffff;
    margin-bottom: 16px;
    page-break-inside: avoid;
    overflow: hidden;
}}
.question-card.multi-step-card {{
    page-break-inside: auto;
}}
.q-title-bar {{
    background: #f8fafc;
    border-bottom: 1px solid #e2e8f0;
    padding: 7px 12px;
    display: flex;
    align-items: center;
    gap: 8px;
}}
.q-pill {{
    background: #1e40af;
    color: #ffffff;
    font-size: 7.5pt;
    font-weight: 700;
    padding: 2px 7px;
    border-radius: 12px;
    text-transform: uppercase;
    letter-spacing: 0.5px;
    white-space: nowrap;
}}
.q-name {{
    font-size: 9.6pt;
    font-weight: 700;
    color: #1e293b;
}}
.q-desc-box {{
    padding: 7px 12px;
    font-size: 8.6pt;
    color: #334155;
    background: #ffffff;
    border-bottom: 1px solid #f1f5f9;
}}
.q-desc-box p {{
    margin: 2px 0;
}}
.q-desc-box ul, .q-desc-box ol {{
    margin: 3px 0;
    padding-left: 20px;
}}
.q-desc-box li {{
    margin-bottom: 2px;
}}

/* Step & Code Styling */
.question-step {{
    page-break-inside: avoid;
    border-bottom: 1px dashed #e2e8f0;
}}
.question-step:last-child {{
    border-bottom: none;
}}
.step-header {{
    padding: 6px 12px 2px 12px;
    font-size: 8.6pt;
    font-weight: 700;
    color: #1e40af;
}}
.step-badge {{
    background: #eff6ff;
    color: #1d4ed8;
    padding: 2px 6px;
    border-radius: 3px;
    border-left: 3px solid #2563eb;
}}
.code-container {{
    margin: 5px 12px 7px 12px;
    border: 1px solid #cbd5e1;
    border-radius: 4px;
    overflow: hidden;
}}
.code-header {{
    background: #1e293b;
    color: #94a3b8;
    padding: 3px 8px;
    font-size: 7.2pt;
    font-family: monospace;
    font-weight: 600;
}}
.code-block {{
    background: #fafafa;
    margin: 0;
    padding: 7px 10px;
    font-family: "Cascadia Code", "Fira Code", "Consolas", "Courier New", monospace;
    font-size: 8pt;
    line-height: 1.35;
    overflow-x: hidden;
    white-space: pre-wrap;
    word-break: break-all;
}}
{pygments_css}

/* Output Styling */
.output-block {{
    background: #f8fafc;
    border: 1px solid #cbd5e1;
    border-left: 3.5px solid #059669;
    padding: 5px 10px;
    margin: 5px 12px 8px 12px;
    border-radius: 3px;
}}
.output-label {{
    font-size: 7pt;
    font-weight: 700;
    color: #047857;
    letter-spacing: 0.5px;
    text-transform: uppercase;
    margin-bottom: 2px;
}}
.output-text {{
    font-family: "Cascadia Code", "Fira Code", "Consolas", "Courier New", monospace;
    font-size: 7.8pt;
    line-height: 1.3;
    color: #0f172a;
    white-space: pre-wrap;
    word-break: break-word;
    margin: 0;
}}

/* Plot Styling */
.plot-box {{
    text-align: center;
    padding: 5px 12px 10px 12px;
}}
.plot-img {{
    max-width: 80%;
    max-height: 80mm;
    height: auto;
    border: 1px solid #cbd5e1;
    border-radius: 4px;
    box-shadow: 0 1px 3px rgba(0,0,0,0.06);
}}
.plot-caption {{
    font-size: 7.6pt;
    font-style: italic;
    color: #64748b;
    margin-top: 3px;
}}
</style>
</head>
<body>
<div class="page-border"></div>

<!-- PAGE 1: INDEX -->
<div class="index-page">
  <div class="header-container">
    <div class="college-title">DEPARTMENT OF COMPUTER SCIENCE &amp; ENGINEERING</div>
    <div class="sub-title">SEMESTER V &bull; PYTHON PROGRAMMING LABORATORY RECORD</div>
    <div class="session-badge">ACADEMIC YEAR 2026&ndash;2027 &bull; COURSE CODE: PY501</div>
  </div>

  <div class="student-info-box">
    <div class="info-row">
      <span><strong>Student Name:</strong> ________________________________</span>
      <span><strong>Roll Number:</strong> ________________</span>
      <span><strong>Register No:</strong> ________________</span>
    </div>
  </div>

  <div class="index-heading">
    <span>INDEX OF EXPERIMENTS</span>
  </div>

  <table class="index-table">
    <thead>
      <tr>
        <th style="width: 5.5%; text-align: center;">Exp.</th>
        <th style="width: 13%;">Module</th>
        <th style="width: 48%;">Practical Experiment Title</th>
        <th style="width: 17.5%; text-align: center;">Scope / Tasks</th>
        <th style="width: 7%; text-align: center;">Page</th>
        <th style="width: 9%; text-align: center;">Sign</th>
      </tr>
    </thead>
    <tbody>
""")

    for exp in experiments_list:
        html.append(f"""      <tr>
        <td style="text-align: center; font-weight: 700;">{exp['num']:02d}</td>
        <td style="font-weight: 600; color: #1e40af;">{escape_html(exp['module'])}</td>
        <td style="font-weight: 600; color: #0f172a;">{escape_html(exp['title'])}</td>
        <td style="text-align: center; color: #475569; font-size: 7pt;">{escape_html(exp['scope'])}</td>
        <td style="text-align: center; font-weight: 700; color: #1e3a8a;">{exp.get('page', '__')}</td>
        <td style="text-align: center;"></td>
      </tr>""")

    html.append("""    </tbody>
  </table>

  <div class="index-footer">
    <div class="sign-block">
      <span>Faculty In-Charge Signature: ___________________________</span>
      <span>Date of Submission: __________________</span>
    </div>
  </div>
</div>
<!-- END PAGE 1 -->
""")

    current_mod = ""
    for exp in experiments_list:
        mod = exp['module']
        if mod != current_mod:
            current_mod = mod
            first_cls = " first-module" if mod == "Module 1" else ""
            if mod == "Module 1":
                banner_title = "Python Fundamentals, Data Structures & File Handling"
                banner_desc = "Core Topics: Lists, Tuples, Strings, Dictionaries, Record Processing, Text File I/O Operations"
            elif mod == "Module 2":
                banner_title = "Probability & Applied Statistical Distributions"
                banner_desc = "Core Topics: Bayes' Theorem, Binomial Distribution, Uniform Distribution, Poisson Modeling, Mean & Variance"
            elif mod == "Module 3":
                banner_title = "Functions, Statistical Visualisation & NumPy Analytics"
                banner_desc = "Core Topics: User Defined Functions, Pandas & Matplotlib Charts, Heatmaps, NumPy Matrix Math, Dataset Wrangling"
            elif mod == "Module 4":
                banner_title = "Exploratory Data Analysis & Advanced Visualisation"
                banner_desc = "Core Topics: Multi-variable Student/Employee Analytics, Correlation Matrices, Seaborn Heatmaps, Iris Classification"

            html.append(f"""
<div class="module-banner{first_cls}">
  <div class="module-tag">{escape_html(mod)}</div>
  <h1 class="module-title">{escape_html(banner_title)}</h1>
  <p class="module-desc">{escape_html(banner_desc)}</p>
</div>
""")
            if mod == "Module 2":
                setup_code = "".join(nb2['cells'][1]['source']).strip()
                html.append(f"""
<div class="question-card" style="margin-bottom: 14px;">
  <div class="q-title-bar">
    <span class="q-pill">SETUP</span>
    <span class="q-name">Module Environment &amp; Library Imports</span>
  </div>
  <div class="code-container" style="margin: 6px 12px 8px 12px;">
    <div class="code-header"><span class="lang-tag">&lt;/&gt; Python 3</span></div>
    <pre class="code-block highlight"><code>{highlight_code(setup_code)}</code></pre>
  </div>
</div>
""")

        html.append(f"""
<div class="exp-header-bar">
  <div class="exp-num-badge">EXPERIMENT {exp['num']:02d} &bull; {escape_html(exp['module'].upper())}</div>
  <div class="exp-title-text">{escape_html(exp['title'])}</div>
</div>
""")

        if exp['type'] == "single_step":
            for q_idx, (md_c, code_c) in enumerate(exp['items'], 1):
                raw_md = "".join(md_c['source']).strip()
                lines = raw_md.split("\n")
                raw_title = lines[0] if lines else f"Question {q_idx}"
                clean_title = clean_question_title(raw_title)
                desc = "\n".join(lines[1:]).strip() if len(lines) > 1 else ""
                
                code_str = "".join(code_c['source']).strip()
                text_out, imgs = extract_cell_output(code_c)
                
                html.append(f"""
<div class="question-card">
  <div class="q-title-bar">
    <span class="q-pill">Q{q_idx}</span>
    <span class="q-name">{escape_html(clean_title)}</span>
  </div>
""")
                if desc:
                    html.append(f'<div class="q-desc-box">{format_markdown(desc)}</div>')
                
                html.append(render_step("", code_str, text_out, imgs))
                html.append('</div>')

        elif exp['type'] == "multi_step":
            raw_md = "".join(exp['md_cell']['source']).strip()
            lines = raw_md.split("\n")
            raw_title = lines[0] if lines else exp['title']
            clean_title = clean_question_title(raw_title)
            desc = "\n".join(lines[1:]).strip() if len(lines) > 1 else ""
            
            html.append(f"""
<div class="question-card multi-step-card">
  <div class="q-title-bar">
    <span class="q-pill">PRACTICAL</span>
    <span class="q-name">{escape_html(clean_title)}</span>
  </div>
""")
            if desc:
                html.append(f'<div class="q-desc-box">{format_markdown(desc)}</div>')
                
            for step_idx, code_c in enumerate(exp['code_cells'], 1):
                code_str = "".join(code_c['source']).strip()
                step_title = extract_step_title(code_str, step_idx)
                text_out, imgs = extract_cell_output(code_c)
                html.append(render_step(step_title, code_str, text_out, imgs))
                
            html.append('</div>')

    html.append("""
</body>
</html>
""")
    return "\n".join(html)

def cdp_render_pdf(html_str, output_pdf):
    proc = subprocess.Popen([
        'google-chrome',
        '--headless=new',
        '--disable-gpu',
        '--no-sandbox',
        '--remote-allow-origins=*',
        '--remote-debugging-port=9222'
    ], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    time.sleep(1.0)
    
    try:
        req = urllib.request.Request('http://localhost:9222/json/new', method='PUT')
        target = json.loads(urllib.request.urlopen(req).read())
        ws = websocket.create_connection(target['webSocketDebuggerUrl'])
        
        data_url = 'data:text/html;base64,' + base64.b64encode(html_str.encode()).decode()
        ws.send(json.dumps({'id': 1, 'method': 'Page.navigate', 'params': {'url': data_url}}))
        json.loads(ws.recv())
        time.sleep(1.0) # Ensure full layout and images loaded
        
        pdf_params = {
            'displayHeaderFooter': True,
            'headerTemplate': '<div style=\"font-size: 7.5pt; width: 100%; text-align: right; padding-right: 12mm; color: #64748b; font-family: -apple-system, sans-serif;\">Python Programming Laboratory Record &bull; SEM V &bull; AY 2026-2027</div>',
            'footerTemplate': '<div style=\"font-size: 8pt; width: 100%; text-align: center; color: #475569; font-family: -apple-system, sans-serif; font-weight: 600;\">Page <span class=\"pageNumber\"></span> of <span class=\"totalPages\"></span></div>',
            'printBackground': True,
            'preferCSSPageSize': True
        }
        ws.send(json.dumps({'id': 2, 'method': 'Page.printToPDF', 'params': pdf_params}))
        while True:
            resp = json.loads(ws.recv())
            if resp.get('id') == 2:
                with open(output_pdf, 'wb') as f:
                    f.write(base64.b64decode(resp['result']['data']))
                break
        ws.close()
        print(f"Rendered {output_pdf} successfully via Chrome CDP!")
    finally:
        proc.terminate()
        proc.wait()

def detect_experiment_pages(pdf_path, num_experiments):
    info_res = subprocess.run(["pdfinfo", pdf_path], capture_output=True, text=True, check=True)
    pages = 1
    for line in info_res.stdout.split("\n"):
        if line.startswith("Pages:"):
            pages = int(line.split(":")[1].strip())
            break
            
    print(f"Total pages in {pdf_path}: {pages}")
    
    exp_pages = {}
    for p in range(1, pages + 1):
        txt_res = subprocess.run(["pdftotext", "-f", str(p), "-l", str(p), pdf_path, "-"], capture_output=True, text=True, check=True)
        content = txt_res.stdout
        for exp_num in range(1, num_experiments + 1):
            target = f"EXPERIMENT {exp_num:02d}"
            if target in content and exp_num not in exp_pages:
                exp_pages[exp_num] = p
                print(f"Found {target} on Page {p}")
                
    return exp_pages

if __name__ == "__main__":
    print("=== PASS 1: Rendering PDF for exact page discovery ===")
    html_pass1 = generate_html(experiments)
    cdp_render_pdf(html_pass1, "temp_pass1.pdf")
    
    detected = detect_experiment_pages("temp_pass1.pdf", len(experiments))
    for exp in experiments:
        num = exp["num"]
        if num in detected:
            exp["page"] = detected[num]
            
    print("=== PASS 2: Re-rendering with verified page numbers ===")
    final_html = generate_html(experiments)
    with open("Python_Lab_Manual_Record.html", "w") as f:
        f.write(final_html)
        
    final_pdf = "Python_Programming_Lab_Record.pdf"
    cdp_render_pdf(final_html, final_pdf)
    
    final_detected = detect_experiment_pages(final_pdf, len(experiments))
    print("=== FINAL VERIFICATION TABLE ===")
    all_match = True
    for exp in experiments:
        num = exp["num"]
        expected = exp["page"]
        actual = final_detected.get(num, -1)
        status = "MATCH" if expected == actual else f"MISMATCH ({expected} != {actual})"
        if expected != actual:
            all_match = False
        print(f"Exp {num:02d}: {exp['title'][:35]:35s} | Index={expected:2d} | PDF Page={actual:2d} -> {status}")
        
    print(f"\nFinal Result: All Index Page Numbers Match 100%: {all_match}")
    os.remove("temp_pass1.pdf")

