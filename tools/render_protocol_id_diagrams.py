"""Render minimalist, editorial-grade diagrams for the Protocol Identification & VPN Detection post.

Strict visual principle: diagrams use icons, arrows, byte signatures, and short labels only.
Wire-format signatures use crisp monochrome textbook layouts.
"""
from __future__ import annotations

import math
from pathlib import Path
from PIL import Image, ImageDraw, ImageFilter, ImageFont

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "assets/images/network/protocol-identification"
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


# ============================================================
# 1. Gateway DPI Protocol Classification Pipeline
# ============================================================
def render_dpi_pipeline() -> None:
    W, H = 1280, 460
    img = new_canvas(W, H)

    # Left: Incoming Traffic box (x=30..230, y=156..304)
    shadow_box(img, 30, 156, 200, 148, r=14, outline=SLATE_BD, width=1.6)

    # Center Top: TCP Stream Peek (x=318..942, y=28..216)
    shadow_box(img, 318, 28, 624, 188, r=14, outline=BLUE_BD, width=1.6)
    # Center Bottom: UDP / IP Packet Peek (x=318..942, y=244..432)
    shadow_box(img, 318, 244, 624, 188, r=14, outline=TEAL_BD, width=1.6)

    # Right: Policy Engine (x=1030..1250, y=156..304)
    shadow_box(img, 1030, 156, 220, 148, r=14, outline=AMBER_BD, width=1.6)

    d = ImageDraw.Draw(img)

    # Left Card
    draw_centered_text(d, 130, 194, "Traffic", mono(14, "Bold"), fill=INK)
    draw_pill(d, 130, 232, "Any Port (443, ...)", mono(9.5, "SemiBold"), fill=SLATE_BG, outline=SLATE_BD, text_color=INK_SUB, px=10, py=4)
    draw_pill(d, 130, 272, "Peek First Bytes", mono(9.8, "Bold"), fill=BLUE_BG, outline=BLUE_BD, text_color=BLUE_DARK, px=10, py=4)

    # Arrows Left -> Center cards
    d.line((sc(232), sc(204), sc(274), sc(204)), fill=BLUE, width=max(1, sc(2.0)))
    d.line((sc(274), sc(204), sc(274), sc(122)), fill=BLUE, width=max(1, sc(2.0)))
    draw_arrow(d, (274, 122), (314, 122), color=BLUE, width=2.0)

    d.line((sc(232), sc(256), sc(274), sc(256)), fill=TEAL, width=max(1, sc(2.0)))
    d.line((sc(274), sc(256), sc(274), sc(338)), fill=TEAL, width=max(1, sc(2.0)))
    draw_arrow(d, (274, 338), (314, 338), color=TEAL, width=2.0)

    # --- Top Card: TCP Stream Peek ---
    draw_pill(d, 412, 54, "TCP Stream Peek", mono(11, "Bold"), fill=BLUE_BG, outline=BLUE_BD, text_color=BLUE_DARK, px=11, py=3.5)
    tcp_rows = [
        (96, "0x16 0x03 0x01..03", "TLS / HTTPS (SNI)", BLUE_BG, BLUE_BD, BLUE_DARK),
        (132, "GET / POST / CONNECT", "HTTP / Proxy", SLATE_BG, SLATE_BD, INK),
        (168, "0x05 <nmethods>", "SOCKS5", TEAL_BG, TEAL_BD, TEAL_DARK),
        (200, "SSH-2.0-...", "SSH", AMBER_BG, AMBER_BD, AMBER_DARK),
    ]
    # Use 2x2 crisp grid inside the 624px wide card so rows have huge breathing room!
    tcp_grid = [
        (344, 108, "0x16 0x03 ...", "TLS (SNI)", BLUE_BG, BLUE_BD, BLUE_DARK),
        (646, 108, "GET / CONNECT", "HTTP", SLATE_BG, SLATE_BD, INK),
        (344, 168, "0x05 <auth>", "SOCKS5", TEAL_BG, TEAL_BD, TEAL_DARK),
        (646, 168, "SSH-2.0-", "SSH", AMBER_BG, AMBER_BD, AMBER_DARK),
    ]
    for gx, gy, sig, proto, bg, bd, fg in tcp_grid:
        d.rounded_rectangle((sc(gx), sc(gy - 22), sc(gx + 272), sc(gy + 22)), radius=sc(8), fill=SLATE_BG, outline=CARD_BD, width=max(1, sc(1.1)))
        d.text((sc(gx + 12), sc(gy)), sig, font=mono(10, "SemiBold"), fill=INK_SUB, anchor="lm")
        draw_pill(d, gx + 216, gy, proto, mono(9.5, "Bold"), fill=bg, outline=bd, text_color=fg, px=9, py=3.5, r=6)

    # --- Bottom Card: UDP / IP Packet Peek ---
    draw_pill(d, 424, 270, "UDP / IP Packet Peek", mono(11, "Bold"), fill=TEAL_BG, outline=TEAL_BD, text_color=TEAL_DARK, px=11, py=3.5)
    udp_grid = [
        (344, 324, "01 00 00 00 (148B)", "WireGuard", GREEN_BG, GREEN_BD, GREEN),
        (646, 324, "0x38 + SessionID", "OpenVPN", AMBER_BG, AMBER_BD, AMBER_DARK),
        (344, 384, "Proto 50 / UDP 4500", "IPsec", BLUE_BG, BLUE_BD, BLUE_DARK),
        (646, 384, "Initial (1200B+)", "QUIC", TEAL_BG, TEAL_BD, TEAL_DARK),
    ]
    for gx, gy, sig, proto, bg, bd, fg in udp_grid:
        d.rounded_rectangle((sc(gx), sc(gy - 22), sc(gx + 272), sc(gy + 22)), radius=sc(8), fill=SLATE_BG, outline=CARD_BD, width=max(1, sc(1.1)))
        d.text((sc(gx + 12), sc(gy)), sig, font=mono(9.6, "SemiBold"), fill=INK_SUB, anchor="lm")
        draw_pill(d, gx + 218, gy, proto, mono(9.2, "Bold"), fill=bg, outline=bd, text_color=fg, px=8, py=3.5, r=6)

    # Arrows Center -> Right Policy Card
    d.line((sc(944), sc(122), sc(986), sc(122)), fill=BLUE, width=max(1, sc(2.0)))
    d.line((sc(986), sc(122), sc(986), sc(204)), fill=BLUE, width=max(1, sc(2.0)))
    draw_arrow(d, (986, 204), (1026, 204), color=BLUE, width=2.0)

    d.line((sc(944), sc(338), sc(986), sc(338)), fill=TEAL, width=max(1, sc(2.0)))
    d.line((sc(986), sc(338), sc(986), sc(256)), fill=TEAL, width=max(1, sc(2.0)))
    draw_arrow(d, (986, 256), (1026, 256), color=TEAL, width=2.0)

    # Right Policy Engine Card
    draw_centered_text(d, 1140, 190, "Policy Action", mono(13.5, "Bold"), fill=AMBER_DARK)
    draw_pill(d, 1140, 228, "Allow / Bypass", mono(9.5, "Bold"), fill=GREEN_BG, outline=GREEN_BD, text_color=GREEN, px=12, py=3.5)
    draw_pill(d, 1140, 260, "Block / Drop", mono(9.5, "Bold"), fill=AMBER_BG, outline=AMBER_BD, text_color=AMBER_DARK, px=15, py=3.5)
    draw_pill(d, 1140, 290, "TLS Inspect", mono(9.5, "Bold"), fill=BLUE_BG, outline=BLUE_BD, text_color=BLUE_DARK, px=18, py=3.5)

    save_retina(img, OUT / "protocol-dpi-pipeline.png", W, H)


