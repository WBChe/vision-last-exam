"""Score five outcomes in playback order. Only report aggregate accuracy."""

import json
import os
import stat
import sys
from pathlib import Path


def one_field(pairs):
    # Check before converting to a dict so duplicate keys cannot overwrite a guess.
    if len(pairs) != 1 or pairs[0][0] != "outcomes":
        raise ValueError("expected only outcomes")
    return dict(pairs)


def invalid_constant(value):
    raise ValueError("nonfinite number")


def read_outcomes(path):
    # Bound both input size and read time for non-regular files.
    fd = os.open(path, os.O_RDONLY | os.O_NOFOLLOW | os.O_NONBLOCK)
    with os.fdopen(fd, "rb") as answer:
        if not stat.S_ISREG(os.fstat(fd).st_mode):
            raise ValueError("expected regular file")
        raw = answer.read(4097)
    if len(raw) > 4096:
        raise ValueError("file too large")
    data = json.loads(raw.decode("utf-8"), object_pairs_hook=one_field,
                      parse_constant=invalid_constant)
    labels = data.get("outcomes") if isinstance(data, dict) else None
    if not isinstance(labels, list) or len(labels) != 5:
        raise ValueError("expected five outcomes")
    if any(label not in ("in", "miss") for label in labels):
        raise ValueError("invalid label")
    return labels


def grade(path, reference):
    try:
        if path.is_symlink() or not path.is_file():
            return "missing_answer", 0
        predictions = read_outcomes(path)
    except (ValueError, OSError, RecursionError):
        return "invalid_answer", 0
    correct = sum(a == b for a, b in zip(predictions, reference))
    return ("correct" if correct == len(reference) else "wrong_outcome"), correct


if __name__ == "__main__":
    answer, reward_file, report_file = map(Path, sys.argv[1:])
    reference = read_outcomes(Path(__file__).with_name("gt.json"))
    reason, correct = grade(answer, reference)
    reward = int(correct == len(reference))
    report = dict(reward=reward, reason=reason, correct=correct, total=len(reference))
    report_file.write_text(json.dumps(report) + "\n", encoding="utf-8")
    reward_file.write_text(f"{reward}\n", encoding="ascii")
    print(json.dumps(report))
