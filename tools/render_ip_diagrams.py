"""Render minimalist, editorial-grade diagrams for the IP, Subnet, CIDR, and Routing post.

Strict visual principle: diagrams use icons, arrows, bit layouts, and short labels only.
Explanatory prose stays in the article body, never inside diagram boxes.
"""
from __future__ import annotations

import math
from pathlib import Path
from PIL import Image, ImageDraw, ImageFilter, ImageFont

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "assets/images/network/ip-subnet-cidr-routing"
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
AMBER_BG = (255, 251, 235, 255)
AMBER_BD = (252, 211, 77, 255)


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


def shadow_box(img: Image.Image, x: float, y: float, w: float, h: float,
               r: float = 12, fill=WHITE, outline=CARD_BD, width: float = 1.3,
               shadow: bool = True, shadow_alpha: int = 15) -> None:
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


def dashed_line(draw: ImageDraw.ImageDraw, x1: float, y1: float, x2: float, y2: float,
                color=SLATE_BD, width: float = 1.4, dash: float = 6, gap: float = 4.5) -> None:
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


def text_size(draw: ImageDraw.ImageDraw, text: str, font: ImageFont.FreeTypeFont) -> tuple[float, float]:
    l, t, r, b = draw.textbbox((0, 0), text, font=font)
    return (r - l) / S, (b - t) / S


def draw_centered_text(draw: ImageDraw.ImageDraw, cx: float, cy: float, text: str,
                       font: ImageFont.FreeTypeFont, fill=INK) -> None:
    draw.text((sc(cx), sc(cy)), text, font=font, fill=fill, anchor="mm")


def draw_pill(draw: ImageDraw.ImageDraw, cx: float, cy: float, text: str,
              font: ImageFont.FreeTypeFont, fill=SLATE_BG, outline=SLATE_BD,
              text_color=INK, px: float = 9, py: float = 4, r: float = 6) -> tuple[float, float]:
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


def arrowhead(draw: ImageDraw.ImageDraw, tip: tuple[float, float], angle: float,
              color=BLUE, length: float = 9.0, half_w: float = 4.6) -> None:
    tx, ty = tip
    bx = tx - length * math.cos(angle)
    by = ty - length * math.sin(angle)
    px = -half_w * math.sin(angle)
    py = half_w * math.cos(angle)
    draw.polygon(
        [(sc(tx), sc(ty)), (sc(bx + px), sc(by + py)), (sc(bx - px), sc(by - py))],
        fill=color,
    )


def draw_arrow(draw: ImageDraw.ImageDraw, p1: tuple[float, float], p2: tuple[float, float],
               color=BLUE, width: float = 2.0) -> None:
    x1, y1 = p1
    x2, y2 = p2
    ang = math.atan2(y2 - y1, x2 - x1)
    ex = x2 - 7.0 * math.cos(ang)
    ey = y2 - 7.0 * math.sin(ang)
    draw.line((sc(x1), sc(y1), sc(ex), sc(ey)), fill=color, width=max(1, sc(width)))
    arrowhead(draw, (x2, y2), ang, color=color)


def icon_laptop(draw: ImageDraw.ImageDraw, cx: float, cy: float, color=INK, size: float = 16) -> None:
    w, h = size * 1.15, size * 0.72
    x0, y0 = cx - w / 2, cy - h / 2 - 2
    draw.rounded_rectangle((sc(x0), sc(y0), sc(x0 + w), sc(y0 + h)),
                           radius=sc(2.2), outline=color, width=max(1, sc(1.8)))
    base_y = y0 + h + 2.8
    draw.line((sc(cx - w * 0.65), sc(base_y), sc(cx + w * 0.65), sc(base_y)),
              fill=color, width=max(1, sc(2.0)))


def icon_switch(draw: ImageDraw.ImageDraw, cx: float, cy: float, color=TEAL, size: float = 16) -> None:
    w, h = size * 1.3, size * 0.72
    x0, y0 = cx - w / 2, cy - h / 2
    draw.rounded_rectangle((sc(x0), sc(y0), sc(x0 + w), sc(y0 + h)),
                           radius=sc(2.5), fill=TEAL_BG, outline=color, width=max(1, sc(1.7)))
    draw.line((sc(x0 + 4), sc(cy - 2.5), sc(x0 + w - 4), sc(cy - 2.5)), fill=color, width=max(1, sc(1.5)))
    draw.line((sc(x0 + 4), sc(cy + 2.5), sc(x0 + w - 4), sc(cy + 2.5)), fill=color, width=max(1, sc(1.5)))


