"""Render clean, editorial-grade diagrams for the 'What is a VPN' blog post.

Uses 3x supersampling with Pillow, Noto Sans KR, Cascadia Mono, soft ambient shadows,
and geometric vector icons to produce crisp 2x Retina PNGs without slide-style headers.
"""
from __future__ import annotations

import math
from pathlib import Path
from PIL import Image, ImageDraw, ImageFilter, ImageFont

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "assets/images/network/what-is-vpn"
OUT.mkdir(parents=True, exist_ok=True)

S = 3  # 3x internal supersampling -> downsample to 2x Retina for crisp anti-aliasing

FONT_KR = "C:/Windows/Fonts/NotoSansKR-VF.ttf"
FONT_MONO = "C:/Windows/Fonts/CascadiaMono.ttf"

# Editorial palette (Slate + Indigo-Blue + Emerald + Coral-Red)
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

INDIGO = (79, 70, 229, 255)
INDIGO_BG = (238, 242, 255, 255)
INDIGO_BD = (199, 210, 254, 255)

RED = (220, 38, 38, 255)
RED_BG = (254, 242, 242, 255)
RED_BD = (252, 165, 165, 255)

AMBER = (217, 119, 6, 255)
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
    step = 24
    r = max(1, int(round(1.0 * S)))
    for x in range(18, w - 12, step):
        for y in range(18, h - 12, step):
            cx, cy = sc(x), sc(y)
            draw.ellipse((cx - r, cy - r, cx + r, cy + r), fill=DOT)
    return img


def save_retina(img: Image.Image, path: Path, logical_w: int, logical_h: int) -> None:
    out = img.resize((logical_w * 2, logical_h * 2), Image.Resampling.LANCZOS).convert("RGB")
    out.save(path, format="PNG", optimize=True)


def shadow_box(img: Image.Image, x: float, y: float, w: float, h: float,
               r: float = 12, fill=WHITE, outline=CARD_BD, width: float = 1.3,
               shadow: bool = True, shadow_alpha: int = 18) -> None:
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
                color=SLATE_BD, width: float = 1.4, dash: float = 7, gap: float = 5) -> None:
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
              text_color=INK, px: float = 9, py: float = 4.5, r: float = 6) -> tuple[float, float]:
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


def draw_step_badge(draw: ImageDraw.ImageDraw, cx: float, cy: float, num: str,
                    fill=BLUE, text_color=WHITE, r: float = 10.5) -> None:
    draw.ellipse((sc(cx - r), sc(cy - r), sc(cx + r), sc(cy + r)), fill=fill)
    draw.text((sc(cx), sc(cy)), num, font=mono(11, "Bold"), fill=text_color, anchor="mm")


def arrowhead(draw: ImageDraw.ImageDraw, tip: tuple[float, float], angle: float,
              color=BLUE, length: float = 9.5, half_w: float = 4.8) -> None:
    tx, ty = tip
    bx = tx - length * math.cos(angle)
    by = ty - length * math.sin(angle)
    px = -half_w * math.sin(angle)
    py = half_w * math.cos(angle)
    pts = [
        (sc(tx), sc(ty)),
        (sc(bx + px), sc(by + py)),
        (sc(bx - px), sc(by - py)),
    ]
    draw.polygon(pts, fill=color)


def draw_arrow(draw: ImageDraw.ImageDraw, p1: tuple[float, float], p2: tuple[float, float],
               color=BLUE, width: float = 2.0, dashed: bool = False) -> None:
    x1, y1 = p1
    x2, y2 = p2
    ang = math.atan2(y2 - y1, x2 - x1)
    ex = x2 - 7.5 * math.cos(ang)
    ey = y2 - 7.5 * math.sin(ang)
    if dashed:
        dashed_line(draw, x1, y1, ex, ey, color=color, width=width, dash=6, gap=4.5)
    else:
        draw.line((sc(x1), sc(y1), sc(ex), sc(ey)), fill=color, width=max(1, sc(width)))
    arrowhead(draw, (x2, y2), ang, color=color)


def draw_bezier_arrow(draw: ImageDraw.ImageDraw, p0: tuple[float, float], p1: tuple[float, float],
                      p2: tuple[float, float], p3: tuple[float, float],
                      color=BLUE, width: float = 2.2, dashed: bool = False) -> None:
    steps = 70
    pts = []
    for i in range(steps + 1):
        t = i / steps
        mt = 1 - t
        x = mt**3 * p0[0] + 3 * mt**2 * t * p1[0] + 3 * mt * t**2 * p2[0] + t**3 * p3[0]
        y = mt**3 * p0[1] + 3 * mt**2 * t * p1[1] + 3 * mt * t**2 * p2[1] + t**3 * p3[1]
        pts.append((x, y))

    # Trim last few points so stroke stops inside arrowhead base
    end_x, end_y = pts[-1]
    prev_x, prev_y = pts[-4]
    ang = math.atan2(end_y - prev_y, end_x - prev_x)

    if dashed:
        acc = 0.0
        drawing = True
        seg = 7.0
        gap = 5.0
        for i in range(len(pts) - 3):
            ax, ay = pts[i]
            bx, by = pts[i + 1]
            d = math.hypot(bx - ax, by - ay)
            if drawing:
                draw.line((sc(ax), sc(ay), sc(bx), sc(by)), fill=color, width=max(1, sc(width)))
            acc += d
            if drawing and acc >= seg:
                drawing = False
                acc = 0.0
            elif not drawing and acc >= gap:
                drawing = True
                acc = 0.0
    else:
        scaled = [(sc(x), sc(y)) for x, y in pts[:-2]]
        draw.line(scaled, fill=color, width=max(1, sc(width)), joint="curve")

    arrowhead(draw, (end_x, end_y), ang, color=color, length=10, half_w=5.0)


