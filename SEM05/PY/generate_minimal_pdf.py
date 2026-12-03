import json
import re
import os
import subprocess
import time
import base64
import urllib.request
import websocket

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
        "title": "Lists, Tuples & String Manipulations (Q1 - Q8)",
        "type": "single_step",
        "items": [(nb1['cells'][i], nb1['cells'][i+1]) for i in range(1, 17, 2)],
        "page": 2
    },
    {
        "num": 2,
        "module": "Module 1",
        "title": "Student Management System - Dictionaries (Q1 - Q6)",
        "type": "single_step",
        "items": [(nb1['cells'][i], nb1['cells'][i+1]) for i in range(18, 30, 2)],
        "page": 5
    },
    {
        "num": 3,
        "module": "Module 1",
        "title": "Employee Management System - Dictionaries (Q1 - Q5)",
        "type": "single_step",
        "items": [(nb1['cells'][i], nb1['cells'][i+1]) for i in range(31, 41, 2)],
        "page": 7
    },
    {
        "num": 4,
        "module": "Module 1",
        "title": "File Handling Operations (Q1 - Q6)",
        "type": "single_step",
        "items": [(nb1['cells'][i], nb1['cells'][i+1]) for i in range(42, 54, 2)],
        "page": 9
    },
    # Module 2
    {
        "num": 5,
        "module": "Module 2",
        "title": "Bayes' Rule & Conditional Probability (Q1 - Q2)",
        "type": "single_step",
        "items": [(nb2['cells'][i], nb2['cells'][i+1]) for i in [3, 5]],
        "page": 17
    },
    {
        "num": 6,
        "module": "Module 2",
        "title": "Binomial Distribution (Q1 - Q3)",
        "type": "single_step",
        "items": [(nb2['cells'][i], nb2['cells'][i+1]) for i in [8, 10, 12]],
        "page": 18
    },
    {
        "num": 7,
        "module": "Module 2",
        "title": "Continuous Uniform Distribution (Q1 - Q3)",
        "type": "single_step",
        "items": [(nb2['cells'][i], nb2['cells'][i+1]) for i in [15, 17, 19]],
        "page": 20
    },
    {
        "num": 8,
        "module": "Module 2",
        "title": "Poisson Distribution (Q1 - Q3)",
        "type": "single_step",
        "items": [(nb2['cells'][i], nb2['cells'][i+1]) for i in [22, 24, 26]],
        "page": 22
    },
    {
        "num": 9,
        "module": "Module 2",
        "title": "Descriptive Statistics: Mean, Variance & Std Dev (Q1 - Q2)",
        "type": "single_step",
        "items": [(nb2['cells'][i], nb2['cells'][i+1]) for i in [29, 31]],
        "page": 24
    },
    # Module 3
    {
        "num": 10,
        "module": "Module 3",
        "title": "User-Defined Functions (Q1 - Q5)",
        "type": "single_step",
        "items": [(nb3['cells'][i], nb3['cells'][i+1]) for i in [2, 4, 6, 8, 10]],
        "page": 26
    },
    {
        "num": 11,
        "module": "Module 3",
        "title": "Student Academic Performance Analysis Using Graphs & Statistics",
        "type": "multi_step",
        "md_cell": nb3['cells'][13],
        "code_cells": nb3['cells'][14:20],
        "page": 32
    },
    {
        "num": 12,
        "module": "Module 3",
        "title": "Healthcare Data Analysis Using Statistical Graphs",
        "type": "multi_step",
        "md_cell": nb3['cells'][20],
        "code_cells": nb3['cells'][21:30],
        "page": 36
    },
    {
        "num": 13,
        "module": "Module 3",
        "title": "Temperature Analysis (NumPy)",
        "type": "multi_step",
        "md_cell": nb3['cells'][30],
        "code_cells": nb3['cells'][31:34],
        "page": 44
    },
    {
        "num": 14,
        "module": "Module 3",
        "title": "Matrix Operations with NumPy",
        "type": "single_step",
        "items": [(nb3['cells'][34], nb3['cells'][35])],
        "page": 46
    },
    {
        "num": 15,
        "module": "Module 3",
        "title": "Random Integers & Array Filtering with NumPy (Q5 - Q6)",
        "type": "single_step",
        "items": [(nb3['cells'][36], nb3['cells'][37]), (nb3['cells'][38], nb3['cells'][39])],
        "page": 48
    },
    {
        "num": 16,
        "module": "Module 3",
        "title": "Academic Dataset Cleaning and Preprocessing (15 Tasks)",
        "type": "multi_step",
        "md_cell": nb3['cells'][40],
        "code_cells": nb3['cells'][41:55],
        "page": 50
    },
    # Module 4
    {
        "num": 17,
        "module": "Module 4",
        "title": "Student Performance Analysis & Visualisation",
        "type": "multi_step",
        "md_cell": nb4['cells'][1],
        "code_cells": nb4['cells'][2:10],
        "page": 57
    },
    {
        "num": 18,
        "module": "Module 4",
        "title": "Employee Data Analysis & Visualisation",
        "type": "multi_step",
        "md_cell": nb4['cells'][10],
        "code_cells": nb4['cells'][11:18],
        "page": 63
    },
    {
        "num": 19,
        "module": "Module 4",
        "title": "Weather Data Correlation Heatmap",
        "type": "multi_step",
        "md_cell": nb4['cells'][18],
        "code_cells": nb4['cells'][19:23],
        "page": 69
    },
    {
        "num": 20,
        "module": "Module 4",
        "title": "Sales Data Correlation Analysis",
        "type": "multi_step",
        "md_cell": nb4['cells'][23],
        "code_cells": nb4['cells'][24:28],
        "page": 72
    },
    {
        "num": 21,
        "module": "Module 4",
        "title": "Iris Dataset Correlation Heatmap & Scatter Plot",
        "type": "multi_step",
        "md_cell": nb4['cells'][28],
        "code_cells": nb4['cells'][29:34],
        "page": 75
    }
]

