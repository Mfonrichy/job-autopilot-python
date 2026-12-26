"""Build an ATS-safe, single-column DOCX CV from a profile dict."""
import re
from pathlib import Path
from docx import Document
from docx.shared import Pt, Inches, RGBColor
from docx.enum.text import WD_ALIGN_PARAGRAPH

def tailored_headline_and_summary(profile, title, description):
    """Keyword-based focus selection. Only facts from the profile are used."""
    text=(title+" "+description).lower()
    if any(k in text for k in ["data","analyst","qa","research"]): focus="Data"
    elif any(k in text for k in ["operations","project","coordinator"]): focus="Operations"
    else: focus="AI"
    return profile.get("headline_base",""), profile.get("summary_base",""), focus

def build_cv(profile, title, company, description, out_dir="/tmp"):
    headline,summary,focus=tailored_headline_and_summary(profile,title,description)
    safe=lambda s: re.sub(r"[^A-Za-z0-9 ]+","",s).strip()[:40]
    filename=f"{profile.get('name','Candidate')} - {safe(title)} - {safe(company)}.docx"
    path=Path(out_dir)/filename
    doc=Document()
    for section in doc.sections:
        section.top_margin=Inches(0.5); section.bottom_margin=Inches(0.5)
        section.left_margin=Inches(0.6); section.right_margin=Inches(0.6)
    style=doc.styles["Normal"]; style.font.name="Calibri"; style.font.size=Pt(10)
    def heading(text):
        p=doc.add_paragraph(); r=p.add_run(text); r.bold=True; r.font.all_caps=True
        r.font.color.rgb=RGBColor(0x1F,0x3A,0x5F); return p
    p=doc.add_paragraph(); p.alignment=WD_ALIGN_PARAGRAPH.CENTER
    r=p.add_run(profile.get("name","")); r.bold=True; r.font.size=Pt(16)
    p=doc.add_paragraph(); p.alignment=WD_ALIGN_PARAGRAPH.CENTER; p.add_run(profile.get("contact",""))
    p=doc.add_paragraph(); p.alignment=WD_ALIGN_PARAGRAPH.CENTER
    r=p.add_run(headline); r.bold=True
    heading("Professional Summary"); doc.add_paragraph(summary)
    heading("Skills")
    for group,skills in profile.get("skills_groups",{}).items():
        value=", ".join(skills) if isinstance(skills,list) else skills
        doc.add_paragraph(f"{group}: {value}",style="List Bullet")
    for label,key in [("Experience","experience"),("Projects","projects"),("Education","education")]:
        if profile.get(key):
            heading(label)
            for item in profile[key]:
                doc.add_paragraph(str(item),style="List Bullet")
    if profile.get("certifications"):
        heading("Certifications")
        for cert in profile["certifications"]: doc.add_paragraph(cert,style="List Bullet")
    doc.save(path)
    return str(path),focus