# ---- Crisp Geometric Vector Icons ----

def icon_laptop(draw: ImageDraw.ImageDraw, cx: float, cy: float, color=INK, size: float = 22) -> None:
    w, h = size * 1.15, size * 0.72
    x0, y0 = cx - w / 2, cy - h / 2 - 2
    draw.rounded_rectangle((sc(x0), sc(y0), sc(x0 + w), sc(y0 + h)),
                           radius=sc(2.5), outline=color, width=max(1, sc(1.9)))
    base_y = y0 + h + 3.2
    draw.line((sc(cx - w * 0.65), sc(base_y), sc(cx + w * 0.65), sc(base_y)),
              fill=color, width=max(1, sc(2.2)))


def icon_lock(draw: ImageDraw.ImageDraw, cx: float, cy: float, color=BLUE, size: float = 18) -> None:
    bw, bh = size * 0.86, size * 0.64
    x0, y0 = cx - bw / 2, cy - bh * 0.25
    # Shackle arc
    sr = bw * 0.30
    draw.arc((sc(cx - sr), sc(y0 - sr * 1.45), sc(cx + sr), sc(y0 + sr * 0.55)),
             start=180, end=360, fill=color, width=max(1, sc(2.0)))
    draw.line((sc(cx - sr), sc(y0 - sr * 0.45), sc(cx - sr), sc(y0 + 1)),
              fill=color, width=max(1, sc(2.0)))
    draw.line((sc(cx + sr), sc(y0 - sr * 0.45), sc(cx + sr), sc(y0 + 1)),
              fill=color, width=max(1, sc(2.0)))
    # Body
    draw.rounded_rectangle((sc(x0), sc(y0), sc(x0 + bw), sc(y0 + bh)),
                           radius=sc(2.8), fill=color)
    # Keyhole dot
    kr_r = 1.7
    draw.ellipse((sc(cx - kr_r), sc(y0 + bh * 0.48 - kr_r),
                  sc(cx + kr_r), sc(y0 + bh * 0.48 + kr_r)), fill=WHITE)


def icon_shield(draw: ImageDraw.ImageDraw, cx: float, cy: float, color=BLUE, size: float = 22) -> None:
    r = size * 0.52
    pts = [
        (sc(cx), sc(cy - r)),
        (sc(cx + r * 0.88), sc(cy - r * 0.62)),
        (sc(cx + r * 0.82), sc(cy + r * 0.12)),
        (sc(cx), sc(cy + r)),
        (sc(cx - r * 0.82), sc(cy + r * 0.12)),
        (sc(cx - r * 0.88), sc(cy - r * 0.62)),
    ]
    draw.polygon(pts, fill=BLUE_BG, outline=color)
    # Re-stroke cleanly for crisp thickness
    for i in range(len(pts)):
        draw.line((pts[i], pts[(i + 1) % len(pts)]), fill=color, width=max(1, sc(1.9)))
    # Checkmark inside shield
    draw.line(
        [(sc(cx - 4.2), sc(cy + 0.5)), (sc(cx - 1.0), sc(cy + 3.8)), (sc(cx + 5.0), sc(cy - 3.2))],
        fill=color, width=max(1, sc(2.0)), joint="curve"
    )


def icon_server(draw: ImageDraw.ImageDraw, cx: float, cy: float, color=TEAL, size: float = 22) -> None:
    w, h = size * 1.05, size * 0.40
    for dy in (-h * 0.68, h * 0.68):
        x0, y0 = cx - w / 2, cy + dy - h / 2
        draw.rounded_rectangle((sc(x0), sc(y0), sc(x0 + w), sc(y0 + h)),
                               radius=sc(2.5), fill=TEAL_BG, outline=color, width=max(1, sc(1.8)))
        draw.ellipse((sc(x0 + 4.2), sc(y0 + h / 2 - 1.6), sc(x0 + 7.4), sc(y0 + h / 2 + 1.6)), fill=color)
        draw.line((sc(x0 + 11), sc(y0 + h / 2), sc(x0 + w - 4.5), sc(y0 + h / 2)),
                  fill=color, width=max(1, sc(1.5)))


def icon_globe(draw: ImageDraw.ImageDraw, cx: float, cy: float, color=INK_SUB, size: float = 22) -> None:
    r = size * 0.50
    draw.ellipse((sc(cx - r), sc(cy - r), sc(cx + r), sc(cy + r)),
                 outline=color, width=max(1, sc(1.8)))
    draw.ellipse((sc(cx - r * 0.48), sc(cy - r), sc(cx + r * 0.48), sc(cy + r)),
                 outline=color, width=max(1, sc(1.4)))
    draw.line((sc(cx - r), sc(cy), sc(cx + r), sc(cy)), fill=color, width=max(1, sc(1.4)))


