#!/usr/bin/env python3
"""Render the 'Tired-but-Awake' Minimalist Everyman character sprites (`everyman_*.png`)."""
import os
from PIL import Image, ImageDraw, ImageFont
from playwright.sync_api import sync_playwright

OUT_DIR = "/Users/vuthyouthdom/projects/youtube-automation/channels/at-your-edge/assets/character"
os.makedirs(OUT_DIR, exist_ok=True)

COMMON_DEFS = """
<defs>
  <filter id="softShadow" x="-20%" y="-20%" width="140%" height="140%">
    <feDropShadow dx="0" dy="10" stdDeviation="8" flood-color="#111111" flood-opacity="0.14"/>
  </filter>
  <radialGradient id="phoneGlow" cx="50%" cy="50%" r="50%">
    <stop offset="0%" stop-color="#60A5FA" stop-opacity="0.50"/>
    <stop offset="100%" stop-color="#60A5FA" stop-opacity="0"/>
  </radialGradient>
</defs>
"""

def messy_hair(cx=300, cy=148, tilt=0):
    return f"""
  <g transform="rotate({tilt} {cx} {cy+45})">
    <path d="M{cx-58} {cy+24} C{cx-54} {cy-18}, {cx-16} {cy-30}, {cx} {cy-22}
             C{cx+18} {cy-34}, {cx+54} {cy-18}, {cx+58} {cy+24}
             C{cx+40} {cy+8}, {cx+16} {cy+12}, {cx+2} {cy+4}
             C{cx-14} {cy+14}, {cx-40} {cy+8}, {cx-58} {cy+24} Z"
          fill="#18181B" stroke="#111111" stroke-width="5.5" stroke-linejoin="round"/>
    <path d="M{cx-20} {cy-22} Q{cx-8} {cy-36} {cx+6} {cy-22}" fill="none" stroke="#111111" stroke-width="5" stroke-linecap="round"/>
  </g>
"""

