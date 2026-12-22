"""Compare semantic steps and (optionally) one Android hit-area snapshot."""
import argparse
import json
import math
import sys
from pathlib import Path

ASSETS = Path(__file__).resolve().parents[1] / "assets"


def require(ok, msg):
    if not ok:
        raise ValueError(msg)


def unique(pairs):
    obj = {}
    for key, value in pairs:
        require(key not in obj, f"duplicate key {key}")
        obj[key] = value
    return obj


def read(path):
    data = json.loads(Path(path).read_text(encoding="utf-8-sig"), object_pairs_hook=unique)
    require(isinstance(data, dict), "JSON object required")
    return data


def number(v):
    return type(v) in (int, float) and math.isfinite(v)


def vector(v, size, field):
    require(isinstance(v, list) and len(v) == size and all(map(number, v)), f"invalid {field}")
    return v


def validate_steps(data):
    steps = data["steps"]
    require(isinstance(steps, list) and steps, "non-empty steps required")
    for i, row in enumerate(steps, 1):
        require(isinstance(row, list) and len(row) == 5, f"invalid row {i}")
        for j in (0, 1, 3):
            require(isinstance(row[j], str) and row[j].strip(), f"invalid label in row {i}")
        for j in (2, 4):
            require(type(row[j]) is int and row[j] >= 0, f"invalid counter in row {i}")
    return steps


def check_steps(contract, observation):
    expected, actual = map(validate_steps, (contract, observation))
    issues = []
    if len(expected) != len(actual):
        issues.append(f"step count {len(actual)}, expected {len(expected)}")
    for i, (a, b) in enumerate(zip(expected, actual), 1):
        if a != b:
            issues.append(f"step {i}: expected {a}, got {b}")
    return issues


def rects(data):
    boxes = data["controls"]
    require(isinstance(boxes, dict) and boxes, "non-empty controls required")
    for key, box in boxes.items():
        x, y, w, h = vector(box, 4, key)
        require(key.strip() and w > 0 and h > 0, f"invalid box {key}")
    return boxes


def collisions(boxes):
    names = sorted(boxes)
    for i, key in enumerate(names):
        x, y, w, h = boxes[key]
        for other in names[:i]:
            a, b, c, d = boxes[other]
            if x < a + c and a < x + w and y < b + d and b < y + h:
                yield f"overlap {key} / {other}"


def check_layout(c, o):
    cw, ch = vector(c["canvas"], 2, "canvas")
    fw, fh = vector(o["frame"], 2, "frame")
    lft, top, right, bottom = vector(o["insets"], 4, "insets")
    density, minimum, tol = o["density"], c["min_dp"], c["tolerance"]
    require(all(map(number, (density, minimum, tol))) and tol >= 0, "invalid thresholds")
    sw, sh = fw - lft - right, fh - top - bottom
    require(min(o["insets"]) >= 0 and min(cw, ch, sw, sh, density, minimum) > 0, "invalid frame or scale")
    scale = min(sw / cw, sh / ch)
    ox, oy = lft + (sw - scale*cw)/2, top + (sh - scale*ch)/2
    expected, actual = map(rects, (c, o))
    require(not list(collisions(expected)), "overlapping reference controls")
    for name, (x, y, w, h) in expected.items():
        require(x >= 0 and y >= 0 and x+w <= cw and y+h <= ch, f"reference outside canvas {name}")
    issues = list(collisions(actual))
    for key in sorted(expected.keys() - actual.keys()):
        issues.append(f"missing {key}")
    for key, (x, y, w, h) in actual.items():
        if x < lft or y < top or x+w > fw-right or y+h > fh-bottom:
            issues.append(f"unsafe {key}")
        if min(w, h)/density < minimum:
            issues.append(f"small {key} {min(w,h)/density:.1f} dp")
        if key not in expected:
            issues.append(f"unexpected {key}")
            continue
        mapped = [(x-ox)/scale, (y-oy)/scale, w/scale, h/scale]
        error = max(abs(a-b) for a, b in zip(mapped, expected[key]))
        if error > tol:
            issues.append(f"offset {key} {error:.2f} logical units")
    return issues


def main(argv=None):
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--contract", type=Path, default=ASSETS / "contract.json")
    p.add_argument("--observed", type=Path, default=ASSETS / "observed.json")
    p.add_argument("--only", choices=("steps", "layout", "both"), default="both")
    args = p.parse_args(argv)
    try:
        c, o = read(args.contract), read(args.observed)
        issues, checked = [], {}
        if args.only != "layout":
            issues += check_steps(c, o)
            checked["steps"] = len(o["steps"])
        if args.only != "steps":
            issues += check_layout(c, o)
            checked["controls"] = len(o["controls"])
        print(json.dumps({"ok": not issues, "checked": checked, "issues": issues}))
        return int(bool(issues))
    except (OSError, KeyError, ValueError, OverflowError) as e:
        print(f"invalid input: {e}", file=sys.stderr)
        return 2


if __name__ == "__main__":
    sys.exit(main())
