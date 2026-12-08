"""Render minimalist, editorial-grade diagrams for the HTTPS and TLS post.

Strict visual principle: diagrams use icons, arrows, sequence lines, trust blocks,
and short labels only. Packet/record structures use crisp monochrome layouts.
"""
from __future__ import annotations

import math
from pathlib import Path
from PIL import Image, ImageDraw, ImageFilter, ImageFont

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "assets/images/network/https-and-tls"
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


def icon_lock(
    draw: ImageDraw.ImageDraw, cx: float, cy: float, color=GREEN, size: float = 14
) -> None:
    bw, bh = size * 0.92, size * 0.68
    bx0, by0 = cx - bw / 2, cy - bh / 2 + 2.5
    draw.rounded_rectangle(
        (sc(bx0), sc(by0), sc(bx0 + bw), sc(by0 + bh)),
        radius=sc(2.2),
        outline=color,
        width=max(1, sc(1.7)),
    )
    sr = bw * 0.30
    draw.arc(
        (sc(cx - sr), sc(by0 - sr * 1.4), sc(cx + sr), sc(by0 + sr * 0.6)),
        start=180,
        end=0,
        fill=color,
        width=max(1, sc(1.7)),
    )


def icon_shield(
    draw: ImageDraw.ImageDraw, cx: float, cy: float, color=AMBER_DARK, size: float = 16
) -> None:
    w, h = size * 0.85, size * 1.0
    pts = [
        (sc(cx), sc(cy - h * 0.5)),
        (sc(cx + w * 0.5), sc(cy - h * 0.25)),
        (sc(cx + w * 0.42), sc(cy + h * 0.22)),
        (sc(cx), sc(cy + h * 0.52)),
        (sc(cx - w * 0.42), sc(cy + h * 0.22)),
        (sc(cx - w * 0.5), sc(cy - h * 0.25)),
    ]
    draw.polygon(pts, outline=color, width=max(1, sc(1.7)))


def draw_endpoint_node(
    draw: ImageDraw.ImageDraw, cx: float, cy: float, title: str, is_server: bool = False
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
    sub: str | None = None,
    color=BLUE,
    bg=BLUE_BG,
    bd=BLUE_BD,
) -> None:
    draw_arrow(draw, (x1, y1), (x2, y2), color=color, width=2.0)
    mx = (x1 + x2) / 2
    my = (y1 + y2) / 2
    if sub:
        draw_pill(draw, mx, my - 42, label, mono(9.8, "Bold"), fill=bg, outline=bd, text_color=color, px=8, py=2.8, r=5)
        draw_pill(draw, mx, my - 21, sub, mono(9.0, "SemiBold"), fill=WHITE, outline=bd, text_color=INK_SUB, px=7, py=2.2, r=5)
    else:
        draw_pill(draw, mx, my - 23, label, mono(9.8, "SemiBold"), fill=bg, outline=bd, text_color=color, px=8, py=3, r=5)


