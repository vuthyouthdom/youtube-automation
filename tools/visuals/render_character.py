#!/usr/bin/env python3
"""Render pure hand-drawn Stick Man character library modeled on bB6sNC0-e1k & KyxYdicOzTg."""
import os
from PIL import Image, ImageDraw, ImageFont
from playwright.sync_api import sync_playwright

OUT_DIR = "/Users/vuthyouthdom/projects/youtube-automation/channels/at-your-edge/assets/character"
os.makedirs(OUT_DIR, exist_ok=True)

COMMON_DEFS = """
<defs>
  <filter id="handDrawn" x="-10%" y="-10%" width="120%" height="120%">
    <feTurbulence type="fractalNoise" baseFrequency="0.035" numOctaves="2" seed="7" result="noise"/>
    <feDisplacementMap in="SourceGraphic" in2="noise" scale="2.2" xChannelSelector="R" yChannelSelector="G"/>
  </filter>
</defs>
"""

STICK_POSES = {
    "stick_pointing": f"""
<svg viewBox="0 0 600 720" width="600" height="720" xmlns="http://www.w3.org/2000/svg">
  {COMMON_DEFS}
  <g filter="url(#handDrawn)" fill="none" stroke="#111111" stroke-linecap="round" stroke-linejoin="round">
    <ellipse cx="292" cy="196" rx="64" ry="66" stroke-width="5.5"/>
    <circle cx="304" cy="192" r="4" fill="#111111" stroke="none"/>
    <circle cx="336" cy="192" r="4" fill="#111111" stroke="none"/>
    <path d="M296 222 Q318 236 338 220" stroke-width="4"/>
    <path d="M292 262 C288 330, 286 390, 284 456" stroke-width="6"/>
    <path d="M289 306 C244 350, 240 400, 250 440" stroke-width="5.5"/>
    <path d="M291 306 C362 308, 428 298, 494 290" stroke-width="5.5"/>
    <path d="M494 290 L516 287 M494 290 L508 302" stroke-width="4.5"/>
    <path d="M284 456 C264 530, 248 595, 238 652" stroke-width="6"/>
    <ellipse cx="228" cy="656" rx="14" ry="6" stroke-width="5"/>
    <path d="M286 456 C312 530, 330 595, 344 652" stroke-width="6"/>
    <ellipse cx="354" cy="656" rx="14" ry="6" stroke-width="5"/>
  </g>
</svg>
""",
    "stick_thinking": f"""
<svg viewBox="0 0 600 720" width="600" height="720" xmlns="http://www.w3.org/2000/svg">
  {COMMON_DEFS}
  <g filter="url(#handDrawn)" fill="none" stroke="#111111" stroke-linecap="round" stroke-linejoin="round">
    <ellipse cx="300" cy="196" rx="64" ry="66" stroke-width="5.5"/>
    <circle cx="282" cy="194" r="4" fill="#111111" stroke="none"/>
    <circle cx="322" cy="194" r="4" fill="#111111" stroke="none"/>
    <path d="M268 176 Q282 168 294 176" stroke-width="4"/>
    <path d="M312 182 Q324 179 336 182" stroke-width="4"/>
    <path d="M292 228 Q304 225 314 229" stroke-width="4"/>
    <path d="M300 262 C298 330, 299 390, 300 456" stroke-width="6"/>
    <path d="M299 306 C250 338, 246 382, 298 398" stroke-width="5.5"/>
    <path d="M301 306 C362 338, 376 286, 326 264" stroke-width="5.5"/>
    <path d="M299 456 C284 530, 272 595, 264 652" stroke-width="6"/>
    <ellipse cx="254" cy="656" rx="14" ry="6" stroke-width="5"/>
    <path d="M301 456 C318 530, 332 595, 340 652" stroke-width="6"/>
    <ellipse cx="350" cy="656" rx="14" ry="6" stroke-width="5"/>
    <path d="M388 122 C388 102, 416 100, 416 120 C416 134, 400 138, 400 150" stroke-width="5.5"/>
    <circle cx="400" cy="164" r="3.5" fill="#111111" stroke="none"/>
  </g>
</svg>
""",
    "stick_shrugging": f"""
<svg viewBox="0 0 600 720" width="600" height="720" xmlns="http://www.w3.org/2000/svg">
  {COMMON_DEFS}
  <g filter="url(#handDrawn)" fill="none" stroke="#111111" stroke-linecap="round" stroke-linejoin="round">
    <ellipse cx="300" cy="196" rx="64" ry="66" stroke-width="5.5"/>
    <circle cx="282" cy="192" r="4" fill="#111111" stroke="none"/>
    <circle cx="318" cy="192" r="4" fill="#111111" stroke="none"/>
    <path d="M270 174 Q282 166 292 174 M308 174 Q318 166 330 174" stroke-width="4"/>
    <path d="M288 228 Q300 222 312 228" stroke-width="4"/>
    <path d="M300 262 L300 456" stroke-width="6"/>
    <!-- Arms out in shrug -->
    <path d="M298 312 C250 342, 206 332, 174 302" stroke-width="5.5"/>
    <path d="M174 302 L156 298 M174 302 L166 286" stroke-width="4.5"/>
    <path d="M302 312 C350 342, 394 332, 426 302" stroke-width="5.5"/>
    <path d="M426 302 L444 298 M426 302 L434 286" stroke-width="4.5"/>
    <!-- Legs -->
    <path d="M299 456 L264 652" stroke-width="6"/>
    <ellipse cx="254" cy="656" rx="14" ry="6" stroke-width="5"/>
    <path d="M301 456 L336 652" stroke-width="6"/>
    <ellipse cx="346" cy="656" rx="14" ry="6" stroke-width="5"/>
  </g>
</svg>
""",
    "stick_locked_in": f"""
<svg viewBox="0 0 600 720" width="600" height="720" xmlns="http://www.w3.org/2000/svg">
  {COMMON_DEFS}
  <g filter="url(#handDrawn)" fill="none" stroke="#111111" stroke-linecap="round" stroke-linejoin="round">
    <ellipse cx="300" cy="196" rx="64" ry="66" stroke-width="5.5"/>
    <circle cx="280" cy="196" r="4.5" fill="#111111" stroke="none"/>
    <circle cx="320" cy="196" r="4.5" fill="#111111" stroke="none"/>
    <path d="M264 176 L292 186 M336 176 L308 186" stroke-width="5"/>
    <path d="M284 230 L316 230" stroke-width="4.5"/>
    <path d="M300 262 L300 456" stroke-width="6"/>
    <path d="M298 304 C242 340, 232 388, 256 416" stroke-width="5.5"/>
    <path d="M302 304 C358 340, 368 388, 344 416" stroke-width="5.5"/>
    <path d="M298 456 C272 530, 250 595, 236 652" stroke-width="6"/>
    <ellipse cx="226" cy="656" rx="14" ry="6" stroke-width="5"/>
    <path d="M302 456 C328 530, 350 595, 364 652" stroke-width="6"/>
    <ellipse cx="374" cy="656" rx="14" ry="6" stroke-width="5"/>
  </g>
</svg>
""",
    "stick_shocked": f"""
<svg viewBox="0 0 600 720" width="600" height="720" xmlns="http://www.w3.org/2000/svg">
  {COMMON_DEFS}
  <g filter="url(#handDrawn)" fill="none" stroke="#111111" stroke-linecap="round" stroke-linejoin="round">
    <ellipse cx="300" cy="196" rx="64" ry="66" stroke-width="5.5"/>
    <circle cx="280" cy="192" r="9" stroke-width="4.5"/>
    <circle cx="280" cy="192" r="2.5" fill="#111111" stroke="none"/>
    <circle cx="320" cy="192" r="9" stroke-width="4.5"/>
    <circle cx="320" cy="192" r="2.5" fill="#111111" stroke="none"/>
    <ellipse cx="300" cy="230" rx="10" ry="13" stroke-width="4.5"/>
    <!-- Stress squiggles above head -->
    <path d="M266 112 Q260 94 270 76 M300 108 Q294 90 304 72 M334 112 Q328 94 338 76" stroke-width="4"/>
    <path d="M298 262 C292 330, 294 390, 300 456" stroke-width="6"/>
    <path d="M298 306 C236 306, 212 260, 218 220" stroke-width="5.5"/>
    <path d="M302 306 C364 306, 388 260, 382 220" stroke-width="5.5"/>
    <path d="M298 456 C276 530, 260 595, 250 652" stroke-width="6"/>
    <ellipse cx="240" cy="656" rx="14" ry="6" stroke-width="5"/>
    <path d="M302 456 C324 530, 340 595, 350 652" stroke-width="6"/>
    <ellipse cx="360" cy="656" rx="14" ry="6" stroke-width="5"/>
  </g>
</svg>
""",
    "stick_peeking": f"""
<svg viewBox="0 0 600 720" width="600" height="720" xmlns="http://www.w3.org/2000/svg">
  {COMMON_DEFS}
  <g filter="url(#handDrawn)" fill="none" stroke="#111111" stroke-linecap="round" stroke-linejoin="round">
    <!-- Vertical edge / chapter divider line -->
    <line x1="340" y1="80" x2="340" y2="660" stroke-width="6"/>
    <!-- Stick man peeking out to the right -->
    <ellipse cx="294" cy="240" rx="58" ry="60" stroke-width="5.5"/>
    <circle cx="308" cy="236" r="4" fill="#111111" stroke="none"/>
    <circle cx="332" cy="236" r="4" fill="#111111" stroke="none"/>
    <path d="M306 266 Q320 272 332 264" stroke-width="4"/>
    <path d="M306 298 L338 468" stroke-width="6"/>
    <!-- Hand gripping edge + pointing right -->
    <path d="M312 326 L342 326" stroke-width="5.5"/>
    <path d="M322 356 C368 352, 418 338, 466 328" stroke-width="5.5"/>
    <path d="M338 468 L312 640" stroke-width="6"/>
    <ellipse cx="304" cy="644" rx="14" ry="6" stroke-width="5"/>
  </g>
</svg>
""",
    "stick_tired_phone": f"""
<svg viewBox="0 0 600 720" width="600" height="720" xmlns="http://www.w3.org/2000/svg">
  {COMMON_DEFS}
  <g filter="url(#handDrawn)" fill="none" stroke="#111111" stroke-linecap="round" stroke-linejoin="round">
    <path d="M136 526 L448 526" stroke-width="5.5"/>
    <ellipse cx="268" cy="242" rx="62" ry="64" stroke-width="5.5"/>
    <line x1="274" y1="238" x2="292" y2="238" stroke-width="4.5"/>
    <circle cx="283" cy="242" r="3.5" fill="#111111" stroke="none"/>
    <line x1="306" y1="238" x2="322" y2="238" stroke-width="4.5"/>
    <circle cx="314" cy="242" r="3.5" fill="#111111" stroke="none"/>
    <path d="M286 272 Q302 264 316 272" stroke-width="4"/>
    <path d="M262 306 C246 376, 248 446, 266 522" stroke-width="6"/>
    <path d="M266 522 C316 520, 368 532, 388 618" stroke-width="6"/>
    <ellipse cx="398" cy="622" rx="14" ry="6" stroke-width="5"/>
    <path d="M266 522 C304 536, 344 554, 360 618" stroke-width="6"/>
    <path d="M254 360 C306 390, 348 378, 374 352" stroke-width="5.5"/>
    <rect x="372" y="318" width="20" height="42" rx="4" transform="rotate(-12 382 339)" stroke-width="5"/>
  </g>
</svg>
""",
    "stick_desk_grind": f"""
<svg viewBox="0 0 600 720" width="600" height="720" xmlns="http://www.w3.org/2000/svg">
  {COMMON_DEFS}
  <g filter="url(#handDrawn)" fill="none" stroke="#111111" stroke-linecap="round" stroke-linejoin="round">
    <!-- Desk + Monitor -->
    <path d="M110 436 L340 436 M160 436 L160 644 M290 436 L290 644" stroke-width="5.5"/>
    <path d="M174 282 L174 420 L196 420 L196 282 Z" stroke-width="5"/>
    <line x1="185" y1="420" x2="185" y2="436" stroke-width="5"/>
    <line x1="164" y1="436" x2="206" y2="436" stroke-width="5"/>
    <!-- Screen glow/text lines -->
    <line x1="212" y1="322" x2="246" y2="316" stroke-width="4"/>
    <line x1="212" y1="346" x2="254" y2="346" stroke-width="4"/>
    <line x1="212" y1="370" x2="244" y2="376" stroke-width="4"/>
    <!-- Office Chair -->
    <path d="M408 326 L418 486 L342 486" stroke-width="5.5"/>
    <line x1="382" y1="486" x2="382" y2="626" stroke-width="5.5"/>
    <path d="M342 636 L422 636" stroke-width="5"/>
    <circle cx="348" cy="646" r="7" stroke-width="4"/>
    <circle cx="416" cy="646" r="7" stroke-width="4"/>
    <!-- Stick Man at desk -->
    <ellipse cx="352" cy="248" rx="56" ry="58" stroke-width="5.5"/>
    <circle cx="326" cy="244" r="4" fill="#111111" stroke="none"/>
    <circle cx="356" cy="244" r="4" fill="#111111" stroke="none"/>
    <path d="M316 226 L338 234 M368 226 L346 234" stroke-width="4.5"/>
    <path d="M332 278 L356 278" stroke-width="4"/>
    <path d="M356 306 C366 364, 368 424, 366 482" stroke-width="6"/>
    <path d="M362 346 C318 380, 272 414, 240 434" stroke-width="5.5"/>
    <path d="M366 482 L308 504 L306 620" stroke-width="6"/>
  </g>
</svg>
""",
    "stick_lying_bed": f"""
<svg viewBox="0 0 600 720" width="600" height="720" xmlns="http://www.w3.org/2000/svg">
  {COMMON_DEFS}
  <g filter="url(#handDrawn)" fill="none" stroke="#111111" stroke-linecap="round" stroke-linejoin="round">
    <!-- Bed frame -->
    <path d="M74 420 L74 584 M526 390 L526 584 M74 532 L526 532 M74 492 L526 492" stroke-width="6"/>
    <!-- Blanket lump -->
    <path d="M104 492 C140 426, 260 448, 364 440 L364 492" stroke-width="5.5"/>
    <!-- Pillow -->
    <ellipse cx="456" cy="466" rx="56" ry="22" stroke-width="5"/>
    <!-- Head lying awake overthinking -->
    <ellipse cx="426" cy="410" rx="56" ry="58" stroke-width="5.5"/>
    <circle cx="408" cy="404" r="4" fill="#111111" stroke="none"/>
    <circle cx="436" cy="404" r="4" fill="#111111" stroke="none"/>
    <path d="M396 388 Q408 380 418 388 M426 388 Q438 380 448 388" stroke-width="4"/>
    <path d="M406 436 Q422 428 436 436" stroke-width="4"/>
    <!-- Thought bubble -->
    <circle cx="354" cy="340" r="6" stroke-width="4"/>
    <circle cx="332" cy="316" r="9" stroke-width="4"/>
    <path d="M168 256 C132 256, 128 202, 162 192 C164 146, 224 142, 246 168 C274 146, 326 162, 320 202 C352 214, 344 264, 304 264 C282 282, 232 280, 214 266 C196 276, 174 268, 168 256 Z" stroke-width="5"/>
  </g>
</svg>
""",
    "stick_at_edge": f"""
<svg viewBox="0 0 600 720" width="600" height="720" xmlns="http://www.w3.org/2000/svg">
  {COMMON_DEFS}
  <g filter="url(#handDrawn)" fill="none" stroke="#111111" stroke-linecap="round" stroke-linejoin="round">
    <path d="M70 656 L356 656 L356 704" stroke-width="6.5"/>
    <line x1="356" y1="656" x2="530" y2="656" stroke="#EF4444" stroke-width="5" stroke-dasharray="14 14"/>
    <ellipse cx="312" cy="196" rx="64" ry="66" stroke-width="5.5"/>
    <circle cx="326" cy="194" r="4" fill="#111111" stroke="none"/>
    <circle cx="354" cy="194" r="4" fill="#111111" stroke="none"/>
    <path d="M314 176 L340 184" stroke-width="4.5"/>
    <path d="M324 228 L350 228" stroke-width="4.5"/>
    <path d="M308 262 C298 330, 294 390, 292 456" stroke-width="6"/>
    <path d="M302 306 C258 342, 232 378, 214 408" stroke-width="5.5"/>
    <path d="M306 306 C344 344, 368 378, 382 408" stroke-width="5.5"/>
    <path d="M292 456 C278 530, 270 595, 266 650" stroke-width="6"/>
    <ellipse cx="276" cy="652" rx="14" ry="5" stroke-width="5"/>
    <path d="M294 456 C316 530, 328 595, 334 650" stroke-width="6"/>
    <ellipse cx="344" cy="652" rx="14" ry="5" stroke-width="5"/>
  </g>
</svg>
""",
    "stick_walking_away": f"""
<svg viewBox="0 0 600 720" width="600" height="720" xmlns="http://www.w3.org/2000/svg">
  {COMMON_DEFS}
  <g filter="url(#handDrawn)" fill="none" stroke="#111111" stroke-linecap="round" stroke-linejoin="round">
    <ellipse cx="286" cy="198" rx="62" ry="64" stroke-width="5.5"/>
    <!-- Sad / drained eyes -->
    <circle cx="298" cy="196" r="4" fill="#111111" stroke="none"/>
    <circle cx="326" cy="196" r="4" fill="#111111" stroke="none"/>
    <path d="M288 180 L308 174 M318 174 L338 180" stroke-width="4"/>
    <path d="M298 232 Q314 224 328 232" stroke-width="4"/>
    <!-- Slouched walking torso -->
    <path d="M286 262 C294 330, 300 390, 304 456" stroke-width="6"/>
    <!-- Arm holding heavy briefcase -->
    <path d="M294 312 L286 436" stroke-width="5.5"/>
    <rect x="248" y="446" width="76" height="58" rx="6" fill="#18181B" stroke-width="5"/>
    <path d="M272 446 L272 434 L300 434 L300 446" stroke-width="5"/>
    <!-- Walking legs -->
    <path d="M304 456 L264 650" stroke-width="6"/>
    <ellipse cx="274" cy="654" rx="14" ry="6" stroke-width="5"/>
    <path d="M304 456 L354 646" stroke-width="6"/>
    <ellipse cx="364" cy="650" rx="14" ry="6" stroke-width="5"/>
  </g>
</svg>
""",
    "stick_brain_buddy": f"""
<svg viewBox="0 0 600 720" width="600" height="720" xmlns="http://www.w3.org/2000/svg">
  {COMMON_DEFS}
  <g filter="url(#handDrawn)" fill="none" stroke="#111111" stroke-linecap="round" stroke-linejoin="round">
    <!-- Little stick legs -->
    <path d="M264 468 L256 592" stroke-width="6"/>
    <ellipse cx="246" cy="596" rx="14" ry="6" stroke-width="5"/>
    <path d="M336 468 L344 592" stroke-width="6"/>
    <ellipse cx="354" cy="596" rx="14" ry="6" stroke-width="5"/>
    <!-- Stick arms gesturing -->
    <path d="M188 370 C142 356, 114 334, 92 314" stroke-width="5.5"/>
    <path d="M412 370 C454 396, 466 430, 450 456" stroke-width="5.5"/>
    <!-- Cute Pink Brain Body (modeled on bB6sNC0-e1k) -->
    <path d="M174 368 C154 314, 194 252, 246 254 C264 226, 336 226, 354 254 C406 252, 446 314, 426 368 C440 426, 390 474, 338 468 C314 482, 286 482, 262 468 C210 474, 160 426, 174 368 Z"
          fill="#F9A8D4" stroke="#9D174D" stroke-width="5.5"/>
    <!-- Brain squiggles -->
    <path d="M220 296 Q244 274 268 296 M324 292 Q352 272 378 298 M206 392 Q232 414 256 392 M344 398 Q368 418 394 394"
          stroke="#DB2777" stroke-width="4"/>
    <!-- Cute face on Brain -->
    <circle cx="272" cy="348" r="5" fill="#111111" stroke="none"/>
    <circle cx="328" cy="348" r="5" fill="#111111" stroke="none"/>
    <path d="M288 368 Q300 380 312 368" stroke="#111111" stroke-width="4.5"/>
  </g>
</svg>
""",
}

