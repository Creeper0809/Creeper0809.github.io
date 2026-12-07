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
    d.text((sc(80), sc(56)), "클라이언트 PC", font=kr(14.5, "Bold"), fill=INK, anchor="lm")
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
    draw_centered_text(d, 143, 152, "애플리케이션", kr(13.5, "Bold"), INK)
    draw_centered_text(d, 143, 178, "소켓으로 원본 패킷 전송", kr(10.5, "Regular"), INK_SUB)
    draw_pill(d, 143, 208, "dst 198.51.100.20", mono(10.0, "SemiBold"), fill=TEAL_BG, outline=TEAL_BD, text_color=TEAL_DARK, px=7, py=3.5)

    # VPN Client card content
    icon_lock(d, 310, 150, color=BLUE, size=15)
    d.text((sc(326), sc(151)), "VPN 클라이언트", font=kr(13.2, "Bold"), fill=BLUE_DARK, anchor="lm")
    draw_centered_text(d, 362, 180, "원본 IP 패킷 통째로 암호화", kr(10.5, "Regular"), INK_SUB)
    draw_pill(d, 362, 208, "+ Outer IP / UDP", mono(10.0, "SemiBold"), fill=WHITE, outline=BLUE_BD, text_color=BLUE_DARK, px=7, py=3.5)

    # Kernel Space Cards: Routing Table (left) & Interfaces tun0 / eth0 (right)
    shadow_box(img, 54, 316, 178, 144, r=12, fill=WHITE, outline=CARD_BD, width=1.3, shadow_alpha=10)
    shadow_box(img, 272, 316, 176, 60, r=11, fill=TEAL_BG, outline=TEAL_BD, width=1.4, shadow_alpha=8)
    shadow_box(img, 272, 400, 176, 60, r=11, fill=WHITE, outline=INK, width=1.5, shadow_alpha=8)
    d = ImageDraw.Draw(img)

    # Routing Table content
    draw_centered_text(d, 143, 342, "OS 라우팅 테이블", kr(13.0, "Bold"), INK)
    draw_centered_text(d, 143, 367, "Longest Prefix Match", mono(9.5, "Regular"), INK_MUTED)
    draw_pill(d, 143, 396, "198.51.100.0/24", mono(10.0, "SemiBold"), fill=TEAL_BG, outline=TEAL_BD, text_color=TEAL_DARK, px=7, py=3)
    draw_centered_text(d, 143, 428, "사내 대역은 tun0으로 분기", kr(10.0, "Medium"), TEAL_DARK)

    # tun0 card
    draw_pill(d, 310, 346, "tun0", mono(11.5, "Bold"), fill=WHITE, outline=TEAL_BD, text_color=TEAL_DARK, px=8, py=3.5)
    d.text((sc(344), sc(346)), "가상 L3 인터페이스", font=kr(10.3, "Medium"), fill=INK_SUB, anchor="lm")

    # eth0 card
    draw_pill(d, 310, 430, "eth0", mono(11.5, "Bold"), fill=SLATE_BG, outline=SLATE_BD, text_color=INK, px=8, py=3.5)
    d.text((sc(344), sc(430)), "물리 네트워크 출구", font=kr(10.3, "Medium"), fill=INK_SUB, anchor="lm")

    # U-shaped path inside Client (Steps 1, 2, 3, 4)
    # 1: App -> Routing Table (shifted slightly right so Kernel Space pill stays completely clear)
    draw_arrow(d, (162, 234), (162, 316), color=TEAL, width=2.2)
    draw_step_badge(d, 162, 266, "1", fill=TEAL)

    # 2: Routing Table -> tun0
    draw_arrow(d, (232, 346), (272, 346), color=TEAL, width=2.2)
    draw_step_badge(d, 252, 346, "2", fill=TEAL)

    # 3: tun0 UP across boundary -> VPN Client
    draw_arrow(d, (336, 316), (336, 234), color=TEAL, width=2.2)
    draw_step_badge(d, 336, 266, "3", fill=TEAL)

    # 4: VPN Client DOWN across boundary -> eth0 (clean margin on right of tun0)
    draw_bezier_arrow(d, (414, 234), (474, 264), (474, 412), (448, 422), color=BLUE, width=2.3)
    draw_step_badge(d, 464, 332, "4", fill=BLUE)

    # --- Zone 2: Public Internet Tunnel (Center) ---
    # Subtle tunnel pipe spanning from Client eth0 to Gateway
    d.rounded_rectangle((sc(516), sc(146), sc(792), sc(386)), radius=sc(16),
                        fill=BLUE_BG, outline=BLUE_BD, width=max(1, sc(1.3)))
    dashed_line(d, 526, 178, 782, 178, color=BLUE_BD, width=1.1, dash=4, gap=4)
    dashed_line(d, 526, 354, 782, 354, color=BLUE_BD, width=1.1, dash=4, gap=4)
    icon_globe(d, 594, 162, color=BLUE_DARK, size=14)
    d.text((sc(610), sc(162)), "공용 인터넷 (암호화 터널)", font=kr(11.5, "Bold"), fill=BLUE_DARK, anchor="lm")

    # Actual Nested Packet Envelope inside the tunnel!
    shadow_box(img, 534, 198, 240, 134, r=12, fill=WHITE, outline=BLUE, width=1.6, shadow_alpha=16)
    d = ImageDraw.Draw(img)
    d.text((sc(548), sc(215)), "Outer UDP/IP", font=mono(10.0, "Bold"), fill=BLUE_DARK, anchor="lm")
    draw_pill(d, 704, 215, "dst 203.0.113.10", mono(9.3, "SemiBold"), fill=BLUE_BG, outline=BLUE_BD, text_color=BLUE_DARK, px=6, py=2.5)

    # Inner encrypted box sealed inside Outer packet
    d.rounded_rectangle((sc(548), sc(236), sc(760), sc(318)), radius=sc(9),
                        fill=INDIGO_BG, outline=INDIGO_BD, width=max(1, sc(1.4)))
    icon_lock(d, 574, 264, color=INDIGO, size=15)
    d.text((sc(592), sc(258)), "암호화된 원본 IP 패킷", font=kr(11.5, "Bold"), fill=INDIGO, anchor="lm")
    d.text((sc(592), sc(278)), "10.10.0.2  /  198.51.100.20", font=mono(9.3, "Regular"), fill=INK_SUB, anchor="lm")
    d.text((sc(654), sc(302)), "중간 라우터는 안쪽 IP와 본문을 볼 수 없음", font=kr(9.3, "Regular"), fill=INK_MUTED, anchor="mm")

    # Bottom annotation inside tunnel
    draw_centered_text(d, 654, 370, "UDP 캡슐화 패킷 전달", kr(10.5, "Medium"), BLUE_DARK)

    # Connector: Client eth0 -> Tunnel -> Gateway
    draw_bezier_arrow(d, (448, 438), (508, 438), (492, 266), (534, 266), color=BLUE, width=2.4)
    draw_step_badge(d, 498, 364, "5", fill=BLUE)

    # --- Zone 3: VPN Gateway + Internal Server (Right) ---
    shadow_box(img, 826, 28, 426, 464, r=16, fill=WHITE, outline=CARD_BD, width=1.4, shadow_alpha=15)
    d = ImageDraw.Draw(img)

    icon_shield(d, 856, 56, color=BLUE, size=19)
    d.text((sc(876), sc(56)), "VPN 게이트웨이와 사내망", font=kr(14.5, "Bold"), fill=INK, anchor="lm")

    # Gateway card (top-right)
    shadow_box(img, 852, 92, 374, 214, r=14, fill=BLUE_BG, outline=BLUE_BD, width=1.5, shadow_alpha=12)
    d = ImageDraw.Draw(img)
    d.text((sc(874), sc(118)), "VPN 게이트웨이", font=kr(13.5, "Bold"), fill=BLUE_DARK, anchor="lm")
    draw_pill(d, 1148, 118, "203.0.113.10", mono(11.0, "SemiBold"), fill=WHITE, outline=BLUE_BD, text_color=BLUE_DARK)

    # Stage A: Decapsulate & Decrypt
    shadow_box(img, 872, 144, 334, 62, r=10, fill=WHITE, outline=CARD_BD, width=1.2, shadow=False)
    d = ImageDraw.Draw(img)
    draw_step_badge(d, 896, 175, "6", fill=BLUE, r=10)
    d.text((sc(918), sc(165)), "바깥 UDP/IP 제거 후 복호화", font=kr(11.8, "Bold"), fill=INK, anchor="lm")
    d.text((sc(918), sc(187)), "원본 복원: 10.10.0.2 → 198.51.100.20", font=kr(10.2, "Regular"), fill=INK_SUB, anchor="lm")

    # Stage B: SNAT
    shadow_box(img, 872, 224, 334, 64, r=10, fill=WHITE, outline=CARD_BD, width=1.2, shadow=False)
    d = ImageDraw.Draw(img)
    draw_step_badge(d, 896, 256, "7", fill=TEAL, r=10)
    d.text((sc(918), sc(245)), "SNAT (출발지 IP 변환)", font=kr(11.8, "Bold"), fill=INK, anchor="lm")
    d.text((sc(918), sc(268)), "응답 경로 보장을 위해 출발지를 게이트웨이 IP로 변경", font=kr(10.0, "Regular"), fill=INK_SUB, anchor="lm")

    # Internal Arrow Stage A -> B
    draw_arrow(d, (1039, 206), (1039, 224), color=BLUE, width=1.8)

    # Arrow from Tunnel to Gateway Stage 6
    draw_bezier_arrow(d, (774, 266), (812, 266), (812, 175), (872, 175), color=BLUE, width=2.4)

    # Origin Server card (bottom-right)
    shadow_box(img, 852, 356, 374, 112, r=14, fill=TEAL_BG, outline=TEAL_BD, width=1.5, shadow_alpha=12)
    d = ImageDraw.Draw(img)
    icon_server(d, 892, 412, color=TEAL, size=24)
    d.text((sc(926), sc(386)), "사내 목적지 서버", font=kr(13.8, "Bold"), fill=TEAL_DARK, anchor="lm")
    draw_pill(d, 1140, 386, "198.51.100.20", mono(11.0, "SemiBold"), fill=WHITE, outline=TEAL_BD, text_color=TEAL_DARK)
    d.text((sc(926), sc(414)), "정상 IP 패킷으로 수신 후 응답 반환", font=kr(11.0, "Regular"), fill=INK_SUB, anchor="lm")
    d.text((sc(926), sc(438)), "응답은 NAT 테이블을 거쳐 10.10.0.2로 복귀", font=kr(10.0, "Regular"), fill=INK_MUTED, anchor="lm")

    # Arrow Gateway -> Origin Server
    draw_arrow(d, (1039, 306), (1039, 356), color=TEAL, width=2.4)
    draw_step_badge(d, 1039, 330, "8", fill=TEAL, r=10)

    save_retina(img, OUT / "vpn-packet-flow.png", W, H)


