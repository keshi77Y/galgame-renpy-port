"""Measure aligned, opaque PNG captures. Output numbers, never write images."""
import argparse
import json
import math
import sys


def measure(a, b, roi):
    from PIL import Image, ImageChops, ImageStat
    with Image.open(a, formats=["PNG"]) as first, Image.open(b, formats=["PNG"]) as second:
        if first.size != second.size:
            raise ValueError("different frame dimensions; compare the layouts separately")
        for im in (first, second):
            if im.mode not in ("RGB", "RGBA") or getattr(im, "is_animated", False) or "transparency" in im.info:
                raise ValueError("static RGB or opaque RGBA PNGs required")
            if im.mode == "RGBA" and im.getchannel("A").getextrema() != (255, 255):
                raise ValueError("transparent capture; use opaque screenshots")
        w, h = first.size
        x1, y1, x2, y2 = roi or (0, 0, w, h)
        if not (0 <= x1 < x2 <= w and 0 <= y1 < y2 <= h):
            raise ValueError("empty or off-screen region")
        box = (x1, y1, x2, y2)
        diff = ImageChops.difference(first.convert("RGB"), second.convert("RGB"))
        diff = diff.crop(box)
        stats = ImageStat.Stat(diff)
        r, g, b = diff.split()
        peak = ImageChops.lighter(r, ImageChops.lighter(g, b))
        count = (x2 - x1) * (y2 - y1)
        return {"frame": [w, h], "box": box, "rgb_mae": sum(stats.sum)/(3*count),
                "max_channel_delta": peak.getextrema()[1],
                "changed_pixels": count - peak.histogram()[0], "pixels": count}


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("reference")
    p.add_argument("observed")
    p.add_argument("--box", type=int, nargs=4, metavar=("LEFT", "TOP", "RIGHT", "BOTTOM"))
    p.add_argument("--max-mae", type=float)
    args = p.parse_args()
    try:
        limit = args.max_mae
        if limit is not None and (not math.isfinite(limit) or not 0 <= limit <= 255):
            raise ValueError("threshold outside 0..255")
        result = measure(args.reference, args.observed, args.box)
        result["within_limit"] = None if limit is None else result["rgb_mae"] <= limit
        print(json.dumps(result))
        return int(result["within_limit"] is False)
    except (ImportError, ValueError, OSError, SyntaxError) as error:
        print(error, file=sys.stderr)
        return 2


if __name__ == "__main__":
    sys.exit(main())