def icon_router(draw: ImageDraw.ImageDraw, cx: float, cy: float, color=BLUE, size: float = 18) -> None:
    r = size * 0.52
    draw.ellipse((sc(cx - r), sc(cy - r), sc(cx + r), sc(cy + r)),
                 fill=BLUE_BG, outline=color, width=max(1, sc(1.8)))
    o = r * 0.52
    draw.line((sc(cx - o), sc(cy), sc(cx + o), sc(cy)), fill=color, width=max(1, sc(1.5)))
    draw.line((sc(cx), sc(cy - o), sc(cx), sc(cy + o)), fill=color, width=max(1, sc(1.5)))


def icon_server(draw: ImageDraw.ImageDraw, cx: float, cy: float, color=INK_SUB, size: float = 16) -> None:
    w, h = size * 1.05, size * 0.40
    for dy in (-h * 0.68, h * 0.68):
        x0, y0 = cx - w / 2, cy + dy - h / 2
        draw.rounded_rectangle((sc(x0), sc(y0), sc(x0 + w), sc(y0 + h)),
                               radius=sc(2.2), fill=WHITE, outline=color, width=max(1, sc(1.7)))
        draw.ellipse((sc(x0 + 3.5), sc(y0 + h / 2 - 1.3), sc(x0 + 6.1), sc(y0 + h / 2 + 1.3)), fill=color)


