"""Render minimalist, editorial-grade diagrams for the NAT and Linux Firewall post.

Strict visual principle: diagrams use icons, arrows, tables, and short labels only.
Explanatory prose stays in the article body.
"""
from __future__ import annotations

import math
from pathlib import Path
from PIL import Image, ImageDraw, ImageFilter, ImageFont

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "assets/images/network/nat-and-linux-firewall"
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


def icon_router(
    draw: ImageDraw.ImageDraw, cx: float, cy: float, color=AMBER_DARK, size: float = 15
) -> None:
    r = size * 0.62
    draw.ellipse(
        (sc(cx - r), sc(cy - r), sc(cx + r), sc(cy + r)),
        fill=AMBER_BG,
        outline=color,
        width=max(1, sc(1.7)),
    )
    d = r * 0.42
    draw.line((sc(cx - d), sc(cy - d), sc(cx + d), sc(cy + d)), fill=color, width=max(1, sc(1.6)))
    draw.line((sc(cx - d), sc(cy + d), sc(cx + d), sc(cy - d)), fill=color, width=max(1, sc(1.6)))


# ============================================================
# 1. NAPT (SNAT + Port Translation via conntrack table)
# ============================================================
def render_napt_translation() -> None:
    W, H = 1280, 440
    img = new_canvas(W, H)

    # Left: 2 Internal Hosts (x=34..262, w=228)
    shadow_box(img, 34, 48, 228, 136, r=14, outline=BLUE_BD, width=1.6)
    shadow_box(img, 34, 256, 228, 136, r=14, outline=TEAL_BD, width=1.6)

    # Center: NAT Router / Gateway (x=418..862, w=444, y=38..402)
    shadow_box(img, 418, 38, 444, 364, r=14, outline=AMBER_BD, width=1.7)

    # Right: External Server (x=1018..1246, w=228, y=152..288)
    shadow_box(img, 1018, 152, 228, 136, r=14, outline=GREEN_BD, width=1.6)

    d = ImageDraw.Draw(img)

    # --- Host A ---
    icon_laptop(d, 72, 86, color=BLUE_DARK, size=14)
    d.text((sc(94), sc(86)), "Host A", font=mono(13.5, "Bold"), fill=BLUE_DARK, anchor="lm")
    draw_pill(d, 148, 140, "192.168.0.10:51000", mono(10.5, "Bold"), fill=BLUE_BG, outline=BLUE_BD, text_color=BLUE_DARK, px=11, py=5)

    # --- Host B ---
    icon_laptop(d, 72, 294, color=TEAL_DARK, size=14)
    d.text((sc(94), sc(294)), "Host B", font=mono(13.5, "Bold"), fill=TEAL_DARK, anchor="lm")
    draw_pill(d, 148, 348, "192.168.0.20:51000", mono(10.5, "Bold"), fill=TEAL_BG, outline=TEAL_BD, text_color=TEAL_DARK, px=11, py=5)

    # --- Center NAT Router ---
    icon_router(d, 458, 76, color=AMBER_DARK, size=15)
    d.text((sc(482), sc(76)), "NAT Gateway", font=mono(14, "Bold"), fill=AMBER_DARK, anchor="lm")
    draw_pill(d, 766, 76, "203.0.113.10", mono(10.5, "Bold"), fill=AMBER_BG, outline=AMBER_BD, text_color=AMBER_DARK, px=10, py=3.5)

    # Inner conntrack table box
    tx, ty, tw, th = 442, 114, 396, 212
    d.rounded_rectangle((sc(tx), sc(ty), sc(tx + tw), sc(ty + th)), radius=sc(10), fill=SLATE_BG, outline=SLATE_BD, width=max(1, sc(1.3)))
    draw_centered_text(d, tx + tw / 2, ty + 20, "conntrack / NAPT Table", mono(10.5, "Bold"), fill=INK_SUB)

    # Table header
    hy = ty + 48
    d.line((sc(tx + 12), sc(hy + 12), sc(tx + tw - 12), sc(hy + 12)), fill=SLATE_BD, width=max(1, sc(1.2)))
    draw_centered_text(d, tx + 102, hy, "Internal (Private)", mono(9.5, "Bold"), fill=INK_MUTED)
    draw_centered_text(d, tx + 294, hy, "Translated (Public)", mono(9.5, "Bold"), fill=INK_MUTED)

    # Row 1 (Host A)
    r1y = ty + 96
    draw_pill(d, tx + 102, r1y, "192.168.0.10:51000", mono(9.8, "SemiBold"), fill=BLUE_BG, outline=BLUE_BD, text_color=BLUE_DARK, px=8, py=4.5)
    draw_centered_text(d, tx + 198, r1y, "=", mono(12, "Bold"), fill=INK_MUTED)
    draw_pill(d, tx + 294, r1y, "203.0.113.10:40001", mono(9.8, "Bold"), fill=BLUE_BG, outline=BLUE, text_color=BLUE_DARK, px=8, py=4.5)

    # Row 2 (Host B)
    r2y = ty + 158
    draw_pill(d, tx + 102, r2y, "192.168.0.20:51000", mono(9.8, "SemiBold"), fill=TEAL_BG, outline=TEAL_BD, text_color=TEAL_DARK, px=8, py=4.5)
    draw_centered_text(d, tx + 198, r2y, "=", mono(12, "Bold"), fill=INK_MUTED)
    draw_pill(d, tx + 294, r2y, "203.0.113.10:40002", mono(9.8, "Bold"), fill=TEAL_BG, outline=TEAL, text_color=TEAL_DARK, px=8, py=4.5)

    # Bottom direction pills inside NAT Router
    draw_pill(d, 540, 366, "Outbound : SNAT", mono(10, "Bold"), fill=AMBER_BG, outline=AMBER_BD, text_color=AMBER_DARK, px=11, py=4)
    draw_pill(d, 738, 366, "Inbound : Reverse NAT", mono(10, "Bold"), fill=GREEN_BG, outline=GREEN_BD, text_color=GREEN, px=11, py=4)

    # --- External Server ---
    icon_server(d, 1056, 190, color=GREEN, size=14)
    d.text((sc(1078), sc(190)), "Web Server", font=mono(13.5, "Bold"), fill=GREEN, anchor="lm")
    draw_pill(d, 1132, 244, "198.51.100.20:443", mono(10.5, "Bold"), fill=GREEN_BG, outline=GREEN_BD, text_color=GREEN, px=11, py=5)

    # --- Arrows Left <-> Center ---
    draw_arrow(d, (266, 116), (412, 176), color=BLUE, width=2.2)
    draw_pill(d, 338, 122, "Src :51000", mono(9.5, "Bold"), fill=BLUE_BG, outline=BLUE_BD, text_color=BLUE_DARK, px=8, py=3)

    draw_arrow(d, (266, 324), (412, 272), color=TEAL, width=2.2)
    draw_pill(d, 338, 322, "Src :51000", mono(9.5, "Bold"), fill=TEAL_BG, outline=TEAL_BD, text_color=TEAL_DARK, px=8, py=3)

    # --- Arrows Center <-> Right ---
    draw_arrow(d, (866, 176), (1012, 200), color=BLUE, width=2.2)
    draw_pill(d, 940, 162, "Src :40001", mono(9.5, "Bold"), fill=BLUE_BG, outline=BLUE_BD, text_color=BLUE_DARK, px=8, py=3)

    draw_arrow(d, (866, 272), (1012, 242), color=TEAL, width=2.2)
    draw_pill(d, 940, 282, "Src :40002", mono(9.5, "Bold"), fill=TEAL_BG, outline=TEAL_BD, text_color=TEAL_DARK, px=8, py=3)

    save_retina(img, OUT / "napt-snat-dnat.png", W, H)


