"""Render minimalist, editorial-grade diagrams for the L4/L7 Load Balancer & Reverse Proxy post.

Strict visual principle: diagrams use icons, arrows, packet strips, and short labels only.
Wire-format comparison uses crisp monochrome textbook styling.
"""
from __future__ import annotations

import math
from pathlib import Path
from PIL import Image, ImageDraw, ImageFilter, ImageFont

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "assets/images/network/load-balancer-and-reverse-proxy"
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
    draw: ImageDraw.ImageDraw, cx: float, cy: float, color=INK, size: float = 14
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
    draw: ImageDraw.ImageDraw, cx: float, cy: float, color=INK, size: float = 14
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
# 1. L4 NAT vs L4 DSR vs L7 Reverse Proxy
# ============================================================
def render_lb_topologies() -> None:
    W, H = 1280, 560
    img = new_canvas(W, H)

    # 3 Stacked Horizontal Cards
    # Card 1: L4 NAT (y=22..178, h=156)
    shadow_box(img, 28, 22, 1224, 156, r=14)
    # Card 2: L4 DSR (y=198..364, h=166)
    shadow_box(img, 28, 198, 1224, 166, r=14)
    # Card 3: L7 Reverse Proxy (y=384..538, h=154)
    shadow_box(img, 28, 384, 1224, 154, r=14)

    d = ImageDraw.Draw(img)

    # --- Card 1: L4 NAT ---
    d.rounded_rectangle((sc(42), sc(38), sc(48), sc(162)), radius=sc(3), fill=BLUE)
    draw_centered_text(d, 124, 88, "L4 NAT", mono(13.5, "Bold"), fill=BLUE_DARK)
    draw_centered_text(d, 124, 112, "Inline DNAT", mono(9.8, "SemiBold"), fill=INK_MUTED)

    cy1 = 100
    # Client (x=214..332), L4 LB (x=520..736), Backend (x=924..1076)
    d.rounded_rectangle((sc(214), sc(cy1 - 32), sc(332), sc(cy1 + 32)), radius=sc(10), fill=SLATE_BG, outline=SLATE_BD, width=max(1, sc(1.4)))
    icon_laptop(d, 273, cy1 - 9, color=INK, size=13)
    draw_centered_text(d, 273, cy1 + 15, "Client", mono(11, "Bold"), fill=INK)

    d.rounded_rectangle((sc(520), sc(cy1 - 38), sc(736), sc(cy1 + 38)), radius=sc(10), fill=BLUE_BG, outline=BLUE_BD, width=max(1, sc(1.5)))
    draw_centered_text(d, 628, cy1 - 12, "L4 LB  (VIP)", mono(11.5, "Bold"), fill=BLUE_DARK)
    draw_centered_text(d, 628, cy1 + 13, "Rewrite IP + Port", mono(9.5, "SemiBold"), fill=INK_SUB)

    d.rounded_rectangle((sc(924), sc(cy1 - 32), sc(1062), sc(cy1 + 32)), radius=sc(10), fill=SLATE_BG, outline=SLATE_BD, width=max(1, sc(1.4)))
    icon_server(d, 993, cy1 - 9, color=INK, size=13)
    draw_centered_text(d, 993, cy1 + 15, "Backend", mono(11, "Bold"), fill=INK)

    # Request arrows (top) & Return arrows (bottom, through LB)
    draw_arrow(d, (336, cy1 - 12), (516, cy1 - 12), color=BLUE, width=2.0)
    draw_pill(d, 426, cy1 - 34, "Dst: VIP", mono(9, "Bold"), fill=BLUE_BG, outline=BLUE_BD, text_color=BLUE_DARK, px=7, py=2.2)

    draw_arrow(d, (740, cy1 - 12), (920, cy1 - 12), color=BLUE, width=2.0)
    draw_pill(d, 830, cy1 - 34, "DNAT -> Pod IP", mono(9, "Bold"), fill=BLUE_BG, outline=BLUE_BD, text_color=BLUE_DARK, px=7, py=2.2)

    draw_arrow(d, (920, cy1 + 14), (740, cy1 + 14), color=INK_MUTED, width=1.8, dashed=True)
    draw_arrow(d, (516, cy1 + 14), (336, cy1 + 14), color=INK_MUTED, width=1.8, dashed=True)
    draw_centered_text(d, 830, cy1 + 32, "Reply via LB", mono(9, "SemiBold"), fill=INK_MUTED)

    draw_pill(d, 1156, cy1, "Return via LB", mono(9.6, "Bold"), fill=BLUE_BG, outline=BLUE_BD, text_color=BLUE_DARK, px=10, py=5)

    # --- Card 2: L4 DSR (Direct Server Return) ---
    d.rounded_rectangle((sc(42), sc(214), sc(48), sc(348)), radius=sc(3), fill=TEAL)
    draw_centered_text(d, 124, 268, "L4 DSR", mono(13.5, "Bold"), fill=TEAL_DARK)
    draw_centered_text(d, 124, 292, "Direct Return", mono(9.8, "SemiBold"), fill=INK_MUTED)

    cy2 = 256
    d.rounded_rectangle((sc(214), sc(cy2 - 30), sc(332), sc(cy2 + 30)), radius=sc(10), fill=SLATE_BG, outline=SLATE_BD, width=max(1, sc(1.4)))
    icon_laptop(d, 273, cy2 - 9, color=INK, size=13)
    draw_centered_text(d, 273, cy2 + 14, "Client", mono(11, "Bold"), fill=INK)

    d.rounded_rectangle((sc(520), sc(cy2 - 34), sc(736), sc(cy2 + 34)), radius=sc(10), fill=TEAL_BG, outline=TEAL_BD, width=max(1, sc(1.5)))
    draw_centered_text(d, 628, cy2 - 11, "L4 LB  (DSR)", mono(11.5, "Bold"), fill=TEAL_DARK)
    draw_centered_text(d, 628, cy2 + 12, "L2 MAC Rewrite Only", mono(9.2, "SemiBold"), fill=INK_SUB)

    d.rounded_rectangle((sc(924), sc(cy2 - 34), sc(1062), sc(cy2 + 34)), radius=sc(10), fill=GREEN_BG, outline=GREEN_BD, width=max(1, sc(1.5)))
    icon_server(d, 993, cy2 - 12, color=GREEN, size=13)
    draw_centered_text(d, 993, cy2 + 8, "Backend", mono(10.5, "Bold"), fill=GREEN)
    draw_centered_text(d, 993, cy2 + 23, "lo: VIP", mono(8.8, "Bold"), fill=INK_SUB)

    # Request goes Client -> LB -> Backend (Dst IP stays VIP)
    draw_arrow(d, (336, cy2), (516, cy2), color=TEAL, width=2.0)
    draw_pill(d, 426, cy2 - 22, "Dst: VIP", mono(9, "Bold"), fill=TEAL_BG, outline=TEAL_BD, text_color=TEAL_DARK, px=7, py=2.2)

    draw_arrow(d, (740, cy2), (920, cy2), color=TEAL, width=2.0)
    draw_pill(d, 830, cy2 - 22, "Dst: VIP (MAC)", mono(9, "Bold"), fill=TEAL_BG, outline=TEAL_BD, text_color=TEAL_DARK, px=7, py=2.2)

    # Direct Return bypassing LB along bottom! (y=332)
    y_ret = 332
    d.line((sc(993), sc(cy2 + 36), sc(993), sc(y_ret)), fill=GREEN, width=max(1, sc(2.3)))
    d.line((sc(993), sc(y_ret), sc(273), sc(y_ret)), fill=GREEN, width=max(1, sc(2.3)))
    draw_arrow(d, (273, y_ret), (273, cy2 + 34), color=GREEN, width=2.3)
    draw_pill(d, 628, y_ret, "Direct Reply (Src: VIP)  Bypasses LB", mono(9.8, "Bold"), fill=GREEN_BG, outline=GREEN_BD, text_color=GREEN, px=12, py=3.5)

    draw_pill(d, 1156, 281, "Bypass LB", mono(9.8, "Bold"), fill=GREEN_BG, outline=GREEN_BD, text_color=GREEN, px=14, py=5)

    # --- Card 3: L7 Reverse Proxy ---
    d.rounded_rectangle((sc(42), sc(400), sc(48), sc(522)), radius=sc(3), fill=AMBER)
    draw_centered_text(d, 124, 449, "L7 Proxy", mono(13.5, "Bold"), fill=AMBER_DARK)
    draw_centered_text(d, 124, 473, "TLS + HTTP", mono(9.8, "SemiBold"), fill=INK_MUTED)

    cy3 = 461
    d.rounded_rectangle((sc(214), sc(cy3 - 32), sc(332), sc(cy3 + 32)), radius=sc(10), fill=SLATE_BG, outline=SLATE_BD, width=max(1, sc(1.4)))
    icon_laptop(d, 273, cy3 - 9, color=INK, size=13)
    draw_centered_text(d, 273, cy3 + 15, "Client", mono(11, "Bold"), fill=INK)

    d.rounded_rectangle((sc(504), sc(cy3 - 42), sc(748), sc(cy3 + 42)), radius=sc(10), fill=AMBER_BG, outline=AMBER_BD, width=max(1, sc(1.6)))
    draw_centered_text(d, 626, cy3 - 17, "L7 Reverse Proxy", mono(11.5, "Bold"), fill=AMBER_DARK)
    draw_pill(d, 626, cy3 + 12, "TLS Term + URL / Header Route", mono(8.8, "Bold"), fill=WHITE, outline=AMBER_BD, text_color=AMBER_DARK, px=8, py=3)

    # Two split Backends on right: /api (top) & /static (bottom)
    d.rounded_rectangle((sc(924), sc(cy3 - 54), sc(1062), sc(cy3 - 8)), radius=sc(9), fill=SLATE_BG, outline=BLUE_BD, width=max(1, sc(1.3)))
    draw_centered_text(d, 993, cy3 - 31, "API Pool", mono(10, "Bold"), fill=BLUE_DARK)

    d.rounded_rectangle((sc(924), sc(cy3 + 8), sc(1062), sc(cy3 + 54)), radius=sc(9), fill=SLATE_BG, outline=TEAL_BD, width=max(1, sc(1.3)))
    draw_centered_text(d, 993, cy3 + 31, "Static Pool", mono(10, "Bold"), fill=TEAL_DARK)

    # TCP/TLS 1 bidirectional
    draw_arrow(d, (336, cy3 - 7), (500, cy3 - 7), color=AMBER, width=2.0)
    draw_arrow(d, (500, cy3 + 7), (336, cy3 + 7), color=AMBER, width=2.0)
    draw_pill(d, 418, cy3 - 29, "TCP/TLS 1", mono(9, "Bold"), fill=AMBER_BG, outline=AMBER_BD, text_color=AMBER_DARK, px=7, py=2.2)

    # Routed TCP 2 branches
    draw_arrow(d, (752, cy3 - 14), (920, cy3 - 31), color=BLUE, width=2.0)
    draw_pill(d, 834, cy3 - 42, "/api -> XFF", mono(8.8, "Bold"), fill=BLUE_BG, outline=BLUE_BD, text_color=BLUE_DARK, px=7, py=2.2)

    draw_arrow(d, (752, cy3 + 14), (920, cy3 + 31), color=TEAL, width=2.0)
    draw_pill(d, 834, cy3 + 42, "/static", mono(8.8, "Bold"), fill=TEAL_BG, outline=TEAL_BD, text_color=TEAL_DARK, px=7, py=2.2)

    draw_pill(d, 1156, cy3, "2 TCP Conn", mono(9.8, "Bold"), fill=AMBER_BG, outline=AMBER_BD, text_color=AMBER_DARK, px=12, py=5)

    save_retina(img, OUT / "l4-nat-vs-dsr-vs-l7.png", W, H)