# ==============================================================================
# DIAGRAM 2: Split-Tunneling vs Full-Tunneling (Clean Network Topology, NO prose wall)
# ==============================================================================
def render_split_vs_full() -> None:
    W, H = 1280, 440
    img = new_canvas(W, H)

    # Two studio cards side-by-side
    shadow_box(img, 28, 28, 596, 384, r=16, fill=WHITE, outline=CARD_BD, width=1.4, shadow_alpha=15)
    shadow_box(img, 656, 28, 596, 384, r=16, fill=WHITE, outline=CARD_BD, width=1.4, shadow_alpha=15)
    d = ImageDraw.Draw(img)

    # --- Left Panel: Split-Tunneling ---
    draw_pill(d, 116, 62, "Split-Tunneling", mono(12.0, "Bold"), fill=BLUE_BG, outline=BLUE_BD, text_color=BLUE_DARK, px=11, py=5, r=8)
    d.text((sc(196), sc(62)), "사내 대역만 터널 경유", font=kr(12.0, "Medium"), fill=INK_SUB, anchor="lm")

    # Nodes (Left)
    shadow_box(img, 54, 174, 128, 106, r=12, fill=WHITE, outline=CARD_BD, width=1.3, shadow_alpha=10)
    shadow_box(img, 282, 104, 134, 96, r=12, fill=BLUE_BG, outline=BLUE_BD, width=1.5, shadow_alpha=10)
    shadow_box(img, 470, 104, 128, 96, r=12, fill=TEAL_BG, outline=TEAL_BD, width=1.4, shadow_alpha=10)
    shadow_box(img, 470, 274, 128, 96, r=12, fill=SLATE_BG, outline=SLATE_BD, width=1.3, shadow_alpha=10)
    d = ImageDraw.Draw(img)

    icon_laptop(d, 118, 208, color=INK, size=20)
    draw_centered_text(d, 118, 244, "클라이언트", kr(12.2, "Bold"), INK)
    draw_centered_text(d, 118, 263, "라우팅 분기", kr(10.0, "Regular"), INK_MUTED)

    icon_shield(d, 349, 134, color=BLUE, size=20)
    draw_centered_text(d, 349, 166, "VPN 게이트웨이", kr(11.8, "Bold"), BLUE_DARK)
    draw_centered_text(d, 349, 184, "203.0.113.10", mono(9.5, "Regular"), INK_SUB)

    icon_server(d, 534, 134, color=TEAL, size=20)
    draw_centered_text(d, 534, 166, "사내 서버", kr(11.8, "Bold"), TEAL_DARK)
    draw_centered_text(d, 534, 184, "198.51.100.20", mono(9.5, "Regular"), INK_SUB)

    icon_globe(d, 534, 304, color=INK_SUB, size=20)
    draw_centered_text(d, 534, 336, "외부 인터넷", kr(11.8, "Bold"), INK)
    draw_centered_text(d, 534, 354, "일반 웹 트래픽", kr(9.8, "Regular"), INK_MUTED)

    # Curves (Left)
    draw_bezier_arrow(d, (182, 208), (234, 208), (226, 152), (282, 152), color=BLUE, width=2.4)
    draw_pill(d, 224, 122, "198.51.100.0/24", mono(9.3, "SemiBold"), fill=BLUE_BG, outline=BLUE_BD, text_color=BLUE_DARK, px=6, py=3)
    draw_pill(d, 224, 146, "via tun0", mono(9.0, "Regular"), fill=WHITE, outline=BLUE_BD, text_color=BLUE_DARK, px=6, py=2)

    draw_arrow(d, (416, 152), (470, 152), color=TEAL, width=2.2)

    draw_bezier_arrow(d, (182, 248), (290, 248), (330, 322), (470, 322), color=INK_MUTED, width=2.1, dashed=True)
    draw_pill(d, 314, 314, "0.0.0.0/0  via eth0", mono(9.5, "SemiBold"), fill=WHITE, outline=SLATE_BD, text_color=INK_SUB, px=8, py=3.5)

    # --- Right Panel: Full-Tunneling ---
    draw_pill(d, 742, 62, "Full-Tunneling", mono(12.0, "Bold"), fill=TEAL_BG, outline=TEAL_BD, text_color=TEAL_DARK, px=11, py=5, r=8)
    d.text((sc(820), sc(62)), "모든 트래픽을 게이트웨이로 집중", font=kr(12.0, "Medium"), fill=INK_SUB, anchor="lm")

    # Nodes (Right)
    shadow_box(img, 682, 174, 128, 106, r=12, fill=WHITE, outline=CARD_BD, width=1.3, shadow_alpha=10)
    shadow_box(img, 904, 166, 144, 122, r=12, fill=TEAL_BG, outline=TEAL_BD, width=1.6, shadow_alpha=12)
    shadow_box(img, 1098, 104, 128, 96, r=12, fill=BLUE_BG, outline=BLUE_BD, width=1.4, shadow_alpha=10)
    shadow_box(img, 1098, 274, 128, 96, r=12, fill=SLATE_BG, outline=SLATE_BD, width=1.3, shadow_alpha=10)
    d = ImageDraw.Draw(img)

    icon_laptop(d, 746, 208, color=INK, size=20)
    draw_centered_text(d, 746, 244, "클라이언트", kr(12.2, "Bold"), INK)
    draw_centered_text(d, 746, 263, "기본 경로 전환", kr(10.0, "Regular"), INK_MUTED)

    icon_shield(d, 976, 198, color=TEAL, size=21)
    draw_centered_text(d, 976, 232, "VPN 게이트웨이", kr(12.0, "Bold"), TEAL_DARK)
    draw_pill(d, 976, 260, "중앙 정책 + 감사", kr(9.5, "Medium"), fill=WHITE, outline=TEAL_BD, text_color=TEAL_DARK, px=7, py=2.5)

    icon_server(d, 1162, 134, color=BLUE, size=20)
    draw_centered_text(d, 1162, 166, "사내 서버", kr(11.8, "Bold"), BLUE_DARK)
    draw_centered_text(d, 1162, 184, "198.51.100.20", mono(9.5, "Regular"), INK_SUB)

    icon_globe(d, 1162, 304, color=INK_SUB, size=20)
    draw_centered_text(d, 1162, 336, "외부 인터넷", kr(11.8, "Bold"), INK)
    draw_centered_text(d, 1162, 354, "게이트웨이 경유", kr(9.8, "Regular"), INK_MUTED)

    # Curves (Right)
    draw_arrow(d, (810, 227), (904, 227), color=TEAL, width=2.6)
    draw_pill(d, 856, 188, "0.0.0.0/0", mono(9.5, "Bold"), fill=TEAL_BG, outline=TEAL_BD, text_color=TEAL_DARK, px=6, py=3)
    draw_pill(d, 856, 211, "via tun0", mono(9.0, "Regular"), fill=WHITE, outline=TEAL_BD, text_color=TEAL_DARK, px=6, py=2)

    draw_bezier_arrow(d, (1048, 206), (1076, 206), (1072, 152), (1098, 152), color=BLUE, width=2.2)
    draw_bezier_arrow(d, (1048, 248), (1076, 248), (1072, 322), (1098, 322), color=INK_SUB, width=2.2)

    # Host-route exception badge cleanly below client->gateway
    draw_pill(d, 856, 354, "예외: 203.0.113.10/32 via eth0 (루프 방지)",
              kr(9.6, "Medium"), fill=AMBER_BG, outline=AMBER_BD, text_color=AMBER, px=10, py=4.5, r=7)

    save_retina(img, OUT / "vpn-split-vs-full.png", W, H)


