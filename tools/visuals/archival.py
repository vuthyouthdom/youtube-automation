#!/usr/bin/env python3
"""Search & download public-domain / CC-BY media from Wikimedia Commons or NASA."""
import argparse, json, os, requests

HEADERS = {"User-Agent": "YouTubeAutomationResearch/1.0 (local-video-editor; mailto:dev@example.com)"}

def search_wikimedia(query, limit=5):
    url = "https://commons.wikimedia.org/w/api.php"
    params = {
        "action": "query", "format": "json", "generator": "search",
        "gsrsearch": f"{query} filetype:bitmap", "gsrnamespace": 6, "gsrlimit": limit,
        "prop": "imageinfo", "iiprop": "url|extmetadata|mime|size", "iiurlwidth": 1920,
    }
    r = requests.get(url, params=params, headers=HEADERS, timeout=20).json()
    pages = r.get("query", {}).get("pages", {}).values()
    results = []
    for p in pages:
        info = (p.get("imageinfo") or [{}])[0]
        meta = info.get("extmetadata", {})
        lic = meta.get("LicenseShortName", {}).get("value", "Unknown")
        if "nc" in lic.lower():
            continue  # skip non-commercial licenses for monetized YouTube safety
        img_url = info.get("thumburl") or info.get("url", "")
        if not img_url:
            continue
        results.append({
            "source": "Wikimedia Commons",
            "title": p.get("title", ""),
            "url": img_url,
            "orig_url": info.get("url", ""),
            "mime": info.get("mime", ""),
            "width": info.get("thumbwidth") or info.get("width", 0),
            "height": info.get("thumbheight") or info.get("height", 0),
            "license": lic,
            "author": meta.get("Artist", {}).get("value", "Unknown"),
        })
    return results

def search_nasa(query, limit=5):
    r = requests.get("https://images-api.nasa.gov/search", params={"q": query, "media_type": "image,video"}, timeout=20).json()
    items = r.get("collection", {}).get("items", [])[:limit]
    results = []
    for it in items:
        d = (it.get("data") or [{}])[0]
        nasa_id = d.get("nasa_id", "")
        asset = requests.get(f"https://images-api.nasa.gov/asset/{nasa_id}", timeout=20).json()
        hrefs = [x["href"] for x in asset.get("collection", {}).get("items", []) if x["href"].endswith((".jpg", ".png", ".mp4"))]
        if hrefs:
            results.append({
                "source": "NASA Image & Video Library",
                "title": d.get("title", nasa_id),
                "url": hrefs[0],
                "license": "Public Domain (NASA)",
                "author": "NASA",
            })
    return results

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--query", required=True)
    ap.add_argument("--source", choices=["wikimedia", "nasa"], default="wikimedia")
    ap.add_argument("--limit", type=int, default=5)
    ap.add_argument("--download", default="", help="Output file path for selected result")
    ap.add_argument("--pick", type=int, default=0, help="0-based result index to download")
    ap.add_argument("--credits", default="credits.md")
    args = ap.parse_args()

    res = search_wikimedia(args.query, args.limit) if args.source == "wikimedia" else search_nasa(args.query, args.limit)
    print(json.dumps(res, indent=2))
    if args.download and res:
        top = res[min(max(args.pick, 0), len(res) - 1)]
        os.makedirs(os.path.dirname(os.path.abspath(args.download)), exist_ok=True)
        with requests.get(top["url"], headers=HEADERS, stream=True, timeout=60) as resp:
            resp.raise_for_status()
            with open(args.download, "wb") as f:
                for chunk in resp.iter_content(8192):
                    f.write(chunk)
        with open(args.credits, "a", encoding="utf8") as cf:
            cf.write(f"- `{os.path.basename(args.download)}` | {top['source']} | {top['title']} | License: {top['license']} | URL: {top['url']}\n")
        print(f"Downloaded -> {args.download} (logged to {args.credits})")

if __name__ == "__main__":
    main()