# ==============================================================================
# DIAGRAM 1: OS User/Kernel Space -> TUN -> Encapsulation -> Gateway SNAT -> Origin
# ==============================================================================
def render_packet_flow() -> None:
    W, H = 1280, 520
    img = new_canvas(W, H)
    d = ImageDraw.Draw(img)

    # --- Zone 1: Client Host (Left) ---
    shadow_box(img, 28, 28, 456, 464, r=16, fill=WHITE, outline=CARD_BD, width=1.4, shadow_alpha=15)
    d = ImageDraw.Draw(img)

    # Top bar inside client card
    icon_laptop(d, 58, 56, color=INK, size=18)
    d.text((sc(80), sc(56)), "Client Host", font=mono(13.2, "Bold"), fill=INK, anchor="lm")
    draw_pill(d, 412, 56, "10.10.0.2", mono(11.5, "SemiBold"), fill=SLATE_BG, outline=SLATE_BD, text_color=INK)

    # Kernel space shaded lower half
    d.rounded_rectangle((sc(40), sc(268), sc(472), sc(480)), radius=sc(12), fill=SLATE_BG, outline=None)

    # User Space / Kernel Space horizontal dashed boundary
    dashed_line(d, 42, 266, 470, 266, color=(148, 163, 184, 255), width=1.4, dash=6, gap=5)
    draw_pill(d, 86, 96, "User Space", mono(9.8, "SemiBold"), fill=WHITE, outline=CARD_BD, text_color=INK_MUTED, px=6, py=3)
    draw_pill(d, 88, 290, "Kernel Space", mono(9.5, "SemiBold"), fill=WHITE, outline=CARD_BD, text_color=INK_MUTED, px=5.5, py=3)

    # User Space Cards: App (left) & VPN Client (right)
    shadow_box(img, 54, 124, 178, 110, r=12, fill=WHITE, outline=CARD_BD, width=1.3, shadow_alpha=12)
    shadow_box(img, 272, 124, 180, 110, r=12, fill=BLUE_BG, outline=BLUE_BD, width=1.5, shadow_alpha=12)
    d = ImageDraw.Draw(img)

    # App card content
    draw_centered_text(d, 143, 152, "Application", mono(13.0, "Bold"), INK)
    draw_centered_text(d, 143, 178, "Socket TX", mono(10.0, "Regular"), INK_MUTED)
    draw_pill(d, 143, 208, "dst 198.51.100.20", mono(10.0, "SemiBold"), fill=TEAL_BG, outline=TEAL_BD, text_color=TEAL_DARK, px=7, py=3.5)

    # VPN Client card content
    icon_lock(d, 306, 151, color=BLUE, size=15)
    d.text((sc(322), sc(152)), "VPN Client", font=mono(12.5, "Bold"), fill=BLUE_DARK, anchor="lm")
    draw_centered_text(d, 362, 180, "Encrypt / Encap", mono(10.0, "Regular"), INK_SUB)
    draw_pill(d, 362, 208, "+ Outer IP / UDP", mono(10.0, "SemiBold"), fill=WHITE, outline=BLUE_BD, text_color=BLUE_DARK, px=7, py=3.5)

    # Kernel Space Cards: Routing Table (left) & Interfaces tun0 / eth0 (right)
    shadow_box(img, 54, 316, 178, 144, r=12, fill=WHITE, outline=CARD_BD, width=1.3, shadow_alpha=10)
    shadow_box(img, 272, 316, 176, 60, r=11, fill=TEAL_BG, outline=TEAL_BD, width=1.4, shadow_alpha=8)
    shadow_box(img, 272, 400, 176, 60, r=11, fill=WHITE, outline=INK, width=1.5, shadow_alpha=8)
    d = ImageDraw.Draw(img)

    # Routing Table content
    draw_centered_text(d, 143, 344, "Routing Table", mono(12.2, "Bold"), INK)
    draw_centered_text(d, 143, 368, "LPM", mono(9.5, "Regular"), INK_MUTED)
    draw_pill(d, 143, 398, "198.51.100.0/24", mono(10.0, "SemiBold"), fill=TEAL_BG, outline=TEAL_BD, text_color=TEAL_DARK, px=7, py=3)
    draw_centered_text(d, 143, 430, "dev tun0", mono(10.2, "Bold"), TEAL_DARK)

    # tun0 card
    draw_pill(d, 312, 346, "tun0", mono(11.5, "Bold"), fill=WHITE, outline=TEAL_BD, text_color=TEAL_DARK, px=8, py=3.5)
    d.text((sc(350), sc(346)), "L3 Virtual", font=mono(10.2, "Regular"), fill=INK_SUB, anchor="lm")

    # eth0 card
    draw_pill(d, 312, 430, "eth0", mono(11.5, "Bold"), fill=SLATE_BG, outline=SLATE_BD, text_color=INK, px=8, py=3.5)
    d.text((sc(350), sc(430)), "Physical NIC", font=mono(10.2, "Regular"), fill=INK_SUB, anchor="lm")

    # U-shaped path inside Client (Steps 1, 2, 3, 4)
    draw_arrow(d, (162, 234), (162, 316), color=TEAL, width=2.2)
    draw_step_badge(d, 162, 266, "1", fill=TEAL)

    draw_arrow(d, (232, 346), (272, 346), color=TEAL, width=2.2)
    draw_step_badge(d, 252, 346, "2", fill=TEAL)

    draw_arrow(d, (336, 316), (336, 234), color=TEAL, width=2.2)
    draw_step_badge(d, 336, 266, "3", fill=TEAL)

    draw_bezier_arrow(d, (414, 234), (474, 264), (474, 412), (448, 422), color=BLUE, width=2.3)
    draw_step_badge(d, 464, 332, "4", fill=BLUE)

    # --- Zone 2: Public Internet Tunnel (Center) ---
    d.rounded_rectangle((sc(516), sc(154), sc(792), sc(376)), radius=sc(16),
                        fill=BLUE_BG, outline=BLUE_BD, width=max(1, sc(1.3)))
    dashed_line(d, 526, 186, 782, 186, color=BLUE_BD, width=1.1, dash=4, gap=4)
    dashed_line(d, 526, 344, 782, 344, color=BLUE_BD, width=1.1, dash=4, gap=4)
    icon_globe(d, 608, 170, color=BLUE_DARK, size=14)
    d.text((sc(624), sc(170)), "Public Internet", font=mono(11.0, "Bold"), fill=BLUE_DARK, anchor="lm")

    shadow_box(img, 534, 204, 240, 122, r=12, fill=WHITE, outline=BLUE, width=1.6, shadow_alpha=16)
    d = ImageDraw.Draw(img)
    d.text((sc(548), sc(222)), "Outer UDP/IP", font=mono(10.0, "Bold"), fill=BLUE_DARK, anchor="lm")
    draw_pill(d, 704, 222, "dst 203.0.113.10", mono(9.3, "SemiBold"), fill=BLUE_BG, outline=BLUE_BD, text_color=BLUE_DARK, px=6, py=2.5)

    d.rounded_rectangle((sc(548), sc(244), sc(760), sc(312)), radius=sc(9),
                        fill=INDIGO_BG, outline=INDIGO_BD, width=max(1, sc(1.4)))
    icon_lock(d, 574, 278, color=INDIGO, size=15)
    d.text((sc(594), sc(268)), "Encrypted Inner IP", font=mono(10.5, "Bold"), fill=INDIGO, anchor="lm")
    d.text((sc(594), sc(290)), "10.10.0.2 → 198.51.100.20", font=kr(9.6, "Regular"), fill=INK_SUB, anchor="lm")

    draw_centered_text(d, 654, 360, "UDP Tunnel", mono(10.2, "Bold"), BLUE_DARK)

    # Connector: Client eth0 -> Tunnel -> Gateway
    draw_bezier_arrow(d, (448, 438), (508, 438), (492, 266), (534, 266), color=BLUE, width=2.4)
    draw_step_badge(d, 498, 364, "5", fill=BLUE)

    # --- Zone 3: VPN Gateway + Internal Server (Right) ---
    shadow_box(img, 826, 28, 426, 464, r=16, fill=WHITE, outline=CARD_BD, width=1.4, shadow_alpha=15)
    d = ImageDraw.Draw(img)

    icon_shield(d, 856, 56, color=BLUE, size=19)
    d.text((sc(876), sc(56)), "VPN Gateway & Internal", font=mono(13.2, "Bold"), fill=INK, anchor="lm")

    shadow_box(img, 852, 92, 374, 214, r=14, fill=BLUE_BG, outline=BLUE_BD, width=1.5, shadow_alpha=12)
    d = ImageDraw.Draw(img)
    d.text((sc(874), sc(118)), "VPN Gateway", font=mono(13.0, "Bold"), fill=BLUE_DARK, anchor="lm")
    draw_pill(d, 1148, 118, "203.0.113.10", mono(11.0, "SemiBold"), fill=WHITE, outline=BLUE_BD, text_color=BLUE_DARK)

    # Stage A: Decapsulate & Decrypt
    shadow_box(img, 872, 144, 334, 62, r=10, fill=WHITE, outline=CARD_BD, width=1.2, shadow=False)
    d = ImageDraw.Draw(img)
    draw_step_badge(d, 896, 175, "6", fill=BLUE, r=10)
    d.text((sc(918), sc(165)), "Decap & Decrypt", font=mono(11.5, "Bold"), fill=INK, anchor="lm")
    d.text((sc(918), sc(187)), "10.10.0.2 → 198.51.100.20", font=kr(10.0, "Regular"), fill=INK_SUB, anchor="lm")

    # Stage B: SNAT
    shadow_box(img, 872, 224, 334, 64, r=10, fill=WHITE, outline=CARD_BD, width=1.2, shadow=False)
    d = ImageDraw.Draw(img)
    draw_step_badge(d, 896, 256, "7", fill=TEAL, r=10)
    d.text((sc(918), sc(245)), "SNAT", font=mono(11.8, "Bold"), fill=INK, anchor="lm")
    d.text((sc(918), sc(268)), "src 10.10.0.2 → GW IP", font=kr(10.0, "Regular"), fill=INK_SUB, anchor="lm")

    draw_arrow(d, (1039, 206), (1039, 224), color=BLUE, width=1.8)
    draw_bezier_arrow(d, (774, 266), (812, 266), (812, 175), (872, 175), color=BLUE, width=2.4)

    # Origin Server card
    shadow_box(img, 852, 356, 374, 108, r=14, fill=TEAL_BG, outline=TEAL_BD, width=1.5, shadow_alpha=12)
    d = ImageDraw.Draw(img)
    icon_server(d, 892, 410, color=TEAL, size=24)
    d.text((sc(926), sc(394)), "Origin Server", font=mono(13.2, "Bold"), fill=TEAL_DARK, anchor="lm")
    draw_pill(d, 1140, 394, "198.51.100.20", mono(11.0, "SemiBold"), fill=WHITE, outline=TEAL_BD, text_color=TEAL_DARK)
    d.text((sc(926), sc(426)), "dst 198.51.100.20 (L3)", font=mono(10.2, "Regular"), fill=INK_SUB, anchor="lm")

    draw_arrow(d, (1039, 306), (1039, 356), color=TEAL, width=2.4)
    draw_step_badge(d, 1039, 330, "8", fill=TEAL, r=10)

    save_retina(img, OUT / "vpn-packet-flow.png", W, H)