# ==============================================================================
# DIAGRAM 3: True Byte-Scale Ruler (0..1600 B) with Visual Overflow past 1500 B
# ==============================================================================
def render_encapsulation_mtu() -> None:
    W, H = 1280, 464
    img = new_canvas(W, H)

    shadow_box(img, 28, 26, 1224, 412, r=16, fill=WHITE, outline=CARD_BD, width=1.4, shadow_alpha=15)
    d = ImageDraw.Draw(img)

    # Coordinate scale: 0 B .. 1620 B mapped to x = 236 .. 1196 (width = 960 px)
    X0 = 236.0
    MAX_B = 1620.0
    SCALE_W = 960.0

    def bx(byte_val: float) -> float:
        return X0 + (byte_val / MAX_B) * SCALE_W

    # Top byte ruler
    ruler_y = 74.0
    d.line((sc(X0), sc(ruler_y), sc(bx(1600)), sc(ruler_y)), fill=SLATE_BD, width=max(1, sc(1.3)))
    for tick in (0, 400, 800, 1280, 1500, 1600):
        tx = bx(tick)
        t_col = RED if tick == 1500 else (BLUE if tick == 1280 else INK_MUTED)
        d.line((sc(tx), sc(ruler_y - 6), sc(tx), sc(ruler_y + 6)), fill=t_col, width=max(1, sc(1.5)))
        weight = "Bold" if tick in (1280, 1500) else "Regular"
        d.text((sc(tx), sc(ruler_y - 16)), f"{tick} B", font=mono(10.0, weight), fill=t_col, anchor="mb")

    # Vertical guide lines across all 3 rows
    dashed_line(d, bx(1280), ruler_y + 8, bx(1280), 396, color=BLUE_BD, width=1.3, dash=5, gap=4)
    dashed_line(d, bx(1500), ruler_y + 8, bx(1500), 396, color=RED, width=1.8, dash=6, gap=4)
    draw_pill(d, bx(1500), 410, "이더넷 MTU 한계 (1500 B)", kr(9.5, "Bold"), fill=RED_BG, outline=RED_BD, text_color=RED, px=8, py=3)
    draw_pill(d, bx(1280), 410, "IPv6 최소 MTU (1280 B)", kr(9.2, "Medium"), fill=BLUE_BG, outline=BLUE_BD, text_color=BLUE_DARK, px=7, py=3)

    def draw_segment(x_b0: float, x_b1: float, y: float, h: float,
                     title: str, sub: str, fill, outline, tc,
                     hatch: bool = False, sub_mono: bool = False) -> None:
        x0, x1 = bx(x_b0), bx(x_b1)
        d.rounded_rectangle((sc(x0 + 1.5), sc(y), sc(x1 - 1.5), sc(y + h)),
                            radius=sc(7), fill=fill, outline=outline, width=max(1, sc(1.5)))
        if hatch:
            step = 10
            for hx in range(int(x0) - int(h), int(x1) + int(h), step):
                p1x = max(x0 + 4, hx)
                p1y = y + h - (p1x - hx)
                p2x = min(x1 - 4, hx + h)
                p2y = y + h - (p2x - hx)
                if p1x < p2x and y + 3 <= p2y <= y + h - 3 and y + 3 <= p1y <= y + h - 3:
                    d.line((sc(p1x), sc(p1y), sc(p2x), sc(p2y)),
                           fill=(248, 113, 113, 150), width=max(1, sc(1.6)))

        cx = (x0 + x1) / 2
        if sub:
            draw_centered_text(d, cx, y + h * 0.36, title, kr(11.0, "Bold"), tc)
            sub_font = mono(9.5, "SemiBold") if sub_mono else kr(9.8, "Regular")
            draw_centered_text(d, cx, y + h * 0.70, sub, sub_font, INK_SUB)
        else:
            draw_centered_text(d, cx, y + h / 2, title, kr(10.5, "Bold"), tc)

    # Row labels (left column)
    rows = [
        (104, "일반 이더넷", "MTU 1500 B"),
        (216, "tun0 = 1500 B", "캡슐화 후 초과"),
        (314, "tun0 = 1280 B", "보수적 터널 설정"),
    ]
    for ry, t1, t2 in rows:
        d.text((sc(56), sc(ry + 21)), t1, font=kr(12.5, "Bold"), fill=INK, anchor="lm")
        col = RED if "초과" in t2 else (BLUE_DARK if "1280" in t1 else INK_MUTED)
        d.text((sc(56), sc(ry + 43)), t2, font=kr(10.0, "Medium"), fill=col, anchor="lm")

    H_BAR = 62.0

    # Row 1: Standard Ethernet (0..1500 B)
    draw_segment(0, 120, 104, H_BAR, "IP", "20 B", BLUE_BG, BLUE_BD, BLUE_DARK, sub_mono=True)
    draw_segment(120, 240, 104, H_BAR, "TCP", "20 B", TEAL_BG, TEAL_BD, TEAL_DARK, sub_mono=True)
    draw_segment(240, 1500, 104, H_BAR, "애플리케이션 페이로드 (최대 1460 B)", "1500 B 한계 안에 딱 맞음", SLATE_BG, SLATE_BD, INK)

    # Row 2: tun0 = 1500 B -> encapsulated spills past 1500 B to 1580 B!
    draw_segment(0, 220, 216, H_BAR, "Outer IP / UDP / VPN", "60~80 B 오버헤드", INDIGO_BG, INDIGO_BD, INDIGO)
    draw_segment(220, 1500, 216, H_BAR, "암호화된 원본 IP 패킷 (1500 B 기준)", "바깥 헤더를 더하면 1500 B를 넘김", BLUE_BG, BLUE_BD, BLUE_DARK)
    draw_segment(1500, 1580, 216, H_BAR, "", "", RED_BG, RED, RED, hatch=True)
    draw_pill(d, bx(1500) - 28, 192, "+60~80 B 초과 (단편화 또는 드롭)", kr(9.5, "Bold"),
              fill=RED_BG, outline=RED_BD, text_color=RED, px=9, py=3.5)

    # Row 3: tun0 = 1280 B -> total 1360 B (cleanly inside 1500 B, leaving 140 B headroom)
    draw_segment(0, 220, 314, H_BAR, "Outer IP / UDP / VPN", "최대 약 80 B", INDIGO_BG, INDIGO_BD, INDIGO)
    draw_segment(220, 1360, 314, H_BAR, "암호화된 원본 IP 패킷 (최대 1280 B)", "전체 약 1360 B로 1500 B 이하 유지", TEAL_BG, TEAL_BD, TEAL_DARK)

    # Headroom block between 1360 B and 1500 B
    x_a, x_b = bx(1366), bx(1494)
    ym = 314 + H_BAR / 2
    d.rounded_rectangle((sc(x_a), sc(314), sc(x_b), sc(314 + H_BAR)),
                        radius=sc(7), fill=SLATE_BG, outline=SLATE_BD, width=max(1, sc(1.2)))
    draw_centered_text(d, (x_a + x_b) / 2, ym - 9, "여유", kr(10.0, "Bold"), TEAL_DARK)
    draw_centered_text(d, (x_a + x_b) / 2, ym + 11, "~140 B", mono(9.5, "SemiBold"), INK_SUB)

    save_retina(img, OUT / "vpn-encapsulation-mtu.png", W, H)


