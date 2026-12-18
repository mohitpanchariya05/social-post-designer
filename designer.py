#!/usr/bin/env python3
"""Social Post Designer.

Generate clean PNG social-media posts, banners and thumbnails from text,
brand colours and size presets. Uses Pillow (PIL); everything else stdlib.

Presets: instagram (1080x1080), story/reel (1080x1920),
youtube thumbnail (1280x720), banner (1500x500), linkedin (1200x627).

Usage:
  python3 designer.py --preset instagram --title "AI Agents, Explained" \
      --subtitle "3 workflows small businesses use today" --output post.png
  python3 designer.py --preset youtube --title "GEO Audit in 10 Minutes" \
      --bg "#6C3CE9" --accent "#FACC15" --output thumb.png
"""
import argparse
import sys
import textwrap
from pathlib import Path

try:
    from PIL import Image, ImageDraw, ImageFont
except ImportError:  # pragma: no cover
    print("Error: Pillow is required — pip install Pillow", file=sys.stderr)
    raise SystemExit(1)

PRESETS = {
    "instagram": (1080, 1080),
    "story": (1080, 1920),
    "reel": (1080, 1920),
    "youtube": (1280, 720),
    "banner": (1500, 500),
    "linkedin": (1200, 627),
}
FONT_CANDIDATES = [
    "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf",
    "/usr/share/fonts/truetype/liberation/LiberationSans-Bold.ttf",
    "C:/Windows/Fonts/arialbd.ttf",
    "/System/Library/Fonts/Supplemental/Arial Bold.ttf",
]
REGULAR_CANDIDATES = [p.replace("-Bold", "").replace("arialbd", "arial")
                      .replace("Arial Bold", "Arial") for p in FONT_CANDIDATES]


def load_font(size: int, bold: bool = True):
    for path in (FONT_CANDIDATES if bold else REGULAR_CANDIDATES):
        if Path(path).exists():
            return ImageFont.truetype(path, size)
    return ImageFont.load_default()


def hex_to_rgb(value: str) -> tuple[int, int, int]:
    v = value.strip().lstrip("#")
    if len(v) == 3:
        v = "".join(c * 2 for c in v)
    if len(v) != 6:
        raise ValueError(f"Invalid colour '{value}' — use #RRGGBB")
    return tuple(int(v[i:i + 2], 16) for i in (0, 2, 4))


def wrap(draw, text: str, font, max_width: int) -> list[str]:
    lines, current = [], ""
    for word in text.split():
        trial = f"{current} {word}".strip()
        if draw.textlength(trial, font=font) <= max_width or not current:
            current = trial
        else:
            lines.append(current)
            current = word
    if current:
        lines.append(current)
    return lines


def design(preset: str, title: str, subtitle: str = "", footer: str = "",
           bg: str = "#6C3CE9", fg: str = "#FFFFFF", accent: str = "#FACC15") -> Image.Image:
    width, height = PRESETS[preset]
    img = Image.new("RGB", (width, height), hex_to_rgb(bg))
    draw = ImageDraw.Draw(img)
    margin = int(width * 0.08)
    # Accent bar + soft circle decoration
    draw.rectangle([0, height - int(height * 0.03), width, height], fill=hex_to_rgb(accent))
    r = int(min(width, height) * 0.35)
    draw.ellipse([width - r, -r // 2, width + r // 2, r], outline=hex_to_rgb(accent), width=6)

    title_size = int(min(width, height) * (0.085 if len(title) > 40 else 0.105))
    title_font = load_font(title_size, bold=True)
    sub_font = load_font(int(title_size * 0.42), bold=False)
    foot_font = load_font(int(title_size * 0.36), bold=True)

    title_lines = wrap(draw, title, title_font, width - 2 * margin)
    sub_lines = wrap(draw, subtitle, sub_font, width - 2 * margin) if subtitle else []
    block_h = (len(title_lines) * title_size * 1.18
               + (len(sub_lines) * title_size * 0.55 + title_size * 0.4 if sub_lines else 0))
    y = (height - block_h) / 2
    for line in title_lines:
        draw.text((margin, y), line, font=title_font, fill=hex_to_rgb(fg))
        y += title_size * 1.18
    if sub_lines:
        y += title_size * 0.4
        for line in sub_lines:
            draw.text((margin, y), line, font=sub_font, fill=hex_to_rgb(fg))
            y += title_size * 0.55
    if footer:
        draw.text((margin, height - margin * 0.9), footer, font=foot_font,
                  fill=hex_to_rgb(accent))
    return img


def main(argv=None) -> int:
    p = argparse.ArgumentParser(description="Generate a PNG social post / banner / thumbnail.")
    p.add_argument("--preset", choices=sorted(PRESETS), default="instagram")
    p.add_argument("--title", required=True)
    p.add_argument("--subtitle", default="")
    p.add_argument("--footer", default="", help="Small brand/handle line, e.g. '@vectorinsightglobal'")
    p.add_argument("--bg", default="#6C3CE9", help="Background colour #RRGGBB")
    p.add_argument("--fg", default="#FFFFFF", help="Text colour #RRGGBB")
    p.add_argument("--accent", default="#FACC15", help="Accent colour #RRGGBB")
    p.add_argument("--output", required=True, help="Output PNG path")
    args = p.parse_args(argv)
    try:
        img = design(args.preset, args.title, args.subtitle, args.footer,
                     args.bg, args.fg, args.accent)
    except ValueError as exc:
        print(f"Error: {exc}", file=sys.stderr)
        return 1
    out = Path(args.output)
    out.parent.mkdir(parents=True, exist_ok=True)
    img.save(out, "PNG")
    print(f"Wrote {out} ({img.width}x{img.height})")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
