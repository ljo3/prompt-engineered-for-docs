"""Convert a CSV file to a JSON file."""

import csv
import json
from pathlib import Path


def csv_to_json(
    csv_path: str | Path,
    json_path: str | Path | None = None,
    indent: int = 2,
) -> Path:
    """Read a CSV file and write its contents to a JSON file.

    Each row in the CSV becomes an object in a top-level JSON array, with
    column headers used as keys.

    Args:
        csv_path: Path to the source CSV file.
        json_path: Destination path for the output JSON file. Defaults to the
            same location as `csv_path` with a ``.json`` extension.
        indent: Number of spaces used to indent the JSON output.

    Returns:
        The resolved path to the written JSON file.

    Raises:
        FileNotFoundError: If `csv_path` does not exist.
    """
    csv_path = Path(csv_path)
    if not csv_path.exists():
        raise FileNotFoundError(f"CSV file not found: {csv_path}")

    if json_path is None:
        json_path = csv_path.with_suffix(".json")
    json_path = Path(json_path)

    with csv_path.open(newline="", encoding="utf-8") as f:
        rows = list(csv.DictReader(f))

    json_path.write_text(json.dumps(rows, indent=indent), encoding="utf-8")
    return json_path.resolve()
