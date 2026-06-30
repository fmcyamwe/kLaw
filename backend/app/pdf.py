"""PDF rendering utilities using headless Chromium."""

from __future__ import annotations

import asyncio
from typing import Optional

from playwright.async_api import Browser, Error as PlaywrightError, Page, async_playwright


class PDFRenderError(Exception):
    """Custom exception for PDF rendering errors with helpful messages."""

    pass


_playwright = None
_browser: Optional[Browser] = None
_init_lock = asyncio.Lock()  # Lock to prevent race condition during initialization


async def init_pdf_renderer() -> None:
    """Initialize the Playwright browser instance.

    Uses asyncio.Lock to prevent race conditions when multiple
    concurrent requests try to initialize the browser simultaneously.
    """
    global _playwright, _browser

    # Fast path: already initialized
    if _browser is not None:
        return

    # Use lock to prevent race condition during initialization
    async with _init_lock:
        # Double-check after acquiring lock
        if _browser is not None:
            return
        _playwright = await async_playwright().start()
        _browser = await _playwright.chromium.launch() #headless=True >>is default so no need to be explicit
        #print("\n 🤖 init_pdf_renderer...INITIALIZE \n", _browser)


async def close_pdf_renderer() -> None:
    """Close the Playwright browser instance."""
    global _playwright, _browser
    if _browser is not None:
        await _browser.close()
        _browser = None
    if _playwright is not None:
        await _playwright.stop()
        _playwright = None


async def render_pdf(
    url: str,
    page_size: str = "A4",
    selector: str = ".document-print",
    margins: Optional[dict] = None,
) -> bytes:
    """Render a URL to PDF bytes.

    Args:
        url: The URL to render (print route)
        page_size: Page size format - "A4" or "LETTER"
        selector: CSS selector to wait for before rendering (default: ".document-print")
        margins: Page margins dict with top/right/bottom/left in mm (applied to every page)

    Note:
        Margins are applied via Playwright's PDF margins, ensuring they appear
        on every page (not just the first page like HTML padding would).
    """
    if _browser is None:
        await init_pdf_renderer()
    assert _browser is not None

    # Map page size to Playwright format
    format_map = {
        "A4": "A4",
        "LETTER": "Letter",
    }
    pdf_format = format_map.get(page_size, "A4")

    # Use provided margins or defaults (applied to every page)
    if margins:
        pdf_margins = {
            "top": f"{margins.get('top', 10)}mm",
            "right": f"{margins.get('right', 10)}mm",
            "bottom": f"{margins.get('bottom', 10)}mm",
            "left": f"{margins.get('left', 10)}mm",
        }
    else:
        pdf_margins = {"top": "10mm", "right": "10mm", "bottom": "10mm", "left": "10mm"}

    page: Page = await _browser.new_page()
    try:
        #await page.goto(url, wait_until="networkidle")
        # "http://localhost:4200/preview" #bon no need to go back to same page hopefully 
        # #networkidle #prolly bad and better to use domcontentloaded? BUT since staying on same page does it work properly?...prolly not
        await page.goto(url, wait_until="networkidle") 
        ##umm is it headless or going to proper url that made it work?!? >>going to same page url but moot as prolly loads original page
        await page.wait_for_selector(selector)
        ## above error out with 
        # ##"PDF rendering failed: Page.wait_for_selector: Timeout 30000ms exceeded.\nCall log:\n  - waiting for locator(\".document-print\") to be visible\n"
        #umm below also works it seems
        #sel = page.locator(selector)
        #await sel.wait_for(state= 'visible')
        await page.evaluate("document.fonts.ready")
        #print(await page.evaluate("1 + 2")) # prints "3"
        pdf_bytes = await page.pdf(
            format=pdf_format,
            print_background=True,
            margin=pdf_margins,
        )
        #page.infer_model(model)
        return pdf_bytes  #just return?
    except PlaywrightError as e:
        error_msg = str(e)
        if "net::ERR_CONNECTION_REFUSED" in error_msg:
            # Extract the URL from the error message if possible
            raise PDFRenderError(
                f"Cannot connect to frontend for PDF generation. "
                f"Attempted URL: {url}. "
                f"Please ensure: 1) The frontend is running, "
                f"2) The FRONTEND_BASE_URL environment variable in the backend .env file "
                f"matches the URL where your frontend is accessible."
            ) from e
        raise PDFRenderError(f"PDF rendering failed: {error_msg}") from e
    finally:
        await page.close()
