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

"""Send a text file to the local server the way Google Pub/Sub would.

uv run python -m scripts.send samples/high_savings.txt
"""

import base64
import sys
import urllib.error
import uuid
from pathlib import Path

from scripts.review import BASE, USER, call


def main() -> None:
    if len(sys.argv) != 2 or not Path(sys.argv[1]).is_file():
        sys.exit("Usage: uv run python -m scripts.send <text file>")
    data = base64.b64encode(Path(sys.argv[1]).read_bytes()).decode()
    try:
        call(
            "/apps/app/trigger/pubsub",
            {
                "message": {"data": data, "messageId": str(uuid.uuid4())},
                "subscription": USER,
            },
        )
    except urllib.error.HTTPError as error:
        sys.exit(f"The server returned an error ({error.code}). Check its terminal.")
    except urllib.error.URLError as error:
        sys.exit(f"Can't reach the server at {BASE}. Is it running? ({error})")
    print("Sent. Now run: uv run python -m scripts.review")


if __name__ == "__main__":
    main()
