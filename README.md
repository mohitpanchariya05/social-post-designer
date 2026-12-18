# Social Post Designer

A Python CLI that generates clean **PNG social-media posts, banners and
thumbnails** from text, brand colours and size presets. Built by Mohit
Panchariya for quick, consistent graphics without opening a design tool.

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

## Usage

```bash
python3 designer.py --preset instagram \
    --title "AI Agents, Explained Simply" \
    --subtitle "3 workflows small businesses use today" \
    --footer "@vectorinsightglobal" \
    --output samples/instagram-post.png

python3 designer.py --preset youtube \
    --title "GEO Audit in 10 Minutes" \
    --subtitle "Get cited by ChatGPT and Perplexity" \
    --bg "#111827" --accent "#6C3CE9" \
    --output samples/youtube-thumbnail.png
```

Colours are `#RRGGBB` (`--bg`, `--fg`, `--accent`). Text wraps automatically
and scales with the preset.

## Verified demo

Generated locally (sample PNGs are kept out of git — see `.gitignore` —
regenerate them with the commands above):

```
Wrote samples/instagram-post.png (1080x1080)
Wrote samples/youtube-thumbnail.png (1280x720)
Wrote samples/banner.png (1500x500)
```

## Tests

```bash
python3 -m unittest discover -s tests -v   # 2 tests, renders every preset
```

## Roadmap

- Logo/photo placement and gradient backgrounds
- Batch mode from a CSV of titles (a week of posts in one run)
- Carousel slides (numbered multi-image sets)
