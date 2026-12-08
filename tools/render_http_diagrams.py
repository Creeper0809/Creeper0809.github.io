"""Render minimalist, editorial-grade diagrams for the HTTP/1.1, HTTP/2, and HTTP/3 post.

Strict visual principle: diagrams use icons, arrows, protocol blocks, stream lanes,
and short labels only. Explanatory prose stays in the article body.
"""
from __future__ import annotations

import math
from pathlib import Path
from PIL import Image, ImageDraw, ImageFilter, ImageFont

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "assets/images/network/http-versions"
OUT.mkdir(parents=True, exist_ok=True)

S = 3
FONT_KR = "C:/Windows/Fonts/NotoSansKR-VF.ttf"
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

RED = (220, 38, 38, 255)
RED_DARK = (185, 28, 28, 255)
RED_BG = (254, 242, 242, 255)
RED_BD = (252, 165, 165, 255)

PURPLE = (124, 58, 237, 255)
PURPLE_DARK = (109, 40, 217, 255)
PURPLE_BG = (245, 243, 255, 255)
PURPLE_BD = (196, 181, 253, 255)


def kr(size: float, weight: str = "Regular") -> ImageFont.FreeTypeFont:
    f = ImageFont.truetype(FONT_KR, int(round(size * S)))
    f.set_variation_by_name(weight)
    return f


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


def draw_endpoint_node(
    draw: ImageDraw.ImageDraw,
    cx: float,
    cy: float,
    title: str,
    is_server: bool = False,
) -> None:
    w, h = 110, 38
    x0, y0 = cx - w / 2, cy - h / 2
    draw.rounded_rectangle(
        (sc(x0), sc(y0), sc(x0 + w), sc(y0 + h)),
        radius=sc(9),
        fill=SLATE_BG,
        outline=SLATE_BD,
        width=max(1, sc(1.2)),
    )
    if is_server:
        icon_server(draw, x0 + 20, cy, color=INK, size=13)
    else:
        icon_laptop(draw, x0 + 20, cy, color=INK, size=13)
    draw.text((sc(x0 + 36), sc(cy)), title, font=mono(12, "Bold"), fill=INK, anchor="lm")


def draw_layer_box(
    draw: ImageDraw.ImageDraw,
    x: float,
    y: float,
    w: float,
    h: float,
    title: str,
    sub: str | None = None,
    fill=WHITE,
    outline=SLATE_BD,
    title_color=INK,
    sub_color=INK_MUTED,
) -> None:
    draw.rounded_rectangle(
        (sc(x), sc(y), sc(x + w), sc(y + h)),
        radius=sc(10),
        fill=fill,
        outline=outline,
        width=max(1, sc(1.5)),
    )
    if sub:
        draw_centered_text(draw, x + w / 2, y + h / 2 - 9, title, mono(13, "Bold"), fill=title_color)
        draw_centered_text(draw, x + w / 2, y + h / 2 + 11, sub, mono(10, "SemiBold"), fill=sub_color)
    else:
        draw_centered_text(draw, x + w / 2, y + h / 2, title, mono(13, "Bold"), fill=title_color)