with sync_playwright() as p:
    browser = p.chromium.launch()
    page = browser.new_page(viewport={"width": 600, "height": 720}, device_scale_factor=2)
    for name, svg in STICK_POSES.items():
        html = f"<!DOCTYPE html><html><body style='margin:0;background:transparent;display:flex;align-items:center;justify-content:center;'>{svg}</body></html>"
        page.set_content(html)
        page.screenshot(path=os.path.join(OUT_DIR, f"{name}.png"), omit_background=True)
        print(f"Rendered {name}.png")
    browser.close()

# Build 4x3 preview sheet on #FAF9F0
sheet = Image.new("RGB", (2600, 2280), "#FAF9F0")
draw = ImageDraw.Draw(sheet)
try:
    fnt = ImageFont.truetype("/System/Library/Fonts/Supplemental/Arial Bold.ttf", 30)
except Exception:
    fnt = ImageFont.load_default()

positions = [
    (30, 20), (670, 20), (1310, 20), (1950, 20),
    (30, 770), (670, 770), (1310, 770), (1950, 770),
    (30, 1520), (670, 1520), (1310, 1520), (1950, 1520),
]
for (name, _), (px, py) in zip(STICK_POSES.items(), positions):
    im = Image.open(os.path.join(OUT_DIR, f"{name}.png")).convert("RGBA").resize((600, 720), Image.LANCZOS)
    sheet.paste(im, (px, py), im)
    label = name.replace("stick_", "").replace("_", " ").upper()
    draw.text((px + 165, py + 695), label, font=fnt, fill="#111111")

sheet_path = os.path.join(OUT_DIR, "_stick_preview_sheet.png")
sheet.save(sheet_path)
print(f"Saved preview sheet -> {sheet_path}")