# ============================================================
# 1. TLS 1.2 (2 RTT) vs TLS 1.3 (1 RTT) Handshake
# ============================================================
def render_tls_handshakes() -> None:
    W, H = 1280, 520
    img = new_canvas(W, H)

    shadow_box(img, 28, 22, 596, 476, r=14)
    shadow_box(img, 656, 22, 596, 476, r=14)

    d = ImageDraw.Draw(img)

    # --- Left Card: TLS 1.2 (2 RTT) ---
    draw_pill(d, 326, 52, "TLS 1.2 Handshake  (2 RTT)", mono(12.5, "Bold"), fill=AMBER_BG, outline=AMBER_BD, text_color=AMBER_DARK, px=14, py=4.5, r=8)

    lx1, lx2 = 196, 536
    draw_endpoint_node(d, lx1, 102, "Client", is_server=False)
    draw_endpoint_node(d, lx2, 102, "Server", is_server=True)
    dashed_line(d, lx1, 124, lx1, 474, color=SLATE_BD, width=1.6)
    dashed_line(d, lx2, 124, lx2, 474, color=SLATE_BD, width=1.6)

    # 1st RTT
    draw_seq(d, lx1 + 4, 160, lx2 - 4, 184, "ClientHello  (SNI, Ciphers)", color=BLUE, bg=BLUE_BG, bd=BLUE_BD)
    draw_seq(
        d, lx2 - 4, 232, lx1 + 4, 256,
        "ServerHello + Certificate",
        "ServerKeyExchange + ServerHelloDone",
        color=AMBER, bg=AMBER_BG, bd=AMBER_BD,
    )
    draw_rtt_bracket(d, 150, 160, 256, "1 RTT", color=BLUE_DARK, bg=BLUE_BG, bd=BLUE_BD)

    # 2nd RTT
    draw_seq(
        d, lx1 + 4, 314, lx2 - 4, 338,
        "ClientKeyExchange",
        "ChangeCipherSpec + Finished",
        color=BLUE, bg=BLUE_BG, bd=BLUE_BD,
    )
    draw_seq(d, lx2 - 4, 370, lx1 + 4, 394, "ChangeCipherSpec + Finished", color=AMBER, bg=AMBER_BG, bd=AMBER_BD)
    draw_rtt_bracket(d, 150, 314, 394, "2 RTT", color=AMBER_DARK, bg=AMBER_BG, bd=AMBER_BD)

    # App data at 2 RTT
    draw_seq(d, lx1 + 4, 438, lx2 - 4, 462, "Encrypted HTTP Data", color=GREEN, bg=GREEN_BG, bd=GREEN_BD)
    draw_pill(d, 114, 442, "Data @ 2 RTT", mono(9.5, "Bold"), fill=GREEN_BG, outline=GREEN_BD, text_color=GREEN, px=8, py=3.5, r=6)

    # --- Right Card: TLS 1.3 (1 RTT) ---
    draw_pill(d, 954, 52, "TLS 1.3 Handshake  (1 RTT)", mono(12.5, "Bold"), fill=TEAL_BG, outline=TEAL_BD, text_color=TEAL_DARK, px=14, py=4.5, r=8)

    rx1, rx2 = 824, 1164
    draw_endpoint_node(d, rx1, 102, "Client", is_server=False)
    draw_endpoint_node(d, rx2, 102, "Server", is_server=True)
    dashed_line(d, rx1, 124, rx1, 474, color=SLATE_BD, width=1.6)
    dashed_line(d, rx2, 124, rx2, 474, color=SLATE_BD, width=1.6)

    # 1st RTT: Key Share sent immediately!
    draw_seq(
        d, rx1 + 4, 174, rx2 - 4, 198,
        "ClientHello  (SNI, ALPN)",
        "+ ECDHE Key Share",
        color=TEAL, bg=TEAL_BG, bd=TEAL_BD,
    )
    draw_seq(
        d, rx2 - 4, 256, rx1 + 4, 280,
        "ServerHello  (+ Key Share)",
        "{Encrypted: Cert, CertVerify, Finished}",
        color=TEAL, bg=TEAL_BG, bd=TEAL_BD,
    )
    draw_rtt_bracket(d, 778, 174, 280, "1 RTT", color=TEAL_DARK, bg=TEAL_BG, bd=TEAL_BD)

    # App data starts immediately after 1 RTT
    draw_seq(
        d, rx1 + 4, 336, rx2 - 4, 362,
        "{Finished} + Encrypted HTTP Data",
        color=GREEN, bg=GREEN_BG, bd=GREEN_BD,
    )
    draw_pill(d, 742, 340, "Data @ 1 RTT", mono(9.5, "Bold"), fill=GREEN_BG, outline=GREEN_BD, text_color=GREEN, px=8, py=3.5, r=6)

    # Bidirectional encrypted session band
    d.rounded_rectangle(
        (sc(rx1 - 12), sc(412), sc(rx2 + 12), sc(456)),
        radius=sc(9),
        fill=GREEN_BG,
        outline=GREEN_BD,
        width=max(1, sc(1.3)),
    )
    icon_lock(d, (rx1 + rx2) / 2 - 96, 434, color=GREEN, size=13)
    draw_centered_text(d, (rx1 + rx2) / 2 + 10, 434, "AEAD Encrypted Session", mono(11, "Bold"), fill=GREEN)

    save_retina(img, OUT / "tls-12-vs-13-handshake.png", W, H)