def clean_question_title(raw_title):
    t = raw_title.strip()
    t = re.sub(r'^##\s*', '', t)
    return t.strip()

def extract_step_title(code_str, default_idx=1):
    lines = code_str.strip().split("\n")
    for l in lines:
        l_s = l.strip()
        if l_s.startswith("#"):
            cleaned = l_s.lstrip("#").strip()
            m = re.match(r'^(\d+)[\.:]\s*(.*)', cleaned)
            if m:
                return f"Task {m.group(1)}: {m.group(2).capitalize()}"
            return f"Task: {cleaned.capitalize()}"
    return f"Task {default_idx}: Code Execution"

def render_step(step_title, code_str, text_out, images):
    html = []
    html.append('<div class="step-container">')
    if step_title:
        html.append(f'<div class="step-title"><strong>{escape_html(step_title)}</strong></div>')
    
    html.append('<div class="label">Code:</div>')
    html.append(f'<pre class="code"><code>{escape_html(code_str)}</code></pre>')
    
    if text_out:
        html.append('<div class="label">Output:</div>')
        html.append(f'<pre class="output"><code>{escape_html(text_out)}</code></pre>')
        
    for img_b64 in images:
        html.append('<div class="plot-container">')
        html.append(f'<img src="data:image/png;base64,{img_b64}" class="plot-img" alt="Graph Output" />')
        html.append('</div>')
        
    html.append('</div>')
    return "\n".join(html)