# ==============================================================================
# DIAGRAM 1: IPv4 32-bit Anatomy & /24 CIDR Split
# ==============================================================================
def render_ipv4_cidr_anatomy() -> None:
    W, H = 1280, 424
    img = new_canvas(W, H)

    shadow_box(img, 28, 24, 1224, 376, r=16, fill=WHITE, outline=CARD_BD, width=1.4, shadow_alpha=15)
    d = ImageDraw.Draw(img)

    xs = [232, 474, 716, 976]
    ow = 224
    octets = [
        ("198", "11000110", "255", "11111111", True),
        ("51",  "00110011", "255", "11111111", True),
        ("100", "01100100", "255", "11111111", True),
        ("20",  "00010100", "0",   "00000000", False),
    ]

    net_x0, net_x1 = xs[0], xs[2] + ow
    host_x0, host_x1 = xs[3], xs[3] + ow

    by = 64
    d.line((sc(net_x0 + 4), sc(by), sc(net_x1 - 4), sc(by)), fill=BLUE, width=max(1, sc(2.0)))
    d.line((sc(net_x0 + 4), sc(by), sc(net_x0 + 4), sc(by + 8)), fill=BLUE, width=max(1, sc(2.0)))
    d.line((sc(net_x1 - 4), sc(by), sc(net_x1 - 4), sc(by + 8)), fill=BLUE, width=max(1, sc(2.0)))
    draw_pill(d, (net_x0 + net_x1) / 2, by, "Network Prefix (24 bit, /24)",
              mono(10.5, "Bold"), fill=BLUE_BG, outline=BLUE_BD, text_color=BLUE_DARK, px=11, py=4)

    d.line((sc(host_x0 + 4), sc(by), sc(host_x1 - 4), sc(by)), fill=TEAL, width=max(1, sc(2.0)))
    d.line((sc(host_x0 + 4), sc(by), sc(host_x0 + 4), sc(by + 8)), fill=TEAL, width=max(1, sc(2.0)))
    d.line((sc(host_x1 - 4), sc(by), sc(host_x1 - 4), sc(by + 8)), fill=TEAL, width=max(1, sc(2.0)))
    draw_pill(d, (host_x0 + host_x1) / 2, by, "Host ID (8 bit)",
              mono(10.5, "Bold"), fill=TEAL_BG, outline=TEAL_BD, text_color=TEAL_DARK, px=10, py=4)

    split_x = (net_x1 + host_x0) / 2
    dashed_line(d, split_x, 82, split_x, 294, color=INK_MUTED, width=1.6, dash=6, gap=4.5)

    d.text((sc(56), sc(124)), "IPv4", font=mono(13.5, "Bold"), fill=INK, anchor="lm")
    d.text((sc(56), sc(148)), "198.51.100.20/24", font=mono(10.5, "SemiBold"), fill=BLUE_DARK, anchor="lm")

    d.text((sc(56), sc(236)), "Mask", font=mono(13.5, "Bold"), fill=INK, anchor="lm")
    d.text((sc(56), sc(260)), "255.255.255.0", font=mono(10.5, "Regular"), fill=INK_SUB, anchor="lm")

    for idx, (dec, bits, mdec, mbits, is_net) in enumerate(octets):
        x = xs[idx]
        fc = BLUE_BG if is_net else TEAL_BG
        ec = BLUE_BD if is_net else TEAL_BD
        tc = BLUE_DARK if is_net else TEAL_DARK

        d.rounded_rectangle((sc(x), sc(94), sc(x + ow), sc(178)), radius=sc(10),
                            fill=fc, outline=ec, width=max(1, sc(1.5)))
        draw_centered_text(d, x + ow / 2, 120, dec, mono(19.0, "Bold"), tc)
        draw_centered_text(d, x + ow / 2, 152, bits, mono(12.2, "SemiBold"), INK_SUB)

        mfc = SLATE_BG if is_net else WHITE
        mec = SLATE_BD if is_net else TEAL_BD
        mtc = INK if is_net else TEAL_DARK
        d.rounded_rectangle((sc(x), sc(208), sc(x + ow), sc(286)), radius=sc(10),
                            fill=mfc, outline=mec, width=max(1, sc(1.4)))
        draw_centered_text(d, x + ow / 2, 232, mdec, mono(16.0, "Bold"), mtc)
        draw_centered_text(d, x + ow / 2, 263, mbits, mono(12.0, "Regular"), INK_MUTED)

        if idx < 3 and idx != 2:
            dot_x = (x + ow + xs[idx + 1]) / 2
            d.ellipse((sc(dot_x - 3), sc(133), sc(dot_x + 3), sc(139)), fill=INK_MUTED)
            d.ellipse((sc(dot_x - 3), sc(244), sc(dot_x + 3), sc(250)), fill=INK_MUTED)

    y_bot = 318
    d.text((sc(56), sc(y_bot + 22)), "/24", font=mono(13.5, "Bold"), fill=INK, anchor="lm")
    d.text((sc(56), sc(y_bot + 43)), "256개", font=kr(10.5, "Regular"), fill=INK_MUTED, anchor="lm")

    d.rounded_rectangle((sc(232), sc(y_bot), sc(490), sc(y_bot + 58)), radius=sc(10),
                        fill=SLATE_BG, outline=SLATE_BD, width=max(1, sc(1.3)))
    draw_centered_text(d, 361, y_bot + 20, "198.51.100.0", mono(11.5, "Bold"), INK)
    draw_centered_text(d, 361, y_bot + 42, "네트워크 주소", kr(10.0, "Medium"), INK_SUB)

    d.rounded_rectangle((sc(508), sc(y_bot), sc(926), sc(y_bot + 58)), radius=sc(10),
                        fill=TEAL_BG, outline=TEAL_BD, width=max(1, sc(1.5)))
    draw_centered_text(d, 717, y_bot + 20, "198.51.100.1 ~ 198.51.100.254", mono(11.5, "Bold"), TEAL_DARK)
    draw_centered_text(d, 717, y_bot + 42, "호스트 할당 (254개)", kr(10.2, "Bold"), TEAL_DARK)

    d.rounded_rectangle((sc(944), sc(y_bot), sc(1200), sc(y_bot + 58)), radius=sc(10),
                        fill=AMBER_BG, outline=AMBER_BD, width=max(1, sc(1.3)))
    draw_centered_text(d, 1072, y_bot + 20, "198.51.100.255", mono(11.5, "Bold"), AMBER)
    draw_centered_text(d, 1072, y_bot + 42, "브로드캐스트", kr(10.0, "Medium"), AMBER)

    save_retina(img, OUT / "ipv4-cidr-anatomy.png", W, H)