# ==============================================================================
# DIAGRAM 2: Split-Tunneling vs Full-Tunneling (Clean Network Topology, NO prose wall)
# ==============================================================================
def render_split_vs_full() -> None:
    W, H = 1280, 424
    img = new_canvas(W, H)

    shadow_box(img, 28, 24, 596, 376, r=16, fill=WHITE, outline=CARD_BD, width=1.4, shadow_alpha=15)
    shadow_box(img, 656, 24, 596, 376, r=16, fill=WHITE, outline=CARD_BD, width=1.4, shadow_alpha=15)
    d = ImageDraw.Draw(img)

    # --- Left Panel: Split-Tunneling ---
    draw_pill(d, 116, 58, "Split-Tunneling", mono(12.0, "Bold"), fill=BLUE_BG, outline=BLUE_BD, text_color=BLUE_DARK, px=11, py=5, r=8)

    shadow_box(img, 54, 166, 128, 100, r=12, fill=WHITE, outline=CARD_BD, width=1.3, shadow_alpha=10)
    shadow_box(img, 282, 98, 134, 92, r=12, fill=BLUE_BG, outline=BLUE_BD, width=1.5, shadow_alpha=10)
    shadow_box(img, 470, 98, 128, 92, r=12, fill=TEAL_BG, outline=TEAL_BD, width=1.4, shadow_alpha=10)
    shadow_box(img, 470, 266, 128, 92, r=12, fill=SLATE_BG, outline=SLATE_BD, width=1.3, shadow_alpha=10)
    d = ImageDraw.Draw(img)

    icon_laptop(d, 118, 200, color=INK, size=20)
    draw_centered_text(d, 118, 238, "Client", mono(12.0, "Bold"), INK)

    icon_shield(d, 349, 126, color=BLUE, size=20)
    draw_centered_text(d, 349, 158, "VPN GW", mono(11.5, "Bold"), BLUE_DARK)
    draw_centered_text(d, 349, 176, "203.0.113.10", mono(9.3, "Regular"), INK_SUB)

    icon_server(d, 534, 126, color=TEAL, size=20)
    draw_centered_text(d, 534, 158, "Internal", mono(11.5, "Bold"), TEAL_DARK)
    draw_centered_text(d, 534, 176, "198.51.100.20", mono(9.3, "Regular"), INK_SUB)

    icon_globe(d, 534, 296, color=INK_SUB, size=20)
    draw_centered_text(d, 534, 332, "Internet", mono(11.5, "Bold"), INK)

    draw_bezier_arrow(d, (182, 200), (234, 200), (226, 144), (282, 144), color=BLUE, width=2.4)
    draw_pill(d, 224, 116, "198.51.100.0/24", mono(9.3, "SemiBold"), fill=BLUE_BG, outline=BLUE_BD, text_color=BLUE_DARK, px=6, py=3)
    draw_pill(d, 224, 140, "via tun0", mono(9.0, "Regular"), fill=WHITE, outline=BLUE_BD, text_color=BLUE_DARK, px=6, py=2)

    draw_arrow(d, (416, 144), (470, 144), color=TEAL, width=2.2)

    draw_bezier_arrow(d, (182, 240), (290, 240), (330, 312), (470, 312), color=INK_MUTED, width=2.1, dashed=True)
    draw_pill(d, 314, 304, "0.0.0.0/0  via eth0", mono(9.5, "SemiBold"), fill=WHITE, outline=SLATE_BD, text_color=INK_SUB, px=8, py=3.5)

    # --- Right Panel: Full-Tunneling ---
    draw_pill(d, 742, 58, "Full-Tunneling", mono(12.0, "Bold"), fill=TEAL_BG, outline=TEAL_BD, text_color=TEAL_DARK, px=11, py=5, r=8)

    shadow_box(img, 682, 166, 128, 100, r=12, fill=WHITE, outline=CARD_BD, width=1.3, shadow_alpha=10)
    shadow_box(img, 904, 158, 144, 116, r=12, fill=TEAL_BG, outline=TEAL_BD, width=1.6, shadow_alpha=12)
    shadow_box(img, 1098, 98, 128, 92, r=12, fill=BLUE_BG, outline=BLUE_BD, width=1.4, shadow_alpha=10)
    shadow_box(img, 1098, 266, 128, 92, r=12, fill=SLATE_BG, outline=SLATE_BD, width=1.3, shadow_alpha=10)
    d = ImageDraw.Draw(img)

    icon_laptop(d, 746, 200, color=INK, size=20)
    draw_centered_text(d, 746, 238, "Client", mono(12.0, "Bold"), INK)

    icon_shield(d, 976, 190, color=TEAL, size=21)
    draw_centered_text(d, 976, 224, "VPN GW", mono(11.8, "Bold"), TEAL_DARK)
    draw_pill(d, 976, 250, "Policy / Audit", mono(9.0, "SemiBold"), fill=WHITE, outline=TEAL_BD, text_color=TEAL_DARK, px=7, py=2.5)

    icon_server(d, 1162, 126, color=BLUE, size=20)
    draw_centered_text(d, 1162, 158, "Internal", mono(11.5, "Bold"), BLUE_DARK)
    draw_centered_text(d, 1162, 176, "198.51.100.20", mono(9.3, "Regular"), INK_SUB)

    icon_globe(d, 1162, 296, color=INK_SUB, size=20)
    draw_centered_text(d, 1162, 332, "Internet", mono(11.5, "Bold"), INK)

    draw_arrow(d, (810, 216), (904, 216), color=TEAL, width=2.6)
    draw_pill(d, 856, 178, "0.0.0.0/0", mono(9.5, "Bold"), fill=TEAL_BG, outline=TEAL_BD, text_color=TEAL_DARK, px=6, py=3)
    draw_pill(d, 856, 201, "via tun0", mono(9.0, "Regular"), fill=WHITE, outline=TEAL_BD, text_color=TEAL_DARK, px=6, py=2)

    draw_bezier_arrow(d, (1048, 196), (1076, 196), (1072, 144), (1098, 144), color=BLUE, width=2.2)
    draw_bezier_arrow(d, (1048, 238), (1076, 238), (1072, 312), (1098, 312), color=INK_SUB, width=2.2)

    draw_pill(d, 856, 344, "203.0.113.10/32 via eth0",
              mono(9.5, "SemiBold"), fill=AMBER_BG, outline=AMBER_BD, text_color=AMBER, px=9, py=4, r=7)

    save_retina(img, OUT / "vpn-split-vs-full.png", W, H)


