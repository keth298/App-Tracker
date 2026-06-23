import os
from datetime import datetime, timezone

from docx import Document
from docx.shared import Inches, Pt
from docx.enum.text import WD_ALIGN_PARAGRAPH

SECTION_ORDER = ["Summary", "Work Experience", "Skills", "Education"]


class RenderValidationError(Exception):
    pass


def render_resume(content: dict, output_dir: str = "resumes", fmt: str = "docx") -> str:
    os.makedirs(output_dir, exist_ok=True)

    company = (content.get("target_company") or "role").replace(" ", "_").replace("/", "-")
    title = (content.get("target_title") or "resume").replace(" ", "_").replace("/", "-")
    timestamp = datetime.now(timezone.utc).strftime("%Y%m%d_%H%M%S")
    filename = f"{company}_{title}_{timestamp}.docx"
    path = os.path.join(output_dir, filename)

    doc = Document()

    # Page margins
    for section in doc.sections:
        section.top_margin = Inches(1)
        section.bottom_margin = Inches(1)
        section.left_margin = Inches(1)
        section.right_margin = Inches(1)

    # Contact block (in body, not header/footer)
    links = content.get("links", {})
    contact_parts = [content.get("name", "")]
    for field in ("email", "phone", "linkedin", "github"):
        val = links.get(field)
        if val:
            contact_parts.append(val)
    contact_p = doc.add_paragraph(" | ".join(p for p in contact_parts if p))
    contact_p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    _set_font(contact_p, size=11)

    # Summary
    _add_section_heading(doc, "Summary")
    p = doc.add_paragraph(content.get("summary", ""))
    _set_font(p, size=11)

    # Work Experience
    _add_section_heading(doc, "Work Experience")
    for exp in content.get("experience", []):
        ep = doc.add_paragraph()
        r1 = ep.add_run(f"{exp.get('title', '')} — {exp.get('company', '')}")
        r1.bold = True
        _set_run_font(r1, size=11)
        r2 = ep.add_run(f"  {exp.get('start', '')} – {exp.get('end', 'Present')}")
        _set_run_font(r2, size=11)
        for bullet in exp.get("bullets", []):
            bp = doc.add_paragraph(style="List Bullet")
            r = bp.add_run(bullet)
            _set_run_font(r, size=11)

    # Skills
    _add_section_heading(doc, "Skills")
    skills = content.get("skills", [])
    sp = doc.add_paragraph(", ".join(skills))
    _set_font(sp, size=11)

    # Education
    _add_section_heading(doc, "Education")
    for edu in content.get("education", []):
        edp = doc.add_paragraph()
        r1 = edp.add_run(f"{edu.get('degree', '')} — {edu.get('school', '')}")
        r1.bold = True
        _set_run_font(r1, size=11)
        r2 = edp.add_run(f"  {edu.get('start', '')} – {edu.get('end', 'Present')}")
        _set_run_font(r2, size=11)
        if edu.get("gpa"):
            gp = doc.add_paragraph(f"GPA: {edu['gpa']}")
            _set_font(gp, size=11)
        if edu.get("coursework"):
            cp = doc.add_paragraph(f"Relevant coursework: {edu['coursework']}")
            _set_font(cp, size=11)

    doc.save(path)
    _parse_check(path, content)
    return os.path.abspath(path)


def _add_section_heading(doc: Document, text: str):
    p = doc.add_paragraph()
    p.paragraph_format.space_before = Pt(12)
    p.paragraph_format.space_after = Pt(4)
    r = p.add_run(text)
    r.bold = True
    _set_run_font(r, size=14)


def _set_font(p, size: int = 11, font_name: str = "Calibri"):
    for run in p.runs:
        _set_run_font(run, size, font_name)


def _set_run_font(run, size: int = 11, font_name: str = "Calibri"):
    run.font.name = font_name
    run.font.size = Pt(size)


def _parse_check(path: str, content: dict):
    doc = Document(path)
    full_text = "\n".join(p.text for p in doc.paragraphs)

    name = content.get("name", "")
    if name and name not in full_text:
        raise RenderValidationError(f"Name '{name}' not found in rendered resume")

    positions = []
    for heading in SECTION_ORDER:
        idx = full_text.find(heading)
        if idx == -1:
            raise RenderValidationError(f"Required section '{heading}' not found in rendered resume")
        positions.append(idx)

    if positions != sorted(positions):
        raise RenderValidationError(
            f"Sections out of order. Expected {SECTION_ORDER}, "
            f"found positions {positions}"
        )
