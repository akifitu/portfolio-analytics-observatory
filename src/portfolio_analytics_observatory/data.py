"""Load portfolio metric data."""

from __future__ import annotations

import json
from pathlib import Path
from typing import Any, Dict, List


MetricRecord = Dict[str, Any]


def load_metrics(data_file: Path | str) -> List[MetricRecord]:
    """Load portfolio metrics from JSON."""
    return json.loads(Path(data_file).read_text(encoding="utf-8"))
