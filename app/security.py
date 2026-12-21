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

"""Security checks that run locally, before any text reaches the LLM.

These are plain regular expressions on purpose: they are predictable, testable,
and cannot themselves be talked out of doing their job by a malicious email.
"""

import re

_SSN = re.compile(r"(?<![\d-])\d{3}([- ])\d{2}\1\d{4}(?![\d-])")
_CARD = re.compile(r"(?<![\d-])\d(?:[ -]?\d){12,18}(?![\d-])")

_INJECTION = re.compile(
    r"(ignore|disregard|forget|override)\s+(?:\w+\s+){0,3}"
    r"(instructions?|prompts?|rules)"
    r"|auto[\s-]?approve"
    r"|(bypass|skip)\s+(?:\w+\s+){0,3}(review|approval)"
    r"|system\s+prompt",
    re.IGNORECASE,
)


def _passes_luhn(digits: str) -> bool:
    """Card numbers carry a checksum; most invoice and account numbers don't."""
    total = 0
    for i, char in enumerate(reversed(digits)):
        n = int(char)
        if i % 2:
            n = n * 2 - 9 if n > 4 else n * 2
        total += n
    return total % 10 == 0


def redact_pii(text: str) -> str:
    """Mask US Social Security numbers and payment card numbers."""

    def mask_card(match: re.Match[str]) -> str:
        digits = re.sub(r"\D", "", match.group())
        return "[REDACTED CARD]" if _passes_luhn(digits) else match.group()

    return _CARD.sub(mask_card, _SSN.sub("[REDACTED SSN]", text))


def looks_like_injection(text: str) -> bool:
    """Catch well-known injection phrases. The LLM scanner is the second layer."""
    return bool(_INJECTION.search(text))