# ============================================================
# 2. X.509 Certificate Chain of Trust
# ============================================================
def render_cert_chain() -> None:
    W, H = 1280, 380
    img = new_canvas(W, H)

    # 3 Trust Cards: w=330, gap=95 -> x=50, 475, 900 (ends at 1230)
    shadow_box(img, 50, 36, 330, 198, r=14, outline=AMBER_BD, width=1.6)
    shadow_box(img, 475, 36, 330, 198, r=14, outline=BLUE_BD, width=1.6)
    shadow_box(img, 900, 36, 330, 198, r=14, outline=TEAL_BD, width=1.6)

    # Bottom Client verification bar
    shadow_box(img, 240, 294, 800, 56, r=12, fill=WHITE, outline=GREEN_BD, width=1.5, shadow_alpha=12)

    d = ImageDraw.Draw(img)

    # --- Card 1: Root CA ---
    icon_shield(d, 90, 74, color=AMBER_DARK, size=17)
    d.text((sc(114), sc(74)), "Root CA", font=mono(14.5, "Bold"), fill=AMBER_DARK, anchor="lm")
    draw_pill(d, 318, 74, "Anchor", mono(9.5, "Bold"), fill=AMBER_BG, outline=AMBER_BD, text_color=AMBER_DARK, px=8, py=3)
    draw_pill(d, 215, 134, "OS / Browser Trust Store", mono(10.5, "SemiBold"), fill=SLATE_BG, outline=SLATE_BD, text_color=INK, px=12, py=5)
    draw_pill(d, 215, 186, "Self-Signed Root Key", mono(10, "SemiBold"), fill=AMBER_BG, outline=AMBER_BD, text_color=AMBER_DARK, px=12, py=4.5)

    # Arrow Root -> Intermediate
    draw_arrow(d, (386, 135), (469, 135), color=AMBER, width=2.2)
    draw_pill(d, 427, 110, "Signs", mono(10, "Bold"), fill=WHITE, outline=AMBER_BD, text_color=AMBER_DARK, px=8, py=3)

    # --- Card 2: Intermediate CA ---
    icon_shield(d, 515, 74, color=BLUE_DARK, size=17)
    d.text((sc(539), sc(74)), "Intermediate CA", font=mono(13.5, "Bold"), fill=BLUE_DARK, anchor="lm")
    draw_pill(d, 640, 134, "Issued by Root CA", mono(10.5, "SemiBold"), fill=SLATE_BG, outline=SLATE_BD, text_color=INK, px=12, py=5)
    draw_pill(d, 640, 186, "Sent in TLS Handshake", mono(10, "SemiBold"), fill=BLUE_BG, outline=BLUE_BD, text_color=BLUE_DARK, px=12, py=4.5)

    # Arrow Intermediate -> Leaf
    draw_arrow(d, (811, 135), (894, 135), color=BLUE, width=2.2)
    draw_pill(d, 852, 110, "Signs", mono(10, "Bold"), fill=WHITE, outline=BLUE_BD, text_color=BLUE_DARK, px=8, py=3)

    # --- Card 3: Leaf Certificate ---
    icon_lock(d, 940, 74, color=TEAL_DARK, size=16)
    d.text((sc(964), sc(74)), "Leaf Certificate", font=mono(13.5, "Bold"), fill=TEAL_DARK, anchor="lm")
    draw_pill(d, 1065, 134, "SAN: example.com", mono(10.5, "Bold"), fill=TEAL_BG, outline=TEAL_BD, text_color=TEAL_DARK, px=12, py=5)
    draw_pill(d, 1065, 186, "Server Public Key + Expiry", mono(10, "SemiBold"), fill=SLATE_BG, outline=SLATE_BD, text_color=INK_SUB, px=12, py=4.5)

    # --- Verification flow lines (Leaf -> Client -> Root) ---
    # Down from Leaf to right side of Client bar
    d.line((sc(1065), sc(236), sc(1065), sc(322)), fill=GREEN, width=max(1, sc(2.0)))
    draw_arrow(d, (1065, 322), (1044, 322), color=GREEN, width=2.0)

    # Left from Client bar up to Root CA
    d.line((sc(240), sc(322), sc(215), sc(322)), fill=GREEN, width=max(1, sc(2.0)))
    draw_arrow(d, (215, 322), (215, 238), color=GREEN, width=2.0)

    # Inside Client verification bar
    icon_laptop(d, 286, 322, color=GREEN, size=15)
    d.text((sc(312), sc(322)), "Client Verify", font=mono(12, "Bold"), fill=GREEN, anchor="lm")
    draw_pill(d, 540, 322, "1. SAN & Expiry", mono(10, "SemiBold"), fill=GREEN_BG, outline=GREEN_BD, text_color=GREEN, px=10, py=4)
    draw_pill(d, 726, 322, "2. Signature Chain", mono(10, "SemiBold"), fill=GREEN_BG, outline=GREEN_BD, text_color=GREEN, px=10, py=4)
    draw_pill(d, 922, 322, "3. CertVerify Sig", mono(10, "SemiBold"), fill=GREEN_BG, outline=GREEN_BD, text_color=GREEN, px=10, py=4)

    save_retina(img, OUT / "tls-cert-chain.png", W, H)