# ============================================================
# 1. Protocol Stack Evolution: HTTP/1.1 -> HTTP/2 -> HTTP/3
# ============================================================
def render_stack_evolution() -> None:
    W, H = 1280, 410
    img = new_canvas(W, H)

    # 3 equal cards: w=372, gap=54 -> x=28, 454, 880 (ends at 1252)
    xs = [28, 454, 880]
    cw, ch = 372, 362
    for x in xs:
        shadow_box(img, x, 24, cw, ch, r=14)

    d = ImageDraw.Draw(img)

    # Evolution arrows between cards
    draw_arrow(d, (406, 205), (448, 205), color=SLATE_BD, width=2.4)
    draw_arrow(d, (832, 205), (874, 205), color=SLATE_BD, width=2.4)

    # Inner horizontal bounds per card
    pad = 26
    bw = cw - pad * 2  # 320

    # --- Card 1: HTTP/1.1 ---
    x1 = xs[0] + pad
    draw_pill(d, xs[0] + cw / 2, 54, "HTTP/1.1", mono(13, "Bold"), fill=AMBER_BG, outline=AMBER_BD, text_color=AMBER_DARK, px=16, py=4.5, r=8)
    draw_layer_box(d, x1, 84, bw, 70, "HTTP/1.1", "Text  /  1 Req per Conn", fill=AMBER_BG, outline=AMBER_BD, title_color=AMBER_DARK, sub_color=INK_SUB)
    draw_layer_box(d, x1, 166, bw, 58, "TLS 1.2 / 1.3", "Encryption", fill=SLATE_BG, outline=SLATE_BD, title_color=INK)
    draw_layer_box(d, x1, 236, bw, 76, "TCP", "Multi-Conn (up to 6 / Host)", fill=BLUE_BG, outline=BLUE_BD, title_color=BLUE_DARK, sub_color=INK_SUB)
    draw_layer_box(d, x1, 324, bw, 42, "IP", None, fill=WHITE, outline=SLATE_BD, title_color=INK_SUB)

    # --- Card 2: HTTP/2 ---
    x2 = xs[1] + pad
    draw_pill(d, xs[1] + cw / 2, 54, "HTTP/2", mono(13, "Bold"), fill=BLUE_BG, outline=BLUE_BD, text_color=BLUE_DARK, px=16, py=4.5, r=8)
    draw_layer_box(d, x2, 84, bw, 70, "HTTP/2", "Binary Frames  /  HPACK", fill=BLUE_BG, outline=BLUE_BD, title_color=BLUE_DARK, sub_color=INK_SUB)
    draw_layer_box(d, x2, 166, bw, 58, "TLS 1.2 / 1.3", "Encryption + ALPN (h2)", fill=SLATE_BG, outline=SLATE_BD, title_color=INK)
    draw_layer_box(d, x2, 236, bw, 76, "TCP", "1 Shared Connection", fill=BLUE_BG, outline=BLUE_BD, title_color=BLUE_DARK, sub_color=INK_SUB)
    draw_layer_box(d, x2, 324, bw, 42, "IP", None, fill=WHITE, outline=SLATE_BD, title_color=INK_SUB)

    # --- Card 3: HTTP/3 ---
    x3 = xs[2] + pad
    draw_pill(d, xs[2] + cw / 2, 54, "HTTP/3", mono(13, "Bold"), fill=TEAL_BG, outline=TEAL_BD, text_color=TEAL_DARK, px=16, py=4.5, r=8)
    draw_layer_box(d, x3, 84, bw, 70, "HTTP/3", "Binary Frames  /  QPACK", fill=TEAL_BG, outline=TEAL_BD, title_color=TEAL_DARK, sub_color=INK_SUB)

    # Tall merged QUIC box (y=166..260, h=94) with embedded TLS 1.3 pill
    d.rounded_rectangle((sc(x3), sc(166), sc(x3 + bw), sc(260)), radius=sc(10), fill=GREEN_BG, outline=GREEN_BD, width=max(1, sc(1.6)))
    draw_centered_text(d, x3 + bw / 2, 189, "QUIC", mono(13.5, "Bold"), fill=GREEN)
    draw_pill(d, x3 + bw / 2, 217, "TLS 1.3 Built-In", mono(9.5, "Bold"), fill=WHITE, outline=GREEN_BD, text_color=GREEN, px=10, py=3, r=6)
    draw_centered_text(d, x3 + bw / 2, 244, "Streams  /  Loss Recovery  /  CID", mono(9.5, "SemiBold"), fill=INK_SUB)

    # Thinner UDP box (y=270..312, h=42)
    draw_layer_box(d, x3, 270, bw, 42, "UDP", None, fill=TEAL_BG, outline=TEAL_BD, title_color=TEAL_DARK)
    draw_layer_box(d, x3, 324, bw, 42, "IP", None, fill=WHITE, outline=SLATE_BD, title_color=INK_SUB)

    save_retina(img, OUT / "http-stack-evolution.png", W, H)