# ==============================================================================
# DIAGRAM 3: True Byte-Scale Ruler (0..1600 B) - Minimal labels only
# ==============================================================================
def render_encapsulation_mtu() -> None:
    W, H = 1280, 444
    img = new_canvas(W, H)

    shadow_box(img, 28, 24, 1224, 396, r=16, fill=WHITE, outline=CARD_BD, width=1.4, shadow_alpha=15)
    d = ImageDraw.Draw(img)

    X0 = 236.0
    MAX_B = 1620.0
    SCALE_W = 960.0

    def bx(byte_val: float) -> float:
        return X0 + (byte_val / MAX_B) * SCALE_W

    ruler_y = 70.0
    d.line((sc(X0), sc(ruler_y), sc(bx(1600)), sc(ruler_y)), fill=SLATE_BD, width=max(1, sc(1.3)))
    for tick in (0, 400, 800, 1280, 1500, 1600):
        tx = bx(tick)
        t_col = RED if tick == 1500 else (BLUE if tick == 1280 else INK_MUTED)
        d.line((sc(tx), sc(ruler_y - 6), sc(tx), sc(ruler_y + 6)), fill=t_col, width=max(1, sc(1.5)))
        weight = "Bold" if tick in (1280, 1500) else "Regular"
        d.text((sc(tx), sc(ruler_y - 15)), f"{tick} B", font=mono(10.0, weight), fill=t_col, anchor="mb")

    dashed_line(d, bx(1280), ruler_y + 8, bx(1280), 382, color=BLUE_BD, width=1.3, dash=5, gap=4)
    dashed_line(d, bx(1500), ruler_y + 8, bx(1500), 382, color=RED, width=1.8, dash=6, gap=4)
    draw_pill(d, bx(1500), 396, "Ethernet MTU 1500 B", mono(9.3, "Bold"), fill=RED_BG, outline=RED_BD, text_color=RED, px=8, py=3)
    draw_pill(d, bx(1280), 396, "IPv6 Min 1280 B", mono(9.0, "SemiBold"), fill=BLUE_BG, outline=BLUE_BD, text_color=BLUE_DARK, px=7, py=3)

    def draw_segment(x_b0: float, x_b1: float, y: float, h: float,
                     title: str, sub: str, fill, outline, tc,
                     hatch: bool = False) -> None:
        x0, x1 = bx(x_b0), bx(x_b1)
        d.rounded_rectangle((sc(x0 + 1.5), sc(y), sc(x1 - 1.5), sc(y + h)),
                            radius=sc(7), fill=fill, outline=outline, width=max(1, sc(1.5)))
        if hatch:
            for hx in range(int(x0) - int(h), int(x1) + int(h), 10):
                p1x = max(x0 + 4, hx)
                p1y = y + h - (p1x - hx)
                p2x = min(x1 - 4, hx + h)
                p2y = y + h - (p2x - hx)
                if p1x < p2x and y + 3 <= p2y <= y + h - 3 and y + 3 <= p1y <= y + h - 3:
                    d.line((sc(p1x), sc(p1y), sc(p2x), sc(p2y)),
                           fill=(248, 113, 113, 150), width=max(1, sc(1.6)))
        cx = (x0 + x1) / 2
        if sub:
            draw_centered_text(d, cx, y + h * 0.36, title, mono(11.0, "Bold"), tc)
            draw_centered_text(d, cx, y + h * 0.70, sub, mono(9.5, "Regular"), INK_SUB)
        elif title:
            draw_centered_text(d, cx, y + h / 2, title, mono(10.5, "Bold"), tc)

    rows = [
        (98,  "Ethernet",      "MTU 1500 B", INK_MUTED),
        (206, "tun0 = 1500 B", "Overflow",   RED),
        (300, "tun0 = 1280 B", "Safe",       TEAL_DARK),
    ]
    for ry, t1, t2, col in rows:
        d.text((sc(56), sc(ry + 20)), t1, font=mono(12.2, "Bold"), fill=INK, anchor="lm")
        d.text((sc(56), sc(ry + 42)), t2, font=mono(10.0, "SemiBold"), fill=col, anchor="lm")

    H_BAR = 60.0

    draw_segment(0, 120, 98, H_BAR, "IP", "20 B", BLUE_BG, BLUE_BD, BLUE_DARK)
    draw_segment(120, 240, 98, H_BAR, "TCP", "20 B", TEAL_BG, TEAL_BD, TEAL_DARK)
    draw_segment(240, 1500, 98, H_BAR, "Payload", "1460 B", SLATE_BG, SLATE_BD, INK)

    draw_segment(0, 220, 206, H_BAR, "Outer + VPN", "60~80 B", INDIGO_BG, INDIGO_BD, INDIGO)
    draw_segment(220, 1500, 206, H_BAR, "Encrypted Inner IP", "1500 B", BLUE_BG, BLUE_BD, BLUE_DARK)
    draw_segment(1500, 1580, 206, H_BAR, "", "", RED_BG, RED, RED, hatch=True)
    draw_pill(d, bx(1500) - 8, 184, "+60~80 B", mono(9.5, "Bold"),
              fill=RED_BG, outline=RED_BD, text_color=RED, px=8, py=3)

    draw_segment(0, 220, 300, H_BAR, "Outer + VPN", "~80 B", INDIGO_BG, INDIGO_BD, INDIGO)
    draw_segment(220, 1360, 300, H_BAR, "Encrypted Inner IP", "1280 B", TEAL_BG, TEAL_BD, TEAL_DARK)

    x_a, x_b = bx(1366), bx(1494)
    ym = 300 + H_BAR / 2
    d.rounded_rectangle((sc(x_a), sc(300), sc(x_b), sc(300 + H_BAR)),
                        radius=sc(7), fill=SLATE_BG, outline=SLATE_BD, width=max(1, sc(1.2)))
    draw_centered_text(d, (x_a + x_b) / 2, ym, "~140 B", mono(10.0, "Bold"), TEAL_DARK)

    save_retina(img, OUT / "vpn-encapsulation-mtu.png", W, H)


