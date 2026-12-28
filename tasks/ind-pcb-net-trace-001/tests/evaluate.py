"""Offline all-or-nothing registration, netlist, centerline and length verifier."""

import argparse
import json
import math
from collections import Counter
from pathlib import Path

WIDTH, HEIGHT = 3584, 5632
LAYERS = {1, 3, 4, 6, 8}
MAX_BYTES = 8 * 1024 * 1024
MAX_STEPS = 1500000
RADIUS = 12


def require(ok, message):
    if not ok:
        raise ValueError(message)


def unique(pairs):
    obj = dict(pairs)
    require(len(obj) == len(pairs), "duplicate JSON key")
    return obj


def pair(value):
    return type(value) is list and len(value) == 2 and all(type(v) is int for v in value)


def point(value):
    return pair(value) and 0 <= value[0] < WIDTH and 0 <= value[1] < HEIGHT


def steps(p, q):
    return max(abs(q[0] - p[0]), abs(q[1] - p[1]))


def check_registration(reg):
    require(type(reg) is dict and set(reg) == {"3", "4", "6", "8"}, "wrong registration layers")
    names = set()
    for layer in reg.values():
        require(type(layer) is dict and set(layer) == {"origin", "tiles"}, "wrong layout fields")
        xy = layer["origin"]
        require(pair(xy) and all(s in range(-80, 81, 16) for s in xy), "invalid field origin")
        tiles = layer["tiles"]
        require(type(tiles) is list and len(tiles) == 77, "expected 77 tiles per layer")
        for item in tiles:
            require(type(item) is list and len(item) == 2 and type(item[0]) is str
                    and type(item[1]) is int and 0 <= item[1] < 8, "invalid tile or orientation")
            names.add(item[0])
    require(names == {f"F{i:03}" for i in range(1, 309)}, "expected every tile exactly once")


def read(path):
    require(path.is_file(), "missing answer file")
    with path.open("rb") as stream:
        data = stream.read(MAX_BYTES + 1)
    require(len(data) <= MAX_BYTES, "answer exceeds 8 MiB")
    doc = json.loads(data.decode("utf-8"), object_pairs_hook=unique)
    require(type(doc) is dict and set(doc) == {"registration", "nets"} and type(doc["nets"]) is list,
            "expected registration and a nets array")
    check_registration(doc["registration"])
    nets, seen, total = {}, set(), 0
    for net in doc["nets"]:
        require(type(net) is dict and set(net) == {"vias", "traces"}, "wrong net fields")
        vias, traces = net["vias"], net["traces"]
        require(type(vias) is list and type(traces) is list, "expected vias and traces arrays")
        for v in vias:
            require(type(v) is dict and set(v) == {"xy", "span"}, "wrong via fields")
            require(point(v["xy"]) and pair(v["span"]), "invalid via center or span")
        pads, edges = set(), set()
        for t in traces:
            require(type(t) is dict and set(t) == {"layer", "ends", "path"}, "wrong trace fields")
            z, ends, curve = t["layer"], t["ends"], t["path"]
            require(type(z) is int and z in LAYERS, "invalid layer")
            require(type(ends) is list and len(ends) == 2, "expected two terminals")
            for node in ends:
                if type(node) is str:
                    pads.add(node)
                else:
                    require(type(node) is int and 0 <= node < len(vias), "invalid via index")
            key = (z, frozenset(ends))
            require(ends[0] != ends[1] and key not in edges, "loop or repeated trace")
            edges.add(key)
            require(type(curve) is list and len(curve) >= 2 and all(map(point, curve)),
                    "invalid centerline")
            total += sum(steps(p, q) for p, q in zip(curve, curve[1:]))
            require(total <= MAX_STEPS, "raster step budget exceeded")
        require(pads and seen.isdisjoint(pads), "missing pads or pad in multiple nets")
        seen.update(pads)
        nets[frozenset(pads)] = net
    return doc["registration"], nets


def squares(curve):
    return [(u-x)**2 + (v-y)**2 for (x, y), (u, v) in zip(curve, curve[1:])]


def length(curve):
    return math.fsum(map(math.sqrt, squares(curve)))


def leq(a, b, left, right, allowance):
    """Compare left*sum(sqrt(a)) to right*sum(sqrt(b)) + allowance.

    Integer square-root bounds avoid rounding away an inclusive boundary.
    Combine square-free terms only when the first interval straddles zero.
    """
    terms = Counter({k: left*v for k, v in Counter(a).items()})
    terms.subtract({k: right*v for k, v in Counter(b).items()})
    terms[1] -= allowance
    bits = 36
    while True:
        low = high = 0
        for k, count in terms.items():
            scaled = k << (2 * bits)
            floor = math.isqrt(scaled)
            ceil = floor + (floor*floor != scaled)
            low += count * (floor if count > 0 else ceil)
            high += count * (ceil if count > 0 else floor)
        if high <= 0 or low > 0:
            return high <= 0
        if bits == 36:
            reduced = Counter()
            for k, count in terms.items():
                if not k or not count:
                    continue
                factor = 2
                while factor*factor <= k:
                    while k % (factor*factor) == 0:
                        k //= factor*factor
                        count *= factor
                    factor += 1
                reduced[k] += count
            terms = reduced
        bits *= 2


