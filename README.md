# Social Post Designer

A Python CLI that generates clean **PNG social-media posts, banners and
thumbnails** from text, brand colours and size presets. Built by Mohit
Panchariya for quick, consistent graphics without opening a design tool.

**v2:** 3 layout templates (**bold**, **minimal**, **quote**), gradient
backgrounds, brand-kit JSON (colours, handle, optional font, default
template), and batch generation from a CSV — a week of posts in one run.

Requires [Pillow](https://pypi.org/project/Pillow/) (`pip install Pillow`);
everything else is Python 3 standard library.

## Presets

| Preset | Size | Use |
|---|---|---|
| `instagram` | 1080×1080 | Instagram/Facebook post |
| `story` / `reel` | 1080×1920 | Story / Reel cover |
| `youtube` | 1280×720 | YouTube thumbnail |
| `banner` | 1500×500 | Profile banner |
| `linkedin` | 1200×627 | LinkedIn post |

## Templates

| Template | Look |
|---|---|
| `bold` | Big left-aligned title, accent bar + circle, footer handle |
| `minimal` | Thin accent rule, smaller type, lots of whitespace |
| `quote` | Centred quote with big quote mark and attribution |

## Usage

Single post (add `--gradient-to` for a gradient background):

```bash
python3 designer.py --preset instagram --template bold \
    --title "AI Agents, Explained Simply" \
    --subtitle "3 workflows small businesses use today" \
    --footer "@vectorinsightglobal" --gradient-to "#111827" \
    --output samples/instagram-post.png

python3 designer.py --preset instagram --template quote \
    --title "Your brand is missing from AI answers. Fix it with an answer-first page." \
    --subtitle "Mohit Panchariya" --gradient-to "#111827" \
    --output samples/quote-post.png
```

Brand kit + batch mode (CSV columns: `title,subtitle,preset,template,output`,
optional `bg,fg,accent,gradient_to,footer` per row):

```bash
python3 designer.py --brand-kit examples/brand-kit.json \
    --batch examples/batch.csv --outdir samples/batch
```

Brand kit format ([`examples/brand-kit.json`](examples/brand-kit.json)):

```json
{"bg": "#6C3CE9", "fg": "#FFFFFF", "accent": "#FACC15",
 "gradient_to": "#111827", "handle": "@vectorinsightglobal",
 "font": "", "template": "bold"}
```

Explicit CLI colours override the brand kit. Colours are `#RRGGBB`.
Text wraps automatically and scales with the preset.

## Verified demo

Generated locally (sample PNGs are kept out of git — see `.gitignore` —
regenerate them with the commands above):

```
$ python3 designer.py --brand-kit examples/brand-kit.json \
    --batch examples/batch.csv --outdir samples/batch
Wrote samples/batch/01-ai-agents.png
Wrote samples/batch/02-get-cited.png
Wrote samples/batch/03-quote.png
Wrote samples/batch/04-youtube-thumb.png
Wrote samples/batch/05-banner.png
Batch done: 5 image(s) in samples/batch

Wrote samples/instagram-post.png (1080x1080, template=bold)
Wrote samples/minimal-post.png (1080x1080, template=minimal)
Wrote samples/quote-post.png (1080x1080, template=quote)
```

The minimal and quote samples were visually checked: clean purple/white
minimal layout and a purple-to-dark gradient quote card with yellow quote
mark and attribution.

## Tests

```bash
python3 -m unittest discover -s tests -v   # 4 tests, renders presets + templates + batch
```

## Roadmap

- Logo/photo placement
- Carousel slides (numbered multi-image sets)
- Text auto-fit for very long titles
