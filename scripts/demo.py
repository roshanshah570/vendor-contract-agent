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

"""Run one contract through the agent in the terminal.

uv run python -m scripts.demo                             # sample contract
uv run python -m scripts.demo samples/low_value.txt       # any text file
"""

import asyncio
import os
import sys
from pathlib import Path

from google.adk.runners import Runner
from google.adk.sessions import InMemorySessionService
from google.genai import types

from app.agent import app

DEFAULT_SAMPLE = Path(__file__).parent.parent / "samples" / "high_savings.txt"
USER, SESSION = "demo", "demo"


def decision_message(decision: str) -> types.Content:
    """Build the reply that resumes a workflow paused for approval."""
    return types.Content(
        role="user",
        parts=[
            types.Part(
                function_response=types.FunctionResponse(
                    id="approve_renegotiation",
                    name="adk_request_input",
                    response={"decision": decision},
                )
            )
        ],
    )


async def main() -> None:
    if not os.getenv("GOOGLE_API_KEY") and not os.getenv("GOOGLE_CLOUD_PROJECT"):
        sys.exit("No Gemini key found. Copy .env.example to .env and add your key.")

    path = Path(sys.argv[1]) if len(sys.argv) > 1 else DEFAULT_SAMPLE
    if not path.is_file():
        sys.exit(f"File not found: {path}")

    sessions = InMemorySessionService()
    runner = Runner(app=app, session_service=sessions, auto_create_session=True)

    async def send(message: types.Content) -> dict:
        async for _ in runner.run_async(
            user_id=USER, session_id=SESSION, new_message=message
        ):
            pass
        session = await sessions.get_session(
            app_name=app.name, user_id=USER, session_id=SESSION
        )
        return session.state

    print(f"Reviewing {path.name}...\n")
    text = path.read_text(encoding="utf-8")
    state = await send(types.Content(role="user", parts=[types.Part(text=text)]))

    terms = state.get("contract_terms", {})
    print(f"\nVendor:           {terms.get('vendor_name')}")
    print(f"Annual price:     ${terms.get('annual_price', 0):,.2f}")
    print(f"Possible savings: ${terms.get('flagged_savings_opportunity', 0):,.2f}/year")
    print(f"Summary:          {terms.get('summary')}")

    if state.get("status") != "pending-approval":
        print("\nLow value, so it was logged with no review needed.")
        return
    if state.get("is_malicious"):
        print("\nWARNING: this text tried to manipulate the agent. Review it closely.")

    answer = input("\nDraft a renegotiation email? [y/N] ").strip().lower()
    state = await send(decision_message("approve" if answer == "y" else "reject"))
    print("\n" + (state.get("email_draft") or "Rejected. No email was drafted."))


if __name__ == "__main__":
    asyncio.run(main())