POSES = {
    "everyman_thinking": f"""
<svg viewBox="0 0 600 720" width="600" height="720" xmlns="http://www.w3.org/2000/svg">
  {COMMON_DEFS}
  <g filter="url(#softShadow)">
    <!-- Legs (plain relaxed pants) -->
    <path d="M268 468 L256 648 L234 654" stroke="#111111" stroke-width="15" stroke-linecap="round" stroke-linejoin="round" fill="none"/>
    <path d="M332 468 L344 648 L366 654" stroke="#111111" stroke-width="15" stroke-linecap="round" stroke-linejoin="round" fill="none"/>
    <!-- Plain Loose Tee / Sweatshirt -->
    <path d="M244 282 C228 336, 230 416, 240 470 L360 470 C370 416, 372 336, 356 282 Q300 300 244 282 Z"
          fill="#FFFFFF" stroke="#111111" stroke-width="8" stroke-linejoin="round"/>
    <path d="M268 286 Q300 308 332 286" fill="none" stroke="#111111" stroke-width="5.5" stroke-linecap="round"/>
    <!-- Left arm relaxed -->
    <path d="M242 296 C206 340, 208 398, 232 436" stroke="#111111" stroke-width="14" stroke-linecap="round" fill="none"/>
    <!-- Right arm hand on chin -->
    <path d="M358 296 C396 336, 386 284, 326 266" stroke="#111111" stroke-width="14" stroke-linecap="round" fill="none"/>
    <circle cx="322" cy="264" r="10" fill="#FFFFFF" stroke="#111111" stroke-width="5.5"/>
    <!-- Head -->
    <ellipse cx="300" cy="202" rx="60" ry="66" fill="#FFFFFF" stroke="#111111" stroke-width="8"/>
    {messy_hair(300, 146, tilt=0)}
    <!-- Honest tired-but-awake eyes + subtle eye bags -->
    <line x1="270" y1="202" x2="292" y2="202" stroke="#111111" stroke-width="5" stroke-linecap="round"/>
    <circle cx="281" cy="206" r="4.5" fill="#111111"/>
    <path d="M273 216 Q281 220 290 216" stroke="#71717A" stroke-width="3" stroke-linecap="round" fill="none"/>
    <line x1="310" y1="202" x2="332" y2="202" stroke="#111111" stroke-width="5" stroke-linecap="round"/>
    <circle cx="321" cy="206" r="4.5" fill="#111111"/>
    <path d="M312 216 Q321 220 329 216" stroke="#71717A" stroke-width="3" stroke-linecap="round" fill="none"/>
    <path d="M268 186 Q282 178 294 185" stroke="#111111" stroke-width="4.5" stroke-linecap="round" fill="none"/>
    <path d="M308 188 Q320 185 332 188" stroke="#111111" stroke-width="4.5" stroke-linecap="round" fill="none"/>
    <path d="M288 238 Q304 235 316 240" stroke="#111111" stroke-width="4.5" stroke-linecap="round" fill="none"/>
  </g>
  <!-- Subtle red question mark -->
  <path d="M394 114 C394 92, 426 90, 426 112 C426 126, 410 132, 410 144" stroke="#EF4444" stroke-width="8" stroke-linecap="round" fill="none"/>
  <circle cx="410" cy="160" r="5" fill="#EF4444"/>
</svg>
""",
    "everyman_pointing": f"""
<svg viewBox="0 0 600 720" width="600" height="720" xmlns="http://www.w3.org/2000/svg">
  {COMMON_DEFS}
  <g filter="url(#softShadow)">
    <path d="M264 468 L244 648 L220 654" stroke="#111111" stroke-width="15" stroke-linecap="round" stroke-linejoin="round" fill="none"/>
    <path d="M326 468 L346 648 L370 654" stroke="#111111" stroke-width="15" stroke-linecap="round" stroke-linejoin="round" fill="none"/>
    <!-- Plain Tee -->
    <path d="M238 282 C224 336, 228 416, 240 470 L356 470 C366 416, 366 336, 350 282 Q296 300 238 282 Z"
          fill="#FFFFFF" stroke="#111111" stroke-width="8" stroke-linejoin="round"/>
    <path d="M262 286 Q296 308 326 286" fill="none" stroke="#111111" stroke-width="5.5" stroke-linecap="round"/>
    <!-- Left arm relaxed -->
    <path d="M236 296 C200 344, 204 402, 224 440" stroke="#111111" stroke-width="14" stroke-linecap="round" fill="none"/>
    <!-- Right arm pointing -->
    <path d="M352 298 C410 306, 460 296, 512 288" stroke="#111111" stroke-width="14" stroke-linecap="round" fill="none"/>
    <circle cx="516" cy="287" r="10" fill="#FFFFFF" stroke="#111111" stroke-width="5.5"/>
    <path d="M524 286 L548 283" stroke="#111111" stroke-width="8" stroke-linecap="round"/>
    <!-- Head looking right -->
    <ellipse cx="296" cy="202" rx="60" ry="66" fill="#FFFFFF" stroke="#111111" stroke-width="8"/>
    {messy_hair(296, 146, tilt=3)}
    <line x1="296" y1="202" x2="316" y2="202" stroke="#111111" stroke-width="5" stroke-linecap="round"/>
    <circle cx="308" cy="206" r="4.5" fill="#111111"/>
    <path d="M298 216 Q306 220 315 216" stroke="#71717A" stroke-width="3" stroke-linecap="round" fill="none"/>
    <line x1="330" y1="202" x2="348" y2="202" stroke="#111111" stroke-width="5" stroke-linecap="round"/>
    <circle cx="341" cy="206" r="4.5" fill="#111111"/>
    <path d="M331 216 Q339 220 347 216" stroke="#71717A" stroke-width="3" stroke-linecap="round" fill="none"/>
    <path d="M296 186 L316 190" stroke="#111111" stroke-width="4.5" stroke-linecap="round"/>
    <path d="M330 186 L348 188" stroke="#111111" stroke-width="4.5" stroke-linecap="round"/>
    <path d="M306 238 L334 238" stroke="#111111" stroke-width="4.5" stroke-linecap="round"/>
  </g>
</svg>
""",
    "everyman_tired_phone": f"""
<svg viewBox="0 0 600 720" width="600" height="720" xmlns="http://www.w3.org/2000/svg">
  {COMMON_DEFS}
  <circle cx="390" cy="318" r="115" fill="url(#phoneGlow)"/>
  <g filter="url(#softShadow)">
    <!-- Bed/couch ledge -->
    <rect x="130" y="478" width="340" height="30" rx="15" fill="#E4E4E7" stroke="#111111" stroke-width="7"/>
    <!-- Sitting legs -->
    <path d="M286 472 C346 472, 396 484, 412 596 L434 600" stroke="#111111" stroke-width="15" stroke-linecap="round" stroke-linejoin="round" fill="none"/>
    <path d="M274 472 C320 488, 358 510, 374 596" stroke="#111111" stroke-width="15" stroke-linecap="round" fill="none"/>
    <!-- Slouched Tee -->
    <path d="M226 296 C210 356, 218 424, 238 474 L334 474 C342 420, 336 352, 314 296 Z"
          fill="#FFFFFF" stroke="#111111" stroke-width="8" stroke-linejoin="round"/>
    <!-- Arm holding glowing phone -->
    <path d="M292 340 C332 372, 366 356, 384 330" stroke="#111111" stroke-width="14" stroke-linecap="round" fill="none"/>
    <rect x="378" y="288" width="24" height="52" rx="6" transform="rotate(-14 390 314)" fill="#3B82F6" stroke="#111111" stroke-width="5.5"/>
    <!-- Head tilted down -->
    <ellipse cx="276" cy="222" rx="60" ry="64" fill="#FFFFFF" stroke="#111111" stroke-width="8"/>
    {messy_hair(276, 168, tilt=8)}
    <!-- Heavy tired eyes + eye bags -->
    <line x1="278" y1="224" x2="298" y2="224" stroke="#111111" stroke-width="5.5" stroke-linecap="round"/>
    <path d="M280 224 A7 7 0 0 0 296 224" fill="#111111"/>
    <line x1="312" y1="224" x2="330" y2="224" stroke="#111111" stroke-width="5.5" stroke-linecap="round"/>
    <path d="M313 224 A7 7 0 0 0 329 224" fill="#111111"/>
    <path d="M279 237 Q288 242 297 237" stroke="#71717A" stroke-width="3.5" stroke-linecap="round" fill="none"/>
    <path d="M312 237 Q321 242 329 237" stroke="#71717A" stroke-width="3.5" stroke-linecap="round" fill="none"/>
    <path d="M290 258 Q304 252 318 258" stroke="#111111" stroke-width="4.5" stroke-linecap="round" fill="none"/>
  </g>
</svg>
""",
    "everyman_locked_in": f"""
<svg viewBox="0 0 600 720" width="600" height="720" xmlns="http://www.w3.org/2000/svg">
  {COMMON_DEFS}
  <g filter="url(#softShadow)">
    <path d="M266 468 L244 648 L220 654" stroke="#111111" stroke-width="15" stroke-linecap="round" stroke-linejoin="round" fill="none"/>
    <path d="M334 468 L356 648 L380 654" stroke="#111111" stroke-width="15" stroke-linecap="round" stroke-linejoin="round" fill="none"/>
    <!-- Upright Tee -->
    <path d="M242 280 C230 336, 232 416, 244 470 L356 470 C368 416, 370 336, 358 280 Q300 298 242 280 Z"
          fill="#FFFFFF" stroke="#111111" stroke-width="8" stroke-linejoin="round"/>
    <path d="M266 284 Q300 306 334 284" fill="none" stroke="#111111" stroke-width="5.5" stroke-linecap="round"/>
    <!-- Grounded arms -->
    <path d="M240 294 C198 338, 198 394, 224 426" stroke="#111111" stroke-width="14" stroke-linecap="round" fill="none"/>
    <circle cx="226" cy="432" r="10" fill="#FFFFFF" stroke="#111111" stroke-width="5.5"/>
    <path d="M360 294 C402 338, 402 394, 376 426" stroke="#111111" stroke-width="14" stroke-linecap="round" fill="none"/>
    <circle cx="374" cy="432" r="10" fill="#FFFFFF" stroke="#111111" stroke-width="5.5"/>
    <!-- Head -->
    <ellipse cx="300" cy="200" rx="60" ry="66" fill="#FFFFFF" stroke="#111111" stroke-width="8"/>
    {messy_hair(300, 144, tilt=0)}
    <!-- Calm, focused eyes -->
    <line x1="270" y1="196" x2="292" y2="200" stroke="#111111" stroke-width="5.5" stroke-linecap="round"/>
    <circle cx="281" cy="204" r="4.5" fill="#111111"/>
    <line x1="330" y1="196" x2="308" y2="200" stroke="#111111" stroke-width="5.5" stroke-linecap="round"/>
    <circle cx="319" cy="204" r="4.5" fill="#111111"/>
    <path d="M284 236 L316 236" stroke="#111111" stroke-width="5" stroke-linecap="round"/>
  </g>
</svg>
""",
    "everyman_shocked": f"""
<svg viewBox="0 0 600 720" width="600" height="720" xmlns="http://www.w3.org/2000/svg">
  {COMMON_DEFS}
  <g filter="url(#softShadow)">
    <path d="M266 468 L248 648 L224 654" stroke="#111111" stroke-width="15" stroke-linecap="round" stroke-linejoin="round" fill="none"/>
    <path d="M334 468 L352 648 L376 654" stroke="#111111" stroke-width="15" stroke-linecap="round" stroke-linejoin="round" fill="none"/>
    <!-- Plain Tee -->
    <path d="M242 282 C230 336, 232 416, 244 470 L356 470 C368 416, 370 336, 358 282 Q300 300 242 282 Z"
          fill="#FFFFFF" stroke="#111111" stroke-width="8" stroke-linejoin="round"/>
    <!-- Hands raised in realization -->
    <path d="M240 296 C192 286, 186 240, 198 210" stroke="#111111" stroke-width="14" stroke-linecap="round" fill="none"/>
    <circle cx="198" cy="204" r="10" fill="#FFFFFF" stroke="#111111" stroke-width="5.5"/>
    <path d="M360 296 C408 286, 414 240, 402 210" stroke="#111111" stroke-width="14" stroke-linecap="round" fill="none"/>
    <circle cx="402" cy="204" r="10" fill="#FFFFFF" stroke="#111111" stroke-width="5.5"/>
    <!-- Head -->
    <ellipse cx="300" cy="202" rx="60" ry="66" fill="#FFFFFF" stroke="#111111" stroke-width="8"/>
    {messy_hair(300, 146, tilt=-3)}
    <circle cx="280" cy="202" r="10" fill="#FFFFFF" stroke="#111111" stroke-width="4.5"/>
    <circle cx="280" cy="202" r="3.5" fill="#111111"/>
    <circle cx="320" cy="202" r="10" fill="#FFFFFF" stroke="#111111" stroke-width="4.5"/>
    <circle cx="320" cy="202" r="3.5" fill="#111111"/>
    <ellipse cx="300" cy="238" rx="10" ry="13" fill="#111111"/>
  </g>
  <!-- Red exclamation -->
  <path d="M416 106 L408 148" stroke="#EF4444" stroke-width="9" stroke-linecap="round"/>
  <circle cx="405" cy="164" r="5.5" fill="#EF4444"/>
</svg>
""",
    "everyman_at_edge": f"""
<svg viewBox="0 0 600 720" width="600" height="720" xmlns="http://www.w3.org/2000/svg">
  {COMMON_DEFS}
  <g filter="url(#softShadow)">
    <!-- Cliff / Edge platform -->
    <path d="M60 656 L360 656 L360 706" stroke="#111111" stroke-width="10" stroke-linecap="round" stroke-linejoin="round" fill="none"/>
    <line x1="360" y1="656" x2="540" y2="656" stroke="#EF4444" stroke-width="6" stroke-dasharray="14 14" stroke-linecap="round"/>
    <!-- Legs at the edge -->
    <path d="M276 468 L262 650" stroke="#111111" stroke-width="15" stroke-linecap="round"/>
    <path d="M324 468 L342 650" stroke="#111111" stroke-width="15" stroke-linecap="round"/>
    <!-- Plain Tee leaning slightly forward -->
    <path d="M254 282 C238 336, 240 416, 250 470 L350 470 C362 416, 366 336, 356 282 Q304 300 254 282 Z"
          fill="#FFFFFF" stroke="#111111" stroke-width="8" stroke-linejoin="round"/>
    <path d="M252 296 C214 336, 196 376, 184 404" stroke="#111111" stroke-width="14" stroke-linecap="round" fill="none"/>
    <path d="M356 296 C386 336, 404 374, 412 404" stroke="#111111" stroke-width="14" stroke-linecap="round" fill="none"/>
    <!-- Head looking ahead -->
    <ellipse cx="312" cy="202" rx="60" ry="66" fill="#FFFFFF" stroke="#111111" stroke-width="8"/>
    {messy_hair(312, 146, tilt=5)}
    <line x1="312" y1="202" x2="332" y2="202" stroke="#111111" stroke-width="5" stroke-linecap="round"/>
    <circle cx="324" cy="206" r="4.5" fill="#111111"/>
    <line x1="344" y1="202" x2="362" y2="202" stroke="#111111" stroke-width="5" stroke-linecap="round"/>
    <circle cx="355" cy="206" r="4.5" fill="#111111"/>
    <path d="M312 186 L332 190" stroke="#111111" stroke-width="4.5" stroke-linecap="round"/>
    <path d="M344 186 L362 188" stroke="#111111" stroke-width="4.5" stroke-linecap="round"/>
    <path d="M322 238 L348 238" stroke="#111111" stroke-width="4.5" stroke-linecap="round"/>
  </g>
</svg>
""",
}

