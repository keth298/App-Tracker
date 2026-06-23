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


def _detect_board(url: str) -> Optional[str]:
    if not url:
        return None
    url_lower = url.lower()
    if "greenhouse.io" in url_lower or "boards.greenhouse.io" in url_lower:
        return "greenhouse"
    if "lever.co" in url_lower:
        return "lever"
    return None


def _check_guards(page_content: str) -> Optional[str]:
    low = page_content.lower()
    if "sign in" in low or "log in" in low or "login" in low:
        if "password" in low:
            return "login"
    if "captcha" in low or "recaptcha" in low or "hcaptcha" in low:
        return "captcha"
    eeo_phrases = ["equal employment opportunity", "race/ethnicity", "veteran status", "disability status"]
    if any(p in low for p in eeo_phrases):
        return "eeo"
    auth_phrases = ["authorized to work", "work authorization", "visa sponsorship required", "require sponsorship"]
    if any(p in low for p in auth_phrases):
        return "work_auth"
    clearance_phrases = ["security clearance", "clearance level", "secret clearance", "top secret"]
    if any(p in low for p in clearance_phrases):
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
    if submit:
        await submit.click()
        await page.wait_for_load_state("networkidle", timeout=15000)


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
    if submit:
        await submit.click()
        await page.wait_for_load_state("networkidle", timeout=15000)


async def auto_submit(
    posting_url: str,
    prefilled_data: Optional[str],
    resume_path: Optional[str],
) -> dict:
    """
    Attempt auto-submission for Greenhouse/Lever simple forms.

    Returns a dict with keys:
      - success: bool
      - guard: str | None  (reason submission was aborted)
      - board: str | None
      - error: str | None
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
        browser = await pw.chromium.launch(headless=True)
        context = await browser.new_context()
        page = await context.new_page()

        try:
            await page.goto(posting_url, timeout=20000, wait_until="domcontentloaded")
            content = await page.content()

            guard = _check_guards(content)
            if guard:
                await browser.close()
                return {"success": False, "guard": _GUARD_REASONS[guard], "board": board, "error": None}

            if board == "greenhouse":
                await _submit_greenhouse(page, prefilled, resume_path)
            else:
                await _submit_lever(page, prefilled, resume_path)

        except Exception as exc:
            await browser.close()
            logger.exception("submit error for %s", posting_url)
            return {"success": False, "guard": None, "board": board, "error": str(exc)}

        await browser.close()

    return {"success": True, "guard": None, "board": board, "error": None}