# ==============================================================================
# DIAGRAM 4: VPN (L3) vs Proxy (L4/L7) - Minimal visual labels only
# ==============================================================================
def render_vpn_vs_proxy() -> None:
    W, H = 1280, 410
    img = new_canvas(W, H)

    shadow_box(img, 28, 24, 596, 362, r=16, fill=WHITE, outline=CARD_BD, width=1.4, shadow_alpha=15)
    shadow_box(img, 656, 24, 596, 362, r=16, fill=WHITE, outline=CARD_BD, width=1.4, shadow_alpha=15)
    d = ImageDraw.Draw(img)

    # --- Left Panel: VPN ---
    draw_pill(d, 82, 58, "VPN", mono(12.0, "Bold"), fill=BLUE_BG, outline=BLUE_BD, text_color=BLUE_DARK, px=12, py=5, r=8)
    draw_pill(d, 558, 58, "L3 / OS", mono(10.0, "SemiBold"), fill=SLATE_BG, outline=SLATE_BD, text_color=INK_MUTED, px=8, py=3.5)

    app_y = [110, 192, 274]
    app_labels = ["Browser", "CLI / SSH", "DB Client"]
    for ay in app_y:
        shadow_box(img, 54, ay, 114, 54, r=10, fill=WHITE, outline=CARD_BD, width=1.2, shadow_alpha=8)
    d = ImageDraw.Draw(img)
    for ay, lbl in zip(app_y, app_labels):
        draw_centered_text(d, 111, ay + 27, lbl, mono(10.8, "Bold"), INK)

    shadow_box(img, 204, 106, 78, 226, r=12, fill=TEAL_BG, outline=TEAL_BD, width=1.4, shadow_alpha=10)
    d = ImageDraw.Draw(img)
    draw_centered_text(d, 243, 184, "OS", mono(12.0, "Bold"), TEAL_DARK)
    draw_pill(d, 243, 220, "tun0", mono(11.0, "Bold"), fill=WHITE, outline=TEAL_BD, text_color=TEAL_DARK, px=8, py=3.5)

    for ay in app_y:
        draw_arrow(d, (168, ay + 27), (204, ay + 27), color=TEAL, width=1.8)

    shadow_box(img, 368, 158, 116, 122, r=12, fill=BLUE_BG, outline=BLUE_BD, width=1.5, shadow_alpha=10)
    shadow_box(img, 518, 170, 84, 98, r=12, fill=SLATE_BG, outline=SLATE_BD, width=1.3, shadow_alpha=8)
    d = ImageDraw.Draw(img)

    icon_shield(d, 426, 190, color=BLUE, size=20)
    draw_centered_text(d, 426, 224, "VPN GW", mono(11.2, "Bold"), BLUE_DARK)
    draw_pill(d, 426, 252, "IP / Port", mono(9.3, "SemiBold"), fill=WHITE, outline=BLUE_BD, text_color=BLUE_DARK, px=6, py=2.5)

    icon_server(d, 560, 202, color=TEAL, size=19)
    draw_centered_text(d, 560, 240, "Origin", mono(10.8, "Bold"), INK)

    draw_arrow(d, (282, 219), (368, 219), color=BLUE, width=2.8)
    icon_lock(d, 325, 190, color=BLUE, size=15)
    draw_arrow(d, (484, 219), (518, 219), color=INK_SUB, width=2.0)

    # --- Right Panel: Proxy ---
    draw_pill(d, 720, 58, "Proxy", mono(12.0, "Bold"), fill=INDIGO_BG, outline=INDIGO_BD, text_color=INDIGO, px=12, py=5, r=8)
    draw_pill(d, 1180, 58, "L4 / L7", mono(10.0, "SemiBold"), fill=SLATE_BG, outline=SLATE_BD, text_color=INK_MUTED, px=8, py=3.5)

    shadow_box(img, 682, 118, 132, 86, r=12, fill=INDIGO_BG, outline=INDIGO_BD, width=1.4, shadow_alpha=10)
    shadow_box(img, 682, 260, 132, 68, r=12, fill=WHITE, outline=CARD_BD, width=1.2, shadow_alpha=8)
    d = ImageDraw.Draw(img)

    draw_centered_text(d, 748, 146, "Browser / curl", mono(10.2, "Bold"), INDIGO)
    draw_pill(d, 748, 180, "HTTP_PROXY", mono(8.8, "SemiBold"), fill=WHITE, outline=INDIGO_BD, text_color=INDIGO, px=6, py=2.5)

    draw_centered_text(d, 748, 294, "Other App", mono(10.5, "Bold"), INK_SUB)

    shadow_box(img, 902, 102, 162, 128, r=13, fill=WHITE, outline=INDIGO, width=1.6, shadow_alpha=12)
    d = ImageDraw.Draw(img)
    draw_centered_text(d, 983, 128, "L7 Proxy", mono(12.0, "Bold"), INDIGO)
    draw_pill(d, 983, 166, "GET /health  OK", mono(8.8, "Bold"), fill=TEAL_BG, outline=TEAL_BD, text_color=TEAL_DARK, px=7, py=3)
    draw_pill(d, 983, 200, "POST /admin  403", mono(8.8, "Bold"), fill=RED_BG, outline=RED_BD, text_color=RED, px=7, py=3)

    shadow_box(img, 1134, 170, 92, 98, r=12, fill=SLATE_BG, outline=SLATE_BD, width=1.3, shadow_alpha=8)
    d = ImageDraw.Draw(img)
    icon_server(d, 1180, 202, color=TEAL, size=19)
    draw_centered_text(d, 1180, 240, "Origin", mono(10.8, "Bold"), INK)

    draw_arrow(d, (814, 161), (902, 161), color=INDIGO, width=2.4)
    draw_pill(d, 858, 136, "HTTP / SOCKS", mono(8.4, "SemiBold"), fill=WHITE, outline=INDIGO_BD, text_color=INDIGO, px=5, py=2)

    draw_bezier_arrow(d, (1064, 166), (1100, 166), (1098, 202), (1134, 202), color=TEAL, width=2.2)

    draw_bezier_arrow(d, (814, 294), (960, 304), (1080, 280), (1134, 240), color=INK_MUTED, width=2.0, dashed=True)
    draw_pill(d, 983, 294, "Direct", mono(9.5, "SemiBold"), fill=WHITE, outline=SLATE_BD, text_color=INK_MUTED, px=8, py=2.5)

    save_retina(img, OUT / "vpn-vs-proxy.png", W, H)


if __name__ == "__main__":
    render_packet_flow()
    render_split_vs_full()
    render_encapsulation_mtu()
    render_vpn_vs_proxy()
    print("Rendered 4 editorial diagrams to", OUT)
