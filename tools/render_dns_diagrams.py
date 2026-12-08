"""Render minimalist, editorial-grade diagrams for the DNS post.

Strict visual principle: diagrams use icons, arrows, hierarchy blocks, and short labels only.
Message header layout uses crisp monochrome textbook formatting.
"""
from __future__ import annotations

import math
from pathlib import Path
from PIL import Image, ImageDraw, ImageFilter, ImageFont

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "assets/images/network/how-dns-works"
OUT.mkdir(parents=True, exist_ok=True)

S = 3
FONT_MONO = "C:/Windows/Fonts/CascadiaMono.ttf"

BG = (250, 251, 253, 255)
DOT = (218, 226, 236, 255)
WHITE = (255, 255, 255, 255)
INK = (15, 23, 42, 255)
INK_SUB = (71, 85, 105, 255)
INK_MUTED = (100, 116, 139, 255)
SLATE_BG = (244, 247, 251, 255)
SLATE_BD = (203, 213, 225, 255)
CARD_BD = (220, 227, 236, 255)

BLUE = (37, 99, 235, 255)
BLUE_DARK = (29, 78, 216, 255)
BLUE_BG = (239, 246, 255, 255)
BLUE_BD = (147, 197, 253, 255)

TEAL = (13, 148, 136, 255)
TEAL_DARK = (15, 118, 110, 255)
TEAL_BG = (240, 253, 250, 255)
TEAL_BD = (153, 246, 228, 255)

AMBER = (180, 83, 9, 255)
AMBER_DARK = (146, 64, 14, 255)
AMBER_BG = (255, 251, 235, 255)
AMBER_BD = (252, 211, 77, 255)

GREEN = (21, 128, 61, 255)
GREEN_BG = (240, 253, 244, 255)
GREEN_BD = (134, 239, 172, 255)


def mono(size: float, weight: str = "Regular") -> ImageFont.FreeTypeFont:
    f = ImageFont.truetype(FONT_MONO, int(round(size * S)))
    f.set_variation_by_name(weight)
    return f


def sc(v: float) -> int:
    return int(round(v * S))


def new_canvas(w: int, h: int) -> Image.Image:
    img = Image.new("RGBA", (w * S, h * S), BG)
    draw = ImageDraw.Draw(img)
    r = max(1, int(round(1.0 * S)))
    for x in range(18, w - 12, 24):
        for y in range(18, h - 12, 24):
            cx, cy = sc(x), sc(y)
            draw.ellipse((cx - r, cy - r, cx + r, cy + r), fill=DOT)
    return img


def save_retina(img: Image.Image, path: Path, logical_w: int, logical_h: int) -> None:
    out = img.resize((logical_w * 2, logical_h * 2), Image.Resampling.LANCZOS).convert("RGB")
    out.save(path, format="PNG", optimize=True)


def shadow_box(
    img: Image.Image,
    x: float,
    y: float,
    w: float,
    h: float,
    r: float = 12,
    fill=WHITE,
    outline=CARD_BD,
    width: float = 1.3,
    shadow: bool = True,
    shadow_alpha: int = 15,
) -> None:
    if shadow:
        layer = Image.new("RGBA", img.size, (0, 0, 0, 0))
        sd = ImageDraw.Draw(layer)
        sd.rounded_rectangle(
            (sc(x), sc(y + 4), sc(x + w), sc(y + h + 4)),
            radius=sc(r),
            fill=(15, 23, 42, shadow_alpha),
        )
        layer = layer.filter(ImageFilter.GaussianBlur(radius=sc(7)))
        img.alpha_composite(layer)

    d = ImageDraw.Draw(img)
    d.rounded_rectangle(
        (sc(x), sc(y), sc(x + w), sc(y + h)),
        radius=sc(r),
        fill=fill,
        outline=outline,
        width=max(1, sc(width)),
    )


def dashed_line(
    draw: ImageDraw.ImageDraw,
    x1: float,
    y1: float,
    x2: float,
    y2: float,
    color=SLATE_BD,
    width: float = 1.4,
    dash: float = 6,
    gap: float = 4.5,
) -> None:
    dx, dy = x2 - x1, y2 - y1
    dist = math.hypot(dx, dy)
    if dist == 0:
        return
    ux, uy = dx / dist, dy / dist
    pos = 0.0
    w_px = max(1, sc(width))
    while pos < dist:
        end = min(pos + dash, dist)
        draw.line(
            (sc(x1 + ux * pos), sc(y1 + uy * pos), sc(x1 + ux * end), sc(y1 + uy * end)),
            fill=color,
            width=w_px,
        )
        pos += dash + gap