# ==============================================================================
# DIAGRAM 2: Bitwise AND -> Visual Next-Hop Path (Minimal labels, ZERO sentences)
# ==============================================================================
def render_subnet_and_decision() -> None:
    W, H = 1280, 446
    img = new_canvas(W, H)

    # Top host bar
    shadow_box(img, 28, 24, 1224, 62, r=14, fill=WHITE, outline=CARD_BD, width=1.4, shadow_alpha=12)
    d = ImageDraw.Draw(img)
    icon_laptop(d, 58, 55, color=INK, size=16)
    d.text((sc(78), sc(55)), "Host", font=mono(12.5, "Bold"), fill=INK, anchor="lm")
    draw_pill(d, 232, 55, "192.168.10.25/24", mono(11.2, "SemiBold"), fill=BLUE_BG, outline=BLUE_BD, text_color=BLUE_DARK, px=10, py=4)
    draw_pill(d, 444, 55, "Mask 255.255.255.0", mono(10.8, "Regular"), fill=SLATE_BG, outline=SLATE_BD, text_color=INK_SUB, px=9, py=4)
    draw_arrow(d, (556, 55), (604, 55), color=BLUE, width=2.0)
    draw_pill(d, 744, 55, "Network ID  192.168.10.0", mono(10.8, "Bold"), fill=TEAL_BG, outline=TEAL_BD, text_color=TEAL_DARK, px=11, py=4)
    draw_pill(d, 1110, 55, "GW  192.168.10.1", mono(10.8, "SemiBold"), fill=WHITE, outline=SLATE_BD, text_color=INK_SUB, px=10, py=4)

    shadow_box(img, 28, 110, 596, 310, r=16, fill=WHITE, outline=TEAL_BD, width=1.5, shadow_alpha=14)
    shadow_box(img, 656, 110, 596, 310, r=16, fill=WHITE, outline=BLUE_BD, width=1.5, shadow_alpha=14)
    d = ImageDraw.Draw(img)

    def draw_case(x0: float, badge: str, dst_ip: str, res_net: str, same: bool) -> None:
        accent = TEAL if same else BLUE
        accent_dark = TEAL_DARK if same else BLUE_DARK
        accent_bg = TEAL_BG if same else BLUE_BG
        accent_bd = TEAL_BD if same else BLUE_BD

        draw_pill(d, x0 + 82, 142, badge, kr(11.5, "Bold"), fill=accent_bg, outline=accent_bd, text_color=accent_dark, px=11, py=4, r=8)
        draw_pill(d, x0 + 482, 142, f"dst {dst_ip}", mono(10.8, "SemiBold"), fill=SLATE_BG, outline=SLATE_BD, text_color=INK, px=9, py=4)

        # Bitwise AND block
        d.rounded_rectangle((sc(x0 + 26), sc(172), sc(x0 + 570), sc(292)), radius=sc(12),
                            fill=SLATE_BG, outline=CARD_BD, width=max(1, sc(1.2)))
        lx = x0 + 50
        rx = x0 + 210
        d.text((sc(lx), sc(196)), "dst IP", font=mono(10.8, "SemiBold"), fill=INK_MUTED, anchor="lm")
        d.text((sc(rx), sc(196)), dst_ip, font=mono(13.0, "Bold"), fill=INK, anchor="lm")

        d.text((sc(lx), sc(224)), "& Mask", font=mono(10.8, "SemiBold"), fill=INK_MUTED, anchor="lm")
        d.text((sc(rx), sc(224)), "255.255.255.0", font=mono(13.0, "Regular"), fill=INK_MUTED, anchor="lm")

        d.line((sc(x0 + 44), sc(243), sc(x0 + 550), sc(243)), fill=SLATE_BD, width=max(1, sc(1.3)))

        d.text((sc(lx), sc(268)), "Result", font=mono(11.0, "Bold"), fill=accent_dark, anchor="lm")
        d.text((sc(rx), sc(268)), res_net, font=mono(13.2, "Bold"), fill=accent_dark, anchor="lm")

        cmp_text = "== 192.168.10.0" if same else "!= 192.168.10.0"
        draw_pill(d, x0 + 478, 268, cmp_text, mono(10.0, "Bold"), fill=accent_bg, outline=accent_bd, text_color=accent_dark, px=8, py=3.5)

        # Visual mini path instead of prose box!
        py = 356
        # Node 1: Host
        d.rounded_rectangle((sc(x0 + 26), sc(py - 34), sc(x0 + 132), sc(py + 34)), radius=sc(10),
                            fill=WHITE, outline=CARD_BD, width=max(1, sc(1.3)))
        icon_laptop(d, x0 + 79, py - 10, color=INK, size=15)
        draw_centered_text(d, x0 + 79, py + 17, ".10.25", mono(9.8, "SemiBold"), INK_SUB)

        # Node 2: Switch (same) or Gateway Router (diff)
        d.rounded_rectangle((sc(x0 + 226), sc(py - 34), sc(x0 + 368), sc(py + 34)), radius=sc(10),
                            fill=accent_bg, outline=accent_bd, width=max(1, sc(1.5)))
        if same:
            icon_switch(d, x0 + 297, py - 11, color=TEAL, size=16)
            draw_centered_text(d, x0 + 297, py + 17, "L2 Switch", mono(10.0, "Bold"), TEAL_DARK)
            draw_arrow(d, (x0 + 132, py), (x0 + 226, py), color=TEAL, width=2.2)
            draw_pill(d, x0 + 179, py - 20, "ARP", mono(9.0, "Bold"), fill=WHITE, outline=TEAL_BD, text_color=TEAL_DARK, px=6, py=2)
        else:
            icon_router(d, x0 + 297, py - 11, color=BLUE, size=17)
            draw_centered_text(d, x0 + 297, py + 17, "GW .10.1", mono(10.0, "Bold"), BLUE_DARK)
            draw_arrow(d, (x0 + 132, py), (x0 + 226, py), color=BLUE, width=2.2)
            draw_pill(d, x0 + 179, py - 20, "L2 MAC", mono(8.8, "Bold"), fill=WHITE, outline=BLUE_BD, text_color=BLUE_DARK, px=5, py=2)

        # Node 3: Destination
        d.rounded_rectangle((sc(x0 + 440), sc(py - 34), sc(x0 + 570), sc(py + 34)), radius=sc(10),
                            fill=WHITE, outline=accent_bd, width=max(1, sc(1.4)))
        icon_server(d, x0 + 505, py - 11, color=accent, size=15)
        draw_centered_text(d, x0 + 505, py + 17, dst_ip, mono(9.3, "Bold"), accent_dark)

        draw_arrow(d, (x0 + 368, py), (x0 + 440, py), color=accent, width=2.2)

    draw_case(28, "같은 서브넷", "192.168.10.80", "192.168.10.0", True)
    draw_case(656, "다른 네트워크", "198.51.100.20", "198.51.100.0", False)

    save_retina(img, OUT / "subnet-and-decision.png", W, H)


