#!/usr/bin/env python3
# /// script
# dependencies = ["pillow", "numpy"]
# ///
"""Turn asciinema recordings into lossless animated WebP for PRs.

render  CAST OUT.gif [--start S] [--end E]   trim the cast (seconds) and render it with agg
encode  IN OUT.webp [--scenes S.json]        lossless WebP; captions and holds per scene
clean   CAST OUT.cast --title T [--start S] [--end E]   trimmed cast without local paths, for asciinema upload
compare PUBLISHED CANDIDATE [--source SRC]   exit 1 unless CANDIDATE may replace PUBLISHED

scenes.json: [{"start": 0, "caption": "unload the bionic scanner"}, ...,
              {"start": 27, "caption": "next turn: invalid ammo error", "color": "red"}]
"start" is a frame index; the bar shows "N/M  caption".
"""
import argparse
import json
import subprocess
import sys
import tempfile
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageSequence

AGG = ["agg", "--speed", "2", "--idle-time-limit", "1", "--last-frame-duration", "4",
       "--font-size", "10", "--fps-cap", "4"]
BG, FG, RULE = (40, 42, 54), (248, 248, 242), (90, 92, 110)
COLORS = {"red": (255, 110, 110), "green": (110, 230, 130)}
FONTS = ["/usr/share/fonts/google-noto/NotoSansMono-Bold.ttf",
         "/usr/share/fonts/truetype/noto/NotoSansMono-Bold.ttf"]


def frames(path):
    out = []
    for f in ImageSequence.Iterator(Image.open(path)):
        f.load()  # duration is only set after load
        out.append((f.convert("RGB"), int(f.info.get("duration", 0) or 0)))
    return out


def trim(a, out, header=None):
    """Write A.cast as asciicast v2 to OUT with only the A.start..A.end window; HEADER replaces its header."""
    # agg 1.5 reads only asciicast v2
    subprocess.run(["asciinema", "convert", "--overwrite", "-f", "asciicast-v2", a.cast, out], check=True)
    first, *events = Path(out).read_text().splitlines()
    kept = [json.dumps(header(json.loads(first))) if header else first]
    for line in events:
        e = json.loads(line)
        if a.end is not None and e[0] > a.end:
            break
        e[0] = round(max(e[0] - a.start, 0), 3)  # events before start collapse to t=0
        kept.append(json.dumps(e))
    Path(out).write_text("\n".join(kept) + "\n")


def render(a):
    with tempfile.TemporaryDirectory() as tmp:
        v2 = str(Path(tmp) / "v2.cast")
        trim(a, v2)
        subprocess.run([*AGG, v2, a.out], check=True, stdout=subprocess.DEVNULL)


def clean(a):
    # the recorded command and env hold local paths (home, user name, session dirs)
    trim(a, a.out, lambda h: {"version": 2, "width": h["width"], "height": h["height"], "title": a.title})


def font(size):
    for path in FONTS:
        if Path(path).exists():
            return ImageFont.truetype(path, size)
    return ImageFont.load_default(size)


def encode(a):
    src = frames(a.input)
    scenes = json.loads(Path(a.scenes).read_text()) if a.scenes else []
    starts = [s["start"] for s in scenes]
    ends = {s - 1 for s in starts[1:]}
    bar = a.bar_height if scenes else 0
    face = font(a.font_size)
    imgs, durs = [], []
    for i, (img, dur) in enumerate(src):
        w, h = img.size
        canvas = Image.new("RGB", (w, h + bar), BG)
        canvas.paste(img, (0, 0))
        if scenes:
            k = max((n for n, s in enumerate(starts) if s <= i), default=0)
            d = ImageDraw.Draw(canvas)
            d.line([(0, h), (w, h)], fill=RULE)
            d.text((12, h + bar // 2), f"{k + 1}/{len(scenes)}  {scenes[k]['caption']}", font=face,
                   fill=COLORS.get(scenes[k].get("color"), FG), anchor="lm")
            dur = a.final_hold if i == len(src) - 1 else a.hold if i in ends else dur
        imgs.append(canvas)
        durs.append(max(dur, 1))
    imgs[0].save(a.out, "WEBP", save_all=True, append_images=imgs[1:], duration=durs, loop=0,
                 lossless=True, quality=100, method=6, minimize_size=True)
    print(f"{a.out}: {len(imgs)} frames, {sum(durs)} ms, {Path(a.out).stat().st_size} B")


def worst_psnr(a, b):
    """Worst PSNR over the merged timeline; frames are compared at every frame start of either side."""
    def starts(fr):
        t, out = 0, []
        for _, d in fr:
            out.append(t)
            t += d
        return out
    sa, sb = starts(a), starts(b)
    worst = float("inf")
    for t in sorted(set(sa) | set(sb)):
        x = np.asarray(a[np.searchsorted(sa, t, side="right") - 1][0], dtype=np.float64)
        y = np.asarray(b[np.searchsorted(sb, t, side="right") - 1][0], dtype=np.float64)
        if x.shape != y.shape:
            return -1.0
        mse = np.mean((x - y) ** 2)
        worst = min(worst, float("inf") if mse == 0 else 10 * np.log10(255**2 / mse))
    return worst


def compare(a):
    pub, cand = frames(a.published), frames(a.candidate)
    pub_ms, cand_ms = sum(d for _, d in pub), sum(d for _, d in cand)
    pub_b, cand_b = Path(a.published).stat().st_size, Path(a.candidate).stat().st_size
    checks = {
        "same size": pub[0][0].size == cand[0][0].size,
        "duration within 2%": abs(cand_ms - pub_ms) <= 0.02 * pub_ms,
        "at least 1% smaller": cand_b < 0.99 * pub_b,
    }
    if a.source:
        ref = frames(a.source)
        need = worst_psnr(ref, pub) - 0.5
        got = worst_psnr(ref, cand)
        checks[f"PSNR vs source {got:.2f} >= {need:.2f} dB"] = got >= need
    else:
        got = worst_psnr(pub, cand)
        checks[f"PSNR vs published {got:.2f} >= 45 dB"] = got >= 45
    print(f"{pub_b} B -> {cand_b} B ({(cand_b / pub_b - 1) * 100:+.1f}%), {pub_ms} ms -> {cand_ms} ms")
    for name, ok in checks.items():
        print(f"{'pass' if ok else 'FAIL'}  {name}")
    sys.exit(0 if all(checks.values()) else 1)


def main():
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = p.add_subparsers(required=True)
    r = sub.add_parser("render")
    r.add_argument("cast")
    r.add_argument("out")
    r.add_argument("--start", type=float, default=0.0)
    r.add_argument("--end", type=float)
    r.set_defaults(run=render)
    c = sub.add_parser("clean")
    c.add_argument("cast")
    c.add_argument("out")
    c.add_argument("--title", required=True)
    c.add_argument("--start", type=float, default=0.0)
    c.add_argument("--end", type=float)
    c.set_defaults(run=clean)
    e = sub.add_parser("encode")
    e.add_argument("input")
    e.add_argument("out")
    e.add_argument("--scenes")
    e.add_argument("--hold", type=int, default=2000, help="ms on the last frame of each scene")
    e.add_argument("--final-hold", type=int, default=6000, help="ms on the last frame")
    e.add_argument("--bar-height", type=int, default=34)
    e.add_argument("--font-size", type=int, default=17)
    e.set_defaults(run=encode)
    g = sub.add_parser("compare")
    g.add_argument("published")
    g.add_argument("candidate")
    g.add_argument("--source", help="pristine GIF or WebP the published file came from")
    g.set_defaults(run=compare)
    a = p.parse_args()
    a.run(a)


main()
