"""Render clean, editorial-grade diagrams for the Hub, Switch, Router, and Gateway post.

Uses 3x supersampling with Pillow, Noto Sans KR, Cascadia Mono, and soft ambient shadows.
No slide-style titles or subtitles are baked into the images.
"""
from __future__ import annotations

import math
from pathlib import Path
from PIL import Image, ImageDraw, ImageFilter, ImageFont

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "assets/images/network/hub-switch-router-gateway"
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

INDIGO = (79, 70, 229, 255)
INDIGO_BG = (238, 242, 255, 255)
INDIGO_BD = (199, 210, 254, 255)

RED = (220, 38, 38, 255)
RED_BG = (254, 242, 242, 255)
RED_BD = (252, 165, 165, 255)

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
              color=BLUE, length: float = 9.5, half_w: float = 4.8) -> None:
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

    end_x, end_y = pts[-1]
    prev_x, prev_y = pts[-4]
    ang = math.atan2(end_y - prev_y, end_x - prev_x)

    if dashed:
        acc = 0.0
        drawing = True
        for i in range(len(pts) - 3):
            ax, ay = pts[i]
            bx, by = pts[i + 1]
            d = math.hypot(bx - ax, by - ay)
            if drawing:
                draw.line((sc(ax), sc(ay), sc(bx), sc(by)), fill=color, width=max(1, sc(width)))
            acc += d
            if drawing and acc >= 7.0:
                drawing = False
                acc = 0.0
            elif not drawing and acc >= 5.0:
                drawing = True
                acc = 0.0
    else:
        scaled = [(sc(x), sc(y)) for x, y in pts[:-2]]
        draw.line(scaled, fill=color, width=max(1, sc(width)), joint="curve")

    arrowhead(draw, (end_x, end_y), ang, color=color, length=9.5, half_w=4.8)


def icon_laptop(draw: ImageDraw.ImageDraw, cx: float, cy: float, color=INK, size: float = 20) -> None:
    w, h = size * 1.15, size * 0.72
    x0, y0 = cx - w / 2, cy - h / 2 - 2
    draw.rounded_rectangle((sc(x0), sc(y0), sc(x0 + w), sc(y0 + h)),
                           radius=sc(2.5), outline=color, width=max(1, sc(1.9)))
    base_y = y0 + h + 3.2
    draw.line((sc(cx - w * 0.65), sc(base_y), sc(cx + w * 0.65), sc(base_y)),
              fill=color, width=max(1, sc(2.1)))


def icon_server(draw: ImageDraw.ImageDraw, cx: float, cy: float, color=TEAL, size: float = 20) -> None:
    w, h = size * 1.05, size * 0.40
    for dy in (-h * 0.68, h * 0.68):
        x0, y0 = cx - w / 2, cy + dy - h / 2
        draw.rounded_rectangle((sc(x0), sc(y0), sc(x0 + w), sc(y0 + h)),
                               radius=sc(2.5), fill=TEAL_BG, outline=color, width=max(1, sc(1.8)))
        draw.ellipse((sc(x0 + 4.0), sc(y0 + h / 2 - 1.5), sc(x0 + 7.0), sc(y0 + h / 2 + 1.5)), fill=color)
        draw.line((sc(x0 + 10.5), sc(y0 + h / 2), sc(x0 + w - 4.0), sc(y0 + h / 2)),
                  fill=color, width=max(1, sc(1.5)))


def icon_router(draw: ImageDraw.ImageDraw, cx: float, cy: float, color=BLUE, size: float = 22) -> None:
    r = size * 0.52
    draw.ellipse((sc(cx - r), sc(cy - r), sc(cx + r), sc(cy + r)),
                 fill=BLUE_BG, outline=color, width=max(1, sc(1.9)))
    # 4 directional arrows inside circle
    o = r * 0.55
    draw.line((sc(cx - o), sc(cy), sc(cx + o), sc(cy)), fill=color, width=max(1, sc(1.7)))
    draw.line((sc(cx), sc(cy - o), sc(cx), sc(cy + o)), fill=color, width=max(1, sc(1.7)))


