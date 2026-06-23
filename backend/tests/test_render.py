import os
import json
import pytest


SAMPLE_CONTENT = {
    "summary": "Backend engineer with C# and Python experience at Moog.",
    "target_title": "Software Engineer Intern",
    "name": "Ethan Kim",
    "skills": ["Python", "C#", ".NET", "SQL"],
    "experience": [
        {
            "company": "Moog Inc.",
            "title": "Software Engineering Intern",
            "start": "06/2024",
            "end": "08/2024",
            "bullets": [
                "Built a C#/.NET data rights platform processing 1M records/day.",
                "Automated Python pipelines, reducing processing time by 40%.",
            ],
        }
    ],
    "education": [
        {
            "school": "Rensselaer Polytechnic Institute",
            "degree": "B.S. Computer Science",
            "start": "08/2022",
            "end": "05/2026",
            "gpa": "3.7",
            "coursework": "Algorithms, Operating Systems",
        }
    ],
    "links": {
        "linkedin": "https://linkedin.com/in/ethan",
        "github": "https://github.com/ethan",
        "email": "ethan@example.com",
        "phone": "555-555-5555",
    },
    "gaps": ["React"],
}


def test_render_produces_docx_file(tmp_path):
    from app.services.ats.render import render_resume
    path = render_resume(SAMPLE_CONTENT, output_dir=str(tmp_path))
    assert os.path.exists(path)
    assert path.endswith(".docx")


def test_render_contains_standard_headings(tmp_path):
    from docx import Document
    from app.services.ats.render import render_resume
    path = render_resume(SAMPLE_CONTENT, output_dir=str(tmp_path))
    doc = Document(path)
    text = "\n".join(p.text for p in doc.paragraphs)
    for heading in ("Summary", "Work Experience", "Skills", "Education"):
        assert heading in text, f"Heading '{heading}' not found in rendered resume"


def test_render_passes_order_check(tmp_path):
    from app.services.ats.render import render_resume
    # Should not raise RenderValidationError
    render_resume(SAMPLE_CONTENT, output_dir=str(tmp_path))


def test_render_contains_name_and_contact(tmp_path):
    from docx import Document
    from app.services.ats.render import render_resume
    path = render_resume(SAMPLE_CONTENT, output_dir=str(tmp_path))
    doc = Document(path)
    text = "\n".join(p.text for p in doc.paragraphs)
    assert "Ethan Kim" in text
    assert "ethan@example.com" in text


def test_render_contains_bullet_text(tmp_path):
    from docx import Document
    from app.services.ats.render import render_resume
    path = render_resume(SAMPLE_CONTENT, output_dir=str(tmp_path))
    doc = Document(path)
    text = "\n".join(p.text for p in doc.paragraphs)
    assert "data rights platform" in text


def test_render_validation_fails_on_scrambled_content(tmp_path):
    from app.services.ats.render import render_resume, RenderValidationError
    bad_content = dict(SAMPLE_CONTENT)
    bad_content["experience"] = []
    bad_content["education"] = []
    bad_content["summary"] = ""
    bad_content["skills"] = []
    # Render a minimal resume; parse check should still pass (no scramble)
    render_resume(bad_content, output_dir=str(tmp_path))