# ============================================================
# 2. Monochrome Client IP Preservation: PROXY Protocol vs XFF
# ============================================================
def render_client_ip_mono() -> None:
    W, H = 980, 310
    img = Image.new("RGBA", (W * S, H * S), WHITE)
    d = ImageDraw.Draw(img)

    BLACK = (15, 23, 42, 255)
    GRAY_TEXT = (71, 85, 105, 255)
    GRAY_FILL = (244, 246, 248, 255)
    GRAY_DARK_FILL = (230, 235, 240, 255)

    x0 = 40
    row_h = 66

    # --- Top Strip: L4 PROXY Protocol ---
    y1 = 54
    d.text((sc(x0), sc(y1 - 18)), "L4 PROXY Protocol  (Prepended on TCP Stream before TLS / App Data)", font=mono(11, "Bold"), fill=BLACK, anchor="lm")

    cells1 = [
        (184, "TCP / IP Header", "Src: LB IP", GRAY_FILL),
        (430, "PROXY TCP4 203.0.113.5 10.0.0.10 54321 443\\r\\n", "v1 Text (or v2 Binary 12B Sig + Addr)", GRAY_DARK_FILL),
        (286, "TLS ClientHello / App Data", "Untouched L7 Payload", WHITE),
    ]
    cx = x0
    for cw, title, sub, bg in cells1:
        d.rectangle((sc(cx), sc(y1), sc(cx + cw), sc(y1 + row_h)), fill=bg, outline=BLACK, width=max(1, sc(1.6)))
        draw_centered_text(d, cx + cw / 2, y1 + row_h / 2 - 10, title, mono(9.5, "Bold"), fill=BLACK)
        draw_centered_text(d, cx + cw / 2, y1 + row_h / 2 + 11, sub, mono(8.8, "Regular"), fill=GRAY_TEXT)
        cx += cw

    # --- Bottom Strip: L7 X-Forwarded-For / Forwarded ---
    y2 = 196
    d.text((sc(x0), sc(y2 - 18)), "L7 HTTP Header  (Injected after TLS Termination inside HTTP Request)", font=mono(11, "Bold"), fill=BLACK, anchor="lm")

    cells2 = [
        (184, "TCP / IP Header", "Src: Proxy IP", GRAY_FILL),
        (190, "HTTP Start Line", "GET /api HTTP/1.1", WHITE),
        (366, "X-Forwarded-For: 203.0.113.5", "or RFC 7239 Forwarded: for=203.0.113.5", GRAY_DARK_FILL),
        (160, "HTTP Body", "JSON / Form", WHITE),
    ]
    cx = x0
    for cw, title, sub, bg in cells2:
        d.rectangle((sc(cx), sc(y2), sc(cx + cw), sc(y2 + row_h)), fill=bg, outline=BLACK, width=max(1, sc(1.6)))
        draw_centered_text(d, cx + cw / 2, y2 + row_h / 2 - 10, title, mono(9.5, "Bold"), fill=BLACK)
        draw_centered_text(d, cx + cw / 2, y2 + row_h / 2 + 11, sub, mono(8.6, "Regular"), fill=GRAY_TEXT)
        cx += cw

    save_retina(img, OUT / "client-ip-preservation.png", W, H)


if __name__ == "__main__":
    render_lb_topologies()
    render_client_ip_mono()
    print("Rendered 2 LB/Proxy diagrams to", OUT)
