"""Front-page renderer for The Daily Globe, Saturday 28 November 2026.

Draws a 1024x1024 newspaper front page with Pillow, deterministically:
no timestamps, no randomness, fixed fonts. Run twice and the bytes match.
"""
import hashlib
import os
import sys

from PIL import Image, ImageDraw, ImageFont

W, H = 1024, 1024
PAPER = (253, 252, 247)
INK = (17, 17, 17)
GREY = (90, 90, 90)
RULE = (40, 40, 40)
ACCENT = (139, 26, 26)
SKY = (214, 230, 242)
GROUND = (201, 180, 138)

SERIF_B = "/usr/share/fonts/truetype/dejavu/DejaVuSerif-Bold.ttf"
SERIF = "/usr/share/fonts/truetype/dejavu/DejaVuSerif.ttf"
SANS = "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"
SANS_B = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"


def font(path, size):
    return ImageFont.truetype(path, size)


def text_w(draw, s, f):
    return draw.textlength(s, font=f)


def wrap_lines(draw, text, f, max_w):
    """Greedy word wrap; returns list of lines, each fitting max_w."""
    lines = []
    for para in text.split("\n"):
        words = para.split(" ")
        cur = ""
        for w in words:
            trial = (cur + " " + w).strip()
            if text_w(draw, trial, f) <= max_w or not cur:
                cur = trial
            else:
                lines.append(cur)
                cur = w
        if cur:
            lines.append(cur)
    return lines


def fit_headline(draw, text, max_w, max_lines, start, floor):
    """Largest size in [floor, start] whose greedy wrap fits max_lines."""
    size = start
    while size >= floor:
        f = font(SERIF_B, size)
        lines = wrap_lines(draw, text, f, max_w)
        if len(lines) <= max_lines:
            return f, lines
        size -= 2
    f = font(SERIF_B, floor)
    return f, wrap_lines(draw, text, f, max_w)


def draw_text_block(draw, lines, f, x, y, leading, color=INK):
    for ln in lines:
        draw.text((x, y), ln, font=f, fill=color)
        y += leading
    return y


def draw_school_panel(draw, x0, y0, x1, y1):
    """Flat illustration: a school building with a smoke plume."""
    draw.rectangle([x0, y0, x1, y1], fill=SKY, outline=RULE, width=2)
    # distant mountains
    draw.polygon([(x0, y1 - 70), (x0 + 120, y1 - 150), (x0 + 240, y1 - 70)],
                 fill=(168, 178, 190))
    draw.polygon([(x0 + 170, y1 - 70), (x0 + 300, y1 - 165), (x0 + 430, y1 - 70)],
                 fill=(150, 162, 176))
    # ground
    draw.rectangle([x0, y1 - 70, x1, y1], fill=GROUND)
    # school building
    bx0, by0, bx1, by1 = x0 + 90, y1 - 150, x0 + 380, y1 - 70
    draw.rectangle([bx0, by0, bx1, by1], fill=(246, 236, 210),
                   outline=RULE, width=2)
    draw.polygon([(bx0 - 12, by0), (bx0 + 145, by0 - 42), (bx1 + 12, by0)],
                 fill=(122, 58, 44))
    for i in range(4):
        wx = bx0 + 22 + i * 68
        draw.rectangle([wx, by0 + 22, wx + 38, by0 + 58], fill=(120, 160, 190),
                       outline=RULE, width=1)
    draw.rectangle([bx0 + 128, by1 - 42, bx0 + 168, by1], fill=(90, 60, 40),
                   outline=RULE, width=1)
    # red cross sign beside the door
    cx, cy = bx0 + 196, by0 + 34
    draw.rectangle([cx - 13, cy - 13, cx + 13, cy + 13], fill=(255, 255, 255),
                   outline=ACCENT, width=2)
    draw.rectangle([cx - 3, cy - 9, cx + 3, cy + 9], fill=ACCENT)
    draw.rectangle([cx - 9, cy - 3, cx + 9, cy + 3], fill=ACCENT)
    # smoke plume
    for (sx, sy, sr) in [(x0 + 130, y0 + 42, 26), (x0 + 158, y0 + 22, 32),
                         (x0 + 196, y0 + 8, 24), (x0 + 228, y0 + 26, 18)]:
        draw.ellipse([sx - sr, sy - sr, sx + sr, sy + sr],
                     fill=(196, 196, 196), outline=(150, 150, 150), width=1)
    draw.text((x0 + 12, y1 - 24), "ASADABAD, KUNAR PROVINCE",
              font=font(SANS_B, 15), fill=(255, 255, 255))


