"""Grade the four final water splits without partial credit."""
import argparse
import json
from pathlib import Path

ROUNDS = ("round1", "round2", "round3", "round4")
SPLITS = (["1", "0"], ["0", "1"], ["1/3", "2/3"], ["2/3", "1/3"], ["1/2", "1/2"])
MAX_BYTES = 4096


def unique_keys(pairs):
    obj = dict(pairs)
    if len(obj) != len(pairs):
        raise ValueError("duplicate key")
    return obj


def read_splits(path):
    if path.is_symlink() or not path.is_file():
        raise ValueError("expected a regular file")
    with path.open("rb") as stream:
        raw = stream.read(MAX_BYTES + 1)
    if len(raw) > MAX_BYTES:
        raise ValueError("file too large")
    obj = json.loads(raw.decode("utf-8"), object_pairs_hook=unique_keys)
    if not isinstance(obj, dict) or set(obj) != set(ROUNDS):
        raise ValueError("expected exactly four round keys")
    if any(pair not in SPLITS for pair in obj.values()):
        raise ValueError("invalid split")
    return obj


def main():
    parser = argparse.ArgumentParser()
    for name in ("gt", "pred", "reward", "report"):
        parser.add_argument("--" + name, required=True, type=Path)
    args = parser.parse_args()
    expected = read_splits(args.gt)
    report = {"valid_format": False, "total_rounds": len(ROUNDS), "reward": 0}
    try:
        actual = read_splits(args.pred)
    except (ValueError, OSError, RecursionError, OverflowError):
        report["error"] = "missing or invalid answer.json"
    else:
        report["valid_format"] = True
        report["exact_round_matches"] = sum(actual[k] == expected[k] for k in ROUNDS)
        report["reward"] = int(actual == expected)

    args.report.write_text(json.dumps(report) + "\n", encoding="utf-8")
    args.reward.write_text(f"{report['reward']}\n", encoding="utf-8")


if __name__ == "__main__":
    main()
