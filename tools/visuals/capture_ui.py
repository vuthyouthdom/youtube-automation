#!/usr/bin/env python3
"""Capture clean article, study, or UI screenshots with optional phrase highlight & surround blur."""
import argparse
from pathlib import Path
from PIL import Image, ImageFilter
from playwright.sync_api import sync_playwright

REPO_ROOT = Path(__file__).resolve().parents[2]
REFS_DIR = REPO_ROOT / "assets" / "refs"


HIGHLIGHT_JS = """
({phrase, color}) => {
  if (!phrase) return false;
  const walker = document.createTreeWalker(document.body, NodeFilter.SHOW_TEXT);
  const lower = phrase.toLowerCase();
  while (walker.nextNode()) {
    const node = walker.currentNode;
    const text = node.nodeValue || "";
    const idx = text.toLowerCase().indexOf(lower);
    if (idx !== -1 && node.parentElement && node.parentElement.offsetHeight > 0) {
      const range = document.createRange();
      range.setStart(node, idx);
      range.setEnd(node, idx + phrase.length);
      const mark = document.createElement("mark");
      mark.style.backgroundColor = color;
      mark.style.color = "#111111";
      mark.style.padding = "2px 6px";
      mark.style.borderRadius = "4px";
      mark.style.fontWeight = "700";
      range.surroundContents(mark);
      mark.scrollIntoView({block: "center", behavior: "instant"});
      return true;
    }
  }
  return false;
}
"""


def capture_page(url, out_path, width=1440, height=900, highlight=None, color="#34D399", blur_surround=False, wait_ms=1500):
    out_path = Path(out_path)
    out_path.parent.mkdir(parents=True, exist_ok=True)
    with sync_playwright() as p:
        browser = p.chromium.launch()
        page = browser.new_page(viewport={"width": width, "height": height}, device_scale_factor=2)
        page.goto(url, wait_until="domcontentloaded", timeout=25000)
        page.wait_for_timeout(wait_ms)
        # Dismiss common sticky banners/popups softly if any overlay blocks center
        page.add_style_tag(content="header[style*='fixed'], [class*='cookie'], [id*='cookie'] { display: none !important; }")
        highlighted = False
        if highlight:
            highlighted = page.evaluate(HIGHLIGHT_JS, {"phrase": highlight, "color": color})
        page.screenshot(path=str(out_path))
        browser.close()

    if blur_surround:
        im = Image.open(out_path).convert("RGB")
        blurred = im.filter(ImageFilter.GaussianBlur(radius=6))
        # Keep crisp center band focused on the highlighted quote/paragraph
        cw, ch = int(im.width * 0.84), int(im.height * 0.36)
        x0, y0 = (im.width - cw) // 2, (im.height - ch) // 2
        band = im.crop((x0, y0, x0 + cw, y0 + ch))
        blurred.paste(band, (x0, y0))
        blurred.save(out_path)

    print(f"Captured {width*2}x{height*2} (highlighted={highlighted}) -> {out_path}")


def main():
    ap = argparse.ArgumentParser(description="Capture crisp article/study/UI screenshots with optional highlight strip.")
    ap.add_argument("--url", required=True)
    ap.add_argument("--slug", default="screen")
    ap.add_argument("--out", help="Optional explicit output PNG path")
    ap.add_argument("--highlight", help="Exact substring on page to wrap in highlighter tape and scroll into center")
    ap.add_argument("--color", default="#34D399", help="Highlighter tape color (default emerald #34D399)")
    ap.add_argument("--blur-surround", action="store_true", help="Gently blur top/bottom outside the center quote band")
    ap.add_argument("--width", type=int, default=1440)
    ap.add_argument("--height", type=int, default=900)
    args = ap.parse_args()

    out = Path(args.out) if args.out else REFS_DIR / f"{args.slug}.png"
    capture_page(
        args.url, out,
        width=args.width, height=args.height,
        highlight=args.highlight, color=args.color,
        blur_surround=args.blur_surround,
    )


if __name__ == "__main__":
    main()