def icon_switch(draw: ImageDraw.ImageDraw, cx: float, cy: float, color=TEAL, size: float = 20) -> None:
    w, h = size * 1.3, size * 0.72
    x0, y0 = cx - w / 2, cy - h / 2
    draw.rounded_rectangle((sc(x0), sc(y0), sc(x0 + w), sc(y0 + h)),
                           radius=sc(3.0), fill=TEAL_BG, outline=color, width=max(1, sc(1.8)))
    draw.line((sc(x0 + 5), sc(cy - 3), sc(x0 + w - 5), sc(cy - 3)), fill=color, width=max(1, sc(1.7)))
    draw.line((sc(x0 + 5), sc(cy + 3), sc(x0 + w - 5), sc(cy + 3)), fill=color, width=max(1, sc(1.7)))


# ==============================================================================
# DIAGRAM 1: Hub (L1 Flood to all ports) vs Switch (L2 MAC Table Unicast)
# ==============================================================================
def render_hub_vs_switch() -> None:
    W, H = 1280, 450
    img = new_canvas(W, H)

    shadow_box(img, 28, 26, 596, 398, r=16, fill=WHITE, outline=CARD_BD, width=1.4, shadow_alpha=15)
    shadow_box(img, 656, 26, 596, 398, r=16, fill=WHITE, outline=CARD_BD, width=1.4, shadow_alpha=15)
    d = ImageDraw.Draw(img)

    # --- Left: Hub (L1) ---
    draw_pill(d, 90, 60, "L1 허브", kr(11.5, "Bold"), fill=RED_BG, outline=RED_BD, text_color=RED, px=11, py=4.5, r=8)
    d.text((sc(142), sc(60)), "들어온 전기 신호를 모든 포트로 복제", font=kr(11.8, "Medium"), fill=INK_SUB, anchor="lm")

    # PC-A (sender) -> Hub -> PC-B, PC-C, PC-D
    shadow_box(img, 54, 186, 110, 78, r=11, fill=BLUE_BG, outline=BLUE_BD, width=1.4, shadow_alpha=9)
    shadow_box(img, 232, 178, 128, 94, r=12, fill=RED_BG, outline=RED_BD, width=1.6, shadow_alpha=10)
    dest_ys = [104, 194, 284]
    for idx, dy in enumerate(dest_ys):
        fc = TEAL_BG if idx == 0 else SLATE_BG
        ec = TEAL_BD if idx == 0 else SLATE_BD
        shadow_box(img, 454, dy, 142, 66, r=10, fill=fc, outline=ec, width=1.3, shadow_alpha=8)
    d = ImageDraw.Draw(img)

    draw_centered_text(d, 109, 212, "PC-A (송신)", kr(11.2, "Bold"), BLUE_DARK)
    draw_centered_text(d, 109, 236, "MAC-A → MAC-B", kr(9.4, "Regular"), INK_SUB)

    draw_centered_text(d, 296, 212, "허브 (Hub)", kr(12.2, "Bold"), RED)
    draw_centered_text(d, 296, 238, "주소 판별 없음", kr(10.0, "Regular"), INK_SUB)

    dest_info = [
        ("PC-B (MAC-B)", "목적지 일치, 수신", TEAL_DARK, TEAL_DARK),
        ("PC-C (MAC-C)", "불필요 수신 후 폐기", INK_SUB, RED),
        ("PC-D (MAC-D)", "불필요 수신 후 폐기", INK_SUB, RED),
    ]
    for (t1, t2, c1, c2), dy in zip(dest_info, dest_ys):
        draw_centered_text(d, 525, dy + 23, t1, kr(10.8, "Bold"), c1)
        draw_centered_text(d, 525, dy + 46, t2, kr(9.4, "Regular"), c2)

    draw_arrow(d, (164, 225), (232, 225), color=BLUE, width=2.4)
    draw_bezier_arrow(d, (360, 206), (404, 206), (404, 137), (454, 137), color=RED, width=2.2)
    draw_arrow(d, (360, 225), (454, 225), color=RED, width=2.2)
    draw_bezier_arrow(d, (360, 244), (404, 244), (404, 317), (454, 317), color=RED, width=2.2)

    draw_pill(d, 326, 384, "모든 포트가 하나의 충돌 도메인을 공유 (반이중)", kr(10.0, "Medium"),
              fill=RED_BG, outline=RED_BD, text_color=RED, px=10, py=4)

    # --- Right: Switch (L2) ---
    draw_pill(d, 724, 60, "L2 스위치", kr(11.5, "Bold"), fill=TEAL_BG, outline=TEAL_BD, text_color=TEAL_DARK, px=11, py=4.5, r=8)
    d.text((sc(782), sc(60)), "MAC 주소 테이블로 목적지 포트만 선택", font=kr(11.8, "Medium"), fill=INK_SUB, anchor="lm")

    shadow_box(img, 682, 186, 110, 78, r=11, fill=BLUE_BG, outline=BLUE_BD, width=1.4, shadow_alpha=9)
    shadow_box(img, 848, 134, 152, 180, r=12, fill=WHITE, outline=TEAL, width=1.6, shadow_alpha=12)
    for idx, dy in enumerate(dest_ys):
        fc = TEAL_BG if idx == 0 else SLATE_BG
        ec = TEAL_BD if idx == 0 else CARD_BD
        shadow_box(img, 1082, dy, 142, 66, r=10, fill=fc, outline=ec, width=1.3, shadow_alpha=8)
    d = ImageDraw.Draw(img)

    draw_centered_text(d, 737, 212, "PC-A (송신)", kr(11.2, "Bold"), BLUE_DARK)
    draw_centered_text(d, 737, 236, "MAC-A → MAC-B", kr(9.4, "Regular"), INK_SUB)

    # Switch + Mini MAC table
    draw_centered_text(d, 924, 158, "스위치 (Switch)", kr(11.8, "Bold"), TEAL_DARK)
    draw_centered_text(d, 924, 180, "MAC Table", mono(9.5, "Bold"), INK_MUTED)
    rows_mac = [
        ("P1", "MAC-A", False),
        ("P2", "MAC-B", True),
        ("P3", "MAC-C", False),
    ]
    for idx, (pt, mc, hit) in enumerate(rows_mac):
        ry = 198 + idx * 34
        d.rounded_rectangle((sc(862), sc(ry), sc(986), sc(ry + 28)), radius=sc(6),
                            fill=TEAL_BG if hit else SLATE_BG,
                            outline=TEAL_BD if hit else CARD_BD, width=max(1, sc(1.1)))
        d.text((sc(874), sc(ry + 14)), pt, font=mono(9.8, "Bold"), fill=TEAL_DARK if hit else INK_MUTED, anchor="lm")
        d.text((sc(974), sc(ry + 14)), mc, font=mono(9.8, "Bold" if hit else "Regular"), fill=TEAL_DARK if hit else INK_SUB, anchor="rm")

    dest_info_r = [
        ("PC-B (Port 2)", "단독 포트로 전달", TEAL_DARK, TEAL_DARK),
        ("PC-C (Port 3)", "프레임 미전송 (대기)", INK_MUTED, INK_MUTED),
        ("PC-D (Port 4)", "프레임 미전송 (대기)", INK_MUTED, INK_MUTED),
    ]
    for (t1, t2, c1, c2), dy in zip(dest_info_r, dest_ys):
        draw_centered_text(d, 1153, dy + 23, t1, kr(10.8, "Bold"), c1)
        draw_centered_text(d, 1153, dy + 46, t2, kr(9.4, "Regular"), c2)

    draw_arrow(d, (792, 225), (848, 225), color=BLUE, width=2.4)
    draw_bezier_arrow(d, (1000, 206), (1038, 206), (1038, 137), (1082, 137), color=TEAL, width=2.5)
    # Faint idle lines to C and D
    dashed_line(d, 1000, 225, 1082, 225, color=CARD_BD, width=1.2, dash=4, gap=4)
    dashed_line(d, 1000, 260, 1082, 317, color=CARD_BD, width=1.2, dash=4, gap=4)

    draw_pill(d, 954, 384, "포트별 충돌 도메인 분리, 모르는 MAC만 Flooding", kr(10.0, "Medium"),
              fill=TEAL_BG, outline=TEAL_BD, text_color=TEAL_DARK, px=10, py=4)

    save_retina(img, OUT / "hub-vs-switch.png", W, H)