# ============================================================
# 2. HOL Blocking: HTTP/1.1 vs HTTP/2 vs HTTP/3
# ============================================================
def draw_pkt_block(
    draw: ImageDraw.ImageDraw,
    x: float,
    cy: float,
    w: float,
    h: float,
    label: str,
    fill,
    outline,
    text_color,
    dashed: bool = False,
) -> None:
    y0 = cy - h / 2
    if dashed:
        draw.rounded_rectangle((sc(x), sc(y0), sc(x + w), sc(y0 + h)), radius=sc(6), fill=fill)
        dashed_line(draw, x + 2, y0, x + w - 2, y0, color=outline, width=1.6, dash=5, gap=3.5)
        dashed_line(draw, x + 2, y0 + h, x + w - 2, y0 + h, color=outline, width=1.6, dash=5, gap=3.5)
        dashed_line(draw, x, y0 + 2, x, y0 + h - 2, color=outline, width=1.6, dash=5, gap=3.5)
        dashed_line(draw, x + w, y0 + 2, x + w, y0 + h - 2, color=outline, width=1.6, dash=5, gap=3.5)
    else:
        draw.rounded_rectangle(
            (sc(x), sc(y0), sc(x + w), sc(y0 + h)),
            radius=sc(6),
            fill=fill,
            outline=outline,
            width=max(1, sc(1.4)),
        )
    draw_centered_text(draw, x + w / 2, cy, label, mono(10.5, "Bold"), fill=text_color)


