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

"""Approve or reject contracts waiting on the local server.

uv run python -m scripts.review
"""

import json
import sys
import urllib.error
import urllib.request

BASE = "http://127.0.0.1:8000"
USER = "local-test-sub"


def call(path: str, body: dict | None = None):
    data = json.dumps(body).encode() if body is not None else None
    request = urllib.request.Request(
        BASE + path, data=data, headers={"Content-Type": "application/json"}
    )
    with urllib.request.urlopen(request, timeout=120) as response:
        return json.load(response)


def main() -> None:
    sessions_path = f"/apps/app/users/{USER}/sessions"
    try:
        sessions = [call(f"{sessions_path}/{s['id']}") for s in call(sessions_path)]
    except urllib.error.URLError as error:
        sys.exit(f"Can't reach the server at {BASE}. Is it running? ({error})")

    pending = [s for s in sessions if s["state"].get("status") == "pending-approval"]
    if not pending:
        print("Nothing is waiting for approval.")

    for session in pending:
        terms = session["state"].get("contract_terms", {})
        print(
            f"\n{terms.get('vendor_name')}: ${terms.get('annual_price', 0):,.2f}/year"
        )
        print(f"  Savings: ${terms.get('flagged_savings_opportunity', 0):,.2f}/year")
        print(f"  {terms.get('summary')}")
        if session["state"].get("is_malicious"):
            print("  WARNING: this text tried to manipulate the agent.")
        answer = input("  Draft an email? [y = yes, n = reject, Enter = later] ")
        answer = answer.strip().lower()
        if answer not in ("y", "n"):
            continue
        part = {
            "functionResponse": {
                "id": "approve_renegotiation",
                "name": "adk_request_input",
                "response": {"decision": "approve" if answer == "y" else "reject"},
            }
        }
        call(
            "/run",
            {
                "appName": "app",
                "userId": USER,
                "sessionId": session["id"],
                "newMessage": {"role": "user", "parts": [part]},
            },
        )
        state = call(f"{sessions_path}/{session['id']}")["state"]
        print("\n" + (state.get("email_draft") or "Rejected."))


if __name__ == "__main__":
    main()