# ==============================================================================
# DIAGRAM 2: Router Hop - L3 IP Stays Constant, L2 MAC Rewritten & TTL -1
# ==============================================================================
def render_router_hop_header_rewrite() -> None:
    W, H = 1280, 440
    img = new_canvas(W, H)

    shadow_box(img, 28, 24, 1224, 392, r=16, fill=WHITE, outline=CARD_BD, width=1.4, shadow_alpha=15)
    d = ImageDraw.Draw(img)

    # Top topology strip: PC-A -> Switch -> Router -> Server
    shadow_box(img, 54, 56, 178, 110, r=12, fill=WHITE, outline=CARD_BD, width=1.3, shadow_alpha=10)
    shadow_box(img, 304, 66, 138, 90, r=12, fill=TEAL_BG, outline=TEAL_BD, width=1.4, shadow_alpha=10)
    shadow_box(img, 540, 50, 268, 122, r=14, fill=BLUE_BG, outline=BLUE_BD, width=1.6, shadow_alpha=12)
    shadow_box(img, 1044, 56, 182, 110, r=12, fill=WHITE, outline=CARD_BD, width=1.3, shadow_alpha=10)
    d = ImageDraw.Draw(img)

    # PC-A
    icon_laptop(d, 143, 82, color=INK, size=18)
    draw_centered_text(d, 143, 112, "PC-A", kr(12.2, "Bold"), INK)
    draw_centered_text(d, 143, 132, "192.168.10.25", mono(9.6, "SemiBold"), BLUE_DARK)
    draw_centered_text(d, 143, 150, "MAC: AA", mono(9.3, "Regular"), AMBER)

    # Switch
    icon_switch(d, 373, 88, color=TEAL, size=18)
    draw_centered_text(d, 373, 118, "L2 스위치", kr(11.8, "Bold"), TEAL_DARK)
    draw_centered_text(d, 373, 138, "헤더 변경 없음", kr(9.6, "Regular"), INK_SUB)

    # Router (Dual interface: R1 on LAN A, R2 on LAN B)
    icon_router(d, 674, 78, color=BLUE, size=20)
    draw_centered_text(d, 674, 108, "L3 라우터 (기본 게이트웨이)", kr(12.0, "Bold"), BLUE_DARK)
    draw_pill(d, 606, 142, "eth0 / R1", mono(9.0, "SemiBold"), fill=WHITE, outline=BLUE_BD, text_color=INK_SUB, px=6, py=2.5)
    draw_pill(d, 742, 142, "eth1 / R2", mono(9.0, "SemiBold"), fill=WHITE, outline=BLUE_BD, text_color=INK_SUB, px=6, py=2.5)

    # Server
    icon_server(d, 1135, 82, color=TEAL, size=18)
    draw_centered_text(d, 1135, 112, "목적지 서버", kr(12.2, "Bold"), INK)
    draw_centered_text(d, 1135, 132, "198.51.100.20", mono(9.6, "SemiBold"), BLUE_DARK)
    draw_centered_text(d, 1135, 150, "MAC: DD", mono(9.3, "Regular"), AMBER)

    # Arrows across topology
    draw_arrow(d, (232, 111), (304, 111), color=INK_SUB, width=2.2)
    draw_arrow(d, (442, 111), (540, 111), color=INK_SUB, width=2.2)
    draw_arrow(d, (808, 111), (1044, 111), color=BLUE, width=2.4)

    # Vertical dashed divider down center of card (x=640) showing Subnet A vs Subnet B
    dashed_line(d, 640, 178, 640, 392, color=SLATE_BD, width=1.4, dash=6, gap=4.5)
    draw_pill(d, 334, 204, "구간 1: 내부 LAN (192.168.10.0/24)", kr(10.5, "Bold"), fill=SLATE_BG, outline=SLATE_BD, text_color=INK_SUB, px=10, py=3.5)
    draw_pill(d, 946, 204, "구간 2: 목적지 망 (198.51.100.0/24)", kr(10.5, "Bold"), fill=SLATE_BG, outline=SLATE_BD, text_color=INK_SUB, px=10, py=3.5)

    # Packet Card 1 (Left, LAN A) & Card 2 (Right, LAN B) symmetrically inside x=28..1252
    def draw_packet_card(x0: float, l2_text: str, l2_note: str, ttl_text: str, ttl_note: str, highlight_rewrite: bool) -> None:
        shadow_box(img, x0, 232, 560, 152, r=12, fill=WHITE, outline=BLUE_BD if highlight_rewrite else CARD_BD, width=1.4, shadow_alpha=10)
        dd = ImageDraw.Draw(img)

        # L2 Header bar (Amber - changes per hop!)
        dd.rounded_rectangle((sc(x0 + 18), sc(248), sc(x0 + 542), sc(304)), radius=sc(9),
                             fill=AMBER_BG, outline=AMBER_BD, width=max(1, sc(1.4)))
        draw_pill(dd, x0 + 62, 276, "L2 MAC", mono(9.8, "Bold"), fill=WHITE, outline=AMBER_BD, text_color=AMBER, px=7, py=3)
        dd.text((sc(x0 + 112), sc(276)), l2_text, font=kr(11.5, "Bold"), fill=INK, anchor="lm")
        draw_pill(dd, x0 + 468, 276, l2_note, kr(9.3, "Bold"),
                  fill=RED_BG if highlight_rewrite else WHITE,
                  outline=RED_BD if highlight_rewrite else AMBER_BD,
                  text_color=RED if highlight_rewrite else AMBER, px=8, py=3)

        # L3 Header bar (Blue - IP stays constant, TTL decrements)
        dd.rounded_rectangle((sc(x0 + 18), sc(316), sc(x0 + 542), sc(372)), radius=sc(9),
                             fill=BLUE_BG, outline=BLUE_BD, width=max(1, sc(1.4)))
        draw_pill(dd, x0 + 62, 344, "L3 IP", mono(9.8, "Bold"), fill=WHITE, outline=BLUE_BD, text_color=BLUE_DARK, px=7, py=3)
        dd.text((sc(x0 + 112), sc(344)), "192.168.10.25 → 198.51.100.20", font=kr(11.0, "Bold"), fill=BLUE_DARK, anchor="lm")
        draw_pill(dd, x0 + 468, 344, f"{ttl_text} ({ttl_note})", kr(9.3, "Bold"),
                  fill=TEAL_BG if highlight_rewrite else WHITE,
                  outline=TEAL_BD if highlight_rewrite else BLUE_BD,
                  text_color=TEAL_DARK if highlight_rewrite else BLUE_DARK, px=8, py=3)

    draw_packet_card(54, "출발 AA → 목적 R1 (라우터)", "현재 링크용", "TTL 64", "IP 고정", False)
    draw_packet_card(666, "출발 R2 → 목적 DD (서버)", "홉마다 재작성", "TTL 63", "IP 유지, -1", True)

    save_retina(img, OUT / "router-hop-header-rewrite.png", W, H)


