"""Exercise all conserving answers and invalid submissions via the shell verifier."""
import itertools
import json
import os
from pathlib import Path
import subprocess
import sys
import tempfile

TASK = Path(__file__).resolve().parents[1]
PAIRS = (["0", "1"], ["1/3", "2/3"], ["1/2", "1/2"], ["2/3", "1/3"], ["1", "0"])


def run(root):
    answer = root / "answer.json"
    logs = root / "logs"
    env = dict(os.environ, VLE_WORKSPACE_DIR=str(root), VLE_LOG_DIR=str(logs),
               VLE_PYTHON=sys.executable)

    def check(reward=0, valid=False):
        subprocess.run(["bash", TASK / "tests/test.sh"], check=True, env=env,
                       stdout=subprocess.DEVNULL, timeout=10)
        report = json.loads((logs / "report.json").read_text())
        assert report["valid_format"] is valid
        assert report["reward"] == reward
        assert (logs / "reward.txt").read_text() == f"{reward}\n"

    check()
    gt = json.loads((TASK / "tests/gt.json").read_text())
    winners = 0
    for pairs in itertools.product(PAIRS, repeat=4):
        obj = dict(zip(gt, pairs))
        answer.write_text(json.dumps(obj))
        check(int(obj == gt), valid=True)
        winners += int(obj == gt)
    assert winners == 1

    good = json.dumps(dict(reversed(list(gt.items()))))
    answer.write_text(good.ljust(4096))
    check(1, valid=True)
    bad = [
        b"", b"\xff", good[:-1], good * 2, good.ljust(4097), "null", "true", "[]", "{}",
        "[" * 1500 + "]" * 1500, good.replace("round1", "round1 "),
        good.replace("round2", "Round2"), json.dumps({**gt, "round1 ": gt["round1"]}),
        json.dumps({**gt, "extra": "0"}), json.dumps({k: gt[k] for k in gt if k != "round4"}),
        '{"round1": null, ' + good[1:], r'{"rou\u006ed1": null, ' + good[1:],
    ]
    for pair in (None, {}, "1/2", [], ["1/2"], ["1/2"] * 3, ["1/3", "1/3"], [1, 0],
                 [0.5, 0.5], ["0.5", "0.5"], ["2/4", "1/2"], [" 1/2", "1/2"],
                 ["1/2", "1/2 "], [True, False], [[], {}], [None, "1/2"],
                 [float("nan"), "0"], [float("inf"), float("-inf")]):
        bad.append(json.dumps({**gt, "round1": pair}))
    for raw in bad:
        answer.write_bytes(raw if isinstance(raw, bytes) else raw.encode())
        check()
    answer.unlink()
    answer.symlink_to(TASK / "tests/gt.json")
    check()
    answer.unlink()
    answer.mkdir()
    check()
    print(f"1 of 625 splits passed. Rejected {len(bad)} malformed files, "
          "a missing file, a symlink and a directory.")


if __name__ == "__main__":
    if not __debug__:
        raise RuntimeError("Run without -O to enable assertions")
    with tempfile.TemporaryDirectory() as tmp:
        run(Path(tmp))
