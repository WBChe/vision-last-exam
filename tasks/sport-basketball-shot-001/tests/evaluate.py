"""Exact five-boolean grading. Never include labels in the verifier report."""

import argparse
import json
from pathlib import Path

KEYS = {f"shot_{i:02d}" for i in range(1, 6)}


def unique_object(pairs):
    obj = dict(pairs)
    if len(obj) != len(pairs):
        raise ValueError("duplicate key")
    return obj


def load_answer(path):
    if path.is_symlink() or not path.is_file():
        raise ValueError("missing answer")
    answer = json.loads(path.read_text(encoding="utf-8"), object_pairs_hook=unique_object)
    if type(answer) is not dict or answer.keys() != KEYS:
        raise ValueError("incorrect key set")
    if any(type(value) is not bool for value in answer.values()):
        raise ValueError("expected JSON booleans")
    return answer


def main():
    parser = argparse.ArgumentParser()
    for name in ("gt", "pred", "reward", "report"):
        parser.add_argument("--" + name, type=Path, required=True)
    args = parser.parse_args()
    expected = load_answer(args.gt)
    try:
        correct = load_answer(args.pred) == expected
        status = "correct" if correct else "incorrect"
    except (ValueError, OSError, RecursionError, MemoryError):
        correct = False
        status = "invalid or missing answer"

    result = {"reward": int(correct), "status": status}
    args.report.write_text(json.dumps(result) + "\n", encoding="utf-8")
    args.reward.write_text(f"{int(correct)}\n", encoding="ascii")


if __name__ == "__main__":
    main()