# ==============================================================================
# DIAGRAM 3: Layer Spectrum (L1..L7) & Router vs Gateway Roles
# ==============================================================================
def render_router_vs_gateway() -> None:
    W, H = 1280, 450
    img = new_canvas(W, H)

    # Top row: 4 device tier cards across L1 -> L7
    tiers = [
        ("L1", "허브 (Hub)", "전기 신호 복제", "주소 개념 없음", RED_BG, RED_BD, RED),
        ("L2", "스위치 (Switch)", "MAC 테이블 전달", "같은 LAN 내부", TEAL_BG, TEAL_BD, TEAL_DARK),
        ("L3", "라우터 (Router)", "IP 라우팅 테이블", "서로 다른 IP망 연결", BLUE_BG, BLUE_BD, BLUE_DARK),
        ("L3~L7", "게이트웨이 (Gateway)", "네트워크 경계 출입구", "주소 / 프로토콜 변환", INDIGO_BG, INDIGO_BD, INDIGO),
    ]
    cw = 282
    gap = 32
    x_start = 28
    for i, (layer, name, line1, line2, fc, ec, tc) in enumerate(tiers):
        x = x_start + i * (cw + gap)
        shadow_box(img, x, 26, cw, 162, r=14, fill=WHITE, outline=ec, width=1.6, shadow_alpha=14)
        d = ImageDraw.Draw(img)
        draw_pill(d, x + 52, 58, layer, mono(11.0, "Bold"), fill=fc, outline=ec, text_color=tc, px=10, py=4, r=7)
        d.text((sc(x + 24), sc(98)), name, font=kr(13.8, "Bold"), fill=INK, anchor="lm")
        d.text((sc(x + 24), sc(128)), line1, font=kr(11.2, "Medium"), fill=tc, anchor="lm")
        d.text((sc(x + 24), sc(154)), line2, font=kr(10.5, "Regular"), fill=INK_SUB, anchor="lm")
        if i < 3:
            draw_arrow(d, (x + cw + 4, 107), (x + cw + gap - 4, 107), color=SLATE_BD, width=2.0)

    # Bottom wide panel: 3 real-world Gateway roles (explaining why Router != all Gateways)
    shadow_box(img, 28, 224, 1224, 198, r=16, fill=WHITE, outline=INDIGO_BD, width=1.5, shadow_alpha=14)
    d = ImageDraw.Draw(img)
    draw_pill(d, 134, 258, "게이트웨이의 실무 역할 3가지", kr(11.2, "Bold"),
              fill=INDIGO_BG, outline=INDIGO_BD, text_color=INDIGO, px=11, py=4, r=8)
    d.text((sc(256), sc(258)), "게이트웨이는 서로 다른 네트워크나 계층이 맞닿는 경계의 '출입구 역할'을 뜻한다",
           font=kr(11.0, "Regular"), fill=INK_SUB, anchor="lm")

    roles = [
        ("기본 게이트웨이 (L3)", "Default Gateway",
         "내 서브넷 바깥으로 나갈 때 처음 건네주는 출입구",
         "실무에서 보통 L3 라우터가 이 역할을 맡는다", BLUE_BG, BLUE_BD, BLUE_DARK),
        ("NAT / VPN 게이트웨이 (L3~L4)", "Network Boundary",
         "사설 IP를 공인 IP로 바꾸거나 암호화 터널을 열고 닫음",
         "외부 공용망과 사내망 사이의 경계에서 동작한다", TEAL_BG, TEAL_BD, TEAL_DARK),
        ("API 게이트웨이 (L7)", "Application Gateway",
         "HTTP 경로 라우팅, 인증 검사, 속도 제한을 수행",
         "IP 라우팅을 넘어 요청 내용(L7)을 해석해 분기한다", INDIGO_BG, INDIGO_BD, INDIGO),
    ]
    rw = 374
    rgap = 24
    rx0 = 54
    for i, (rt, rsub, d1, d2, fc, ec, tc) in enumerate(roles):
        rx = rx0 + i * (rw + rgap)
        d.rounded_rectangle((sc(rx), sc(288), sc(rx + rw), sc(400)), radius=sc(12),
                            fill=fc, outline=ec, width=max(1, sc(1.4)))
        d.text((sc(rx + 18), sc(312)), rt, font=kr(12.2, "Bold"), fill=tc, anchor="lm")
        d.text((sc(rx + rw - 18), sc(312)), rsub, font=mono(9.0, "Regular"), fill=INK_MUTED, anchor="rm")
        d.text((sc(rx + 18), sc(348)), d1, font=kr(10.4, "Medium"), fill=INK, anchor="lm")
        d.text((sc(rx + 18), sc(374)), d2, font=kr(9.8, "Regular"), fill=INK_SUB, anchor="lm")

    save_retina(img, OUT / "router-vs-gateway.png", W, H)


if __name__ == "__main__":
    render_hub_vs_switch()
    render_router_hop_header_rewrite()
    render_router_vs_gateway()
    print("Rendered 3 device diagrams to", OUT)