# ============================================================
# 2. Monochrome VPN & TLS Wire Signatures (Strict Monochrome)
# ============================================================
def render_vpn_signatures_mono() -> None:
    W, H = 980, 410
    img = Image.new("RGBA", (W * S, H * S), WHITE)
    d = ImageDraw.Draw(img)

    BLACK = (15, 23, 42, 255)
    GRAY_TEXT = (71, 85, 105, 255)
    GRAY_FILL = (244, 246, 248, 255)
    GRAY_DARK_FILL = (230, 235, 240, 255)

    x_label = 34
    x_bar = 204
    bar_w = 740
    row_h = 56
    gap = 36

    rows = [
        (
            "WireGuard",
            "UDP (148B Init)",
            [
                (108, "0x01", "Type 1B", GRAY_DARK_FILL),
                (116, "00 00 00", "Rsrvd 3B", GRAY_DARK_FILL),
                (136, "Sender Idx", "4B", GRAY_FILL),
                (180, "Ephemeral Key", "32B (Plain)", WHITE),
                (200, "Encrypted + MAC1/2", "108B", WHITE),
            ],
        ),
        (
            "OpenVPN",
            "UDP (Control)",
            [
                (136, "0x38", "Op 7 | Key 0", GRAY_DARK_FILL),
                (168, "Session ID", "8B", GRAY_FILL),
                (156, "Pkt ID Array", "1B + 4B", WHITE),
                (280, "Control Payload / TLS Handshake", "variable", WHITE),
            ],
        ),
        (
            "IPsec NAT-T",
            "UDP 4500",
            [
                (172, "0x00000000", "Non-ESP 4B", GRAY_DARK_FILL),
                (184, "IKEv2 SPIs", "16B", GRAY_FILL),
                (156, "Ver 0x20 | Exch", "4B", GRAY_FILL),
                (228, "IKEv2 SA / Key Exchange", "variable", WHITE),
            ],
        ),
        (
            "TLS 1.3",
            "TCP (ClientHello)",
            [
                (96, "0x16", "HS 1B", GRAY_DARK_FILL),
                (118, "0x03 0x01", "Ver 2B", GRAY_DARK_FILL),
                (98, "Length", "2B", GRAY_FILL),
                (136, "0x01 + Ver", "ClientHello", GRAY_FILL),
                (292, "Random + Cipher + SNI + KeyShare", "Plaintext", WHITE),
            ],
        ),
    ]

    y = 38
    for title, sub, cells in rows:
        d.text((sc(x_label), sc(y + row_h / 2 - 9)), title, font=mono(12, "Bold"), fill=BLACK, anchor="lm")
        d.text((sc(x_label), sc(y + row_h / 2 + 11)), sub, font=mono(9.2, "Regular"), fill=GRAY_TEXT, anchor="lm")

        cx = x_bar
        for cw, ctitle, csub, bg in cells:
            d.rectangle((sc(cx), sc(y), sc(cx + cw), sc(y + row_h)), fill=bg, outline=BLACK, width=max(1, sc(1.5)))
            draw_centered_text(d, cx + cw / 2, y + row_h / 2 - 9, ctitle, mono(10.2, "Bold"), fill=BLACK)
            draw_centered_text(d, cx + cw / 2, y + row_h / 2 + 10, csub, mono(8.8, "Regular"), fill=GRAY_TEXT)
            cx += cw

        y += row_h + gap

    save_retina(img, OUT / "vpn-wire-signatures.png", W, H)


if __name__ == "__main__":
    render_dpi_pipeline()
    render_vpn_signatures_mono()
    print("Rendered 2 Protocol ID diagrams to", OUT)
