#!/usr/bin/env python3
"""Capture clean 1920x1080 (16:9) webpage screenshots via Playwright."""
import argparse, os
from playwright.sync_api import sync_playwright

HIDE_POPUPS_CSS = """
[class*="cookie" i], [id*="cookie" i], [class*="consent" i], [id*="consent" i],
[class*="banner" i][role="dialog"], [aria-label*="cookie" i] {
  display: none !important;
}
"""

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--url", required=True)
    ap.add_argument("--out", required=True)
    ap.add_argument("--highlight", default="", help="Optional exact text snippet to highlight in yellow")
    ap.add_argument("--dark", action="store_true")
    ap.add_argument("--wait", type=int, default=1500, help="Extra wait ms after load")
    args = ap.parse_args()

    os.makedirs(os.path.dirname(os.path.abspath(args.out)), exist_ok=True)
    with sync_playwright() as p:
        browser = p.chromium.launch(headless=True)
        ctx = browser.new_context(
            viewport={"width": 1920, "height": 1080},
            device_scale_factor=2,
            color_scheme="dark" if args.dark else "light",
        )
        page = ctx.new_page()
        page.goto(args.url, wait_until="domcontentloaded", timeout=30000)
        page.wait_for_timeout(args.wait)
        page.add_style_tag(content=HIDE_POPUPS_CSS)
        if args.highlight:
            page.evaluate(
                """(txt) => {
                    const walk = document.createTreeWalker(document.body, NodeFilter.SHOW_TEXT);
                    let n;
                    while ((n = walk.nextNode())) {
                        const idx = n.nodeValue.indexOf(txt);
                        if (idx !== -1 && n.parentElement) {
                            const span = document.createElement('mark');
                            span.style.background = '#FDE047';
                            span.style.color = '#111827';
                            span.style.padding = '2px 4px';
                            const r = document.createRange();
                            r.setStart(n, idx);
                            r.setEnd(n, idx + txt.length);
                            r.surroundContents(span);
                            span.scrollIntoView({block: 'center'});
                            break;
                        }
                    }
                }""",
                args.highlight,
            )
            page.wait_for_timeout(300)
        page.screenshot(path=args.out)
        browser.close()
    print(f"Saved screenshot -> {args.out}")

if __name__ == "__main__":
    main()
