"""Browser lifecycle manager for Playwright Chromium."""

from contextlib import asynccontextmanager
from typing import AsyncGenerator
from playwright.async_api import async_playwright, Browser, BrowserContext, Page


class BrowserManager:
    def __init__(self, headless: bool = True, slow_mo: int = 0):
        self.headless = headless
        self.slow_mo = slow_mo

    @asynccontextmanager
    async def get_page(self) -> AsyncGenerator[Page, None]:
        async with async_playwright() as p:
            browser: Browser = await p.chromium.launch(
                headless=self.headless,
                slow_mo=self.slow_mo,
                args=[
                    "--disable-blink-features=AutomationControlled",
                    "--no-sandbox",
                    "--disable-setuid-sandbox",
                ],
            )
            context: BrowserContext = await browser.new_context(
                viewport={"width": 1280, "height": 800},
                device_scale_factor=1,
            )
            page: Page = await context.new_page()
            try:
                yield page
            finally:
                await context.close()
                await browser.close()