def length_ok(ref, pred):
    a, b = squares(ref), squares(pred)
    return ((leq(a, b, 1, 1, 12) and leq(b, a, 1, 1, 12))
            or (leq(a, b, 24, 25, 0) and leq(b, a, 25, 26, 0)))


def samples(curve):
    yield tuple(curve[0])
    for p, q in zip(curve, curve[1:]):
        n = steps(p, q)
        dx, dy = q[0] - p[0], q[1] - p[1]
        for i in range(1, n + 1):
            yield (p[0] + (2*i*dx + n) // (2*n), p[1] + (2*i*dy + n) // (2*n))


def follows(ref, pred, radius=RADIUS):
    """Decision version of discrete Fréchet, with only two reachable rows."""
    if ref == pred:
        return True
    xy = list(samples(ref))
    prev = {-1}
    for x, y in samples(pred):
        row = set()
        j, last = max(0, min(prev)), max(prev) + 1
        while j < len(xy) and (j <= last or j-1 in row):
            u, v = xy[j]
            if ((x-u)**2 + (y-v)**2 <= radius**2
                    and (j in prev or j-1 in prev or j-1 in row)):
                row.add(j)
            j += 1
        if not row:
            return False
        prev = row
    return len(xy)-1 in prev


def compare(ref, pred):
    expected, actual = ref["vias"], pred["vias"]
    if len(expected) != len(actual):
        return {"error": "via count", "expected": len(expected), "submitted": len(actual)}
    # All reference centers are separated by more than two radii.
    mapping, used, errors = [], set(), []
    for i, v in enumerate(actual):
        x, y = v["xy"]
        d, j = min(((x-w["xy"][0])**2 + (y-w["xy"][1])**2, j)
                   for j, w in enumerate(expected))
        if d > RADIUS**2 or j in used:
            return {"error": "via position or duplicate", "index": i}
        used.add(j)
        mapping.append(j)
        errors.append(d)
        if v["span"] != expected[j]["span"]:
            return {"error": "via span", "index": i}
    known = {(t["layer"], frozenset(t["ends"])): t for t in ref["traces"]}
    if len(known) != len(pred["traces"]):
        return {"error": "trace count", "expected": len(known), "submitted": len(pred["traces"])}
    checks = []
    for t in pred["traces"]:
        ends = [mapping[n] if type(n) is int else n for n in t["ends"]]
        original = known.get((t["layer"], frozenset(ends)))
        if original is None:
            return {"error": "trace topology", "layer": t["layer"], "ends": t["ends"]}
        curve = t["path"] if ends == original["ends"] else t["path"][::-1]
        checks.append((original["path"], curve, t))
    bad = []
    for a, b, t in checks:
        size = length_ok(a, b)
        shape = follows(a, b)
        if not size or not shape:
            bad.append({"layer": t["layer"], "ends": t["ends"], "length_ok": size,
                        "centerline_ok": shape, "reference_px": length(a), "submitted_px": length(b)})
    if bad:
        return {"error": "trace geometry", "traces": bad}
    return {"via_error2": max(errors, default=0)}


def grade(reference, path):
    reg, gt = reference
    report = {"reward": 0, "total_nets": len(gt)}
    try:
        submitted, pred = read(path)
        require(set().union(*pred) == set().union(*gt), "expected exactly the specified pads")
    except (OSError, ValueError, RecursionError) as exc:
        report.update(valid=False, error=str(exc)[:200])
        return report
    wrong = {}
    for z, layer in reg.items():
        actual = submitted[z]
        cells = [i for i, t in enumerate(layer["tiles"]) if t != actual["tiles"][i]]
        offset = layer["origin"] != actual["origin"]
        if cells or offset:
            wrong[z] = {"wrong_origin": offset, "wrong_cells": cells}
    report.update(correct_tile_poses=308 - sum(len(v["wrong_cells"]) for v in wrong.values()),
                  correct_origins=4 - sum(v["wrong_origin"] for v in wrong.values()),
                  registration_errors=wrong)
    bad, errors = [], []
    for key, net in gt.items():
        if key not in pred:
            bad.append({"pads": sorted(key), "error": "pad partition"})
            continue
        result = compare(net, pred[key])
        if "error" in result:
            bad.append({"pads": sorted(key), **result})
        else:
            errors.append(result["via_error2"])
    report.update(valid=True, submitted_nets=len(pred), matched_pad_sets=len(gt.keys() & pred.keys()),
                  correct_nets=len(errors), max_squared_error_on_correct_nets_px=max(errors, default=None),
                  mismatches=bad, reward=int(not wrong and not bad and gt.keys() == pred.keys()))
    return report


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    for name in ("gt", "pred", "reward", "report"):
        parser.add_argument("--" + name, type=Path, required=True)
    args = parser.parse_args()
    result = grade(read(args.gt), args.pred)
    args.report.write_text(json.dumps(result, indent=2) + "\n", encoding="utf-8")
    args.reward.write_text(str(result["reward"]) + "\n", encoding="ascii")
    print(json.dumps(result))
