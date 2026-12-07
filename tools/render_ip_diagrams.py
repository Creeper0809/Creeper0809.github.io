"""Render clean, editorial-grade diagrams for the IP, Subnet, CIDR, and Routing post.

Uses 3x supersampling with Pillow, Noto Sans KR, Cascadia Mono, and soft ambient shadows.
No slide-style titles or subtitles are baked into the images.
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
               shadow: bool = True, shadow_alpha: int = 16) -> None:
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
               color=BLUE, width: float = 2.0) -> None:
    x1, y1 = p1
    x2, y2 = p2
    ang = math.atan2(y2 - y1, x2 - x1)
    ex = x2 - 7.5 * math.cos(ang)
    ey = y2 - 7.5 * math.sin(ang)
    draw.line((sc(x1), sc(y1), sc(ex), sc(ey)), fill=color, width=max(1, sc(width)))
    arrowhead(draw, (x2, y2), ang, color=color)


# ==============================================================================
# DIAGRAM 1: IPv4 32-bit Anatomy & /24 CIDR Split (198.51.100.20/24)
# ==============================================================================
def render_ipv4_cidr_anatomy() -> None:
    W, H = 1280, 440
    img = new_canvas(W, H)

    shadow_box(img, 28, 26, 1224, 388, r=16, fill=WHITE, outline=CARD_BD, width=1.4, shadow_alpha=15)
    d = ImageDraw.Draw(img)

    # Top prefix bracket: 24-bit Network vs 8-bit Host
    # 4 octet cards at x = [232, 474, 716, 976], width = 224 each
    xs = [232, 474, 716, 976]
    ow = 224
    octets = [
        ("198", "11000110", "255", "11111111", True),
        ("51",  "00110011", "255", "11111111", True),
        ("100", "01100100", "255", "11111111", True),
        ("20",  "00010100", "0",   "00000000", False),
    ]

    # Top zone brackets
    net_x0, net_x1 = xs[0], xs[2] + ow
    host_x0, host_x1 = xs[3], xs[3] + ow

    # Bracket lines
    by = 68
    d.line((sc(net_x0 + 4), sc(by), sc(net_x1 - 4), sc(by)), fill=BLUE, width=max(1, sc(2.0)))
    d.line((sc(net_x0 + 4), sc(by), sc(net_x0 + 4), sc(by + 8)), fill=BLUE, width=max(1, sc(2.0)))
    d.line((sc(net_x1 - 4), sc(by), sc(net_x1 - 4), sc(by + 8)), fill=BLUE, width=max(1, sc(2.0)))
    draw_pill(d, (net_x0 + net_x1) / 2, by, "네트워크 프리픽스 (24비트, /24)",
              kr(11.0, "Bold"), fill=BLUE_BG, outline=BLUE_BD, text_color=BLUE_DARK, px=11, py=4)

    d.line((sc(host_x0 + 4), sc(by), sc(host_x1 - 4), sc(by)), fill=TEAL, width=max(1, sc(2.0)))
    d.line((sc(host_x0 + 4), sc(by), sc(host_x0 + 4), sc(by + 8)), fill=TEAL, width=max(1, sc(2.0)))
    d.line((sc(host_x1 - 4), sc(by), sc(host_x1 - 4), sc(by + 8)), fill=TEAL, width=max(1, sc(2.0)))
    draw_pill(d, (host_x0 + host_x1) / 2, by, "호스트 ID (8비트)",
              kr(11.0, "Bold"), fill=TEAL_BG, outline=TEAL_BD, text_color=TEAL_DARK, px=10, py=4)

    # Vertical dashed split at bit 24
    split_x = (net_x1 + host_x0) / 2
    dashed_line(d, split_x, 86, split_x, 304, color=INK_MUTED, width=1.6, dash=6, gap=4.5)

    # Left row labels
    d.text((sc(56), sc(128)), "IPv4 주소", font=kr(13.0, "Bold"), fill=INK, anchor="lm")
    d.text((sc(56), sc(152)), "198.51.100.20/24", font=mono(10.5, "SemiBold"), fill=BLUE_DARK, anchor="lm")

    d.text((sc(56), sc(242)), "서브넷 마스크", font=kr(13.0, "Bold"), fill=INK, anchor="lm")
    d.text((sc(56), sc(266)), "255.255.255.0", font=mono(10.5, "Regular"), fill=INK_SUB, anchor="lm")

    # Draw 4 octet cards (IP row + Mask row)
    for idx, (dec, bits, mdec, mbits, is_net) in enumerate(octets):
        x = xs[idx]
        fc = BLUE_BG if is_net else TEAL_BG
        ec = BLUE_BD if is_net else TEAL_BD
        tc = BLUE_DARK if is_net else TEAL_DARK

        # IP octet box
        d.rounded_rectangle((sc(x), sc(98), sc(x + ow), sc(184)), radius=sc(10),
                            fill=fc, outline=ec, width=max(1, sc(1.5)))
        draw_centered_text(d, x + ow / 2, 124, dec, mono(19.0, "Bold"), tc)
        draw_centered_text(d, x + ow / 2, 158, bits, mono(12.2, "SemiBold"), INK_SUB)

        # Mask octet box
        mfc = SLATE_BG if is_net else WHITE
        mec = SLATE_BD if is_net else TEAL_BD
        mtc = INK if is_net else TEAL_DARK
        d.rounded_rectangle((sc(x), sc(214), sc(x + ow), sc(294)), radius=sc(10),
                            fill=mfc, outline=mec, width=max(1, sc(1.4)))
        draw_centered_text(d, x + ow / 2, 238, mdec, mono(16.0, "Bold"), mtc)
        draw_centered_text(d, x + ow / 2, 270, mbits, mono(12.0, "Regular"), INK_MUTED)

        # Dot separator between octets
        if idx < 3:
            dot_x = (x + ow + xs[idx + 1]) / 2
            if idx != 2:
                d.ellipse((sc(dot_x - 3), sc(138), sc(dot_x + 3), sc(144)), fill=INK_MUTED)
                d.ellipse((sc(dot_x - 3), sc(251), sc(dot_x + 3), sc(257)), fill=INK_MUTED)

    # Bottom /24 block breakdown bar (3 clean range chips)
    y_bot = 330
    d.text((sc(56), sc(y_bot + 26)), "/24 대역 구성", font=kr(12.5, "Bold"), fill=INK, anchor="lm")
    d.text((sc(56), sc(y_bot + 47)), "총 256개 주소", font=kr(10.0, "Regular"), fill=INK_MUTED, anchor="lm")

    # Card 1: Network address (.0)
    d.rounded_rectangle((sc(232), sc(y_bot), sc(490), sc(y_bot + 62)), radius=sc(10),
                        fill=SLATE_BG, outline=SLATE_BD, width=max(1, sc(1.3)))
    draw_centered_text(d, 361, y_bot + 21, "198.51.100.0", mono(11.5, "Bold"), INK)
    draw_centered_text(d, 361, y_bot + 44, "네트워크 주소 (예약)", kr(10.0, "Medium"), INK_SUB)

    # Card 2: Usable host range (.1 ~ .254)
    d.rounded_rectangle((sc(508), sc(y_bot), sc(926), sc(y_bot + 62)), radius=sc(10),
                        fill=TEAL_BG, outline=TEAL_BD, width=max(1, sc(1.5)))
    draw_centered_text(d, 717, y_bot + 21, "198.51.100.1 ~ 198.51.100.254", mono(11.5, "Bold"), TEAL_DARK)
    draw_centered_text(d, 717, y_bot + 44, "호스트에 할당 가능한 주소 (254개)", kr(10.2, "Bold"), TEAL_DARK)

    # Card 3: Broadcast address (.255)
    d.rounded_rectangle((sc(944), sc(y_bot), sc(1200), sc(y_bot + 62)), radius=sc(10),
                        fill=AMBER_BG, outline=AMBER_BD, width=max(1, sc(1.3)))
    draw_centered_text(d, 1072, y_bot + 21, "198.51.100.255", mono(11.5, "Bold"), AMBER)
    draw_centered_text(d, 1072, y_bot + 44, "브로드캐스트 주소 (예약)", kr(10.0, "Medium"), AMBER)

    save_retina(img, OUT / "ipv4-cidr-anatomy.png", W, H)


# ==============================================================================
# DIAGRAM 2: Bitwise AND Same-Subnet vs Different-Subnet Decision
# ==============================================================================
def render_subnet_and_decision() -> None:
    W, H = 1280, 450
    img = new_canvas(W, H)

    # Top host identity banner card
    shadow_box(img, 28, 24, 1224, 68, r=14, fill=WHITE, outline=CARD_BD, width=1.4, shadow_alpha=12)
    d = ImageDraw.Draw(img)
    d.text((sc(56), sc(58)), "내 PC 네트워크 설정", font=kr(13.0, "Bold"), fill=INK, anchor="lm")
    draw_pill(d, 280, 58, "IP 192.168.10.25", mono(11.2, "SemiBold"), fill=BLUE_BG, outline=BLUE_BD, text_color=BLUE_DARK, px=10, py=4)
    draw_pill(d, 504, 58, "Mask 255.255.255.0 (/24)", mono(11.0, "SemiBold"), fill=SLATE_BG, outline=SLATE_BD, text_color=INK, px=10, py=4)
    draw_arrow(d, (628, 58), (674, 58), color=BLUE, width=2.0)
    draw_pill(d, 816, 58, "내 네트워크 ID: 192.168.10.0", kr(11.0, "Bold"), fill=TEAL_BG, outline=TEAL_BD, text_color=TEAL_DARK, px=11, py=4.5)
    draw_pill(d, 1110, 58, "GW 192.168.10.1", mono(10.8, "SemiBold"), fill=WHITE, outline=SLATE_BD, text_color=INK_SUB, px=9, py=4)

    # Left Case: Same Subnet (192.168.10.80)
    shadow_box(img, 28, 116, 596, 308, r=16, fill=WHITE, outline=TEAL_BD, width=1.5, shadow_alpha=14)
    # Right Case: Different Subnet (198.51.100.20)
    shadow_box(img, 656, 116, 596, 308, r=16, fill=WHITE, outline=BLUE_BD, width=1.5, shadow_alpha=14)
    d = ImageDraw.Draw(img)

    def draw_case(x0: float, badge: str, dst_ip: str, res_net: str,
                  same: bool, action_title: str, action_sub: str) -> None:
        accent = TEAL if same else BLUE
        accent_dark = TEAL_DARK if same else BLUE_DARK
        accent_bg = TEAL_BG if same else BLUE_BG
        accent_bd = TEAL_BD if same else BLUE_BD

        draw_pill(d, x0 + 96, 150, badge, kr(11.5, "Bold"), fill=accent_bg, outline=accent_bd, text_color=accent_dark, px=11, py=4.5, r=8)
        draw_pill(d, x0 + 480, 150, f"dst {dst_ip}", mono(11.0, "SemiBold"), fill=SLATE_BG, outline=SLATE_BD, text_color=INK, px=9, py=4)

        # Bitwise AND calculation card
        d.rounded_rectangle((sc(x0 + 26), sc(182), sc(x0 + 570), sc(312)), radius=sc(12),
                            fill=SLATE_BG, outline=CARD_BD, width=max(1, sc(1.2)))

        # Rows inside AND card
        lx = x0 + 50
        rx = x0 + 240
        d.text((sc(lx), sc(208)), "목적지 IP", font=kr(10.8, "Medium"), fill=INK_SUB, anchor="lm")
        d.text((sc(rx), sc(208)), dst_ip, font=mono(13.0, "Bold"), fill=INK, anchor="lm")

        d.text((sc(lx), sc(238)), "AND 마스크", font=kr(10.8, "Medium"), fill=INK_SUB, anchor="lm")
        d.text((sc(rx), sc(238)), "255.255.255.0", font=mono(13.0, "Regular"), fill=INK_MUTED, anchor="lm")

        d.line((sc(x0 + 44), sc(258), sc(x0 + 550), sc(258)), fill=SLATE_BD, width=max(1, sc(1.3)))

        d.text((sc(lx), sc(284)), "계산된 네트워크", font=kr(11.0, "Bold"), fill=accent_dark, anchor="lm")
        d.text((sc(rx), sc(284)), res_net, font=mono(13.5, "Bold"), fill=accent_dark, anchor="lm")

        cmp_text = "== 192.168.10.0" if same else "!= 192.168.10.0"
        draw_pill(d, x0 + 478, 284, cmp_text, mono(10.0, "Bold"), fill=accent_bg, outline=accent_bd, text_color=accent_dark, px=8, py=3.5)

        # Bottom action result card
        d.rounded_rectangle((sc(x0 + 26), sc(334), sc(x0 + 570), sc(402)), radius=sc(12),
                            fill=accent_bg, outline=accent_bd, width=max(1, sc(1.4)))
        draw_centered_text(d, x0 + 298, 356, action_title, kr(12.2, "Bold"), accent_dark)
        draw_centered_text(d, x0 + 298, 381, action_sub, kr(10.2, "Regular"), INK_SUB)

    draw_case(
        28, "같은 서브넷 판정", "192.168.10.80", "192.168.10.0", True,
        "ARP로 목적지 MAC 조회 후 L2 스위치로 직접 전송",
        "라우터를 거치지 않고 같은 LAN 안에서 바로 전달"
    )
    draw_case(
        656, "다른 네트워크 판정", "198.51.100.20", "198.51.100.0", False,
        "기본 게이트웨이(192.168.10.1)로 패킷 전달",
        "목적지 IP는 유지하고 L2 목적지 MAC만 게이트웨이로 지정"
    )

    save_retina(img, OUT / "subnet-and-decision.png", W, H)


# ==============================================================================
# DIAGRAM 3: Longest Prefix Match in Routing Table (dst 10.10.20.5, pure L3)
# ==============================================================================
def render_longest_prefix_match() -> None:
    W, H = 1280, 446
    img = new_canvas(W, H)

    shadow_box(img, 28, 24, 1224, 398, r=16, fill=WHITE, outline=CARD_BD, width=1.4, shadow_alpha=15)
    d = ImageDraw.Draw(img)

    # Top target header strip inside card
    d.text((sc(56), sc(60)), "전송할 패킷의 목적지 IP", font=kr(13.0, "Bold"), fill=INK, anchor="lm")
    draw_pill(d, 266, 60, "10.10.20.5", mono(12.5, "Bold"), fill=BLUE_BG, outline=BLUE_BD, text_color=BLUE_DARK, px=12, py=5)
    d.text((sc(356), sc(60)), "라우팅 테이블의 모든 항목과 대조한 뒤, 일치하는 프리픽스 중 길이가 가장 긴 경로를 선택",
           font=kr(11.0, "Regular"), fill=INK_SUB, anchor="lm")

    # Column headers
    hy = 104
    d.text((sc(66), sc(hy)), "라우팅 규칙 (CIDR)", font=kr(10.5, "Bold"), fill=INK_MUTED, anchor="lm")
    d.text((sc(292), sc(hy)), "출구 인터페이스", font=kr(10.5, "Bold"), fill=INK_MUTED, anchor="lm")
    d.text((sc(456), sc(hy)), "프리픽스 일치 길이 (0 ~ 32비트)", font=kr(10.5, "Bold"), fill=INK_MUTED, anchor="lm")
    d.text((sc(1136), sc(hy)), "판정", font=kr(10.5, "Bold"), fill=INK_MUTED, anchor="mm")
    d.line((sc(52), sc(120), sc(1228), sc(120)), fill=CARD_BD, width=max(1, sc(1.2)))

    entries = [
        ("192.168.0.0/16", "eth0", 0,  False, False, "대역 불일치"),
        ("0.0.0.0/0",      "eth0", 0,  True,  False, "일치 (0비트)"),
        ("10.0.0.0/8",     "eth1", 8,  True,  False, "일치 (8비트)"),
        ("10.10.20.0/24",  "eth2", 24, True,  True,  "최장 일치 선택"),
    ]

    bar_x0 = 456.0
    bar_w = 500.0

    for i, (cidr, iface, bits, matched, winner, status) in enumerate(entries):
        ry = 136 + i * 68
        rh = 56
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
        draw_pill(d, 336, cy, f"dev {iface}", mono(10.8, "SemiBold"), fill=if_fc, outline=if_ec, text_color=if_tc, px=9, py=3.5)

        # Proportional 0..32 bit progress bar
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
            bit_lbl = f"{bits} / 32 bit"
            d.text((sc(bar_x0 + bar_w + 14), sc(cy)), bit_lbl,
                   font=mono(10.0, "Bold" if winner else "Regular"),
                   fill=TEAL_DARK if winner else INK_SUB, anchor="lm")
        else:
            d.text((sc(bar_x0 + 14), sc(cy)), "상위 16비트가 10.10과 다름",
                   font=kr(9.8, "Regular"), fill=INK_MUTED, anchor="lm")

        # Status badge on right
        if winner:
            draw_pill(d, 1136, cy, status, kr(10.8, "Bold"), fill=TEAL, outline=TEAL_DARK, text_color=WHITE, px=11, py=4.5, r=7)
        elif matched:
            draw_pill(d, 1136, cy, status, kr(10.2, "Medium"), fill=BLUE_BG, outline=BLUE_BD, text_color=BLUE_DARK, px=10, py=4, r=7)
        else:
            draw_pill(d, 1136, cy, status, kr(10.0, "Regular"), fill=WHITE, outline=SLATE_BD, text_color=INK_MUTED, px=10, py=4, r=7)

    save_retina(img, OUT / "longest-prefix-match.png", W, H)


if __name__ == "__main__":
    render_ipv4_cidr_anatomy()
    render_subnet_and_decision()
    render_longest_prefix_match()
    print("Rendered 3 IP/subnet diagrams to", OUT)