def text_size(
    draw: ImageDraw.ImageDraw, text: str, font: ImageFont.FreeTypeFont
) -> tuple[float, float]:
    l, t, r, b = draw.textbbox((0, 0), text, font=font)
    return (r - l) / S, (b - t) / S


def draw_centered_text(
    draw: ImageDraw.ImageDraw,
    cx: float,
    cy: float,
    text: str,
    font: ImageFont.FreeTypeFont,
    fill=INK,
) -> None:
    draw.text((sc(cx), sc(cy)), text, font=font, fill=fill, anchor="mm")


def draw_pill(
    draw: ImageDraw.ImageDraw,
    cx: float,
    cy: float,
    text: str,
    font: ImageFont.FreeTypeFont,
    fill=SLATE_BG,
    outline=SLATE_BD,
    text_color=INK,
    px: float = 9,
    py: float = 4,
    r: float = 6,
) -> tuple[float, float]:
    tw, th = text_size(draw, text, font)
    pw, ph = tw + px * 2, th + py * 2
    x0, y0 = cx - pw / 2, cy - ph / 2
    draw.rounded_rectangle(
        (sc(x0), sc(y0), sc(x0 + pw), sc(y0 + ph)),
        radius=sc(r),
        fill=fill,
        outline=outline,
        width=max(1, sc(1.1)),
    )
    draw.text((sc(cx), sc(cy)), text, font=font, fill=text_color, anchor="mm")
    return pw, ph


def arrowhead(
    draw: ImageDraw.ImageDraw,
    tip: tuple[float, float],
    angle: float,
    color=BLUE,
    length: float = 9.0,
    half_w: float = 4.6,
) -> None:
    tx, ty = tip
    bx = tx - length * math.cos(angle)
    by = ty - length * math.sin(angle)
    px = -half_w * math.sin(angle)
    py = half_w * math.cos(angle)
    draw.polygon(
        [(sc(tx), sc(ty)), (sc(bx + px), sc(by + py)), (sc(bx - px), sc(by - py))],
        fill=color,
    )


def draw_arrow(
    draw: ImageDraw.ImageDraw,
    p1: tuple[float, float],
    p2: tuple[float, float],
    color=BLUE,
    width: float = 2.0,
    dashed: bool = False,
) -> None:
    x1, y1 = p1
    x2, y2 = p2
    ang = math.atan2(y2 - y1, x2 - x1)
    ex = x2 - 7.5 * math.cos(ang)
    ey = y2 - 7.5 * math.sin(ang)
    if dashed:
        dashed_line(draw, x1, y1, ex, ey, color=color, width=width, dash=6, gap=4)
    else:
        draw.line((sc(x1), sc(y1), sc(ex), sc(ey)), fill=color, width=max(1, sc(width)))
    arrowhead(draw, (x2, y2), ang, color=color)


def icon_laptop(
    draw: ImageDraw.ImageDraw, cx: float, cy: float, color=INK, size: float = 15
) -> None:
    w, h = size * 1.15, size * 0.72
    x0, y0 = cx - w / 2, cy - h / 2 - 2
    draw.rounded_rectangle(
        (sc(x0), sc(y0), sc(x0 + w), sc(y0 + h)),
        radius=sc(2.2),
        outline=color,
        width=max(1, sc(1.7)),
    )
    base_y = y0 + h + 2.8
    draw.line(
        (sc(cx - w * 0.65), sc(base_y), sc(cx + w * 0.65), sc(base_y)),
        fill=color,
        width=max(1, sc(1.9)),
    )


def icon_server(
    draw: ImageDraw.ImageDraw, cx: float, cy: float, color=INK, size: float = 15
) -> None:
    w, h = size * 1.1, size * 0.42
    for offset in (-size * 0.27, size * 0.25):
        x0, y0 = cx - w / 2, cy + offset - h / 2
        draw.rounded_rectangle(
            (sc(x0), sc(y0), sc(x0 + w), sc(y0 + h)),
            radius=sc(2.0),
            outline=color,
            width=max(1, sc(1.6)),
        )
        dot_x = x0 + 3.5
        dot_y = y0 + h / 2
        r = 1.2
        draw.ellipse(
            (sc(dot_x - r), sc(dot_y - r), sc(dot_x + r), sc(dot_y + r)),
            fill=color,
        )


