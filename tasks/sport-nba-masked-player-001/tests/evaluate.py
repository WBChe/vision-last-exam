"""Grade all three labeled roster names offline. Invalid reference data is a task error."""

import argparse
import json
from pathlib import Path
import sys
import unicodedata

LABELS = ("player1", "player2", "player3")


def unique(pairs):
    obj = dict(pairs)
    if len(obj) != len(pairs):
        raise ValueError("duplicate key")
    return obj


def parse(path):
    return json.loads(path.read_bytes().decode("utf-8"), object_pairs_hook=unique)


def name(value):
    if not isinstance(value, str):
        raise ValueError("expected string")
    value.encode("utf-8")  # Reject escaped, unpaired UTF-16 surrogates.
    normalized = " ".join(unicodedata.normalize("NFKC", value).split()).casefold()
    if not normalized:
        raise ValueError("empty name")
    return normalized


def references(path):
    obj = parse(path)
    if not isinstance(obj, dict) or set(obj) != set(LABELS):
        raise ValueError("invalid reference labels")
    accepted = {}
    seen = set()
    for key in LABELS:
        ref = obj[key]
        if not isinstance(ref, dict) or set(ref) != {"player", "aliases"} or not isinstance(ref["aliases"], list):
            raise ValueError("invalid reference schema")
        accepted[key] = set()
        for value in [ref["player"], *ref["aliases"]]:
            normalized = name(value)
            if normalized in seen or " " not in normalized:
                raise ValueError("expected distinct full names")
            seen.add(normalized)
            accepted[key].add(normalized)
    return accepted


def grade(path, accepted):
    if not path.is_file():
        return "missing_answer"
    try:
        obj = parse(path)
    except (ValueError, OSError, RecursionError):
        return "invalid_json"
    if not isinstance(obj, dict) or set(obj) != set(LABELS):
        return "invalid_schema"
    try:
        players = {key: name(obj[key]) for key in LABELS}
    except ValueError:
        return "invalid_name"
    return "correct" if all(players[k] in accepted[k] for k in LABELS) else "wrong_name"


def main():
    parser = argparse.ArgumentParser()
    for key in ("gt", "pred", "reward", "report"):
        parser.add_argument("--" + key, required=True, type=Path)
    args = parser.parse_args()
    try:
        accepted = references(args.gt)
    except (ValueError, OSError, RecursionError) as exc:
        print(f"Verifier configuration error: {exc}", file=sys.stderr)
        return 2
    reason = grade(args.pred, accepted)
    reward = int(reason == "correct")
    report = json.dumps({"reward": reward, "reason": reason})
    args.report.write_text(report + "\n", encoding="utf-8")
    args.reward.write_text(str(reward) + "\n", encoding="ascii")
    print(report)
    return 0


if __name__ == "__main__":
    sys.exit(main())
