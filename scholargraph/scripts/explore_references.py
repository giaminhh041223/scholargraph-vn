"""Inspect one outgoing citation page from OpenAlex."""
import argparse
import json
from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))

from scholargraph.public_search.contracts import load_config
from scholargraph.public_search.references import reference_page
from scholargraph.public_search.transport import Transport, TransportError


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("work_id")
    parser.add_argument("--offset", type=int, default=0)
    parser.add_argument("--config", type=Path, default=ROOT / "configs/public_search.json")
    args = parser.parse_args()
    try:
        with Transport(load_config(args.config)) as transport:
            result = reference_page(args.work_id, args.offset, transport)
        print(json.dumps(result, ensure_ascii=True))
        return 0
    except (OSError, ValueError, TransportError) as exc:
        print(f"FAIL: {exc}", file=sys.stderr)
        return 1


if __name__ == "__main__":
    raise SystemExit(main())