# ============================================================
# 2. Linux Kernel Netfilter 5 Hooks Packet Flow
# ============================================================
def draw_hook_box(
    img: Image.Image,
    x: float,
    y: float,
    w: float,
    h: float,
    title: str,
    sub: str,
    fill,
    outline,
    title_color,
) -> None:
    shadow_box(img, x, y, w, h, r=12, fill=fill, outline=outline, width=1.6, shadow_alpha=12)
    d = ImageDraw.Draw(img)
    draw_centered_text(d, x + w / 2, y + h / 2 - 9, title, mono(11.5, "Bold"), fill=title_color)
    draw_centered_text(d, x + w / 2, y + h / 2 + 11, sub, mono(9.2, "SemiBold"), fill=INK_SUB)


def render_netfilter_hooks() -> None:
    W, H = 1280, 380
    img = new_canvas(W, H)

    # Bottom Row (Forwarding backbone, y=224..298, cy=261)
    # NIC RX: x=26..104 (w=78)
    shadow_box(img, 26, 232, 78, 58, r=10, fill=SLATE_BG, outline=SLATE_BD, width=1.4, shadow_alpha=10)
    # PREROUTING: x=138..294 (w=156)
    draw_hook_box(img, 138, 224, 156, 74, "PREROUTING", "DNAT / conntrack", AMBER_BG, AMBER_BD, AMBER_DARK)
    # Routing Decision: x=330..438 (w=108)
    shadow_box(img, 330, 228, 108, 66, r=11, fill=WHITE, outline=INK_SUB, width=1.5, shadow_alpha=12)
    # FORWARD: x=582..742 (w=160)
    draw_hook_box(img, 582, 224, 160, 74, "FORWARD", "Filter (Router)", TEAL_BG, TEAL_BD, TEAL_DARK)
    # POSTROUTING: x=964..1124 (w=160)
    draw_hook_box(img, 964, 224, 160, 74, "POSTROUTING", "SNAT / MASQ", AMBER_BG, AMBER_BD, AMBER_DARK)
    # NIC TX: x=1158..1254 (w=96? keep w=78 -> 1158..1236, actually 1176..1254)
    shadow_box(img, 1176, 232, 78, 58, r=10, fill=SLATE_BG, outline=SLATE_BD, width=1.4, shadow_alpha=10)

    # Top Row (Local Host path, y=54..128, cy=91)
    # INPUT: x=456..598 (w=142)
    draw_hook_box(img, 456, 54, 142, 74, "INPUT", "Filter (RX)", BLUE_BG, BLUE_BD, BLUE_DARK)
    # Local Process: x=638..796 (w=158)
    shadow_box(img, 638, 54, 158, 74, r=12, fill=GREEN_BG, outline=GREEN_BD, width=1.6, shadow_alpha=12)
    # OUTPUT: x=836..978 (w=142)
    draw_hook_box(img, 836, 54, 142, 74, "OUTPUT", "Route + Filter", BLUE_BG, BLUE_BD, BLUE_DARK)

    d = ImageDraw.Draw(img)

    # Text inside NIC RX, Routing, Local Process, NIC TX
    draw_centered_text(d, 65, 252, "NIC", mono(11.5, "Bold"), fill=INK)
    draw_centered_text(d, 65, 271, "RX", mono(10, "SemiBold"), fill=INK_MUTED)

    draw_centered_text(d, 384, 252, "Routing", mono(11, "Bold"), fill=INK)
    draw_centered_text(d, 384, 270, "Table", mono(10, "SemiBold"), fill=INK_MUTED)

    draw_centered_text(d, 717, 82, "Local Process", mono(11.5, "Bold"), fill=GREEN)
    draw_centered_text(d, 717, 102, "User Space", mono(9.5, "SemiBold"), fill=INK_SUB)

    draw_centered_text(d, 1215, 252, "NIC", mono(11.5, "Bold"), fill=INK)
    draw_centered_text(d, 1215, 271, "TX", mono(10, "SemiBold"), fill=INK_MUTED)

    # --- Arrows ---
    # NIC RX -> PREROUTING
    draw_arrow(d, (106, 261), (134, 261), color=INK_SUB, width=2.0)
    # PREROUTING -> Routing
    draw_arrow(d, (296, 261), (326, 261), color=AMBER, width=2.0)

    # Branch 1: Routing -> FORWARD -> POSTROUTING
    draw_arrow(d, (440, 261), (578, 261), color=TEAL, width=2.2)
    draw_pill(d, 509, 238, "Other Host", mono(9.2, "Bold"), fill=WHITE, outline=TEAL_BD, text_color=TEAL_DARK, px=7, py=2.5)
    draw_arrow(d, (744, 261), (960, 261), color=TEAL, width=2.2)
    draw_pill(d, 662, 326, "ip_forward = 1", mono(9.8, "SemiBold"), fill=TEAL_BG, outline=TEAL_BD, text_color=TEAL_DARK, px=10, py=3.5)

    # Branch 2: Routing -> INPUT -> Local Process -> OUTPUT -> POSTROUTING
    d.line((sc(384), sc(226), sc(384), sc(91)), fill=BLUE, width=max(1, sc(2.0)))
    draw_arrow(d, (384, 91), (452, 91), color=BLUE, width=2.0)
    draw_pill(d, 384, 158, "Local IP", mono(9.2, "Bold"), fill=WHITE, outline=BLUE_BD, text_color=BLUE_DARK, px=7, py=2.5)

    draw_arrow(d, (600, 91), (634, 91), color=BLUE, width=2.0)
    draw_arrow(d, (798, 91), (832, 91), color=GREEN, width=2.0)

    # OUTPUT -> right to x=1044 -> down into POSTROUTING top
    d.line((sc(980), sc(91), sc(1044), sc(91)), fill=BLUE, width=max(1, sc(2.0)))
    draw_arrow(d, (1044, 91), (1044, 220), color=BLUE, width=2.0)

    # POSTROUTING -> NIC TX
    draw_arrow(d, (1126, 261), (1172, 261), color=INK_SUB, width=2.0)

    save_retina(img, OUT / "netfilter-hooks-flow.png", W, H)


if __name__ == "__main__":
    render_napt_translation()
    render_netfilter_hooks()
    print("Rendered 2 NAT/Netfilter diagrams to", OUT)