# ==============================================================================
# DIAGRAM 4: VPN (OS-level L3 Tunnel) vs Proxy (App-level L4/L7 Intermediary)
# ==============================================================================
def render_vpn_vs_proxy() -> None:
    W, H = 1280, 450
    img = new_canvas(W, H)

    shadow_box(img, 28, 28, 596, 394, r=16, fill=WHITE, outline=CARD_BD, width=1.4, shadow_alpha=15)
    shadow_box(img, 656, 28, 596, 394, r=16, fill=WHITE, outline=CARD_BD, width=1.4, shadow_alpha=15)
    d = ImageDraw.Draw(img)

    # --- Left Panel: VPN (OS L3) ---
    draw_pill(d, 82, 62, "VPN", mono(12.0, "Bold"), fill=BLUE_BG, outline=BLUE_BD, text_color=BLUE_DARK, px=12, py=5, r=8)
    d.text((sc(126), sc(62)), "OS 커널 라우팅 단위 (L3 암호화 터널)", font=kr(12.0, "Medium"), fill=INK_SUB, anchor="lm")

    # 3 stacked app cards
    app_y = [118, 200, 282]
    app_labels = ["브라우저", "터미널 / CLI", "DB 클라이언트"]
    for ay, lbl in zip(app_y, app_labels):
        shadow_box(img, 54, ay, 114, 54, r=10, fill=WHITE, outline=CARD_BD, width=1.2, shadow_alpha=8)
    d = ImageDraw.Draw(img)
    for ay, lbl in zip(app_y, app_labels):
        draw_centered_text(d, 111, ay + 27, lbl, kr(11.0, "Bold"), INK)

    # Shared OS tun0 collector bar
    shadow_box(img, 204, 114, 78, 226, r=12, fill=TEAL_BG, outline=TEAL_BD, width=1.4, shadow_alpha=10)
    d = ImageDraw.Draw(img)
    draw_centered_text(d, 243, 186, "OS", kr(11.5, "Bold"), TEAL_DARK)
    draw_pill(d, 243, 224, "tun0", mono(11.0, "Bold"), fill=WHITE, outline=TEAL_BD, text_color=TEAL_DARK, px=8, py=3.5)
    draw_centered_text(d, 243, 268, "전체 수집", kr(9.8, "Medium"), INK_SUB)

    for ay in app_y:
        draw_arrow(d, (168, ay + 27), (204, ay + 27), color=TEAL, width=1.8)

    # VPN Gateway & Target Server
    shadow_box(img, 368, 166, 116, 122, r=12, fill=BLUE_BG, outline=BLUE_BD, width=1.5, shadow_alpha=10)
    shadow_box(img, 518, 178, 84, 98, r=12, fill=SLATE_BG, outline=SLATE_BD, width=1.3, shadow_alpha=8)
    d = ImageDraw.Draw(img)

    icon_shield(d, 426, 198, color=BLUE, size=20)
    draw_centered_text(d, 426, 232, "VPN 게이트웨이", kr(11.0, "Bold"), BLUE_DARK)
    draw_pill(d, 426, 260, "IP / Port", mono(9.3, "SemiBold"), fill=WHITE, outline=BLUE_BD, text_color=BLUE_DARK, px=6, py=2.5)

    icon_server(d, 560, 210, color=TEAL, size=19)
    draw_centered_text(d, 560, 248, "목적지 서버", kr(10.8, "Bold"), INK)

    # Encrypted tunnel pipe between tun0 and Gateway
    draw_arrow(d, (282, 227), (368, 227), color=BLUE, width=2.8)
    icon_lock(d, 325, 196, color=BLUE, size=15)
    draw_pill(d, 325, 256, "암호화 터널", kr(9.2, "Bold"), fill=BLUE_BG, outline=BLUE_BD, text_color=BLUE_DARK, px=6, py=2.5)
    draw_arrow(d, (484, 227), (518, 227), color=INK_SUB, width=2.0)

    # Subtle bottom tag
    draw_pill(d, 326, 376, "앱별 설정 없이 단말 트래픽 전체를 암호화해 전달",
              kr(10.0, "Medium"), fill=SLATE_BG, outline=CARD_BD, text_color=INK_SUB, px=10, py=4)

    # --- Right Panel: Proxy (L4 / L7) ---
    draw_pill(d, 720, 62, "Proxy", mono(12.0, "Bold"), fill=INDIGO_BG, outline=INDIGO_BD, text_color=INDIGO, px=12, py=5, r=8)
    d.text((sc(774), sc(62)), "애플리케이션 연결 중계 (L4 / L7 해석)", font=kr(12.0, "Medium"), fill=INK_SUB, anchor="lm")

    # Left apps: Configured app (top) & Unconfigured app (bottom)
    shadow_box(img, 682, 126, 132, 92, r=12, fill=INDIGO_BG, outline=INDIGO_BD, width=1.4, shadow_alpha=10)
    shadow_box(img, 682, 268, 132, 74, r=12, fill=WHITE, outline=CARD_BD, width=1.2, shadow_alpha=8)
    d = ImageDraw.Draw(img)

    draw_centered_text(d, 748, 154, "프록시 설정 앱", kr(11.3, "Bold"), INDIGO)
    draw_centered_text(d, 748, 177, "브라우저 / curl", kr(9.8, "Regular"), INK_SUB)
    draw_pill(d, 748, 200, "HTTP_PROXY", mono(8.8, "SemiBold"), fill=WHITE, outline=INDIGO_BD, text_color=INDIGO, px=6, py=2)

    draw_centered_text(d, 748, 294, "설정 없는 앱", kr(11.0, "Bold"), INK_SUB)
    draw_centered_text(d, 748, 318, "프록시 미경유", kr(9.6, "Regular"), INK_MUTED)

    # Proxy server card (center-right)
    shadow_box(img, 902, 108, 162, 136, r=13, fill=WHITE, outline=INDIGO, width=1.6, shadow_alpha=12)
    d = ImageDraw.Draw(img)
    draw_centered_text(d, 983, 132, "L7 프록시 서버", kr(11.8, "Bold"), INDIGO)
    draw_centered_text(d, 983, 154, "요청 내용 해석 및 제어", kr(9.5, "Regular"), INK_SUB)
    draw_pill(d, 983, 184, "GET /health  허용", kr(9.2, "Bold"), fill=TEAL_BG, outline=TEAL_BD, text_color=TEAL_DARK, px=8, py=3)
    draw_pill(d, 983, 218, "POST /admin  차단", kr(9.2, "Bold"), fill=RED_BG, outline=RED_BD, text_color=RED, px=8, py=3)

    # Target Server card (far right)
    shadow_box(img, 1134, 178, 92, 98, r=12, fill=SLATE_BG, outline=SLATE_BD, width=1.3, shadow_alpha=8)
    d = ImageDraw.Draw(img)
    icon_server(d, 1180, 210, color=TEAL, size=19)
    draw_centered_text(d, 1180, 248, "목적지 서버", kr(10.8, "Bold"), INK)

    # Arrows (Right)
    draw_arrow(d, (814, 172), (902, 172), color=INDIGO, width=2.4)
    draw_pill(d, 858, 146, "HTTP / SOCKS", mono(8.4, "SemiBold"), fill=WHITE, outline=INDIGO_BD, text_color=INDIGO, px=5, py=2)

    draw_bezier_arrow(d, (1064, 184), (1100, 184), (1098, 210), (1134, 210), color=TEAL, width=2.2)

    # Bypass dashed path for unconfigured app
    draw_bezier_arrow(d, (814, 305), (960, 316), (1080, 290), (1134, 248), color=INK_MUTED, width=2.0, dashed=True)
    draw_pill(d, 983, 306, "직접 연결 (우회)", kr(9.3, "Medium"), fill=WHITE, outline=SLATE_BD, text_color=INK_MUTED, px=7, py=2.5)

    draw_pill(d, 954, 376, "요청 경로와 쿼리까지 제어, 구간 암호화는 별도 TLS 필요",
              kr(10.0, "Medium"), fill=SLATE_BG, outline=CARD_BD, text_color=INK_SUB, px=10, py=4)

    save_retina(img, OUT / "vpn-vs-proxy.png", W, H)


if __name__ == "__main__":
    render_packet_flow()
    render_split_vs_full()
    render_encapsulation_mtu()
    render_vpn_vs_proxy()
    print("Rendered 4 editorial diagrams to", OUT)
