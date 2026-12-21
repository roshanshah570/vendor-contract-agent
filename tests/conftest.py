# Copyright 2026 Google LLC
#
# Licensed under the Apache License, Version 2.0 (the "License");
# you may not use this file except in compliance with the License.
# You may obtain a copy of the License at
#
#     https://www.apache.org/licenses/LICENSE-2.0
#
# Unless required by applicable law or agreed to in writing, software
# distributed under the License is distributed on an "AS IS" BASIS,
# WITHOUT WARRANTIES OR CONDITIONS OF ANY KIND, either express or implied.
# See the License for the specific language governing permissions and
# limitations under the License.

"""Runs the real workflow with a scripted model, so tests need no API key."""

import json
import os
from collections.abc import AsyncGenerator

os.environ["GOOGLE_API_KEY"] = "test-key-not-real"
os.environ["GOOGLE_GENAI_USE_VERTEXAI"] = "False"
os.environ.pop("GOOGLE_CLOUD_PROJECT", None)

import pytest
from google.adk.models import Gemini, LlmRequest, LlmResponse
from google.genai import types


class FakeGemini:
    """Answers each step of the workflow and records what it was sent."""

    def __init__(self, terms: dict) -> None:
        self.terms = terms
        self.llm_flags_injection = False
        self.seen: list[str] = []

    def reply_to(self, request: LlmRequest) -> str:
        sent = " ".join(
            part.text or ""
            for content in request.contents
            for part in content.parts or []
        )
        self.seen.append(sent)
        system = str(request.config.system_instruction)
        if "security scanner" in system:
            return json.dumps(
                {"has_injection": self.llm_flags_injection, "clean_text": sent}
            )
        if "contract analyst" in system:
            return json.dumps(self.terms)
        return "Hello, we would like to reduce our plan to 5 seats."


TERMS = {
    "vendor_name": "BrightDesk",
    "renewal_date": "2027-03-01",
    "auto_renewal_clause": True,
    "annual_price": 10000.0,
    "notice_period_days": 60,
    "usage_known": True,
    "usage_tier": "Enterprise, 50 seats",
    "flagged_savings_opportunity": 9000.0,
    "summary": "Paying for 50 seats and using 5.",
}


@pytest.fixture
def gemini(monkeypatch: pytest.MonkeyPatch) -> FakeGemini:
    fake = FakeGemini(dict(TERMS))

    async def generate(
        self: Gemini, llm_request: LlmRequest, stream: bool = False
    ) -> AsyncGenerator[LlmResponse, None]:
        text = fake.reply_to(llm_request)
        yield LlmResponse(
            content=types.Content(role="model", parts=[types.Part(text=text)])
        )

    monkeypatch.setattr(Gemini, "generate_content_async", generate)
    return fake
