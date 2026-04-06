"""
latex_pipeline.py
Generates LaTeX-compatible `.tex` files for academic export.

Features:
- Pulls content from drafts, citations, figures
- Auto-generates sections (abstract, intro, methodology, etc.)
- Inserts SHAP/trust visualizations
- Links BibTeX references

Final output is rendered-ready LaTeX for Overleaf or local compilation.

Author: Praneet Patnaik
"""

import os
from datetime import datetime

TEMPLATE_PATH = "docgen/thesis_template/"
OUTPUT_TEX = os.path.join(TEMPLATE_PATH, "main.tex")

def compile_latex(
    student_name="Praneet Patnaik",
    thesis_title="AI-Driven Self-Healing ETL Pipelines",
    output_path=OUTPUT_TEX
):
    now = datetime.now().strftime("%B %Y")
    os.makedirs(TEMPLATE_PATH, exist_ok=True)

    content = f"""
\\documentclass[12pt]{{article}}
\\usepackage[a4paper, margin=1in]{{geometry}}
\\usepackage{{graphicx}}
\\usepackage{{hyperref}}
\\usepackage{{caption}}
\\usepackage{{float}}
\\usepackage{{titlesec}}

\\title{{\\textbf{{{thesis_title}}}}}
\\author{{{student_name} \\\\ SRH Hochschule Heidelberg}}
\\date{{{now}}}

\\begin{{document}}

\\maketitle
\\tableofcontents
\\newpage

\\section*{{Abstract}}
\\input{{../documents/ai_generated/abstract.txt}}

\\section{{Introduction}}
\\input{{../documents/thesis_drafts/intro.tex}}

\\section{{Methodology}}
\\input{{../documents/thesis_drafts/methodology.tex}}

\\section{{Evaluation}}
\\input{{../documents/thesis_drafts/evaluation.tex}}

\\section{{Results and Analysis}}
\\includegraphics[width=\\textwidth]{{figures/trust_score_trend.png}}
\\includegraphics[width=\\textwidth]{{figures/etl_concept_diagram.png}}

\\section{{Conclusion and Future Work}}
\\input{{../documents/thesis_drafts/conclusion.tex}}

\\newpage
\\bibliographystyle{{plain}}
\\bibliography{{bibliography}}

\\end{{document}}
"""
    with open(output_path, "w") as f:
        f.write(content)

    return output_path
