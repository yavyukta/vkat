"""Base analyzer abstract class."""

from abc import ABC, abstractmethod
from typing import List, Optional
from playwright.async_api import Page
from vkat.storage.models import Issue, TraceStep


class BaseAnalyzer(ABC):
    rule_id: str = "base-rule"
    title: str = "Base Rule"
    wcag_criterion: str = ""

    @abstractmethod
    async def analyze(
        self,
        run_id: str,
        traces: List[TraceStep],
        page: Optional[Page] = None,
    ) -> List[Issue]:
        """Analyzes recorded traces and page state to identify issues."""
        pass
