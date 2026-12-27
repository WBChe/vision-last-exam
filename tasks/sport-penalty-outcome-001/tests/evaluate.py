"""Exact-match verifier for the five independent penalty outcomes."""

import json
import sys
from pathlib import Path

KEYS = {f"play{i}" for i in range(1, 6)}
LABELS = {"goal", "miss", "save"}


def unique_object(pairs):
    obj = {}
    seen = set()
    for key, value in pairs:
        if key.strip() in seen:
            raise ValueError("duplicate key")
        seen.add(key.strip())
        obj[key] = value
    return obj


def invalid_number(_):
    raise ValueError("non-finite constant")


def read_answer(path):
    if not path.is_file() or path.is_symlink():
        raise ValueError("expected a regular answer file")
    obj = json.loads(path.read_bytes().decode("utf-8"),
                     object_pairs_hook=unique_object, parse_constant=invalid_number)
    if not isinstance(obj, dict) or obj.keys() != KEYS:
        raise ValueError("wrong keys")
    if any(not isinstance(v, str) or v not in LABELS for v in obj.values()):
        raise ValueError("invalid label")
    return obj


def main(prediction, reference, reward, report):
    truth = read_answer(reference)
    try:
        answer = read_answer(prediction)
    except (OSError, ValueError, RecursionError):
        score, reason = 0, "missing or invalid submission"
    else:
        score = int(answer == truth)
        reason = "exact match" if score else "incorrect prediction"
    report.write_text(json.dumps({"reward": score, "reason": reason}) + "\n")
    reward.write_text(f"{score}\n")
    print(f"reward={score} ({reason})")


if __name__ == "__main__":
    main(*map(Path, sys.argv[1:]))
