"""Render minimalist, editorial-grade diagrams for the Proxy TLS Inspection post.

Strict visual principle: diagrams use icons, arrows, sequence lines, and short labels only.
Explanatory prose stays in the article body.
"""
from __future__ import annotations

import math
from pathlib import Path
from PIL import Image, ImageDraw, ImageFilter, ImageFont

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "assets/images/network/tls-inspection"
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

RED = (220, 38, 38, 255)
RED_DARK = (185, 28, 28, 255)
RED_BG = (254, 242, 242, 255)
RED_BD = (252, 165, 165, 255)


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


# ============================================================
# 1. SNI Passthrough vs TLS Inspection (Split-TLS)
# ============================================================
def render_passthrough_vs_split() -> None:
    W, H = 1280, 470
    img = new_canvas(W, H)

    # Top Band: SNI Passthrough (y=24..216, h=192)
    shadow_box(img, 28, 24, 1224, 192, r=14)
    # Bottom Band: TLS Inspection / Split-TLS (y=240..446, h=206)
    shadow_box(img, 28, 240, 1224, 206, r=14)

    d = ImageDraw.Draw(img)

    # --- Top Band: SNI Passthrough ---
    d.rounded_rectangle((sc(42), sc(42), sc(48), sc(198)), radius=sc(3), fill=TEAL)
    draw_centered_text(d, 134, 108, "SNI Passthrough", mono(12.5, "Bold"), fill=TEAL_DARK)
    draw_centered_text(d, 134, 132, "No Decryption", mono(10, "SemiBold"), fill=INK_MUTED)

    # Nodes: Client (x=236..364), Proxy (x=590..816), Origin (x=1046..1216)
    cy1 = 120
    # Continuous End-to-End TLS Tunnel band running behind Proxy!
    d.rounded_rectangle((sc(356), sc(cy1 - 24), sc(1054), sc(cy1 + 24)), radius=sc(10), fill=GREEN_BG, outline=GREEN_BD, width=max(1, sc(1.5)))
    draw_centered_text(d, 474, cy1, "1 End-to-End TLS", mono(10, "Bold"), fill=GREEN)
    draw_centered_text(d, 932, cy1, "Encrypted Bytes", mono(10, "Bold"), fill=GREEN)

    # Client box
    d.rounded_rectangle((sc(236), sc(cy1 - 38), sc(368), sc(cy1 + 38)), radius=sc(10), fill=SLATE_BG, outline=SLATE_BD, width=max(1, sc(1.4)))
    icon_laptop(d, 302, cy1 - 12, color=INK, size=14)
    draw_centered_text(d, 302, cy1 + 16, "Client", mono(11.5, "Bold"), fill=INK)

    # Proxy overlay box (reads only SNI)
    d.rounded_rectangle((sc(594), sc(cy1 - 54), sc(814), sc(cy1 + 54)), radius=sc(11), fill=WHITE, outline=TEAL, width=max(1, sc(1.7)))
    icon_shield(d, 650, cy1 - 28, color=TEAL_DARK, size=14)
    d.text((sc(668), sc(cy1 - 28)), "Proxy", font=mono(12.5, "Bold"), fill=TEAL_DARK, anchor="lm")
    draw_pill(d, 704, cy1 + 4, "Peek SNI Only", mono(9.8, "Bold"), fill=TEAL_BG, outline=TEAL_BD, text_color=TEAL_DARK, px=10, py=3.5)
    draw_centered_text(d, 704, cy1 + 36, "Body Hidden", mono(9.2, "SemiBold"), fill=INK_MUTED)

    # Origin box
    d.rounded_rectangle((sc(1044), sc(cy1 - 38), sc(1216), sc(cy1 + 38)), radius=sc(10), fill=SLATE_BG, outline=SLATE_BD, width=max(1, sc(1.4)))
    icon_server(d, 1130, cy1 - 12, color=INK, size=14)
    draw_centered_text(d, 1130, cy1 + 16, "Origin Server", mono(11, "Bold"), fill=INK)

    # --- Bottom Band: Split-TLS Inspection ---
    d.rounded_rectangle((sc(42), sc(258), sc(48), sc(428)), radius=sc(3), fill=AMBER)
    draw_centered_text(d, 134, 332, "TLS Inspection", mono(12.5, "Bold"), fill=AMBER_DARK)
    draw_centered_text(d, 134, 356, "Split-TLS Proxy", mono(10, "SemiBold"), fill=INK_MUTED)

    cy2 = 342

    # TLS Session 1 (Client <-> Proxy)
    draw_arrow(d, (370, cy2 - 8), (566, cy2 - 8), color=AMBER, width=2.2)
    draw_arrow(d, (566, cy2 + 8), (370, cy2 + 8), color=AMBER, width=2.2)
    draw_pill(d, 468, cy2 - 32, "TLS Session 1", mono(9.8, "Bold"), fill=AMBER_BG, outline=AMBER_BD, text_color=AMBER_DARK, px=9, py=3)
    draw_centered_text(d, 468, cy2 + 32, "Corp CA Cert", mono(9.2, "SemiBold"), fill=AMBER_DARK)

    # TLS Session 2 (Proxy <-> Origin)
    draw_arrow(d, (844, cy2 - 8), (1040, cy2 - 8), color=BLUE, width=2.2)
    draw_arrow(d, (1040, cy2 + 8), (844, cy2 + 8), color=BLUE, width=2.2)
    draw_pill(d, 942, cy2 - 32, "TLS Session 2", mono(9.8, "Bold"), fill=BLUE_BG, outline=BLUE_BD, text_color=BLUE_DARK, px=9, py=3)
    draw_centered_text(d, 942, cy2 + 32, "Real Public Cert", mono(9.2, "SemiBold"), fill=BLUE_DARK)

    # Client box + Corp Root CA badge
    d.rounded_rectangle((sc(236), sc(cy2 - 48), sc(368), sc(cy2 + 48)), radius=sc(10), fill=SLATE_BG, outline=AMBER_BD, width=max(1, sc(1.5)))
    icon_laptop(d, 302, cy2 - 22, color=INK, size=14)
    draw_centered_text(d, 302, cy2 + 4, "Client", mono(11.5, "Bold"), fill=INK)
    draw_pill(d, 302, cy2 + 30, "Corp Root CA", mono(8.8, "Bold"), fill=AMBER_BG, outline=AMBER_BD, text_color=AMBER_DARK, px=7, py=2.5)

    # Proxy Decryption/Inspection box (center)
    d.rounded_rectangle((sc(570), sc(cy2 - 66), sc(840), sc(cy2 + 66)), radius=sc(12), fill=WHITE, outline=AMBER, width=max(1, sc(1.8)))
    icon_shield(d, 636, cy2 - 42, color=AMBER_DARK, size=14)
    d.text((sc(654), sc(cy2 - 42)), "MITM Proxy", font=mono(12.5, "Bold"), fill=AMBER_DARK, anchor="lm")
    # Plaintext HTTP box inside Proxy!
    d.rounded_rectangle((sc(590), sc(cy2 - 18), sc(820), sc(cy2 + 24)), radius=sc(8), fill=RED_BG, outline=RED_BD, width=max(1, sc(1.3)))
    draw_centered_text(d, 705, cy2 + 3, "Plaintext HTTP Inspect", mono(10, "Bold"), fill=RED_DARK)
    draw_centered_text(d, 705, cy2 + 46, "DLP / URL / Audit Log", mono(9.2, "SemiBold"), fill=INK_SUB)

    # Origin box
    d.rounded_rectangle((sc(1044), sc(cy2 - 48), sc(1216), sc(cy2 + 48)), radius=sc(10), fill=SLATE_BG, outline=BLUE_BD, width=max(1, sc(1.5)))
    icon_server(d, 1130, cy2 - 16, color=INK, size=14)
    draw_centered_text(d, 1130, cy2 + 12, "Origin Server", mono(11, "Bold"), fill=INK)
    draw_centered_text(d, 1130, cy2 + 34, "Public CA", mono(9, "SemiBold"), fill=BLUE_DARK)

    save_retina(img, OUT / "sni-passthrough-vs-split-tls.png", W, H)