# ============================================================
# 1. DNS Recursive + Iterative Resolution Flow
# ============================================================
def render_dns_resolution_clean() -> None:
    W, H = 1280, 480
    img = new_canvas(W, H)

    # Left: Client x=36..268 (w=232, y=158..322)
    shadow_box(img, 36, 158, 232, 164, r=14, outline=BLUE_BD, width=1.6)
    # Center: Recursive Resolver x=466..710 (w=244, y=158..322)
    shadow_box(img, 466, 158, 244, 164, r=14, outline=TEAL_BD, width=1.6)

    # Right: 3 Hierarchy Cards x=956..1244 (w=288, h=110 each)
    shadow_box(img, 956, 40, 288, 110, r=14, outline=AMBER_BD, width=1.6)
    shadow_box(img, 956, 185, 288, 110, r=14, outline=BLUE_BD, width=1.6)
    shadow_box(img, 956, 330, 288, 110, r=14, outline=GREEN_BD, width=1.6)

    d = ImageDraw.Draw(img)

    # --- Client Card ---
    icon_laptop(d, 74, 196, color=BLUE_DARK, size=15)
    d.text((sc(96), sc(196)), "Client", font=mono(14, "Bold"), fill=BLUE_DARK, anchor="lm")
    draw_pill(d, 152, 246, "Stub Resolver", mono(10.5, "SemiBold"), fill=BLUE_BG, outline=BLUE_BD, text_color=BLUE_DARK, px=12, py=4.5)
    draw_pill(d, 152, 290, "OS / Browser Cache", mono(9.5, "SemiBold"), fill=SLATE_BG, outline=SLATE_BD, text_color=INK_SUB, px=10, py=4)

    # --- Recursive Resolver Card ---
    icon_server(d, 504, 196, color=TEAL_DARK, size=15)
    d.text((sc(526), sc(196)), "Resolver", font=mono(14, "Bold"), fill=TEAL_DARK, anchor="lm")
    draw_pill(d, 588, 246, "Recursive (ISP / 8.8.8.8)", mono(9.5, "SemiBold"), fill=TEAL_BG, outline=TEAL_BD, text_color=TEAL_DARK, px=10, py=4.5)
    draw_pill(d, 588, 290, "DNS Cache (TTL)", mono(9.5, "SemiBold"), fill=SLATE_BG, outline=SLATE_BD, text_color=INK_SUB, px=12, py=4)

    # --- Right 1: Root NS ---
    icon_server(d, 992, 76, color=AMBER_DARK, size=14)
    d.text((sc(1014), sc(76)), "Root NS", font=mono(13.5, "Bold"), fill=AMBER_DARK, anchor="lm")
    draw_pill(d, 1188, 76, "Root (.)", mono(10, "Bold"), fill=AMBER_BG, outline=AMBER_BD, text_color=AMBER_DARK, px=9, py=3)
    draw_pill(d, 1100, 118, "Knows TLD (.com)", mono(9.5, "SemiBold"), fill=SLATE_BG, outline=SLATE_BD, text_color=INK_SUB, px=12, py=3.5)

    # --- Right 2: TLD NS ---
    icon_server(d, 992, 221, color=BLUE_DARK, size=14)
    d.text((sc(1014), sc(221)), "TLD NS", font=mono(13.5, "Bold"), fill=BLUE_DARK, anchor="lm")
    draw_pill(d, 1188, 221, ".com", mono(10.5, "Bold"), fill=BLUE_BG, outline=BLUE_BD, text_color=BLUE_DARK, px=10, py=2.5)
    draw_pill(d, 1100, 263, "Knows Auth NS", mono(9.5, "SemiBold"), fill=SLATE_BG, outline=SLATE_BD, text_color=INK_SUB, px=12, py=3.5)

    # --- Right 3: Authoritative NS ---
    icon_server(d, 992, 366, color=GREEN, size=14)
    d.text((sc(1014), sc(366)), "Auth NS", font=mono(13.5, "Bold"), fill=GREEN, anchor="lm")
    draw_pill(d, 1168, 366, "example.com", mono(9.5, "Bold"), fill=GREEN_BG, outline=GREEN_BD, text_color=GREEN, px=8, py=2.5)
    draw_pill(d, 1100, 408, "A  93.184.216.34", mono(10, "Bold"), fill=GREEN_BG, outline=GREEN_BD, text_color=GREEN, px=12, py=3.5)

    # --- Left Arrows: Recursive (1 & 8) ---
    draw_pill(d, 367, 134, "Recursive Query", mono(10, "Bold"), fill=WHITE, outline=SLATE_BD, text_color=INK_MUTED, px=10, py=3.5, r=10)

    draw_arrow(d, (272, 214), (460, 214), color=BLUE, width=2.2)
    draw_pill(d, 367, 191, "1. example.com?", mono(10, "Bold"), fill=BLUE_BG, outline=BLUE_BD, text_color=BLUE_DARK, px=9, py=3)

    draw_arrow(d, (460, 274), (272, 274), color=GREEN, width=2.2)
    draw_pill(d, 367, 299, "8. 93.184.216.34", mono(10, "Bold"), fill=GREEN_BG, outline=GREEN_BD, text_color=GREEN, px=9, py=3)

    # --- Right Arrows: Iterative (2-3, 4-5, 6-7) ---
    draw_pill(d, 833, 28, "Iterative Queries", mono(10, "Bold"), fill=WHITE, outline=SLATE_BD, text_color=INK_MUTED, px=10, py=3.5, r=10)

    # 2 & 3: Resolver <-> Root NS (clean orthogonal elbows)
    # 2: Resolver top (x=642, y=156) up to y=74 -> right to Root (x=950, y=74)
    d.line((sc(642), sc(156), sc(642), sc(74)), fill=AMBER, width=max(1, sc(2.0)))
    draw_arrow(d, (642, 74), (950, 74), color=AMBER, width=2.0)
    draw_pill(d, 808, 74, "2. example.com?", mono(9.5, "Bold"), fill=AMBER_BG, outline=AMBER_BD, text_color=AMBER_DARK, px=9, py=3)

    # 3: Root (x=952, y=118) left to x=684 -> down into Resolver top (x=684, y=154)
    dashed_line(d, 952, 118, 684, 118, color=AMBER, width=1.9, dash=6, gap=4)
    draw_arrow(d, (684, 118), (684, 154), color=AMBER, width=1.9, dashed=True)
    draw_pill(d, 818, 118, "3. Ask .com TLD", mono(9.5, "SemiBold"), fill=WHITE, outline=AMBER_BD, text_color=AMBER_DARK, px=9, py=3)

    # 4 & 5: Resolver <-> TLD NS (straight horizontal pair)
    draw_arrow(d, (714, 218), (950, 218), color=BLUE, width=2.0)
    draw_pill(d, 832, 218, "4. example.com?", mono(9.5, "Bold"), fill=BLUE_BG, outline=BLUE_BD, text_color=BLUE_DARK, px=9, py=3)

    draw_arrow(d, (950, 262), (714, 262), color=BLUE, width=1.9, dashed=True)
    draw_pill(d, 832, 262, "5. Ask Auth NS", mono(9.5, "SemiBold"), fill=WHITE, outline=BLUE_BD, text_color=BLUE_DARK, px=9, py=3)

    # 6 & 7: Resolver <-> Auth NS (clean bottom orthogonal elbows)
    # 6: Resolver bottom (x=684, y=324) down to y=362 -> right to Auth NS (x=950, y=362)
    d.line((sc(684), sc(324), sc(684), sc(362)), fill=GREEN, width=max(1, sc(2.0)))
    draw_arrow(d, (684, 362), (950, 362), color=GREEN, width=2.0)
    draw_pill(d, 818, 362, "6. example.com?", mono(9.5, "Bold"), fill=GREEN_BG, outline=GREEN_BD, text_color=GREEN, px=9, py=3)

    # 7: Auth NS (x=952, y=408) left to x=642 -> up into Resolver bottom (x=642, y=326)
    dashed_line(d, 952, 408, 642, 408, color=GREEN, width=1.9, dash=6, gap=4)
    draw_arrow(d, (642, 408), (642, 326), color=GREEN, width=1.9, dashed=True)
    draw_pill(d, 808, 408, "7. 93.184.216.34", mono(9.5, "Bold"), fill=WHITE, outline=GREEN_BD, text_color=GREEN, px=9, py=3)

    save_retina(img, OUT / "dns-resolution-flow.png", W, H)


