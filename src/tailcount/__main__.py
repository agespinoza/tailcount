"""Commands: download, run, rehearse."""

import json
import sys
import time
from dataclasses import asdict
from pathlib import Path

from tailcount.damage import DAMAGE
from tailcount.download import download
from tailcount.pipeline import Stopped, run
from tailcount.publish import results

DATA = Path("data")
WEB = Path("web")


def main() -> int:
    command = sys.argv[1] if len(sys.argv) == 2 else ""
    if command == "download":
        download(DATA)
    elif command == "run":
        start = time.perf_counter()
        try:
            db = run(DATA)
        except Stopped as stopped:
            print("Stopped. Nothing was published.")
            for failure in stopped.failures:
                print(f"  {failure.check}: {failure.found} found, for example {failure.example}")
            return 1
        save("results.json", results(db))
        print(f"Published in {time.perf_counter() - start:.1f} s")
    elif command == "rehearse":
        save("rehearsals.json", [rehearse(name) for name in DAMAGE])
    else:
        print("Use: python -m tailcount download | run | rehearse")
        return 2
    return 0


def rehearse(name: str) -> dict:
    try:
        run(DATA, DAMAGE[name])
    except Stopped as stopped:
        return {"damage": name, "failures": [asdict(failure) for failure in stopped.failures]}
    return {"damage": name, "failures": []}


def save(name: str, content: object) -> None:
    text = json.dumps(content, ensure_ascii=False, indent=1)
    (WEB / name).write_text(text + "\n", encoding="utf-8")


if __name__ == "__main__":
    sys.exit(main())
