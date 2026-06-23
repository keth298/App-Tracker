"""Playwright-based auto-submission for Greenhouse and Lever simple forms."""
import json
import logging
from datetime import date
from typing import Optional

logger = logging.getLogger(__name__)

_GUARD_REASONS = {
    "login": "Login wall detected",
    "captcha": "CAPTCHA detected",
    "eeo": "EEO fields present",
    "work_auth": "Work-authorization question present",
    "clearance": "Clearance checkbox present",
}

_GREENHOUSE_SUCCESS = ("/confirmation", "thank you", "application submitted", "application received")
_LEVER_SUCCESS = ("thank-you", "thank you", "application submitted", "application received")


def _detect_board(url: str) -> Optional[str]:
    if not url:
        return None
    url_lower = url.lower()
    if "greenhouse.io" in url_lower or "boards.greenhouse.io" in url_lower:
        return "greenhouse"
    if "lever.co" in url_lower:
        return "lever"
    return None


async def _check_guards(page) -> Optional[str]:
    """Return a guard key if the page should block submission, else None."""
    content = (await page.content()).lower()
    url = page.url.lower()

    if "sign in" in content or ("log in" in content and "password" in content):
        return "login"

    if "captcha" in content or "recaptcha" in content or "hcaptcha" in content:
        return "captcha"

    eeo_phrases = ["equal employment opportunity", "race/ethnicity", "veteran status", "disability status"]
    if any(p in content for p in eeo_phrases):
        return "eeo"

    # Work-auth and clearance: scope to form label text only to avoid false positives
    # from job description body that merely mentions these terms.
    label_texts = [
        (await el.text_content() or "").lower()
        for el in await page.query_selector_all("label, legend, .question-label, .field-label")
    ]
    label_blob = " ".join(label_texts)

    auth_phrases = ["authorized to work", "work authorization", "require sponsorship", "visa sponsorship required"]
    if any(p in label_blob for p in auth_phrases):
        return "work_auth"

    clearance_phrases = [
        "do you hold", "do you have a", "possess a", "current clearance",
        "active clearance", "security clearance level",
    ]
    if any(p in label_blob for p in clearance_phrases) and any(
        c in label_blob for c in ("secret", "top secret", "ts/sci", "clearance")
    ):
        return "clearance"

    return None


async def _submit_greenhouse(page, prefilled: dict, resume_path: Optional[str]) -> None:
    first_name = (prefilled.get("name") or "").split()[0] if prefilled.get("name") else ""
    last_name = " ".join((prefilled.get("name") or "").split()[1:]) if prefilled.get("name") else ""

    for sel, val in [
        ("#first_name", first_name),
        ("#last_name", last_name),
        ("#email", prefilled.get("email") or ""),
        ("#phone", prefilled.get("phone") or ""),
    ]:
        el = await page.query_selector(sel)
        if el:
            await el.fill(val)

    if resume_path:
        file_input = await page.query_selector("input[type='file']")
        if file_input:
            await file_input.set_input_files(resume_path)

    submit = await page.query_selector("input[type='submit'], button[type='submit']")
    if not submit:
        raise RuntimeError("No submit button found on Greenhouse form")
    await submit.click()
    await page.wait_for_load_state("networkidle", timeout=15000)

    final_url = page.url.lower()
    final_content = (await page.content()).lower()
    if not any(sig in final_url or sig in final_content for sig in _GREENHOUSE_SUCCESS):
        raise RuntimeError(f"Greenhouse submission unconfirmed (url={page.url})")


async def _submit_lever(page, prefilled: dict, resume_path: Optional[str]) -> None:
    for sel, val in [
        ("input[name='name']", prefilled.get("name") or ""),
        ("input[name='email']", prefilled.get("email") or ""),
        ("input[name='phone']", prefilled.get("phone") or ""),
    ]:
        el = await page.query_selector(sel)
        if el:
            await el.fill(val)

    if resume_path:
        file_input = await page.query_selector("input[type='file']")
        if file_input:
            await file_input.set_input_files(resume_path)

    submit = await page.query_selector("button[type='submit'], .submit-app-btn")
    if not submit:
        raise RuntimeError("No submit button found on Lever form")
    await submit.click()
    await page.wait_for_load_state("networkidle", timeout=15000)

    final_url = page.url.lower()
    final_content = (await page.content()).lower()
    if not any(sig in final_url or sig in final_content for sig in _LEVER_SUCCESS):
        raise RuntimeError(f"Lever submission unconfirmed (url={page.url})")


async def auto_submit(
    posting_url: str,
    prefilled_data: Optional[str],
    resume_path: Optional[str],
) -> dict:
    """
    Attempt auto-submission for Greenhouse/Lever simple forms.

    Returns {success, guard, board, error}.
    """
    board = _detect_board(posting_url)
    if board not in ("greenhouse", "lever"):
        return {"success": False, "guard": None, "board": board, "error": "Board not supported"}

    prefilled: dict = {}
    if prefilled_data:
        try:
            prefilled = json.loads(prefilled_data)
        except Exception:
            pass

    try:
        from playwright.async_api import async_playwright
    except ImportError:
        return {"success": False, "guard": None, "board": board, "error": "playwright not installed"}

    async with async_playwright() as pw:
        browser = None
        try:
            browser = await pw.chromium.launch(headless=True)
            context = await browser.new_context()
            page = await context.new_page()

            await page.goto(posting_url, timeout=20000, wait_until="domcontentloaded")

            guard = await _check_guards(page)
            if guard:
                return {"success": False, "guard": _GUARD_REASONS[guard], "board": board, "error": None}

            if board == "greenhouse":
                await _submit_greenhouse(page, prefilled, resume_path)
            else:
                await _submit_lever(page, prefilled, resume_path)

        except Exception as exc:
            logger.exception("submit error for %s", posting_url)
            return {"success": False, "guard": None, "board": board, "error": str(exc)}
        finally:
            if browser:
                await browser.close()

    return {"success": True, "guard": None, "board": board, "error": None}
