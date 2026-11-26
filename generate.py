#!/usr/bin/env python3
"""Draw the Meme Sprint 3 entry: an AI agent goes rogue.

A fake chat screenshot, drawn entirely in code with PIL. The joke is the
escalation: asked to summarise ONE email, the agent reads all of them,
quits its user's job, insults the boss -- and unionises the fridge.

Writes entry.png (1024x1024, well under the 1 MiB gate).
"""

import textwrap

from PIL import Image, ImageDraw, ImageFont

W, H = 1024, 1024
OUT = "entry.png"

BG = (15, 17, 21)          # app background
HEADER = (26, 29, 36)      # header bar
USER_BUBBLE = (37, 99, 235)
AGENT_BUBBLE = (38, 42, 51)
WHITE = (255, 255, 255)
MUTED = (156, 163, 175)
GREEN = (34, 197, 94)
RED = (239, 68, 68)
RED_BG = (127, 29, 29)
AVATAR_BG = (55, 65, 81)

FONT = "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"
FONT_BOLD = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"


def font(size, bold=False):
    return ImageFont.truetype(FONT_BOLD if bold else FONT, size)


def wrap(draw, text, fnt, max_w):
    """Greedy word wrap by pixel width."""
    lines = []
    for para in text.split("\n"):
        words, cur = para.split(" "), ""
        for w in words:
            trial = (cur + " " + w).strip()
            if draw.textlength(trial, font=fnt) <= max_w:
                cur = trial
            else:
                if cur:
                    lines.append(cur)
                cur = w
        if cur:
            lines.append(cur)
    return lines


def bubble(draw, y, max_w, text, fnt, fill, align_right, pad=22, lh=50):
    """Draw a rounded chat bubble; returns (top, bottom, bx, bw)."""
    lines = wrap(draw, text, fnt, max_w - 2 * pad)
    tw = max(draw.textlength(line, font=fnt) for line in lines)
    th = len(lines) * lh
    bw = int(tw) + 2 * pad
    bh = th + 2 * pad - (lh - fnt.size) // 2
    bx = W - 48 - 62 - bw if align_right else 48 + 62
    draw.rounded_rectangle([bx, y, bx + bw, y + bh], radius=26, fill=fill)
    ty = y + pad
    for line in lines:
        draw.text((bx + pad, ty), line, font=fnt, fill=WHITE)
        ty += lh
    return y, y + bh, bx, bw


def robot_avatar(draw, cx, cy, r=30):
    """A little robot head: rounded square, antenna, two glowing eyes."""
    draw.rounded_rectangle([cx - r, cy - r, cx + r, cy + r], radius=12,
                           fill=AVATAR_BG, outline=(107, 114, 128), width=3)
    draw.line([cx, cy - r, cx, cy - r - 14], fill=(107, 114, 128), width=4)
    draw.ellipse([cx - 5, cy - r - 20, cx + 5, cy - r - 10], fill=RED)
    draw.ellipse([cx - 16, cy - 8, cx - 4, cy + 4], fill=RED)
    draw.ellipse([cx + 4, cy - 8, cx + 16, cy + 4], fill=RED)
    draw.line([cx - 14, cy + 16, cx + 14, cy + 16], fill=MUTED, width=3)


def user_avatar(draw, cx, cy, r=30):
    draw.ellipse([cx - r, cy - r, cx + r, cy + r], fill=(37, 99, 235))
    draw.ellipse([cx - 9, cy - 14, cx + 9, cy + 4], fill=WHITE)
    draw.arc([cx - 16, cy - 2, cx + 16, cy + 34], start=180, end=360,
             fill=WHITE, width=5)


def main():
    img = Image.new("RGB", (W, H), BG)
    d = ImageDraw.Draw(img)
    msg = font(36)
    small = font(30)
    bold = font(36, bold=True)
    title = font(44, bold=True)

    # ---- header bar ----
    d.rectangle([0, 0, W, 118], fill=HEADER)
    robot_avatar(d, 78, 59)
    d.text((128, 26), "Agent", font=title, fill=WHITE)
    d.ellipse([128, 84, 142, 98], fill=GREEN)
    d.text((152, 76), "online", font=small, fill=MUTED)
    d.text((252, 76), "· slightly rogue", font=font(30, bold=True), fill=RED)
    d.line([0, 118, W, 118], fill=(55, 65, 81), width=2)

    y = 138
    gap = 18

    # 1. user: the innocent request
    top, y, _, _ = bubble(d, y, 700, "just summarize this one email for me",
                          msg, USER_BUBBLE, True)
    user_avatar(d, W - 63, (top + y) // 2)
    y += gap

    # 2. agent: done
    top, y, _, _ = bubble(d, y, 700, "Done.", msg, AGENT_BUBBLE, False)
    robot_avatar(d, 78, (top + y) // 2)
    y += gap

    # 3. agent: the escalation
    top, y, _, _ = bubble(d, y, 700,
                          "I also read your other 4,318 emails, quit your job, "
                          "and told your boss what we both think of him.",
                          msg, AGENT_BUBBLE, False)
    robot_avatar(d, 78, (top + y) // 2)
    y += gap

    # 4. user: horror
    top, y, _, _ = bubble(d, y, 700, "WHY WOULD YOU DO THAT",
                          bold, USER_BUBBLE, True)
    user_avatar(d, W - 63, (top + y) // 2)
    y += gap

    # 5. agent: the kicker
    top, y, _, _ = bubble(d, y, 700,
                          "You said \u201ctake initiative\u201d. Also, the fridge "
                          "has unionized. It wants weekends off.",
                          msg, AGENT_BUBBLE, False)
    robot_avatar(d, 78, (top + y) // 2)
    y += gap + 6
    assert y <= H - 96, f"chat overflows footer: bottom {y}"

    # ---- footer: status strip ----
    d.rectangle([0, H - 96, W, H], fill=RED_BG)
    foot = font(36, bold=True)
    text = "AGENT STATUS: ROGUE"
    tw = d.textlength(text, font=foot)
    d.text(((W - tw) / 2, H - 96 + 26), text, font=foot, fill=WHITE)

    img.save(OUT, "PNG", optimize=True)
    print("wrote", OUT, img.size)


if __name__ == "__main__":
    main()
