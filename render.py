#!/usr/bin/env python3
"""Draw the 28 November 2026 world-news one-page image.

Fresh implementation: every glyph is drawn with Pillow from the story data
below. No network, no randomness, no timestamps, so repeated runs produce
byte-identical PNG output.
"""

import os
import sys

from PIL import Image, ImageDraw, ImageFont

W, H = 1024, 1024
PAPER = (246, 241, 229)
INK = (25, 25, 25)
MUTED = (107, 100, 85)
RED = (179, 32, 44)
NAVY = (30, 50, 80)
CARD_BG = (255, 253, 246)
CARD_EDGE = (216, 208, 189)
WHITE = (255, 255, 255)
ORANGE = (255, 138, 92)

FONT_DIRS = [
    "/usr/share/fonts/truetype/dejavu",
    "/usr/share/fonts/truetype/liberation",
    "/usr/share/fonts/TTF",
    "/usr/share/fonts",
]


def find_font(bold=False, serif=False):
    names = []
    if serif:
        names = ["DejaVuSerif-Bold.ttf", "DejaVuSerif.ttf"] if bold else ["DejaVuSerif.ttf", "DejaVuSerif-Bold.ttf"]
    elif bold:
        names = ["DejaVuSans-Bold.ttf", "DejaVuSans.ttf"]
    else:
        names = ["DejaVuSans.ttf", "DejaVuSans-Bold.ttf"]
    for d in FONT_DIRS:
        for n in names:
            p = os.path.join(d, n)
            if os.path.exists(p):
                return p
    return None


_SERIF_B = find_font(bold=True, serif=True)
_SANS = find_font(bold=False, serif=False)
_SANS_B = find_font(bold=True, serif=False)


def font(path, size):
    if path:
        return ImageFont.truetype(path, size)
    return ImageFont.load_default()


def serif_b(size):
    return font(_SERIF_B, size)


def sans(size):
    return font(_SANS, size)


def sans_b(size):
    return font(_SANS_B, size)


def wrap(draw, text, fnt, max_w):
    """Greedy word wrap; returns a list of lines that fit max_w."""
    lines = []
    for para in text.split("\n"):
        words = para.split()
        if not words:
            lines.append("")
            continue
        cur = words[0]
        for word in words[1:]:
            trial = cur + " " + word
            if draw.textlength(trial, font=fnt) <= max_w:
                cur = trial
            else:
                lines.append(cur)
                cur = word
        lines.append(cur)
    return lines


def fit_text(draw, text, size, max_w, max_lines, bold_serif=True):
    """Shrink the font until the wrapped text fits max_lines lines."""
    while size > 10:
        fnt = serif_b(size) if bold_serif else sans_b(size)
        lines = wrap(draw, text, fnt, max_w)
        if len(lines) <= max_lines:
            return fnt, lines
        size -= 1
    fnt = serif_b(size) if bold_serif else sans_b(size)
    return fnt, wrap(draw, text, fnt, max_w)


def draw_burst(dr, cx, cy, r_out, r_in, points, fill):
    import math

    pts = []
    for i in range(points * 2):
        r = r_out if i % 2 == 0 else r_in
        a = math.pi * i / points - math.pi / 2
        pts.append((cx + r * math.cos(a), cy + r * math.sin(a)))
    dr.polygon(pts, fill=fill)