# ============================================================
# 2. Split-TLS Dynamic Certificate Issuance Sequence
# ============================================================
def render_split_tls_sequence() -> None:
    W, H = 1280, 500
    img = new_canvas(W, H)

    shadow_box(img, 36, 22, 1208, 456, r=14)
    d = ImageDraw.Draw(img)

    # 3 Lifelines: Client (x=210), Inspection Proxy (x=640), Origin Server (x=1070)
    x1, x2, x3 = 210, 640, 1070

    def endpoint(cx: float, title: str, sub: str, bg, bd, fg, kind: str) -> None:
        w, h = 196, 52
        d.rounded_rectangle((sc(cx - w / 2), sc(46), sc(cx + w / 2), sc(46 + h)), radius=sc(10), fill=bg, outline=bd, width=max(1, sc(1.4)))
        if kind == "laptop":
            icon_laptop(d, cx - 64, 72, color=fg, size=14)
        elif kind == "shield":
            icon_shield(d, cx - 64, 72, color=fg, size=15)
        else:
            icon_server(d, cx - 64, 72, color=fg, size=14)
        d.text((sc(cx - 42), sc(64)), title, font=mono(11.5, "Bold"), fill=fg, anchor="lm")
        d.text((sc(cx - 42), sc(83)), sub, font=mono(9, "SemiBold"), fill=INK_MUTED, anchor="lm")

    endpoint(x1, "Client", "Corp Root CA", SLATE_BG, SLATE_BD, INK, "laptop")
    endpoint(x2, "Proxy", "Corp Root Key", AMBER_BG, AMBER_BD, AMBER_DARK, "shield")
    endpoint(x3, "Origin", "api.example.com", BLUE_BG, BLUE_BD, BLUE_DARK, "server")

    for lx in (x1, x2, x3):
        dashed_line(d, lx, 102, lx, 456, color=SLATE_BD, width=1.6)

    def seq(sx: float, sy: float, ex: float, ey: float, label: str, color, bg, bd) -> None:
        draw_arrow(d, (sx, sy), (ex, ey), color=color, width=2.1)
        draw_pill(d, (sx + ex) / 2, (sy + ey) / 2 - 19, label, mono(9.8, "SemiBold"), fill=bg, outline=bd, text_color=color, px=9, py=3, r=5)

    # 1. Client -> Proxy: ClientHello (SNI)
    seq(x1 + 4, 144, x2 - 4, 160, "1. ClientHello (SNI: api.example.com)", BLUE, BLUE_BG, BLUE_BD)

    # 2. Proxy -> Origin: ClientHello (SNI)
    seq(x2 + 4, 174, x3 - 4, 190, "2. ClientHello (SNI: api.example.com)", BLUE, BLUE_BG, BLUE_BD)

    # 3. Origin -> Proxy: Real Cert + ServerHello
    seq(x3 - 4, 224, x2 + 4, 240, "3. Real Public Cert + ServerHello", TEAL, TEAL_BG, TEAL_BD)

    # 4. Proxy internal step: Verify Real Cert & Mint Dynamic Cert
    d.rounded_rectangle((sc(x2 - 146), sc(258), sc(x2 + 146), sc(304)), radius=sc(8), fill=AMBER_BG, outline=AMBER_BD, width=max(1, sc(1.4)))
    draw_centered_text(d, x2, 272, "4. Verify Real Cert & Sign Dynamic Cert", mono(9.8, "Bold"), fill=AMBER_DARK)
    draw_centered_text(d, x2, 291, "SAN: api.example.com  (Issuer: Corp CA)", mono(9, "SemiBold"), fill=INK_SUB)

    # 5. Proxy -> Client: Dynamic Cert + ServerHello
    seq(x2 - 4, 336, x1 + 4, 352, "5. Dynamic Cert + ServerHello", AMBER, AMBER_BG, AMBER_BD)

    # 6. Data Flow: Encrypted S1 -> Plaintext Inspect -> Encrypted S2
    y_data = 408
    draw_arrow(d, (x1 + 4, y_data), (x2 - 102, y_data), color=GREEN, width=2.2)
    draw_pill(d, (x1 + x2 - 100) / 2, y_data - 22, "TLS Session 1 (HTTP Req)", mono(9.5, "Bold"), fill=GREEN_BG, outline=GREEN_BD, text_color=GREEN, px=8, py=3)

    d.rounded_rectangle((sc(x2 - 96), sc(y_data - 22), sc(x2 + 96), sc(y_data + 22)), radius=sc(8), fill=RED_BG, outline=RED_BD, width=max(1, sc(1.4)))
    draw_centered_text(d, x2, y_data, "Inspect Plaintext", mono(10, "Bold"), fill=RED_DARK)

    draw_arrow(d, (x2 + 102, y_data), (x3 - 4, y_data), color=GREEN, width=2.2)
    draw_pill(d, (x2 + 100 + x3) / 2, y_data - 22, "TLS Session 2 (Re-Encrypt)", mono(9.5, "Bold"), fill=GREEN_BG, outline=GREEN_BD, text_color=GREEN, px=8, py=3)

    save_retina(img, OUT / "tls-inspection-handshake.png", W, H)


if __name__ == "__main__":
    render_passthrough_vs_split()
    render_split_tls_sequence()
    print("Rendered 2 TLS Inspection diagrams to", OUT)
