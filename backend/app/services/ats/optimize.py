import logging

from docx import Document

from ...config import settings
from .extract import extract_requirements
from .render import render_resume
from .score import score_resume
from .tailor import tailor_resume, _fallback_content

logger = logging.getLogger(__name__)


def _docx_to_text(path: str) -> str:
    doc = Document(path)
    return "\n".join(p.text for p in doc.paragraphs)


async def build_tailored_resume(
    profile,
    jd_text: str,
    output_dir: str = "resumes",
) -> dict:
    try:
        requirements = await extract_requirements(jd_text)
    except Exception as e:
        logger.warning(f"[optimize] extract failed: {e}. Falling back to plain profile.")
        return _render_fallback(profile, output_dir)

    missing: list[str] = []
    content = None
    score = None
    file_path = None

    for iteration in range(settings.ats_max_iters):
        try:
            content = await tailor_resume(profile, requirements, missing)
        except Exception as e:
            logger.warning(f"[optimize] tailor failed (iter {iteration}): {e}")
            break

        # Inject contact fields the LLM doesn't have directly
        content["links"].setdefault("email", profile.email or "")
        content["links"].setdefault("phone", profile.phone or "")

        try:
            file_path = render_resume(content, output_dir=output_dir, fmt=settings.resume_format)
            resume_text = _docx_to_text(file_path)
            result = score_resume(resume_text, requirements)
            score = result["score"]
            missing = result["missing"]
        except Exception as e:
            logger.warning(f"[optimize] render/score failed (iter {iteration}): {e}")
            break

        logger.info(f"[optimize] iter={iteration} score={score} missing={missing}")

        if score is not None and score >= settings.ats_target:
            break

    if file_path is None or content is None:
        return _render_fallback(profile, output_dir)

    gaps = content.get("gaps", [])
    return {
        "content": content,
        "score": score,
        "missing": missing,
        "gaps": gaps,
        "file_path": file_path,
    }


def _render_fallback(profile, output_dir: str) -> dict:
    content = _fallback_content(profile)
    content["links"].setdefault("email", profile.email or "")
    content["links"].setdefault("phone", profile.phone or "")
    try:
        file_path = render_resume(content, output_dir=output_dir, fmt=settings.resume_format)
    except Exception as e:
        logger.error(f"[optimize] fallback render failed: {e}")
        file_path = ""
    return {
        "content": content,
        "score": None,
        "missing": [],
        "gaps": [],
        "file_path": file_path,
    }