def render_hol_blocking() -> None:
    W, H = 1280, 536
    img = new_canvas(W, H)

    # 3 stacked cards
    # Lane 1: y=22..164 (h=142)
    # Lane 2: y=184..340 (h=156)
    # Lane 3: y=360..514 (h=154)
    shadow_box(img, 28, 22, 1224, 142, r=14)
    shadow_box(img, 28, 184, 1224, 156, r=14)
    shadow_box(img, 28, 360, 1224, 154, r=14)

    d = ImageDraw.Draw(img)

    # --- Lane 1: HTTP/1.1 (L7 HOL Blocking) ---
    d.rounded_rectangle((sc(42), sc(38), sc(48), sc(148)), radius=sc(3), fill=AMBER)
    draw_centered_text(d, 118, 82, "HTTP/1.1", mono(14.5, "Bold"), fill=AMBER_DARK)
    draw_centered_text(d, 118, 106, "L7 HOL Blocking", mono(10, "SemiBold"), fill=INK_MUTED)

    # Single sequential TCP lane container (x=208..972)
    d.rounded_rectangle((sc(208), sc(52), sc(972), sc(134)), radius=sc(10), fill=SLATE_BG, outline=SLATE_BD, width=max(1, sc(1.3)))
    draw_centered_text(d, 260, 66, "TCP Conn", mono(9.5, "SemiBold"), fill=INK_MUTED)

    cy1 = 100
    draw_pkt_block(d, 228, cy1, 190, 38, "Req 3  (Wait)", WHITE, SLATE_BD, INK_MUTED, dashed=True)
    draw_pkt_block(d, 434, cy1, 190, 38, "Req 2  (Wait)", WHITE, SLATE_BD, INK_MUTED, dashed=True)
    d.line((sc(644), sc(74), sc(644), sc(126)), fill=AMBER, width=max(1, sc(3.0)))
    draw_pkt_block(d, 664, cy1, 286, 38, "Req 1  (In Progress)", AMBER_BG, AMBER, AMBER_DARK)

    draw_arrow(d, (982, 93), (1034, 93), color=AMBER, width=2.0)
    draw_pill(d, 1134, 93, "Blocked by Req 1", mono(10.5, "Bold"), fill=AMBER_BG, outline=AMBER_BD, text_color=AMBER_DARK, px=12, py=6, r=8)

    # --- Lane 2: HTTP/2 (TCP HOL Blocking) ---
    d.rounded_rectangle((sc(42), sc(200), sc(48), sc(324)), radius=sc(3), fill=BLUE)
    draw_centered_text(d, 118, 250, "HTTP/2", mono(14.5, "Bold"), fill=BLUE_DARK)
    draw_centered_text(d, 118, 274, "TCP HOL Blocking", mono(10, "SemiBold"), fill=INK_MUTED)

    # Shared TCP Byte Stream pipe (x=208..972)
    d.rounded_rectangle((sc(208), sc(208), sc(972), sc(316)), radius=sc(10), fill=SLATE_BG, outline=BLUE_BD, width=max(1, sc(1.4)))
    draw_centered_text(d, 286, 224, "1 TCP Byte Stream", mono(9.5, "SemiBold"), fill=BLUE_DARK)

    cy2 = 266
    # Queued in TCP recv buffer behind the missing S1 #1 segment
    draw_pkt_block(d, 232, cy2, 86, 38, "S3 #2", PURPLE_BG, PURPLE_BD, PURPLE_DARK)
    draw_pkt_block(d, 328, cy2, 86, 38, "S2 #2", TEAL_BG, TEAL_BD, TEAL_DARK)
    draw_pkt_block(d, 424, cy2, 86, 38, "S1 #2", BLUE_BG, BLUE_BD, BLUE_DARK)
    draw_pkt_block(d, 520, cy2, 86, 38, "S3 #1", PURPLE_BG, PURPLE_BD, PURPLE_DARK)
    draw_pkt_block(d, 616, cy2, 86, 38, "S2 #1", TEAL_BG, TEAL_BD, TEAL_DARK)

    # Red blocking wall at x=724
    d.line((sc(724), sc(236), sc(724), sc(298)), fill=RED, width=max(1, sc(3.2)))

    # Missing Head-of-Line packet
    draw_pkt_block(d, 744, cy2, 204, 38, "S1 #1   LOST", RED_BG, RED, RED_DARK, dashed=True)

    draw_centered_text(d, 467, 302, "TCP Recv Buffer Stalled", mono(9.5, "SemiBold"), fill=RED_DARK)

    draw_arrow(d, (982, 262), (1034, 262), color=RED, width=2.0, dashed=True)
    draw_pill(d, 1134, 262, "All Streams Stall", mono(10.5, "Bold"), fill=RED_BG, outline=RED_BD, text_color=RED_DARK, px=12, py=6, r=8)

    # --- Lane 3: HTTP/3 (QUIC Independent Streams) ---
    d.rounded_rectangle((sc(42), sc(376), sc(48), sc(498)), radius=sc(3), fill=TEAL)
    draw_centered_text(d, 118, 426, "HTTP/3", mono(14.5, "Bold"), fill=TEAL_DARK)
    draw_centered_text(d, 118, 450, "QUIC / UDP", mono(10, "SemiBold"), fill=INK_MUTED)

    # 3 parallel independent stream tracks inside QUIC container (x=208..972)
    d.rounded_rectangle((sc(208), sc(374), sc(972), sc(500)), radius=sc(10), fill=SLATE_BG, outline=TEAL_BD, width=max(1, sc(1.4)))

    tracks = [
        (398, "S1", BLUE_BG, BLUE_BD, BLUE_DARK, True),
        (437, "S2", TEAL_BG, TEAL_BD, TEAL_DARK, False),
        (476, "S3", PURPLE_BG, PURPLE_BD, PURPLE_DARK, False),
    ]
    for ty, sname, bg, bd, fg, has_loss in tracks:
        draw_pill(d, 242, ty, sname, mono(9.5, "Bold"), fill=bg, outline=bd, text_color=fg, px=8, py=2.5, r=5)
        draw_pkt_block(d, 286, ty, 82, 26, f"{sname} #3", bg, bd, fg)
        draw_pkt_block(d, 382, ty, 82, 26, f"{sname} #2", bg, bd, fg)
        if has_loss:
            draw_pkt_block(d, 478, ty, 114, 26, "S1 #1  LOST", RED_BG, RED, RED_DARK, dashed=True)
            draw_arrow(d, (604, ty), (722, ty), color=AMBER, width=1.8, dashed=True)
            draw_pill(d, 828, ty, "Only S1 Retransmits", mono(9.5, "Bold"), fill=AMBER_BG, outline=AMBER_BD, text_color=AMBER_DARK, px=10, py=3, r=6)
        else:
            draw_pkt_block(d, 478, ty, 82, 26, f"{sname} #1", bg, bd, fg)
            draw_arrow(d, (574, ty), (746, ty), color=GREEN, width=1.9)
            draw_pill(d, 828, ty, "Delivered", mono(9.5, "Bold"), fill=GREEN_BG, outline=GREEN_BD, text_color=GREEN, px=12, py=3, r=6)

    draw_arrow(d, (982, 437), (1034, 437), color=GREEN, width=2.0)
    draw_pill(d, 1134, 437, "S2, S3 Unaffected", mono(10.5, "Bold"), fill=GREEN_BG, outline=GREEN_BD, text_color=GREEN, px=12, py=6, r=8)

    save_retina(img, OUT / "http-hol-blocking.png", W, H)


