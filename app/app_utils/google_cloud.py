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

"""Optional Google Cloud logging and tracing.

Local development needs only a Gemini API key. Cloud features switch on when
GOOGLE_CLOUD_PROJECT is set and Google Cloud credentials are available.
"""

import logging
import os
from typing import Any


def setup_google_cloud() -> Any | None:
    """Return a Cloud Logging logger, or None when Google Cloud isn't set up."""
    if not os.getenv("GOOGLE_CLOUD_PROJECT"):
        return None

    import google.auth
    from google.auth.exceptions import DefaultCredentialsError

    try:
        credentials, default_project = google.auth.default()
    except DefaultCredentialsError:
        logging.warning("No Google Cloud credentials found; using local logging.")
        return None

    from google.cloud import logging as cloud_logging

    from app.app_utils.telemetry import setup_telemetry

    project = os.getenv("GOOGLE_CLOUD_PROJECT") or default_project
    setup_telemetry(credentials, project)
    client = cloud_logging.Client(project=project, credentials=credentials)
    return client.logger("vendor-contract-agent")