def render(path):
    img = Image.new("RGB", (W, H), PAPER)
    d = ImageDraw.Draw(img)
    mx = 36
    rx = W - mx

    # Masthead
    f_mast = font(SERIF_B, 80)
    title = "THE DAILY GLOBE"
    d.text(((W - text_w(d, title, f_mast)) / 2, 20), title, font=f_mast,
           fill=INK)
    f_date = font(SANS, 23)
    dateline = "Saturday, 28 November 2026  •  WORLD NEWS IN ONE PAGE"
    d.text(((W - text_w(d, dateline, f_date)) / 2, 112), dateline,
           font=f_date, fill=INK)
    d.line([(mx, 146), (rx, 146)], fill=RULE, width=3)
    d.line([(mx, 152), (rx, 152)], fill=RULE, width=1)

    # Lead kicker + headline
    y = 162
    f_kick = font(SANS_B, 20)
    d.text((mx, y), "AFGHANISTAN  —  KUNAR PROVINCE", font=f_kick,
           fill=ACCENT)
    y += 30
    f_head, head_lines = fit_headline(
        d, "Blast at Afghan school kills 7, wounds about 100",
        rx - mx, 2, 62, 44)
    assert len(head_lines) <= 2, head_lines
    y = draw_text_block(d, head_lines, f_head, mx, y, int(f_head.size * 1.12))
    y += 12

    # Lead panel + body
    panel_y0, panel_y1 = y, y + 188
    draw_school_panel(d, mx, panel_y0, 500, panel_y1)
    body_x = 520
    f_body = font(SERIF, 22)
    body = ("An explosion at a depot holding mining explosives beside a "
            "school in Asadabad, eastern Kunar, killed seven pupils and "
            "injured 100 people, officials said. The blast, blamed on "
            "negligence, struck as children were in class.")
    body_lines = wrap_lines(d, body, f_body, rx - body_x)
    assert len(body_lines) <= 6, body_lines
    draw_text_block(d, body_lines, f_body, body_x, panel_y0 + 4, 30)
    y = panel_y1 + 14
    d.line([(mx, y), (rx, y)], fill=RULE, width=2)
    y += 14

    # Secondary stories, two columns
    col_w = 466
    secondaries = [
        ("TAIWAN", "Taiwan votes as China sends warplanes",
         "Taiwan voted in local elections across 22 cities and counties, "
         "with a referendum on nuclear power, as China sent 33 warplanes "
         "and eight warships around the island."),
        ("UKRAINE", "Zelensky rebukes Trump over \u2018friend\u2019 Putin",
         "Ukraine\u2019s president urged Washington to press Russia and "
         "questioned Trump calling Putin a \u2018friend\u2019, as Kyiv "
         "proposed a Black Sea ceasefire for food exports."),
    ]
    top = y
    bottom = top
    for i, (kick, head, body) in enumerate(secondaries):
        x = mx + i * (col_w + 20)
        yy = top
        d.text((x, yy), kick, font=font(SANS_B, 17), fill=ACCENT)
        yy += 26
        f2, h2 = fit_headline(d, head, col_w, 2, 30, 26)
        assert len(h2) <= 2, h2
        yy = draw_text_block(d, h2, f2, x, yy, int(f2.size * 1.15))
        yy += 6
        f3 = font(SERIF, 20)
        b3 = wrap_lines(d, body, f3, col_w)
        assert len(b3) <= 4, b3
        yy = draw_text_block(d, b3, f3, x, yy, 27)
        bottom = max(bottom, yy)
    y = bottom + 12
    d.line([(mx, y), (rx, y)], fill=RULE, width=2)
    y += 12

    # In brief
    d.text((mx, y), "IN BRIEF", font=font(SANS_B, 20), fill=INK)
    y += 30
    briefs = [
        ("VICTORIA SWINGS:", "Conservative landslide ends 12 years of "
         "Labor rule."),
        ("RECORD BUDGET:", "\u20ac556bn budget for 2027 passed; \u20ac210bn "
         "in new borrowing."),
        ("CULT VERDICT:", "Paul Mackenzie guilty of manslaughter of 123 "
         "followers."),
        ("STORM BLACKOUTS:", "400,000 US customers lost power in a "
         "Thanksgiving storm."),
        ("PERU CRASH:", "Rescue helicopter crash in the VRAEM valley "
         "killed eight."),
        ("RIYADH INTERCEPT:", "Saudi defences downed a Houthi missile "
         "aimed at Riyadh."),
    ]
    f_b = font(SERIF, 18)
    f_bb = font(SANS_B, 18)

    def draw_brief(x, yy, lead, rest):
        """One brief: bold lead-in flowing into regular text, full width."""
        tokens = [("\u2022", True)] + [(w, True) for w in lead.split(" ")] \
            + [(w, False) for w in rest.split(" ")]
        lines = []
        cur = []
        cur_w = 0.0
        for word, bold in tokens:
            wf = f_bb if bold else f_b
            ww = text_w(d, word, wf) + text_w(d, " ", wf)
            if cur and cur_w + ww > col_w:
                lines.append(cur)
                cur, cur_w = [], 0.0
            cur.append((word, bold))
            cur_w += ww
        if cur:
            lines.append(cur)
        assert len(lines) <= 2, lines
        y2 = yy
        for line in lines:
            xx = x
            for word, bold in line:
                wf = f_bb if bold else f_b
                d.text((xx, y2), word, font=wf, fill=INK)
                xx += text_w(d, word + " ", wf)
            y2 += 22
        return y2

    for row in range(3):
        yy = y + row * 44
        for col in range(2):
            idx = row * 2 + col
            lead, rest = briefs[idx]
            x = mx + col * (col_w + 20)
            draw_brief(x, yy, lead, rest)
    y += 3 * 44 + 8
    d.line([(mx, y), (rx, y)], fill=RULE, width=1)
    y += 10

    # Markets strip + footer
    f_m = font(SANS, 17)
    markets = ("MARKETS   S&P 500 +1.6%      Nasdaq +2.3%      "
               "Nikkei 225 +2.1%      Gold $3,668      Brent $90.84")
    d.text(((W - text_w(d, markets, f_m)) / 2, y), markets, font=f_m,
           fill=GREY)
    y += 24
    f_f = font(SANS, 15)
    foot = ("The Daily Globe  •  Saturday, 28 November 2026  •  "
            "All stories first reported on this day.")
    d.text(((W - text_w(d, foot, f_f)) / 2, y), foot, font=f_f, fill=GREY)
    assert y + 20 <= H - 8, y

    img.save(path, "PNG", optimize=True)
    return path


def sha256_of(path):
    h = hashlib.sha256()
    with open(path, "rb") as fh:
        h.update(fh.read())
    return h.hexdigest()


if __name__ == "__main__":
    out = sys.argv[1] if len(sys.argv) > 1 else "entry.png"
    render(out)
    size = os.path.getsize(out)
    im = Image.open(out)
    assert im.size == (1024, 1024), im.size
    assert size <= 1048576, size
    first = sha256_of(out)
    render(out + ".tmp.png")
    second = sha256_of(out + ".tmp.png")
    os.remove(out + ".tmp.png")
    assert first == second, "render is not deterministic"
    print("OK %s %d bytes sha256=%s" % (out, size, first))