def generate_minimal_html(experiments_list):
    html = []
    html.append(f"""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8">
<title>Python Lab Record</title>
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
    font-family: -apple-system, BlinkMacSystemFont, "Segoe UI", Roboto, Arial, sans-serif;
    color: #000000;
    font-size: 9.5pt;
    line-height: 1.4;
}}
.page-border {{
    position: fixed;
    top: -8mm;
    left: -6mm;
    right: -6mm;
    bottom: -8mm;
    border: 1px solid #000000;
    pointer-events: none;
    z-index: 9999;
}}
/* Index Page */
.index-page {{
    page-break-after: always;
    padding-top: 10px;
}}
.index-title {{
    text-align: center;
    font-size: 16pt;
    font-weight: bold;
    letter-spacing: 1px;
    margin-top: 0;
    margin-bottom: 20px;
    text-transform: uppercase;
}}
.index-table {{
    width: 100%;
    border-collapse: collapse;
    font-size: 8.5pt;
    margin-bottom: 20px;
}}
.index-table th {{
    border: 1px solid #000000;
    padding: 6px 8px;
    text-align: left;
    font-weight: bold;
    background-color: #f0f0f0;
}}
.index-table td {{
    border: 1px solid #000000;
    padding: 5px 8px;
    vertical-align: middle;
}}
.index-table tr:nth-child(even) {{
    background-color: #fafafa;
}}

/* Module Header */
.module-heading {{
    page-break-before: always;
    font-size: 15pt;
    font-weight: bold;
    margin-top: 0;
    margin-bottom: 15px;
    padding-bottom: 6px;
    border-bottom: 2px solid #000000;
}}
.module-heading.first {{
    page-break-before: auto;
}}

/* Experiment Header */
.exp-heading {{
    font-size: 11.5pt;
    font-weight: bold;
    margin-top: 18px;
    margin-bottom: 12px;
    padding-bottom: 4px;
    border-bottom: 1px solid #666666;
    color: #000000;
}}

/* Question Item */
.question-item {{
    margin-bottom: 18px;
    page-break-inside: avoid;
}}
.question-item.multi {{
    page-break-inside: auto;
}}
.q-title {{
    font-size: 10.5pt;
    font-weight: bold;
    margin-bottom: 4px;
    color: #000000;
}}
.q-desc {{
    font-size: 9pt;
    margin-bottom: 6px;
    color: #222222;
}}
.q-desc p {{
    margin: 2px 0;
}}
.q-desc ul, .q-desc ol {{
    margin: 3px 0;
    padding-left: 20px;
}}
.q-desc li {{
    margin-bottom: 2px;
}}

.step-container {{
    margin-bottom: 12px;
    page-break-inside: avoid;
}}
.step-title {{
    font-size: 9.5pt;
    font-weight: bold;
    margin-top: 6px;
    margin-bottom: 4px;
    color: #222222;
}}

.label {{
    font-size: 8.5pt;
    font-weight: bold;
    margin-top: 4px;
    margin-bottom: 2px;
    color: #333333;
}}

pre.code {{
    background-color: #fafafa;
    border: 1px solid #cccccc;
    padding: 8px 10px;
    margin: 0 0 6px 0;
    font-family: "Consolas", "Courier New", monospace;
    font-size: 8.2pt;
    line-height: 1.35;
    white-space: pre-wrap;
    word-break: break-all;
}}

pre.output {{
    background-color: #f4f4f4;
    border: 1px solid #cccccc;
    padding: 8px 10px;
    margin: 0 0 8px 0;
    font-family: "Consolas", "Courier New", monospace;
    font-size: 8pt;
    line-height: 1.3;
    white-space: pre-wrap;
    word-break: break-word;
}}

.plot-container {{
    text-align: center;
    margin: 8px 0 12px 0;
}}
.plot-img {{
    max-width: 80%;
    max-height: 80mm;
    height: auto;
    border: 1px solid #999999;
}}
</style>
</head>
<body>
<div class="page-border"></div>

<!-- PAGE 1: INDEX -->
<div class="index-page">
  <div class="index-title">INDEX</div>

  <table class="index-table">
    <thead>
      <tr>
        <th style="width: 8%; text-align: center;">S.No.</th>
        <th style="width: 16%;">Module</th>
        <th style="width: 64%;">Topic / Experiment</th>
        <th style="width: 12%; text-align: center;">Page No.</th>
      </tr>
    </thead>
    <tbody>
""")

    for exp in experiments_list:
        html.append(f"""      <tr>
        <td style="text-align: center;">{exp['num']}</td>
        <td>{escape_html(exp['module'])}</td>
        <td>{escape_html(exp['title'])}</td>
        <td style="text-align: center; font-weight: bold;">{exp.get('page', '__')}</td>
      </tr>""")

    html.append("""    </tbody>
  </table>
</div>
<!-- END PAGE 1 -->
""")

    current_mod = ""
    for exp in experiments_list:
        mod = exp['module']
        if mod != current_mod:
            current_mod = mod
            first_cls = " first" if mod == "Module 1" else ""
            if mod == "Module 1":
                banner_title = "Module 1 - Python Lab Questions (Lists, Tuples, Dictionaries, Files)"
            elif mod == "Module 2":
                banner_title = "Module 2 - Probability and Statistics Lab Questions"
            elif mod == "Module 3":
                banner_title = "Module 3 - Functions, Graphs and Statistics"
            elif mod == "Module 4":
                banner_title = "Module 4 - Data Analysis and Visualisation"

            html.append(f"""
<div class="module-heading{first_cls}">{escape_html(banner_title)}</div>
""")
            if mod == "Module 2":
                setup_code = "".join(nb2['cells'][1]['source']).strip()
                html.append(f"""
<div class="question-item" style="margin-bottom: 12px;">
  <div class="q-title">Setup / Imports</div>
  <pre class="code"><code>{escape_html(setup_code)}</code></pre>
</div>
""")

        html.append(f"""
<div class="exp-heading">EXPERIMENT {exp['num']:02d}: {escape_html(exp['title'])}</div>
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
<div class="question-item">
  <div class="q-title">{escape_html(clean_title)}</div>
""")
                if desc:
                    html.append(f'<div class="q-desc">{format_markdown(desc)}</div>')
                
                html.append(render_step("", code_str, text_out, imgs))
                html.append('</div>')

        elif exp['type'] == "multi_step":
            raw_md = "".join(exp['md_cell']['source']).strip()
            lines = raw_md.split("\n")
            raw_title = lines[0] if lines else exp['title']
            clean_title = clean_question_title(raw_title)
            desc = "\n".join(lines[1:]).strip() if len(lines) > 1 else ""
            
            html.append(f"""
<div class="question-item multi">
  <div class="q-title">{escape_html(clean_title)}</div>
""")
            if desc:
                html.append(f'<div class="q-desc">{format_markdown(desc)}</div>')
                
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
        time.sleep(1.0)
        
        # Simple minimal footer with just the page number, NO header
        pdf_params = {
            'displayHeaderFooter': True,
            'headerTemplate': '<div></div>',
            'footerTemplate': '<div style=\"font-size: 9pt; width: 100%; text-align: center; color: #000; font-family: sans-serif;\"><span class=\"pageNumber\"></span></div>',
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
            target = f"EXPERIMENT {exp_num:02d}:"
            if target in content and exp_num not in exp_pages:
                exp_pages[exp_num] = p
                print(f"Found Experiment {exp_num} on Page {p}")
                
    return exp_pages

if __name__ == "__main__":
    print("=== PASS 1: Minimal PDF generation for page discovery ===")
    html_pass1 = generate_minimal_html(experiments)
    cdp_render_pdf(html_pass1, "temp_minimal.pdf")
    
    detected = detect_experiment_pages("temp_minimal.pdf", len(experiments))
    for exp in experiments:
        num = exp["num"]
        if num in detected:
            exp["page"] = detected[num]
            
    print("=== PASS 2: Re-rendering with verified page numbers ===")
    final_html = generate_minimal_html(experiments)
    with open("Python_Lab_Manual_Minimal.html", "w") as f:
        f.write(final_html)
        
    final_pdf = "Python_Lab_Manual.pdf"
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
        print(f"Exp {num:02d}: {exp['title'][:40]:40s} | Index={expected:2d} | PDF Page={actual:2d} -> {status}")
        
    print(f"\nFinal Result: All Index Page Numbers Match 100%: {all_match}")
    os.remove("temp_minimal.pdf")