# ============================================================
# 3. Handshake RTT: TCP + TLS 1.3 (2 RTT) vs QUIC (1 RTT / 0-RTT)
# ============================================================
def draw_rtt_bracket(
    draw: ImageDraw.ImageDraw,
    x: float,
    y1: float,
    y2: float,
    label: str,
    color=BLUE,
    bg=BLUE_BG,
    bd=BLUE_BD,
) -> None:
    draw.line((sc(x + 8), sc(y1), sc(x), sc(y1)), fill=color, width=max(1, sc(1.6)))
    draw.line((sc(x), sc(y1), sc(x), sc(y2)), fill=color, width=max(1, sc(1.6)))
    draw.line((sc(x + 8), sc(y2), sc(x), sc(y2)), fill=color, width=max(1, sc(1.6)))
    draw_pill(draw, x - 34, (y1 + y2) / 2, label, mono(9.5, "Bold"), fill=bg, outline=bd, text_color=color, px=7, py=3, r=5)


def draw_seq(
    draw: ImageDraw.ImageDraw,
    x1: float,
    y1: float,
    x2: float,
    y2: float,
    label: str,
    color=BLUE,
    bg=BLUE_BG,
    bd=BLUE_BD,
) -> None:
    draw_arrow(draw, (x1, y1), (x2, y2), color=color, width=2.0)
    mx = (x1 + x2) / 2
    my = (y1 + y2) / 2
    draw_pill(draw, mx, my - 23, label, mono(10, "SemiBold"), fill=bg, outline=bd, text_color=color, px=8, py=3, r=5)