# ============================================================
# 3. TLS 1.3 Record Format (Strict Monochrome, RFC 8446)
# ============================================================
def render_tls_record_mono() -> None:
    W, H = 980, 290
    img = Image.new("RGBA", (W * S, H * S), WHITE)
    d = ImageDraw.Draw(img)

    BLACK = (15, 23, 42, 255)
    GRAY_TEXT = (71, 85, 105, 255)
    GRAY_FILL = (244, 246, 248, 255)
    GRAY_DARK_FILL = (232, 236, 240, 255)
    GRAY_LINE = (148, 163, 184, 255)

    # Horizontal proportional layout:
    # 5-byte Record Header (plaintext) + Variable AEAD Encrypted Payload + 16B Auth Tag
    # Let's draw a clean 2-row textbook diagram:
    # Top strip: Plaintext TCP/IP + [TLS Record Header 5B] + [Encrypted Payload + Tag]
    # Bottom detailed box: 5-byte header fields (1B | 2B | 2B) + Encrypted Fragment + 16B AEAD Tag
    x0 = 44
    total_w = 892

    # Top labels for Plaintext vs Encrypted regions
    # Header = 340px (68 + 136 + 136 = 340), Encrypted Payload = 412px, AEAD Tag = 140px -> total 892px!
    w_type = 104
    w_ver = 128
    w_len = 128
    w_hdr = w_type + w_ver + w_len  # 360
    w_pay = 392
    w_tag = 140
    # 360 + 392 + 140 = 892

    # Top bracket: 5-byte Header (Plaintext)
    y_br = 46
    d.line((sc(x0 + 2), sc(y_br + 6), sc(x0 + 2), sc(y_br)), fill=BLACK, width=max(1, sc(1.5)))
    d.line((sc(x0 + 2), sc(y_br), sc(x0 + w_hdr - 2), sc(y_br)), fill=BLACK, width=max(1, sc(1.5)))
    d.line((sc(x0 + w_hdr - 2), sc(y_br + 6), sc(x0 + w_hdr - 2), sc(y_br)), fill=BLACK, width=max(1, sc(1.5)))
    draw_centered_text(d, x0 + w_hdr / 2, y_br - 14, "TLS Record Header  (5 bytes, Plaintext)", mono(10.5, "Bold"), fill=BLACK)

    # Top bracket: AEAD Ciphertext
    xe = x0 + w_hdr
    we = w_pay + w_tag
    d.line((sc(xe + 2), sc(y_br + 6), sc(xe + 2), sc(y_br)), fill=GRAY_TEXT, width=max(1, sc(1.5)))
    d.line((sc(xe + 2), sc(y_br), sc(xe + we - 2), sc(y_br)), fill=GRAY_TEXT, width=max(1, sc(1.5)))
    d.line((sc(xe + we - 2), sc(y_br + 6), sc(xe + we - 2), sc(y_br)), fill=GRAY_TEXT, width=max(1, sc(1.5)))
    draw_centered_text(d, xe + we / 2, y_br - 14, "AEAD Encrypted Record  (AES-GCM / ChaCha20-Poly1305)", mono(10.5, "Bold"), fill=GRAY_TEXT)

    def mbox(x: float, y: float, w: float, h: float, title: str, sub: str, fill=WHITE, dashed: bool = False) -> None:
        if dashed:
            d.rectangle((sc(x), sc(y), sc(x + w), sc(y + h)), fill=fill)
            dashed_line(d, x, y, x + w, y, color=BLACK, width=1.6, dash=6, gap=4)
            dashed_line(d, x, y + h, x + w, y + h, color=BLACK, width=1.6, dash=6, gap=4)
            dashed_line(d, x, y, x, y + h, color=BLACK, width=1.6, dash=6, gap=4)
            dashed_line(d, x + w, y, x + w, y + h, color=BLACK, width=1.6, dash=6, gap=4)
        else:
            d.rectangle((sc(x), sc(y), sc(x + w), sc(y + h)), fill=fill, outline=BLACK, width=max(1, sc(1.6)))
        draw_centered_text(d, x + w / 2, y + h / 2 - 10, title, mono(11.5, "Bold"), fill=BLACK)
        draw_centered_text(d, x + w / 2, y + h / 2 + 10, sub, mono(9.5, "Regular"), fill=GRAY_TEXT)

    y_row = 62
    rh = 76
    mbox(x0, y_row, w_type, rh, "Type", "1B (0x17)", fill=GRAY_FILL)
    mbox(x0 + w_type, y_row, w_ver, rh, "Version", "2B (0x0303)", fill=GRAY_FILL)
    mbox(x0 + w_type + w_ver, y_row, w_len, rh, "Length", "2B (<= 16KB)", fill=GRAY_FILL)
    mbox(xe, y_row, w_pay, rh, "Encrypted Payload", "HTTP Data + Inner Type + Padding", fill=WHITE, dashed=True)
    mbox(xe + w_pay, y_row, w_tag, rh, "Auth Tag", "16B (MAC)", fill=GRAY_DARK_FILL)

    # Bottom zoom of Inner Plaintext (inside Encrypted Payload)
    y_in = 186
    rh_in = 62
    # Subtle trapezoid lines from Encrypted Payload down to inner plaintext box
    in_x = xe + 20
    in_w = w_pay - 40  # 352
    dashed_line(d, xe + 4, y_row + rh + 2, in_x, y_in, color=GRAY_LINE, width=1.2)
    dashed_line(d, xe + w_pay - 4, y_row + rh + 2, in_x + in_w, y_in, color=GRAY_LINE, width=1.2)

    w_http = 200
    w_itype = 82
    w_pad = in_w - w_http - w_itype  # 70
    mbox(in_x, y_in, w_http, rh_in, "Plaintext Content", "HTTP / Handshake", fill=WHITE)
    mbox(in_x + w_http, y_in, w_itype, rh_in, "Type", "1B", fill=GRAY_FILL)
    mbox(in_x + w_http + w_itype, y_in, w_pad, rh_in, "Pad", "0..n B", fill=GRAY_FILL)

    draw_centered_text(d, in_x + in_w / 2, y_in + rh_in + 18, "TLSInnerPlaintext (Encrypted inside Payload)", mono(9.5, "SemiBold"), fill=GRAY_TEXT)

    save_retina(img, OUT / "tls-record-format.png", W, H)


if __name__ == "__main__":
    render_tls_handshakes()
    render_cert_chain()
    render_tls_record_mono()
    print("Rendered 3 TLS diagrams to", OUT)
