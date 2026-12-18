#!/usr/bin/env python3
"""Social Post Designer v2.

Generate clean PNG social-media posts, banners and thumbnails from text,
brand colours and size presets. Uses Pillow (PIL); everything else stdlib.

Presets: instagram (1080x1080), story/reel (1080x1920),
youtube thumbnail (1280x720), banner (1500x500), linkedin (1200x627).

v2 adds: 3 layout templates (bold, minimal, quote), gradient backgrounds,
brand-kit JSON (colours, handle, optional font), and batch generation
from a CSV (a week of posts in one run).

Usage:
  python3 designer.py --preset instagram --title "AI Agents, Explained" \
      --subtitle "3 workflows small businesses use today" --output post.png
  python3 designer.py --template quote --gradient-to "#111827" \
      --title "Get cited, get clients" --subtitle "Mohit Panchariya" \
      --output quote.png
  python3 designer.py --brand-kit examples/brand-kit.json \
      --batch examples/batch.csv --outdir samples/batch
"""
import argparse
import csv
import json
import sys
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
TEMPLATES = ("bold", "minimal", "quote")
FONT_CANDIDATES = [
    "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf",
    "/usr/share/fonts/truetype/liberation/LiberationSans-Bold.ttf",
    "C:/Windows/Fonts/arialbd.ttf",
    "/System/Library/Fonts/Supplemental/Arial Bold.ttf",
]
REGULAR_CANDIDATES = [p.replace("-Bold", "").replace("arialbd", "arial")
                      .replace("Arial Bold", "Arial") for p in FONT_CANDIDATES]

DEFAULT_BRAND = {
    "bg": "#6C3CE9", "fg": "#FFFFFF", "accent": "#FACC15",
    "gradient_to": "", "handle": "", "font": "", "template": "bold",
}


def load_font(size: int, bold: bool = True, font_path: str = ""):
    candidates = ([font_path] if font_path else []) + \
        (FONT_CANDIDATES if bold else REGULAR_CANDIDATES)
    for path in candidates:
        if path and Path(path).exists():
            return ImageFont.truetype(path, size)
    return ImageFont.load_default()


def hex_to_rgb(value: str) -> tuple[int, int, int]:
    v = value.strip().lstrip("#")
    if len(v) == 3:
        v = "".join(c * 2 for c in v)
    if len(v) != 6:
        raise ValueError(f"Invalid colour '{value}' — use #RRGGBB")
    return tuple(int(v[i:i + 2], 16) for i in (0, 2, 4))


def load_brand_kit(path: Path) -> dict:
    """Brand kit JSON: bg, fg, accent, gradient_to, handle, font, template."""
    data = json.loads(path.read_text(encoding="utf-8"))
    if not isinstance(data, dict):
        raise ValueError("Brand kit must be a JSON object")
    brand = {**DEFAULT_BRAND, **{k: str(v) for k, v in data.items() if k in DEFAULT_BRAND}}
    for key in ("bg", "fg", "accent"):
        hex_to_rgb(brand[key])  # validate early
    if brand["gradient_to"]:
        hex_to_rgb(brand["gradient_to"])
    if brand["template"] not in TEMPLATES:
        raise ValueError(f"Brand kit template must be one of {TEMPLATES}")
    return brand


def gradient_image(width: int, height: int, top: str, bottom: str) -> Image.Image:
    """Vertical gradient, built small then resized (fast, smooth)."""
    c1, c2 = hex_to_rgb(top), hex_to_rgb(bottom)
    strip = Image.new("RGB", (1, height))
    px = strip.load()
    for y in range(height):
        t = y / max(1, height - 1)
        px[0, y] = tuple(round(c1[i] + (c2[i] - c1[i]) * t) for i in range(3))
    return strip.resize((width, height))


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


def _draw_block(draw, lines, font, x, y, line_h, fill, align="left", width=0):
    for line in lines:
        lx = x
        if align == "center":
            lx = (width - draw.textlength(line, font=font)) / 2
        draw.text((lx, y), line, font=font, fill=fill)
        y += line_h
    return y