def render_handshake_rtt() -> None:
    W, H = 1280, 500
    img = new_canvas(W, H)

    # Left card: TCP + TLS 1.3 (HTTP/1.1, HTTP/2)
    shadow_box(img, 28, 22, 596, 456, r=14)
    # Right card: QUIC + TLS 1.3 (HTTP/3)
    shadow_box(img, 656, 22, 596, 456, r=14)

    d = ImageDraw.Draw(img)

    # --- Left Card: TCP + TLS 1.3 (2 RTT) ---
    draw_pill(d, 326, 52, "TCP + TLS 1.3  (HTTP/1.1, HTTP/2)", mono(12, "Bold"), fill=BLUE_BG, outline=BLUE_BD, text_color=BLUE_DARK, px=14, py=4.5, r=8)

    lx1, lx2 = 200, 520
    draw_endpoint_node(d, lx1, 102, "Client", is_server=False)
    draw_endpoint_node(d, lx2, 102, "Server", is_server=True)
    dashed_line(d, lx1, 124, lx1, 456, color=SLATE_BD, width=1.6)
    dashed_line(d, lx2, 124, lx2, 456, color=SLATE_BD, width=1.6)

    # RTT 1: TCP SYN / SYN-ACK
    draw_seq(d, lx1 + 4, 158, lx2 - 4, 184, "TCP SYN", color=BLUE, bg=BLUE_BG, bd=BLUE_BD)
    draw_seq(d, lx2 - 4, 206, lx1 + 4, 232, "TCP SYN-ACK", color=BLUE, bg=BLUE_BG, bd=BLUE_BD)
    draw_rtt_bracket(d, 152, 158, 232, "1 RTT", color=BLUE_DARK, bg=BLUE_BG, bd=BLUE_BD)

    # RTT 2: TCP ACK + TLS ClientHello / ServerHello
    draw_seq(d, lx1 + 4, 274, lx2 - 4, 300, "TCP ACK + TLS ClientHello", color=AMBER, bg=AMBER_BG, bd=AMBER_BD)
    draw_seq(d, lx2 - 4, 324, lx1 + 4, 350, "TLS ServerHello + Cert + Finished", color=AMBER, bg=AMBER_BG, bd=AMBER_BD)
    draw_rtt_bracket(d, 152, 274, 350, "2 RTT", color=AMBER_DARK, bg=AMBER_BG, bd=AMBER_BD)

    # Data transfer after 2 RTT
    draw_seq(d, lx1 + 4, 396, lx2 - 4, 422, "TLS Finished + HTTP Request", color=GREEN, bg=GREEN_BG, bd=GREEN_BD)
    draw_pill(d, 114, 400, "Data @ 2 RTT", mono(9.5, "Bold"), fill=GREEN_BG, outline=GREEN_BD, text_color=GREEN, px=8, py=3.5, r=6)

    # --- Right Card: QUIC + TLS 1.3 (1 RTT & 0-RTT) ---
    draw_pill(d, 954, 52, "QUIC + TLS 1.3  (HTTP/3)", mono(12, "Bold"), fill=TEAL_BG, outline=TEAL_BD, text_color=TEAL_DARK, px=14, py=4.5, r=8)

    rx1, rx2 = 828, 1148
    draw_endpoint_node(d, rx1, 102, "Client", is_server=False)
    draw_endpoint_node(d, rx2, 102, "Server", is_server=True)
    dashed_line(d, rx1, 124, rx1, 316, color=SLATE_BD, width=1.6)
    dashed_line(d, rx2, 124, rx2, 316, color=SLATE_BD, width=1.6)

    # RTT 1: QUIC Initial + TLS ClientHello / ServerHello
    draw_seq(d, rx1 + 4, 158, rx2 - 4, 184, "QUIC Initial + TLS ClientHello", color=TEAL, bg=TEAL_BG, bd=TEAL_BD)
    draw_seq(d, rx2 - 4, 206, rx1 + 4, 232, "QUIC Handshake + TLS ServerHello", color=TEAL, bg=TEAL_BG, bd=TEAL_BD)
    draw_rtt_bracket(d, 780, 158, 232, "1 RTT", color=TEAL_DARK, bg=TEAL_BG, bd=TEAL_BD)

    # Data starts at 1 RTT
    draw_seq(d, rx1 + 4, 274, rx2 - 4, 300, "QUIC + HTTP/3 Request", color=GREEN, bg=GREEN_BG, bd=GREEN_BD)
    draw_pill(d, 742, 278, "Data @ 1 RTT", mono(9.5, "Bold"), fill=GREEN_BG, outline=GREEN_BD, text_color=GREEN, px=8, py=3.5, r=6)

    # Divider for 0-RTT Resumption section
    dashed_line(d, 684, 336, 1224, 336, color=CARD_BD, width=1.4)
    draw_pill(d, 954, 358, "0-RTT Session Resumption", mono(10.5, "Bold"), fill=SLATE_BG, outline=SLATE_BD, text_color=INK_SUB, px=12, py=3.5, r=8)

    dashed_line(d, rx1, 376, rx1, 456, color=SLATE_BD, width=1.6)
    dashed_line(d, rx2, 376, rx2, 456, color=SLATE_BD, width=1.6)

    draw_seq(d, rx1 + 4, 412, rx2 - 4, 438, "QUIC 0-RTT + HTTP/3 Request", color=GREEN, bg=GREEN_BG, bd=GREEN_BD)
    draw_pill(d, 742, 416, "Data @ 0 RTT", mono(9.5, "Bold"), fill=GREEN_BG, outline=GREEN_BD, text_color=GREEN, px=8, py=3.5, r=6)

    save_retina(img, OUT / "http-handshake-rtt.png", W, H)