# ==============================================================================
# DIAGRAM 3: Longest Prefix Match (Clean, minimal labels)
# ==============================================================================
def render_longest_prefix_match() -> None:
    W, H = 1280, 434
    img = new_canvas(W, H)

    shadow_box(img, 28, 24, 1224, 386, r=16, fill=WHITE, outline=CARD_BD, width=1.4, shadow_alpha=15)
    d = ImageDraw.Draw(img)

    d.text((sc(56), sc(58)), "dst IP", font=mono(12.5, "Bold"), fill=INK_MUTED, anchor="lm")
    draw_pill(d, 190, 58, "10.10.20.5", mono(13.0, "Bold"), fill=BLUE_BG, outline=BLUE_BD, text_color=BLUE_DARK, px=12, py=5)
    draw_pill(d, 1136, 58, "Longest Prefix Match", mono(10.5, "SemiBold"), fill=SLATE_BG, outline=SLATE_BD, text_color=INK_SUB, px=10, py=4)

    hy = 100
    d.text((sc(66), sc(hy)), "CIDR", font=mono(10.5, "Bold"), fill=INK_MUTED, anchor="lm")
    d.text((sc(312), sc(hy)), "Interface", font=mono(10.5, "Bold"), fill=INK_MUTED, anchor="lm")
    d.text((sc(456), sc(hy)), "Prefix Match (0 ~ 32 bit)", font=mono(10.5, "Bold"), fill=INK_MUTED, anchor="lm")
    d.text((sc(1136), sc(hy)), "Result", font=mono(10.5, "Bold"), fill=INK_MUTED, anchor="mm")
    d.line((sc(52), sc(116), sc(1228), sc(116)), fill=CARD_BD, width=max(1, sc(1.2)))

    entries = [
        ("192.168.0.0/16", "eth0", 0,  False, False, "불일치"),
        ("0.0.0.0/0",      "eth0", 0,  True,  False, "0 bit"),
        ("10.0.0.0/8",     "eth1", 8,  True,  False, "8 bit"),
        ("10.10.20.0/24",  "eth2", 24, True,  True,  "24 bit 선택"),
    ]

    bar_x0 = 456.0
    bar_w = 500.0

    for i, (cidr, iface, bits, matched, winner, status) in enumerate(entries):
        ry = 130 + i * 66
        rh = 54
        if winner:
            fc, ec, lw = TEAL_BG, TEAL, 2.0
        elif matched:
            fc, ec, lw = WHITE, CARD_BD, 1.3
        else:
            fc, ec, lw = SLATE_BG, CARD_BD, 1.1

        d.rounded_rectangle((sc(52), sc(ry), sc(1228), sc(ry + rh)), radius=sc(11),
                            fill=fc, outline=ec, width=max(1, sc(lw)))

        cy = ry + rh / 2
        cidr_col = TEAL_DARK if winner else (INK if matched else INK_MUTED)
        d.text((sc(68), sc(cy)), cidr, font=mono(12.8, "Bold" if winner else "SemiBold"), fill=cidr_col, anchor="lm")

        if_fc = WHITE if winner else (BLUE_BG if matched else SLATE_BG)
        if_ec = TEAL_BD if winner else (BLUE_BD if matched else SLATE_BD)
        if_tc = TEAL_DARK if winner else (BLUE_DARK if matched else INK_MUTED)
        draw_pill(d, 344, cy, f"dev {iface}", mono(10.8, "SemiBold"), fill=if_fc, outline=if_ec, text_color=if_tc, px=9, py=3.5)

        track_h = 18
        d.rounded_rectangle((sc(bar_x0), sc(cy - track_h / 2), sc(bar_x0 + bar_w), sc(cy + track_h / 2)),
                            radius=sc(6), fill=WHITE if not winner else (220, 248, 242, 255),
                            outline=CARD_BD if not winner else TEAL_BD, width=max(1, sc(1.1)))

        if matched:
            if bits > 0:
                fill_w = max(14.0, (bits / 32.0) * bar_w)
                fill_col = TEAL if winner else BLUE
                d.rounded_rectangle((sc(bar_x0), sc(cy - track_h / 2), sc(bar_x0 + fill_w), sc(cy + track_h / 2)),
                                    radius=sc(6), fill=fill_col)
            d.text((sc(bar_x0 + bar_w + 14), sc(cy)), f"{bits} / 32",
                   font=mono(10.2, "Bold" if winner else "Regular"),
                   fill=TEAL_DARK if winner else INK_SUB, anchor="lm")
        else:
            d.text((sc(bar_x0 + bar_w + 14), sc(cy)), "-", font=mono(11.0, "Regular"), fill=INK_MUTED, anchor="lm")

        if winner:
            draw_pill(d, 1136, cy, status, kr(10.8, "Bold"), fill=TEAL, outline=TEAL_DARK, text_color=WHITE, px=11, py=4.5, r=7)
        elif matched:
            draw_pill(d, 1136, cy, status, mono(10.2, "SemiBold"), fill=BLUE_BG, outline=BLUE_BD, text_color=BLUE_DARK, px=10, py=4, r=7)
        else:
            draw_pill(d, 1136, cy, status, kr(10.0, "Regular"), fill=WHITE, outline=SLATE_BD, text_color=INK_MUTED, px=10, py=4, r=7)

    save_retina(img, OUT / "longest-prefix-match.png", W, H)


if __name__ == "__main__":
    render_ipv4_cidr_anatomy()
    render_subnet_and_decision()
    render_longest_prefix_match()
    print("Rendered 3 minimalist IP/subnet diagrams to", OUT)