def design(preset: str, title: str, subtitle: str = "", footer: str = "",
           bg: str = "#6C3CE9", fg: str = "#FFFFFF", accent: str = "#FACC15",
           template: str = "bold", gradient_to: str = "",
           font_path: str = "") -> Image.Image:
    if template not in TEMPLATES:
        raise ValueError(f"Template must be one of {TEMPLATES}")
    width, height = PRESETS[preset]
    img = (gradient_image(width, height, bg, gradient_to) if gradient_to
           else Image.new("RGB", (width, height), hex_to_rgb(bg)))
    draw = ImageDraw.Draw(img)
    margin = int(width * 0.08)
    fg_rgb, accent_rgb = hex_to_rgb(fg), hex_to_rgb(accent)
    base = min(width, height)

    if template == "bold":
        draw.rectangle([0, height - int(height * 0.03), width, height], fill=accent_rgb)
        r = int(base * 0.35)
        draw.ellipse([width - r, -r // 2, width + r // 2, r], outline=accent_rgb, width=6)
        title_size = int(base * (0.085 if len(title) > 40 else 0.105))
        title_font = load_font(title_size, True, font_path)
        sub_font = load_font(int(title_size * 0.42), False, font_path)
        title_lines = wrap(draw, title, title_font, width - 2 * margin)
        sub_lines = wrap(draw, subtitle, sub_font, width - 2 * margin) if subtitle else []
        block_h = (len(title_lines) * title_size * 1.18
                   + (len(sub_lines) * title_size * 0.55 + title_size * 0.4 if sub_lines else 0))
        y = (height - block_h) / 2
        y = _draw_block(draw, title_lines, title_font, margin, y, title_size * 1.18, fg_rgb)
        if sub_lines:
            _draw_block(draw, sub_lines, sub_font, margin, y + title_size * 0.4,
                        title_size * 0.55, fg_rgb)
        foot_font = load_font(int(title_size * 0.36), True, font_path)
        if footer:
            draw.text((margin, height - margin * 0.9), footer, font=foot_font, fill=accent_rgb)

    elif template == "minimal":
        # Quiet layout: thin accent rule, smaller left-aligned type, whitespace.
        rule_y = int(height * 0.22)
        draw.rectangle([margin, rule_y, margin + int(width * 0.12), rule_y + 6], fill=accent_rgb)
        title_size = int(base * 0.062)
        title_font = load_font(title_size, True, font_path)
        sub_font = load_font(int(title_size * 0.5), False, font_path)
        y = rule_y + int(height * 0.05)
        y = _draw_block(draw, wrap(draw, title, title_font, width - 2 * margin),
                        title_font, margin, y, title_size * 1.25, fg_rgb)
        if subtitle:
            _draw_block(draw, wrap(draw, subtitle, sub_font, width - 2 * margin),
                        sub_font, margin, y + title_size * 0.5, title_size * 0.68, fg_rgb)
        if footer:
            foot_font = load_font(int(title_size * 0.42), False, font_path)
            draw.text((margin, height - margin), footer, font=foot_font, fill=accent_rgb)

    else:  # quote — centred, big quote mark, attribution as subtitle
        quote_size = int(base * 0.22)
        draw.text((width / 2, height * 0.10), "“",
                  font=load_font(quote_size, True, font_path), fill=accent_rgb, anchor="ma")
        title_size = int(base * (0.06 if len(title) > 60 else 0.075))
        title_font = load_font(title_size, False, font_path)
        title_lines = wrap(draw, title, title_font, width - 2 * int(margin * 1.4))
        block_h = len(title_lines) * title_size * 1.3
        y = (height - block_h) / 2 + height * 0.04
        y = _draw_block(draw, title_lines, title_font, 0, y, title_size * 1.3,
                        fg_rgb, align="center", width=width)
        if subtitle:
            sub_font = load_font(int(title_size * 0.5), True, font_path)
            _draw_block(draw, [f"— {subtitle}"], sub_font, 0, y + title_size * 0.6,
                        title_size * 0.7, accent_rgb, align="center", width=width)
        if footer:
            foot_font = load_font(int(title_size * 0.4), False, font_path)
            draw.text((width / 2, height - margin), footer, font=foot_font,
                      fill=fg_rgb, anchor="ma")
    return img


# ------------------------------------------------------------------- batch --
def load_batch(path: Path) -> list[dict]:
    """Batch CSV columns: title (required), subtitle, preset, template,
    output, bg, fg, accent, gradient_to, footer. Empty cells use defaults."""
    reader = csv.DictReader(path.read_text(encoding="utf-8").splitlines())
    if reader.fieldnames is None or "title" not in [f.strip().lower() for f in reader.fieldnames]:
        raise ValueError("Batch CSV needs at least a 'title' column")
    rows = []
    for i, raw in enumerate(reader, start=1):
        row = {(k or "").strip().lower(): (v or "").strip() for k, v in raw.items()}
        if not row.get("title"):
            continue
        row.setdefault("output", "")
        if not row["output"]:
            row["output"] = f"post-{i:02d}.png"
        rows.append(row)
    if not rows:
        raise ValueError("Batch CSV has no rows with a title")
    return rows


def run_batch(rows: list[dict], outdir: Path, brand: dict | None = None) -> list[Path]:
    brand = brand or DEFAULT_BRAND
    outdir.mkdir(parents=True, exist_ok=True)
    written = []
    for row in rows:
        preset = row.get("preset") or "instagram"
        if preset not in PRESETS:
            raise ValueError(f"Unknown preset '{preset}' in batch row '{row['title']}'")
        img = design(
            preset=preset, title=row["title"],
            subtitle=row.get("subtitle", ""),
            footer=row.get("footer") or brand["handle"],
            bg=row.get("bg") or brand["bg"],
            fg=row.get("fg") or brand["fg"],
            accent=row.get("accent") or brand["accent"],
            template=row.get("template") or brand["template"],
            gradient_to=row.get("gradient_to") or brand["gradient_to"],
            font_path=brand["font"],
        )
        out = outdir / row["output"]
        out.parent.mkdir(parents=True, exist_ok=True)
        img.save(out, "PNG")
        written.append(out)
    return written


def main(argv=None) -> int:
    p = argparse.ArgumentParser(description="Generate a PNG social post / banner / thumbnail.")
    p.add_argument("--preset", choices=sorted(PRESETS), default="instagram")
    p.add_argument("--template", choices=TEMPLATES, default=None,
                   help="Layout template (default: bold, or brand-kit template)")
    p.add_argument("--title", default="", help="Post title (not needed with --batch)")
    p.add_argument("--subtitle", default="")
    p.add_argument("--footer", default="", help="Small brand/handle line, e.g. '@vectorinsightglobal'")
    p.add_argument("--bg", default=None, help="Background colour #RRGGBB")
    p.add_argument("--fg", default=None, help="Text colour #RRGGBB")
    p.add_argument("--accent", default=None, help="Accent colour #RRGGBB")
    p.add_argument("--gradient-to", default=None,
                   help="Second colour for a vertical gradient background")
    p.add_argument("--brand-kit", help="Brand kit JSON (colours, handle, font, template)")
    p.add_argument("--batch", help="Batch CSV of posts to generate")
    p.add_argument("--outdir", default="samples/batch", help="Output folder for --batch")
    p.add_argument("--output", default="", help="Output PNG path (single post)")
    args = p.parse_args(argv)

    brand = dict(DEFAULT_BRAND)
    if args.brand_kit:
        try:
            brand = load_brand_kit(Path(args.brand_kit))
        except (OSError, ValueError, json.JSONDecodeError) as exc:
            print(f"Error: brand kit: {exc}", file=sys.stderr)
            return 1
    # Explicit CLI colours win over the brand kit.
    for key, value in (("bg", args.bg), ("fg", args.fg), ("accent", args.accent),
                       ("gradient_to", args.gradient_to), ("template", args.template)):
        if value:
            brand[key] = value

    try:
        if args.batch:
            rows = load_batch(Path(args.batch))
            written = run_batch(rows, Path(args.outdir), brand)
            for out in written:
                print(f"Wrote {out}")
            print(f"Batch done: {len(written)} image(s) in {args.outdir}")
            return 0
        if not args.title or not args.output:
            print("Error: --title and --output are required (or use --batch)", file=sys.stderr)
            return 1
        img = design(args.preset, args.title, args.subtitle,
                     args.footer or brand["handle"], brand["bg"], brand["fg"],
                     brand["accent"], template=brand["template"],
                     gradient_to=brand["gradient_to"], font_path=brand["font"])
    except (OSError, ValueError, json.JSONDecodeError) as exc:
        print(f"Error: {exc}", file=sys.stderr)
        return 1
    out = Path(args.output)
    out.parent.mkdir(parents=True, exist_ok=True)
    img.save(out, "PNG")
    print(f"Wrote {out} ({img.width}x{img.height}, template={brand['template']})")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