# ============================================================
# 4. HTTP/2 Binary Frame Format (Strict Monochrome, RFC 9113)
# ============================================================
def render_http2_frame_mono() -> None:
    W, H = 980, 340
    img = Image.new("RGBA", (W * S, H * S), WHITE)
    d = ImageDraw.Draw(img)

    # Pure monochrome palette
    BLACK = (15, 23, 42, 255)
    GRAY_TEXT = (71, 85, 105, 255)
    GRAY_FILL = (244, 246, 248, 255)
    GRAY_LINE = (148, 163, 184, 255)

    # 32 bits * 22px = 704px wide; x0 = 56 -> ends at 760 (right room 760..940 for 9-byte bracket)
    x0 = 56
    bw = 22  # px per bit
    gw = 32 * bw  # 704

    # Bit ruler along top (0, 1, 8, 16, 24, 31)
    y_ruler = 40
    for bit, label in [(0, "0"), (1, "1"), (8, "8"), (16, "16"), (24, "24"), (31, "31")]:
        bx = x0 + (bit * bw if bit < 31 else gw)
        anc = "lb" if bit == 0 else ("rb" if bit == 31 else "mb")
        d.text((sc(bx), sc(y_ruler - 6)), label, font=mono(10.5, "SemiBold"), fill=GRAY_TEXT, anchor=anc)
        d.line((sc(bx), sc(y_ruler), sc(bx), sc(y_ruler + 5)), fill=GRAY_LINE, width=max(1, sc(1.2)))

    def mono_cell(x: float, y: float, w: float, h: float, title: str, sub: str | None = None,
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
            draw_centered_text(d, x + w / 2, y + h / 2 - 8, title, mono(12, "Bold"), fill=BLACK)
            draw_centered_text(d, x + w / 2, y + h / 2 + 10, sub, mono(9.5, "Regular"), fill=GRAY_TEXT)
        else:
            draw_centered_text(d, x + w / 2, y + h / 2, title, mono(12, "Bold"), fill=BLACK)

    y0 = 48
    rh = 58

    # Row 0: Length (24 bits)
    mono_cell(x0, y0, 24 * bw, rh, "Length", "24 bits", fill=GRAY_FILL)

    # Row 1: Type (8 bits) | Flags (8 bits)
    y1 = y0 + rh
    mono_cell(x0, y1, 8 * bw, rh, "Type", "8 bits", fill=GRAY_FILL)
    mono_cell(x0 + 8 * bw, y1, 8 * bw, rh, "Flags", "8 bits", fill=GRAY_FILL)

    # Row 2: R (1 bit) | Stream Identifier (31 bits)
    y2 = y1 + rh
    mono_cell(x0, y2, 1 * bw, rh, "R", None, fill=WHITE)
    mono_cell(x0 + 1 * bw, y2, 31 * bw, rh, "Stream Identifier", "31 bits", fill=GRAY_FILL)

    # Double separator line between 9-byte header and payload (classic RFC convention)
    y_sep = y2 + rh
    d.line((sc(x0), sc(y_sep + 3), sc(x0 + gw), sc(y_sep + 3)), fill=BLACK, width=max(1, sc(1.6)))

    # Row 3: Frame Payload (0 ... Length)
    y3 = y_sep + 8
    rh3 = 68
    mono_cell(x0, y3, gw, rh3, "Frame Payload", "0 ... Length bytes", fill=WHITE, dashed=True)

    # Right-side dimension brackets
    bx = x0 + gw + 24
    # 9-byte header bracket (y0..y_sep)
    d.line((sc(bx - 6), sc(y0 + 2), sc(bx), sc(y0 + 2)), fill=BLACK, width=max(1, sc(1.6)))
    d.line((sc(bx), sc(y0 + 2), sc(bx), sc(y_sep - 2)), fill=BLACK, width=max(1, sc(1.6)))
    d.line((sc(bx - 6), sc(y_sep - 2), sc(bx), sc(y_sep - 2)), fill=BLACK, width=max(1, sc(1.6)))
    d.text((sc(bx + 12), sc((y0 + y_sep) / 2 - 8)), "Frame Header", font=mono(11, "Bold"), fill=BLACK, anchor="lm")
    d.text((sc(bx + 12), sc((y0 + y_sep) / 2 + 10)), "9 bytes fixed", font=mono(9.5, "Regular"), fill=GRAY_TEXT, anchor="lm")

    # Payload bracket (y3..y3+rh3)
    d.line((sc(bx - 6), sc(y3 + 2), sc(bx), sc(y3 + 2)), fill=GRAY_TEXT, width=max(1, sc(1.4)))
    d.line((sc(bx), sc(y3 + 2), sc(bx), sc(y3 + rh3 - 2)), fill=GRAY_TEXT, width=max(1, sc(1.4)))
    d.line((sc(bx - 6), sc(y3 + rh3 - 2), sc(bx), sc(y3 + rh3 - 2)), fill=GRAY_TEXT, width=max(1, sc(1.4)))
    d.text((sc(bx + 12), sc(y3 + rh3 / 2 - 8)), "Payload", font=mono(11, "Bold"), fill=BLACK, anchor="lm")
    d.text((sc(bx + 12), sc(y3 + rh3 / 2 + 10)), "variable", font=mono(9.5, "Regular"), fill=GRAY_TEXT, anchor="lm")

    save_retina(img, OUT / "http2-frame-format.png", W, H)


if __name__ == "__main__":
    render_stack_evolution()
    render_hol_blocking()
    render_handshake_rtt()
    render_http2_frame_mono()
    print("Rendered 4 HTTP diagrams to", OUT)