def draw_icon(dr, kind, x, y, s, color):
    """Small geometric pictogram inside a s x s box at (x, y)."""
    if kind == "ballot":
        dr.rectangle([x + 8, y + 16, x + s - 8, y + s - 6], outline=color, width=3)
        dr.line([x + 14, y + 12, x + s - 14, y + 12], fill=color, width=3)
        dr.line([x + 14, y + 24, x + 24, y + 34, x + s - 14, y + 14], fill=color, width=3)
    elif kind == "flag":
        dr.rectangle([x + 8, y + 10, x + s - 8, y + 24], fill=(21, 87, 160))
        dr.rectangle([x + 8, y + 24, x + s - 8, y + 38], fill=(255, 213, 0))
        dr.line([x + 8, y + 10, x + 8, y + s - 6], fill=color, width=3)
    elif kind == "drone":
        cx, cy = x + s // 2, y + s // 2
        dr.ellipse([cx - 8, cy - 6, cx + 8, cy + 6], fill=color)
        for dx, dy in [(-1, -1), (1, -1), (-1, 1), (1, 1)]:
            ex, ey = cx + dx * 16, cy + dy * 12
            dr.line([cx, cy, ex, ey], fill=color, width=2)
            dr.ellipse([ex - 7, ey - 3, ex + 7, ey + 3], fill=color)
    elif kind == "scales":
        cx = x + s // 2
        dr.line([cx, y + 8, cx, y + s - 10], fill=color, width=3)
        dr.line([x + 8, y + 12, x + s - 8, y + 12], fill=color, width=3)
        for px in (x + 10, x + s - 26):
            dr.polygon([(px, y + 12), (px + 16, y + 12), (px + 8, y + 30)], outline=color, width=2)
        dr.rectangle([cx - 8, y + s - 10, cx + 8, y + s - 6], fill=color)
    elif kind == "heli":
        dr.ellipse([x + 12, y + 20, x + 38, y + 34], fill=color)
        dr.line([x + 38, y + 27, x + s - 6, y + 22], fill=color, width=3)
        dr.line([x + 8, y + 14, x + s - 8, y + 14], fill=color, width=3)
        dr.line([x + 18, y + 34, x + 16, y + 42], fill=color, width=2)
        dr.line([x + 32, y + 34, x + 34, y + 42], fill=color, width=2)
        dr.line([x + 12, y + 42, x + 38, y + 42], fill=color, width=2)
    elif kind == "check":
        dr.ellipse([x + 6, y + 6, x + s - 6, y + s - 6], outline=color, width=3)
        dr.line([x + 14, y + s // 2, x + s // 2 - 2, y + s - 16, x + s - 12, y + 14], fill=color, width=4)
    elif kind == "euro":
        dr.ellipse([x + 6, y + 6, x + s - 6, y + s - 6], outline=color, width=3)
        fnt = sans_b(26)
        dr.text((x + s // 2, y + s // 2), "€", font=fnt, fill=color, anchor="mm")
    elif kind == "chart":
        dr.line([x + 8, y + s - 10, x + s - 8, y + s - 10], fill=color, width=2)
        dr.line([x + 8, y + s - 10, x + 8, y + 8], fill=color, width=2)
        dr.line([x + 12, y + 34, x + 24, y + 26, x + 34, y + 28, x + s - 10, y + 12], fill=color, width=3)
        dr.polygon([(x + s - 10, y + 12), (x + s - 18, y + 12), (x + s - 10, y + 20)], fill=color)


def draw_headline_art(dr, x, y, w, h):
    """Simple scene: schoolhouse under a blast burst, pale sky."""
    dr.rectangle([x, y, x + w, y + h], fill=(158, 200, 232))
    dr.rectangle([x, y + h - 26, x + w, y + h], fill=(74, 110, 68))
    bx, by, bw, bh = x + 30, y + h - 96, 150, 70
    dr.polygon([(bx - 12, by), (bx + bw // 2, by - 34), (bx + bw + 12, by)], fill=(125, 60, 48))
    dr.rectangle([bx, by, bx + bw, by + bh], fill=(232, 214, 176))
    for i in range(3):
        wx = bx + 16 + i * 46
        dr.rectangle([wx, by + 16, wx + 26, by + 38], fill=(40, 70, 110))
    dr.rectangle([bx + bw // 2 - 13, by + 40, bx + bw // 2 + 13, by + bh], fill=(90, 60, 40))
    draw_burst(dr, x + w - 62, y + 52, 44, 20, 10, (255, 176, 32))
    draw_burst(dr, x + w - 62, y + 52, 28, 13, 10, (255, 110, 40))
    for cx, cy, r in [(x + 40, y + 34, 12), (x + 62, y + 24, 15), (x + 88, y + 34, 11)]:
        dr.ellipse([cx - r, cy - r, cx + r, cy + r], fill=(240, 240, 235))


HEADLINE = {
    "kicker": "AFGHANISTAN  •  SCHOOL BLAST",
    "title": "SEVEN KILLED AS BLAST HITS SCHOOL IN KUNAR",
    "deck": (
        "An explosion beside a middle school in Asadabad, Kunar province, kills "
        "seven people and injures 97, officials say. The blast appears to have "
        "come from a neighbouring depot storing mining explosives."
    ),
    "caption": "Asadabad, Kunar: blast beside a school",
}

CARDS = [
    {
        "accent": (21, 94, 158), "kicker": "TAIWAN", "icon": "ballot",
        "headline": "Taiwan votes as China sends warplanes",
        "body": "Local elections in 22 cities and counties as 33 warplanes and 8 warships circle the island.",
    },
    {
        "accent": (15, 118, 110), "kicker": "UKRAINE", "icon": "flag",
        "headline": "Zelenskyy: press Putin, don't call him 'friend'",
        "body": "Kyiv urges the US to pressure Moscow and questions Trump calling Putin a 'friend'.",
    },
    {
        "accent": (156, 43, 43), "kicker": "DRONES", "icon": "drone",
        "headline": "Russia claims record 1,246 drones downed",
        "body": "Moscow says its defences downed 1,246 Ukrainian drones overnight — a record, unconfirmed claim.",
    },
    {
        "accent": (138, 90, 29), "kicker": "KENYA", "icon": "scales",
        "headline": "Cult leader guilty over 123 more deaths",
        "body": "Paul Mackenzie is convicted of the manslaughter of 123 followers he told to fast to death.",
    },
    {
        "accent": (46, 125, 50), "kicker": "PERU", "icon": "heli",
        "headline": "Army helicopter crash kills eight",
        "body": "A military helicopter crashes in the remote VRAEM valley; the pilot is the sole survivor.",
    },
    {
        "accent": (109, 40, 217), "kicker": "AUSTRALIA", "icon": "check",
        "headline": "Conservatives sweep Victoria election",
        "body": "The conservatives win a landslide in Victoria, ending 12 years of Labor rule in the state.",
    },
    {
        "accent": (30, 58, 95), "kicker": "GERMANY", "icon": "euro",
        "headline": "Record €556bn budget passes",
        "body": "The Bundestag approves a record 2027 budget, 317–260, with €210.4bn in new borrowing.",
    },
    {
        "accent": (194, 65, 12), "kicker": "MARKETS", "icon": "chart",
        "headline": "Wall Street rallies into month's end",
        "body": "The S&P 500 climbs 1.6% and the Nasdaq 2.3% as tech rebounds; gold up 3.8%, Brent down 4%.",
    },
]

BRIEFS = (
    "Saudi defences stop a Houthi missile aimed at Riyadh  •  "
    "Israeli strike kills two MSF staff in Gaza City  •  "
    "Two American jets clip wings at Reagan National  •  "
    "Canada's top court upholds Quebec symbols ban  •  "
    "Eight dead on a migrant boat off the Canary Islands  •  "
    "OpenAI sues Apple over trade secrets"
)


def draw_card(dr, x, y, w, h, card):
    dr.rectangle([x, y, x + w, y + h], fill=CARD_BG, outline=CARD_EDGE, width=1)
    dr.rectangle([x, y, x + w, y + 4], fill=card["accent"])
    kf = sans_b(14)
    dr.text((x + 12, y + 12), card["kicker"], font=kf, fill=card["accent"])
    icon_x, icon_y, icon_s = x + w - 60, y + 34, 48
    draw_icon(dr, card["icon"], icon_x, icon_y, icon_s, card["accent"])
    hf, lines = fit_text(dr, card["headline"], 21, w - 24 - 62, 2)
    ty = y + 34
    for line in lines:
        dr.text((x + 12, ty), line, font=hf, fill=INK)
        ty += hf.size + 3
    bf = sans(14)
    body_lines = wrap(dr, card["body"], bf, w - 24 - 62)
    room = (y + h - 4 - (ty + 4)) // 18
    body_lines = body_lines[:max(room, 1)]
    by = ty + 4
    for line in body_lines:
        dr.text((x + 12, by), line, font=bf, fill=(51, 51, 51))
        by += 18


def render(out_path):
    img = Image.new("RGB", (W, H), PAPER)
    dr = ImageDraw.Draw(img)
    mx = 36
    cw = W - 2 * mx

    # Masthead
    mf = serif_b(54)
    dr.text((mx, 22), "THE WORLD IN ONE DAY", font=mf, fill=INK)
    dr.line([mx, 96, mx + cw, 96], fill=INK, width=2)
    df = sans_b(21)
    dr.text((mx, 106), "SATURDAY  •  28 NOVEMBER 2026", font=df, fill=RED)
    rf = sans_b(15)
    tag = "ONE DAY  •  ONE PAGE"
    dr.text((mx + cw - dr.textlength(tag, font=rf), 110), tag, font=rf, fill=MUTED)
    dr.line([mx, 134, mx + cw, 134], fill=INK, width=3)
    dr.line([mx, 139, mx + cw, 139], fill=INK, width=1)

    # Headline block
    hx, hy, hw, hh = mx, 150, cw, 196
    dr.rectangle([hx, hy, hx + hw, hy + hh], fill=NAVY)
    kf = sans_b(17)
    dr.text((hx + 18, hy + 14), HEADLINE["kicker"], font=kf, fill=ORANGE)
    art_x, art_y, art_w, art_h = hx + hw - 318, hy + 16, 300, 128
    draw_headline_art(dr, art_x, art_y, art_w, art_h)
    cf = sans(12)
    dr.text((art_x, art_y + art_h + 6), HEADLINE["caption"], font=cf, fill=(190, 200, 215))
    hf, lines = fit_text(dr, HEADLINE["title"], 40, hw - 360, 2)
    ty = hy + 40
    for line in lines:
        dr.text((hx + 18, ty), line, font=hf, fill=WHITE)
        ty += hf.size + 4
    df2 = sans(17)
    deck_lines = wrap(dr, HEADLINE["deck"], df2, hw - 360)[:3]
    dy = ty + 6
    for line in deck_lines:
        dr.text((hx + 18, dy), line, font=df2, fill=(225, 230, 238))
        dy += 22

    # Card grid: 2 columns x 4 rows
    gx, gy = mx, 358
    col_w, row_h, gap_x, gap_y = 470, 128, 12, 10
    for i, card in enumerate(CARDS):
        cx = gx + (i % 2) * (col_w + gap_x)
        cy = gy + (i // 2) * (row_h + gap_y)
        draw_card(dr, cx, cy, col_w, row_h, card)

    # Briefs strip
    by0 = gy + 4 * row_h + 3 * gap_y + 12
    dr.line([mx, by0, mx + cw, by0], fill=INK, width=2)
    bf = sans_b(16)
    label = "ALSO:  "
    lw = dr.textlength(label, font=bf)
    tf = sans(16)
    blines = wrap(dr, BRIEFS, tf, cw - lw)
    ty = by0 + 10
    dr.text((mx, ty), label, font=bf, fill=INK)
    for j, line in enumerate(blines):
        dr.text((mx + (lw if j == 0 else 0), ty), line, font=tf, fill=INK)
        ty += 21

    # Footer
    fy = H - 30
    dr.line([mx, fy - 8, mx + cw, fy - 8], fill=MUTED, width=1)
    ff = sans(12)
    dr.text(
        (mx, fy),
        "Reported 28 Nov 2026  •  Sources: Reuters, AP, AFP, The Hindu, NDTV, Dawn  •  Claims labelled as reported.",
        font=ff,
        fill=MUTED,
    )

    img.save(out_path, format="PNG", optimize=True)


def main(argv):
    out_path = argv[1] if len(argv) > 1 else "entry.png"
    render(out_path)


if __name__ == "__main__":
    main(sys.argv)
