import json
import sys
from pathlib import Path

from fisa_mesaj.core import load_config, run

REQUIRED = ("monthly_bill",)


def _fail(message: str) -> int:
    json.dump({"error": message}, sys.stderr, ensure_ascii=False)
    sys.stderr.write("\n")
    return 2


def main(argv=None) -> int:
    import argparse

    parser = argparse.ArgumentParser(prog="fisa-mesaj")
    parser.add_argument("input", nargs="?", default="-")
    parser.add_argument("--config")
    args = parser.parse_args(argv)

    try:
        if args.input == "-":
            raw = sys.stdin.read()
        else:
            raw = Path(args.input).read_text(encoding="utf-8")
    except (OSError, UnicodeError) as exc:
        return _fail(f"Nu pot citi intrarea: {exc}")

    try:
        payload = json.loads(raw)
    except json.JSONDecodeError:
        return _fail("JSON invalid")

    if not isinstance(payload, dict):
        return _fail("Intrarea trebuie să fie un obiect JSON")

    missing = [key for key in REQUIRED if key not in payload or payload[key] is None]
    if missing:
        return _fail("Lipsește câmpul obligatoriu: " + ", ".join(missing))

    for key in REQUIRED:
        try:
            float(payload[key])
        except (TypeError, ValueError):
            return _fail(f"Câmpul {key} trebuie să fie un număr")

    try:
        config = load_config(args.config)
    except json.JSONDecodeError:
        return _fail("Config JSON invalid")
    except SystemExit as exc:
        message = exc.code if isinstance(exc.code, str) else "Lipsește config/default.json"
        return _fail(message)

    try:
        result = run(payload, config)
    except (AttributeError, KeyError, TypeError, ValueError) as exc:
        return _fail(f"Intrare invalidă: {exc}")

    json.dump(result, sys.stdout, ensure_ascii=False, indent=2)
    sys.stdout.write("\n")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
