import json
import os
import subprocess
import copy
from generate_final_lab_record import experiments, generate_html, cdp_render_pdf, detect_experiment_pages

for mod_num in [1, 2, 3, 4]:
    mod_name = f"Module {mod_num}"
    mod_exps = copy.deepcopy([exp for exp in experiments if exp["module"] == mod_name])
    
    print(f"Generating PDF for {mod_name} ({len(mod_exps)} experiments)...")
    
    # Pass 1
    html_p1 = generate_html(mod_exps)
    temp_pdf = f"temp_mod{mod_num}.pdf"
    cdp_render_pdf(html_p1, temp_pdf)
    
    detected = detect_experiment_pages(temp_pdf, len(experiments))
    for exp in mod_exps:
        num = exp["num"]
        if num in detected:
            exp["page"] = detected[num]
            
    # Pass 2
    final_mod_html = generate_html(mod_exps)
    out_pdf = f"Module{mod_num}_Lab_Record.pdf"
    cdp_render_pdf(final_mod_html, out_pdf)
    
    if os.path.exists(temp_pdf):
        os.remove(temp_pdf)
    print(f"Completed {out_pdf}!")

print("All individual module PDFs generated successfully!")