with sync_playwright() as p:
    browser = p.chromium.launch()
    page = browser.new_page(viewport={"width": 600, "height": 720}, device_scale_factor=2)
    for name, svg in POSES.items():
        html = f"<!DOCTYPE html><html><body style='margin:0;background:transparent;display:flex;align-items:center;justify-content:center;'>{svg}</body></html>"
        page.set_content(html)
        page.screenshot(path=os.path.join(OUT_DIR, f"{name}.png"), omit_background=True)
        print(f"Rendered {name}.png")
    browser.close()

# Build 3x2 preview sheet on #FAF9F0
sheet = Image.new("RGB", (2100, 1540), "#FAF9F0")
draw = ImageDraw.Draw(sheet)
try:
    fnt = ImageFont.truetype("/System/Library/Fonts/Supplemental/Arial Bold.ttf", 34)
except Exception:
    fnt = ImageFont.load_default()

positions = [
    (50, 30), (750, 30), (1450, 30),
    (50, 780), (750, 780), (1450, 780),
]
for (name, _), (px, py) in zip(POSES.items(), positions):
    im = Image.open(os.path.join(OUT_DIR, f"{name}.png")).convert("RGBA").resize((600, 720), Image.LANCZOS)
    sheet.paste(im, (px, py), im)
    label = name.replace("everyman_", "").replace("_", " ").upper()
    draw.text((px + 180, py + 690), label, font=fnt, fill="#111111")

sheet_path = os.path.join(OUT_DIR, "_everyman_preview_sheet.png")
sheet.save(sheet_path)
print(f"Saved preview sheet -> {sheet_path}")
