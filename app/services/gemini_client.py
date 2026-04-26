from __future__ import annotations

import json

import httpx

from app.config import Settings
from app.models import ClassificationResult, RedditPost


PROMPT_TEMPLATE = """You are a Reddit opportunity detector. Analyze this Reddit post and decide if it's a genuine opportunity to add value through a comment, for someone who has an interactive Claude Code guide.

An opportunity exists when the post is about:
- How to use Claude Code or AI coding tools
- Struggling with coding workflow or developer productivity
- Indie hacker / developer productivity tips or systems

Post subreddit: {subreddit}
Post title: {title}
Post body: {body}

Respond ONLY with valid JSON, no markdown, no explanation:
{{
  "is_opportunity": true or false,
  "reason": "one sentence explaining why",
  "suggested_angle": "one sentence on what value I could add in a comment"
}}"""


class GeminiClient:
    def __init__(self, settings: Settings) -> None:
        self.settings = settings
        self.endpoint = (
            "https://generativelanguage.googleapis.com/v1beta/models/"
            f"{settings.gemini_model}:generateContent"
        )

    async def classify_post(self, post: RedditPost) -> ClassificationResult:
        prompt = PROMPT_TEMPLATE.format(
            subreddit=post.subreddit,
            title=post.title.strip(),
            body=self._truncate_text((post.body or "").strip()),
        )
        payload = {
            "contents": [{"parts": [{"text": prompt}]}],
            "generationConfig": {
                "temperature": 0.2,
                "responseMimeType": "application/json",
            },
        }
        headers = {"x-goog-api-key": self.settings.gemini_api_key}
        async with httpx.AsyncClient(timeout=30.0) as client:
            response = await client.post(self.endpoint, headers=headers, json=payload)
            response.raise_for_status()

        data = response.json()
        text = self._extract_text(data)
        parsed = self._parse_json(text)
        return ClassificationResult(
            is_opportunity=bool(parsed.get("is_opportunity", False)),
            reason=str(parsed.get("reason", "")).strip(),
            suggested_angle=str(parsed.get("suggested_angle", "")).strip(),
        )

    @staticmethod
    def _extract_text(data: dict[str, object]) -> str:
        candidates = data.get("candidates", [])
        if not candidates:
            raise ValueError("Gemini returned no candidates.")

        content = candidates[0].get("content", {})
        parts = content.get("parts", [])
        if not parts:
            raise ValueError("Gemini response did not include text parts.")

        text = parts[0].get("text", "")
        if not text:
            raise ValueError("Gemini response text was empty.")
        return str(text)

    @staticmethod
    def _parse_json(text: str) -> dict[str, object]:
        cleaned = text.strip()
        if cleaned.startswith("```"):
            cleaned = cleaned.strip("`")
            cleaned = cleaned.replace("json", "", 1).strip()

        start = cleaned.find("{")
        end = cleaned.rfind("}")
        if start == -1 or end == -1:
            raise ValueError(f"Gemini did not return valid JSON: {text}")

        return json.loads(cleaned[start : end + 1])

    def _truncate_text(self, value: str) -> str:
        if len(value) <= self.settings.max_post_body_chars:
            return value
        return value[: self.settings.max_post_body_chars].rstrip() + "..."