# ============================================================
# 2. DNS 12-Byte Message Header & Sections (Strict Monochrome, RFC 1035)
# ============================================================
def render_dns_header_mono() -> None:
    W, H = 980, 410
    img = Image.new("RGBA", (W * S, H * S), WHITE)
    d = ImageDraw.Draw(img)

    BLACK = (15, 23, 42, 255)
    GRAY_TEXT = (71, 85, 105, 255)
    GRAY_FILL = (244, 246, 248, 255)
    GRAY_DARK_FILL = (232, 236, 240, 255)
    GRAY_LINE = (148, 163, 184, 255)

    # 32 bits * 22px = 704px wide; x0 = 56 -> ends at 760
    x0 = 56
    bw = 22
    gw = 32 * bw  # 704

    # Bit ruler along top: 0, 16, 31 (plus sub-marks for flags: 16..31)
    y_ruler = 38
    for bit, label in [(0, "0"), (16, "16"), (21, "21"), (24, "24"), (28, "28"), (31, "31")]:
        bx = x0 + (bit * bw if bit < 31 else gw)
        anc = "lb" if bit == 0 else ("rb" if bit == 31 else "mb")
        d.text((sc(bx), sc(y_ruler - 6)), label, font=mono(10, "SemiBold"), fill=GRAY_TEXT, anchor=anc)
        d.line((sc(bx), sc(y_ruler), sc(bx), sc(y_ruler + 5)), fill=GRAY_LINE, width=max(1, sc(1.2)))

    def mcell(x: float, y: float, w: float, h: float, title: str, sub: str | None = None,
              fill=WHITE, dashed: bool = False) -> None:
        if dashed:
            d.rectangle((sc(x), sc(y), sc(x + w), sc(y + h)), fill=fill)
            dashed_line(d, x, y, x + w, y, color=BLACK, width=1.6, dash=7, gap=4)
            dashed_line(d, x, y + h, x + w, y + h, color=BLACK, width=1.6, dash=7, gap=4)
            dashed_line(d, x, y, x, y + h, color=BLACK, width=1.6, dash=7, gap=4)
            dashed_line(d, x + w, y, x + w, y + h, color=BLACK, width=1.6, dash=7, gap=4)
        else:
            d.rectangle((sc(x), sc(y), sc(x + w), sc(y + h)), fill=fill, outline=BLACK, width=max(1, sc(1.6)))
        if sub:
            draw_centered_text(d, x + w / 2, y + h / 2 - 8, title, mono(11.5, "Bold"), fill=BLACK)
            draw_centered_text(d, x + w / 2, y + h / 2 + 10, sub, mono(9.2, "Regular"), fill=GRAY_TEXT)
        else:
            draw_centered_text(d, x + w / 2, y + h / 2, title, mono(11.5, "Bold"), fill=BLACK)

    y0 = 46
    rh0 = 64  # taller row 0 for 1-bit vertical flag labels
    rh = 54

    # Row 0: Transaction ID (16b) | Flags (16b: QR 1, Opcode 4, AA 1, TC 1, RD 1, RA 1, Z 3, RCODE 4)
    mcell(x0, y0, 16 * bw, rh0, "Transaction ID", "16 bits", fill=GRAY_FILL)

    fx = x0 + 16 * bw
    # Bit 16: QR (1b)
    flag_specs = [
        (1, "QR", True, GRAY_DARK_FILL),
        (4, "Opcode", False, GRAY_FILL),
        (1, "AA", True, GRAY_DARK_FILL),
        (1, "TC", True, GRAY_DARK_FILL),
        (1, "RD", True, GRAY_DARK_FILL),
        (1, "RA", True, GRAY_DARK_FILL),
        (3, "Z", False, WHITE),
        (4, "RCODE", False, GRAY_FILL),
    ]
    cur = fx
    for bits, name, vertical, bg in flag_specs:
        w = bits * bw
        d.rectangle((sc(cur), sc(y0), sc(cur + w), sc(y0 + rh0)), fill=bg, outline=BLACK, width=max(1, sc(1.4)))
        if vertical:
            for ci, ch in enumerate(name):
                draw_centered_text(d, cur + w / 2, y0 + 21 + ci * 20, ch, mono(10, "Bold"), fill=BLACK)
        else:
            draw_centered_text(d, cur + w / 2, y0 + rh0 / 2 - 8, name, mono(10, "Bold"), fill=BLACK)
            draw_centered_text(d, cur + w / 2, y0 + rh0 / 2 + 10, f"{bits}b", mono(8.8, "Regular"), fill=GRAY_TEXT)
        cur += w

    # Row 1: QDCOUNT (16b) | ANCOUNT (16b)
    y1 = y0 + rh0
    mcell(x0, y1, 16 * bw, rh, "QDCOUNT", "Question Count (16b)", fill=WHITE)
    mcell(x0 + 16 * bw, y1, 16 * bw, rh, "ANCOUNT", "Answer Count (16b)", fill=WHITE)

    # Row 2: NSCOUNT (16b) | ARCOUNT (16b)
    y2 = y1 + rh
    mcell(x0, y2, 16 * bw, rh, "NSCOUNT", "Authority Count (16b)", fill=WHITE)
    mcell(x0 + 16 * bw, y2, 16 * bw, rh, "ARCOUNT", "Additional Count (16b)", fill=WHITE)

    # Double separator line after 12-byte header
    y_sep = y2 + rh
    d.line((sc(x0), sc(y_sep + 3), sc(x0 + gw), sc(y_sep + 3)), fill=BLACK, width=max(1, sc(1.6)))

    # Variable 4 sections below
    y3 = y_sep + 9
    sh = 38
    sections = [
        ("Question", "Queried Name (QNAME), Type (A / AAAA / HTTPS), Class (IN)"),
        ("Answer", "Resource Records answering the query (+ TTL)"),
        ("Authority", "NS records pointing to authoritative servers"),
        ("Additional", "Glue records & EDNS0 OPT (UDP size > 512B)"),
    ]
    for i, (sec_name, sec_sub) in enumerate(sections):
        sy = y3 + i * sh
        d.rectangle((sc(x0), sc(sy), sc(x0 + gw), sc(sy + sh)), fill=WHITE if i % 2 == 0 else GRAY_FILL)
        dashed_line(d, x0, sy, x0 + gw, sy, color=GRAY_LINE if i > 0 else BLACK, width=1.4, dash=6, gap=4)
        dashed_line(d, x0, sy, x0, sy + sh, color=BLACK, width=1.6, dash=6, gap=4)
        dashed_line(d, x0 + gw, sy, x0 + gw, sy + sh, color=BLACK, width=1.6, dash=6, gap=4)
        if i == len(sections) - 1:
            dashed_line(d, x0, sy + sh, x0 + gw, sy + sh, color=BLACK, width=1.6, dash=6, gap=4)
        d.text((sc(x0 + 16), sc(sy + sh / 2)), sec_name, font=mono(10.5, "Bold"), fill=BLACK, anchor="lm")
        d.text((sc(x0 + 148), sc(sy + sh / 2)), sec_sub, font=mono(9.5, "Regular"), fill=GRAY_TEXT, anchor="lm")

    # Right-side dimension brackets
    bx = x0 + gw + 22
    # 12-byte Header bracket
    d.line((sc(bx - 6), sc(y0 + 2), sc(bx), sc(y0 + 2)), fill=BLACK, width=max(1, sc(1.6)))
    d.line((sc(bx), sc(y0 + 2), sc(bx), sc(y_sep - 2)), fill=BLACK, width=max(1, sc(1.6)))
    d.line((sc(bx - 6), sc(y_sep - 2), sc(bx), sc(y_sep - 2)), fill=BLACK, width=max(1, sc(1.6)))
    d.text((sc(bx + 12), sc((y0 + y_sep) / 2 - 8)), "DNS Header", font=mono(11, "Bold"), fill=BLACK, anchor="lm")
    d.text((sc(bx + 12), sc((y0 + y_sep) / 2 + 10)), "12 bytes fixed", font=mono(9.5, "Regular"), fill=GRAY_TEXT, anchor="lm")

    # Variable sections bracket
    y_end = y3 + len(sections) * sh
    d.line((sc(bx - 6), sc(y3 + 2), sc(bx), sc(y3 + 2)), fill=GRAY_TEXT, width=max(1, sc(1.4)))
    d.line((sc(bx), sc(y3 + 2), sc(bx), sc(y_end - 2)), fill=GRAY_TEXT, width=max(1, sc(1.4)))
    d.line((sc(bx - 6), sc(y_end - 2), sc(bx), sc(y_end - 2)), fill=GRAY_TEXT, width=max(1, sc(1.4)))
    d.text((sc(bx + 12), sc((y3 + y_end) / 2 - 8)), "Sections", font=mono(11, "Bold"), fill=BLACK, anchor="lm")
    d.text((sc(bx + 12), sc((y3 + y_end) / 2 + 10)), "variable", font=mono(9.5, "Regular"), fill=GRAY_TEXT, anchor="lm")

    save_retina(img, OUT / "dns-message-header.png", W, H)


if __name__ == "__main__":
    render_dns_resolution_clean()
    render_dns_header_mono()
    print("Rendered 2 DNS diagrams to", OUT)
