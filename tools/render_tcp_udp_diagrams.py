"""Render minimalist, editorial-grade diagrams for the TCP and UDP post.

Strict visual principle: diagrams use icons, arrows, sequence lines, buffer blocks,
and short labels only. Explanatory prose stays in the article body.
"""
from __future__ import annotations

import math
from pathlib import Path
from PIL import Image, ImageDraw, ImageFilter, ImageFont

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "assets/images/network/tcp-and-udp"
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
    draw: ImageDraw.ImageDraw, cx: float, cy: float, color=AMBER, size: float = 16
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


def draw_endpoint_node(
    draw: ImageDraw.ImageDraw,
    cx: float,
    cy: float,
    title: str,
    sub: str | None = None,
    is_server: bool = False,
) -> None:
    w, h = 112, 46 if sub else 38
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

    tx = x0 + 36
    if sub:
        draw.text((sc(tx), sc(cy - 7)), title, font=mono(12, "Bold"), fill=INK, anchor="lm")
        draw.text((sc(tx), sc(cy + 9)), sub, font=mono(9.5, "Regular"), fill=INK_MUTED, anchor="lm")
    else:
        draw.text((sc(tx), sc(cy)), title, font=mono(12, "Bold"), fill=INK, anchor="lm")


def draw_seq_msg(
    draw: ImageDraw.ImageDraw,
    x1: float,
    y1: float,
    x2: float,
    y2: float,
    flag: str,
    detail: str | None = None,
    color=BLUE,
    pill_bg=BLUE_BG,
    pill_bd=BLUE_BD,
) -> None:
    draw_arrow(draw, (x1, y1), (x2, y2), color=color, width=2.1)
    mx = (x1 + x2) / 2
    my = (y1 + y2) / 2
    if detail:
        draw_pill(
            draw,
            mx,
            my - 23,
            f"{flag}  {detail}",
            mono(10.5, "SemiBold"),
            fill=pill_bg,
            outline=pill_bd,
            text_color=color,
            px=8,
            py=3.5,
            r=5,
        )
    else:
        draw_pill(
            draw,
            mx,
            my - 14,
            flag,
            mono(11, "Bold"),
            fill=pill_bg,
            outline=pill_bd,
            text_color=color,
            px=10,
            py=3.5,
            r=5,
        )


def render_handshakes() -> None:
    W, H = 1280, 540
    img = new_canvas(W, H)

    # Left card: 3-Way Handshake
    shadow_box(img, 28, 24, 596, 492, r=14)
    # Right card: 4-Way Handshake
    shadow_box(img, 656, 24, 596, 492, r=14)

    d = ImageDraw.Draw(img)

    # --- Left: 3-Way Handshake ---
    draw_pill(
        d,
        326,
        56,
        "3-Way Handshake",
        mono(13, "Bold"),
        fill=BLUE_BG,
        outline=BLUE_BD,
        text_color=BLUE_DARK,
        px=14,
        py=5,
        r=8,
    )

    lx1, lx2 = 204, 448
    draw_endpoint_node(d, lx1, 108, "Client", is_server=False)
    draw_endpoint_node(d, lx2, 108, "Server", is_server=True)

    dashed_line(d, lx1, 132, lx1, 488, color=SLATE_BD, width=1.6)
    dashed_line(d, lx2, 132, lx2, 488, color=SLATE_BD, width=1.6)

    # Initial Server LISTEN state
    draw_pill(d, 534, 146, "LISTEN", mono(10, "SemiBold"), fill=SLATE_BG, outline=SLATE_BD, text_color=INK_SUB, px=8, py=3.5)

    # 1. SYN
    draw_seq_msg(d, lx1 + 4, 178, lx2 - 4, 214, "SYN", "seq=x", color=BLUE, pill_bg=BLUE_BG, pill_bd=BLUE_BD)
    draw_pill(d, 114, 178, "SYN_SENT", mono(10, "SemiBold"), fill=BLUE_BG, outline=BLUE_BD, text_color=BLUE_DARK, px=8, py=3.5)
    draw_pill(d, 534, 214, "SYN_RCVD", mono(10, "SemiBold"), fill=BLUE_BG, outline=BLUE_BD, text_color=BLUE_DARK, px=8, py=3.5)

    # 2. SYN-ACK
    draw_seq_msg(d, lx2 - 4, 266, lx1 + 4, 302, "SYN-ACK", "seq=y, ack=x+1", color=TEAL, pill_bg=TEAL_BG, pill_bd=TEAL_BD)
    draw_pill(d, 114, 304, "ESTABLISHED", mono(10, "Bold"), fill=GREEN_BG, outline=GREEN_BD, text_color=GREEN, px=8, py=3.5)

    # 3. ACK
    draw_seq_msg(d, lx1 + 4, 354, lx2 - 4, 390, "ACK", "ack=y+1", color=BLUE, pill_bg=BLUE_BG, pill_bd=BLUE_BD)
    draw_pill(d, 534, 392, "ESTABLISHED", mono(10, "Bold"), fill=GREEN_BG, outline=GREEN_BD, text_color=GREEN, px=8, py=3.5)

    # Established data band
    d.rounded_rectangle(
        (sc(lx1 - 14), sc(438), sc(lx2 + 14), sc(474)),
        radius=sc(8),
        fill=GREEN_BG,
        outline=GREEN_BD,
        width=max(1, sc(1.2)),
    )
    draw_arrow(d, (lx1 + 78, 456), (lx1 + 14, 456), color=GREEN, width=1.6)
    draw_arrow(d, (lx2 - 78, 456), (lx2 - 14, 456), color=GREEN, width=1.6)
    draw_centered_text(d, (lx1 + lx2) / 2, 456, "Data", mono(11, "Bold"), fill=GREEN)

    # --- Right: 4-Way Handshake ---
    draw_pill(
        d,
        954,
        56,
        "4-Way Handshake",
        mono(13, "Bold"),
        fill=AMBER_BG,
        outline=AMBER_BD,
        text_color=AMBER_DARK,
        px=14,
        py=5,
        r=8,
    )

    rx1, rx2 = 832, 1076
    draw_endpoint_node(d, rx1, 108, "Client", "Active", is_server=False)
    draw_endpoint_node(d, rx2, 108, "Server", "Passive", is_server=True)

    dashed_line(d, rx1, 134, rx1, 488, color=SLATE_BD, width=1.6)
    dashed_line(d, rx2, 134, rx2, 488, color=SLATE_BD, width=1.6)

    # 1. FIN (Client -> Server)
    draw_seq_msg(d, rx1 + 4, 162, rx2 - 4, 192, "FIN", color=BLUE, pill_bg=BLUE_BG, pill_bd=BLUE_BD)
    draw_pill(d, 742, 162, "FIN_WAIT_1", mono(10, "SemiBold"), fill=BLUE_BG, outline=BLUE_BD, text_color=BLUE_DARK, px=8, py=3.5)
    draw_pill(d, 1164, 192, "CLOSE_WAIT", mono(10, "Bold"), fill=AMBER_BG, outline=AMBER_BD, text_color=AMBER_DARK, px=8, py=3.5)

    # 2. ACK (Server -> Client)
    draw_seq_msg(d, rx2 - 4, 224, rx1 + 4, 254, "ACK", color=TEAL, pill_bg=TEAL_BG, pill_bd=TEAL_BD)
    draw_pill(d, 742, 254, "FIN_WAIT_2", mono(10, "SemiBold"), fill=BLUE_BG, outline=BLUE_BD, text_color=BLUE_DARK, px=8, py=3.5)

    # Half-Close marker between Server ACK and Server FIN
    d.line((sc(rx2), sc(196), sc(rx2), sc(304)), fill=AMBER, width=max(1, sc(3.5)))
    draw_pill(d, (rx1 + rx2) / 2, 278, "Half-Close", mono(10, "SemiBold"), fill=SLATE_BG, outline=SLATE_BD, text_color=INK_SUB, px=10, py=3, r=10)

    # 3. FIN (Server -> Client)
    draw_seq_msg(d, rx2 - 4, 308, rx1 + 4, 338, "FIN", color=AMBER, pill_bg=AMBER_BG, pill_bd=AMBER_BD)
    draw_pill(d, 1164, 308, "LAST_ACK", mono(10, "SemiBold"), fill=SLATE_BG, outline=SLATE_BD, text_color=INK_SUB, px=8, py=3.5)
    draw_pill(d, 742, 342, "TIME_WAIT", mono(10, "Bold"), fill=AMBER_BG, outline=AMBER_BD, text_color=AMBER_DARK, px=8, py=3.5)

    # 4. ACK (Client -> Server)
    draw_seq_msg(d, rx1 + 4, 368, rx2 - 4, 398, "ACK", color=BLUE, pill_bg=BLUE_BG, pill_bd=BLUE_BD)
    draw_pill(d, 1164, 398, "CLOSED", mono(10, "SemiBold"), fill=SLATE_BG, outline=SLATE_BD, text_color=INK_MUTED, px=8, py=3.5)

    # 2 MSL timer bar on Client lifeline
    d.line((sc(rx1), sc(344), sc(rx1), sc(456)), fill=AMBER, width=max(1, sc(3.5)))
    draw_pill(d, 742, 404, "2 MSL", mono(10, "Bold"), fill=WHITE, outline=AMBER_BD, text_color=AMBER_DARK, px=8, py=3, r=10)
    draw_pill(d, 742, 464, "CLOSED", mono(10, "SemiBold"), fill=SLATE_BG, outline=SLATE_BD, text_color=INK_MUTED, px=8, py=3.5)

    save_retina(img, OUT / "tcp-3way-4way-handshake.png", W, H)


def draw_byte_cells(
    draw: ImageDraw.ImageDraw,
    x: float,
    cy: float,
    chars: list[tuple[str, tuple[int, int, int, int], tuple[int, int, int, int], tuple[int, int, int, int]]],
    cell_w: float = 34,
    cell_h: float = 34,
) -> float:
    """Draw contiguous byte cells; returns total width."""
    y0 = cy - cell_h / 2
    for i, (ch, bg, bd, fg) in enumerate(chars):
        cx0 = x + i * cell_w
        draw.rectangle(
            (sc(cx0), sc(y0), sc(cx0 + cell_w), sc(y0 + cell_h)),
            fill=bg,
            outline=bd,
            width=max(1, sc(1.3)),
        )
        draw_centered_text(draw, cx0 + cell_w / 2, cy, ch, mono(13, "Bold"), fill=fg)
    return len(chars) * cell_w


def render_stream_vs_datagram() -> None:
    W, H = 1280, 440
    img = new_canvas(W, H)

    # Top card: UDP Datagram
    shadow_box(img, 28, 24, 1224, 184, r=14)
    # Bottom card: TCP Byte Stream
    shadow_box(img, 28, 232, 1224, 184, r=14)

    d = ImageDraw.Draw(img)

    c_m1 = (BLUE_BG, BLUE_BD, BLUE_DARK)
    c_m2 = (TEAL_BG, TEAL_BD, TEAL_DARK)

    # Column header labels (subtle, inside top edge)
    # Left strip accent + label for UDP
    d.rounded_rectangle((sc(42), sc(42), sc(48), sc(190)), radius=sc(3), fill=TEAL)
    draw_centered_text(d, 108, 100, "UDP", mono(17, "Bold"), fill=TEAL_DARK)
    draw_centered_text(d, 108, 126, "Datagram", mono(11.5, "SemiBold"), fill=INK_MUTED)

    # UDP Sender side
    # Row 1: y=82, Row 2: y=150
    y_u1, y_u2 = 82, 150
    draw_pill(d, 250, y_u1, 'send("AB")', mono(11.5, "SemiBold"), fill=BLUE_BG, outline=BLUE_BD, text_color=BLUE_DARK, px=12, py=5)
    draw_pill(d, 250, y_u2, 'send("CDEF")', mono(11.5, "SemiBold"), fill=TEAL_BG, outline=TEAL_BD, text_color=TEAL_DARK, px=12, py=5)

    draw_arrow(d, (336, y_u1), (456, y_u1), color=BLUE, width=2.0)
    draw_arrow(d, (336, y_u2), (456, y_u2), color=TEAL, width=2.0)

    # UDP Wire: 2 separate datagram packets
    # Packet 1
    d.rounded_rectangle((sc(468), sc(y_u1 - 24), sc(798), sc(y_u1 + 24)), radius=sc(9), fill=SLATE_BG, outline=BLUE_BD, width=max(1, sc(1.4)))
    draw_pill(d, 514, y_u1, "UDP", mono(10.5, "Bold"), fill=WHITE, outline=SLATE_BD, text_color=INK_SUB, px=10, py=4)
    draw_byte_cells(d, 566, y_u1, [("A", *c_m1), ("B", *c_m1)], cell_w=34, cell_h=30)

    # Packet 2
    d.rounded_rectangle((sc(468), sc(y_u2 - 24), sc(798), sc(y_u2 + 24)), radius=sc(9), fill=SLATE_BG, outline=TEAL_BD, width=max(1, sc(1.4)))
    draw_pill(d, 514, y_u2, "UDP", mono(10.5, "Bold"), fill=WHITE, outline=SLATE_BD, text_color=INK_SUB, px=10, py=4)
    draw_byte_cells(d, 566, y_u2, [("C", *c_m2), ("D", *c_m2), ("E", *c_m2), ("F", *c_m2)], cell_w=34, cell_h=30)

    draw_arrow(d, (808, y_u1), (922, y_u1), color=BLUE, width=2.0)
    draw_arrow(d, (808, y_u2), (922, y_u2), color=TEAL, width=2.0)

    # UDP Receiver side
    draw_pill(d, 976, y_u1, "recv()", mono(11.5, "SemiBold"), fill=SLATE_BG, outline=SLATE_BD, text_color=INK, px=10, py=5)
    draw_byte_cells(d, 1036, y_u1, [("A", *c_m1), ("B", *c_m1)], cell_w=34, cell_h=30)

    draw_pill(d, 976, y_u2, "recv()", mono(11.5, "SemiBold"), fill=SLATE_BG, outline=SLATE_BD, text_color=INK, px=10, py=5)
    draw_byte_cells(d, 1036, y_u2, [("C", *c_m2), ("D", *c_m2), ("E", *c_m2), ("F", *c_m2)], cell_w=34, cell_h=30)

    # --- Bottom Card: TCP Byte Stream ---
    d.rounded_rectangle((sc(42), sc(250), sc(48), sc(398)), radius=sc(3), fill=BLUE)
    draw_centered_text(d, 108, 308, "TCP", mono(17, "Bold"), fill=BLUE_DARK)
    draw_centered_text(d, 108, 334, "Byte Stream", mono(11.5, "SemiBold"), fill=INK_MUTED)

    y_t1, y_t2 = 290, 358
    y_tm = 324
    draw_pill(d, 250, y_t1, 'send("AB")', mono(11.5, "SemiBold"), fill=BLUE_BG, outline=BLUE_BD, text_color=BLUE_DARK, px=12, py=5)
    draw_pill(d, 250, y_t2, 'send("CDEF")', mono(11.5, "SemiBold"), fill=TEAL_BG, outline=TEAL_BD, text_color=TEAL_DARK, px=12, py=5)

    # Merge arrows into one continuous stream buffer
    draw_arrow(d, (336, y_t1), (458, y_tm - 10), color=BLUE, width=2.0)
    draw_arrow(d, (336, y_t2), (458, y_tm + 10), color=TEAL, width=2.0)

    # TCP Stream container
    d.rounded_rectangle((sc(468), sc(272), sc(798), sc(376)), radius=sc(10), fill=SLATE_BG, outline=SLATE_BD, width=max(1, sc(1.4)))
    draw_centered_text(d, 633, 290, "Byte Stream Buffer", mono(10.5, "SemiBold"), fill=INK_MUTED)

    # Contiguous A B C D E F with no gap
    stream_chars = [
        ("A", *c_m1),
        ("B", *c_m1),
        ("C", *c_m2),
        ("D", *c_m2),
        ("E", *c_m2),
        ("F", *c_m2),
    ]
    draw_byte_cells(d, 513, 334, stream_chars, cell_w=40, cell_h=38)

    # Split arrows out to Receiver recv()
    draw_arrow(d, (808, y_tm - 10), (922, y_t1), color=AMBER, width=2.0)
    draw_arrow(d, (808, y_tm + 10), (922, y_t2), color=TEAL, width=2.0)

    # TCP Receiver side (arbitrary chunking: ABC and DEF)
    draw_pill(d, 976, y_t1, "recv()", mono(11.5, "SemiBold"), fill=AMBER_BG, outline=AMBER_BD, text_color=AMBER_DARK, px=10, py=5)
    draw_byte_cells(d, 1036, y_t1, [("A", *c_m1), ("B", *c_m1), ("C", *c_m2)], cell_w=34, cell_h=30)

    draw_pill(d, 976, y_t2, "recv()", mono(11.5, "SemiBold"), fill=SLATE_BG, outline=SLATE_BD, text_color=INK, px=10, py=5)
    draw_byte_cells(d, 1036, y_t2, [("D", *c_m2), ("E", *c_m2), ("F", *c_m2)], cell_w=34, cell_h=30)

    save_retina(img, OUT / "tcp-stream-vs-udp-datagram.png", W, H)


def render_flow_vs_congestion() -> None:
    W, H = 1280, 468
    img = new_canvas(W, H)

    # 3 Main Nodes
    # Sender: x=44..344 (w=300), Network: x=490..790 (w=300), Receiver: x=936..1236 (w=300)
    shadow_box(img, 44, 32, 300, 196, r=14, outline=BLUE_BD, width=1.6)
    shadow_box(img, 490, 32, 300, 196, r=14, outline=AMBER_BD, width=1.6)
    shadow_box(img, 936, 32, 300, 196, r=14, outline=TEAL_BD, width=1.6)

    # Bottom formula box
    shadow_box(img, 384, 404, 512, 42, r=10, fill=WHITE, outline=INK, width=1.4, shadow_alpha=12)

    d = ImageDraw.Draw(img)

    # --- Sender Card ---
    icon_laptop(d, 82, 66, color=BLUE_DARK, size=15)
    d.text((sc(104), sc(66)), "Sender", font=mono(14, "Bold"), fill=BLUE_DARK, anchor="lm")
    draw_pill(d, 286, 66, "TX", mono(10, "Bold"), fill=BLUE_BG, outline=BLUE_BD, text_color=BLUE_DARK, px=8, py=3)

    # Send Window bar inside Sender
    d.text((sc(68), sc(110)), "Send Window", font=mono(10.5, "SemiBold"), fill=INK_SUB, anchor="lm")
    bar_x, bar_y, bar_w, bar_h = 68, 126, 252, 34
    d.rounded_rectangle((sc(bar_x), sc(bar_y), sc(bar_x + bar_w), sc(bar_y + bar_h)), radius=sc(6), fill=SLATE_BG, outline=SLATE_BD, width=max(1, sc(1.2)))
    # In-Flight part
    d.rounded_rectangle((sc(bar_x), sc(bar_y), sc(bar_x + 146), sc(bar_y + bar_h)), radius=sc(6), fill=BLUE_BG, outline=BLUE, width=max(1, sc(1.3)))
    draw_centered_text(d, bar_x + 73, bar_y + bar_h / 2, "In-Flight", mono(10.5, "Bold"), fill=BLUE_DARK)
    draw_centered_text(d, bar_x + 199, bar_y + bar_h / 2, "Ready", mono(10.5, "SemiBold"), fill=INK_MUTED)

    draw_pill(d, 194, 192, "Limit = min(rwnd, cwnd)", mono(10.5, "Bold"), fill=BLUE_BG, outline=BLUE_BD, text_color=BLUE_DARK, px=10, py=4)

    # --- Network Card ---
    icon_router(d, 528, 66, color=AMBER_DARK, size=15)
    d.text((sc(550), sc(66)), "Network", font=mono(14, "Bold"), fill=AMBER_DARK, anchor="lm")
    draw_pill(d, 728, 66, "Routers", mono(10, "Bold"), fill=AMBER_BG, outline=AMBER_BD, text_color=AMBER_DARK, px=8, py=3)

    # Router queue visualization
    d.text((sc(514), sc(110)), "Link Queue", font=mono(10.5, "SemiBold"), fill=INK_SUB, anchor="lm")
    qx, qy, qw, qh = 514, 126, 252, 34
    d.rounded_rectangle((sc(qx), sc(qy), sc(qx + qw), sc(qy + qh)), radius=sc(6), fill=SLATE_BG, outline=SLATE_BD, width=max(1, sc(1.2)))
    for i in range(6):
        bx = qx + 6 + i * 32
        fill_c = AMBER_BG if i >= 4 else BLUE_BG
        bd_c = AMBER if i >= 4 else BLUE_BD
        d.rounded_rectangle((sc(bx), sc(qy + 5), sc(bx + 26), sc(qy + qh - 5)), radius=sc(4), fill=fill_c, outline=bd_c, width=max(1, sc(1.2)))
    # Drop indicator on right slot
    draw_centered_text(d, qx + 224, qy + qh / 2, "Drop!", mono(9.5, "Bold"), fill=AMBER_DARK)

    draw_pill(d, 640, 192, "cwnd", mono(11, "Bold"), fill=AMBER_BG, outline=AMBER_BD, text_color=AMBER_DARK, px=14, py=4)

    # --- Receiver Card ---
    icon_server(d, 974, 66, color=TEAL_DARK, size=15)
    d.text((sc(996), sc(66)), "Receiver", font=mono(14, "Bold"), fill=TEAL_DARK, anchor="lm")
    draw_pill(d, 1180, 66, "RX", mono(10, "Bold"), fill=TEAL_BG, outline=TEAL_BD, text_color=TEAL_DARK, px=8, py=3)

    # Recv Buffer bar inside Receiver
    d.text((sc(960), sc(110)), "Recv Buffer", font=mono(10.5, "SemiBold"), fill=INK_SUB, anchor="lm")
    rx, ry, rw, rh = 960, 126, 252, 34
    d.rounded_rectangle((sc(rx), sc(ry), sc(rx + rw), sc(ry + rh)), radius=sc(6), fill=TEAL_BG, outline=TEAL_BD, width=max(1, sc(1.2)))
    # Used part
    d.rounded_rectangle((sc(rx), sc(ry), sc(rx + 152), sc(ry + rh)), radius=sc(6), fill=(204, 251, 241, 255), outline=TEAL, width=max(1, sc(1.3)))
    draw_centered_text(d, rx + 76, ry + rh / 2, "Buffered", mono(10.5, "Bold"), fill=TEAL_DARK)
    draw_centered_text(d, rx + 202, ry + rh / 2, "Free", mono(10.5, "Bold"), fill=TEAL)

    draw_pill(d, 1086, 192, "rwnd", mono(11, "Bold"), fill=TEAL_BG, outline=TEAL_BD, text_color=TEAL_DARK, px=14, py=4)

    # --- Forward Data Path Arrows ---
    draw_arrow(d, (348, 130), (484, 130), color=BLUE, width=2.4)
    draw_pill(d, 416, 108, "Segments", mono(10.5, "SemiBold"), fill=WHITE, outline=BLUE_BD, text_color=BLUE_DARK, px=8, py=3)

    draw_arrow(d, (794, 130), (930, 130), color=BLUE, width=2.4)
    draw_pill(d, 862, 108, "Segments", mono(10.5, "SemiBold"), fill=WHITE, outline=BLUE_BD, text_color=BLUE_DARK, px=8, py=3)

    # --- Feedback Loop 1: Congestion Control (Network -> Sender) ---
    y_cc = 286
    x_net = 640
    x_snd_cc = 246
    dashed_line(d, x_net, 230, x_net, y_cc, color=AMBER, width=2.0, dash=6, gap=4)
    dashed_line(d, x_net, y_cc, x_snd_cc, y_cc, color=AMBER, width=2.0, dash=6, gap=4)
    draw_arrow(d, (x_snd_cc, y_cc), (x_snd_cc, 232), color=AMBER, width=2.0, dashed=True)

    draw_pill(
        d,
        (x_net + x_snd_cc) / 2,
        y_cc,
        "Congestion Control : Loss / ECN (cwnd)",
        mono(11, "Bold"),
        fill=AMBER_BG,
        outline=AMBER_BD,
        text_color=AMBER_DARK,
        px=12,
        py=5,
        r=8,
    )

    # --- Feedback Loop 2: Flow Control (Receiver -> Sender) ---
    y_fc = 352
    x_rcv = 1086
    x_snd_fc = 142
    d.line((sc(x_rcv), sc(230), sc(x_rcv), sc(y_fc)), fill=TEAL, width=max(1, sc(2.2)))
    d.line((sc(x_rcv), sc(y_fc), sc(x_snd_fc), sc(y_fc)), fill=TEAL, width=max(1, sc(2.2)))
    draw_arrow(d, (x_snd_fc, y_fc), (x_snd_fc, 232), color=TEAL, width=2.2)

    draw_pill(
        d,
        (x_rcv + x_snd_fc) / 2,
        y_fc,
        "Flow Control : ACK (rwnd)",
        mono(11, "Bold"),
        fill=TEAL_BG,
        outline=TEAL_BD,
        text_color=TEAL_DARK,
        px=12,
        py=5,
        r=8,
    )

    # --- Bottom Formula ---
    draw_centered_text(
        d,
        640,
        425,
        "Effective Send Window = min(rwnd, cwnd)",
        mono(13, "Bold"),
        fill=INK,
    )

    save_retina(img, OUT / "tcp-flow-vs-congestion.png", W, H)


def render_header_anatomy() -> None:
    W, H = 1280, 560
    img = new_canvas(W, H)

    # Left card: UDP Header (x=28..624, w=596), Right card: TCP Header (x=656..1252, w=596)
    shadow_box(img, 28, 22, 596, 516, r=14)
    shadow_box(img, 656, 22, 596, 516, r=14)

    # Semi-transparent zoom trapezoids (drawn onto alpha overlay before crisp lines)
    overlay = Image.new("RGBA", img.size, (0, 0, 0, 0))
    od = ImageDraw.Draw(overlay)

    # Left (UDP) grid coords: 32 bits * 16px = 512px
    # Center of left card = 326 -> grid x = 70..582
    ux0, gw = 70, 512
    # Mini IP datagram bar at y=74..110 (w=456, x=98..554)
    # [IP Header proto=17: 98..258] [UDP 8B: 258..354] [UDP Data: 354..554]
    od.polygon(
        [(sc(258), sc(110)), (sc(354), sc(110)), (sc(ux0 + gw), sc(166)), (sc(ux0), sc(166))],
        fill=(13, 148, 136, 26),
    )

    # Right (TCP) grid coords: 32 bits * 16px = 512px
    # Shift slightly left inside right card to leave room for right-side 20B/60B bracket
    # Card x=656..1252 -> grid x=678..1190 (right room 1190..1244 = 54px)
    tx0 = 678
    # Mini IP datagram bar at y=74..110 (w=456, x=706..1162)
    # [IP Header proto=6: 706..866] [TCP 20B: 866..976] [TCP Data: 976..1162]
    od.polygon(
        [(sc(866), sc(110)), (sc(976), sc(110)), (sc(tx0 + gw), sc(166)), (sc(tx0), sc(166))],
        fill=(37, 99, 235, 24),
    )
    img.alpha_composite(overlay)

    d = ImageDraw.Draw(img)

    # --- Helper for mini IP packet bar ---
    def draw_ip_strip(x_start: float, proto_str: str, l4_label: str, l4_w: float,
                      data_label: str, l4_bg, l4_bd, l4_fg) -> None:
        y0, h = 74, 36
        ip_w = 160
        total_w = 456
        data_w = total_w - ip_w - l4_w
        # IP Header
        d.rectangle((sc(x_start), sc(y0), sc(x_start + ip_w), sc(y0 + h)),
                    fill=SLATE_BG, outline=SLATE_BD, width=max(1, sc(1.3)))
        draw_centered_text(d, x_start + ip_w / 2, y0 + 12, "IP Header", mono(9.5, "Bold"), fill=INK)
        draw_centered_text(d, x_start + ip_w / 2, y0 + 25, proto_str, mono(8.5, "SemiBold"), fill=INK_MUTED)
        # L4 Header
        lx = x_start + ip_w
        d.rectangle((sc(lx), sc(y0), sc(lx + l4_w), sc(y0 + h)),
                    fill=l4_bg, outline=l4_bd, width=max(1, sc(1.6)))
        draw_centered_text(d, lx + l4_w / 2, y0 + h / 2, l4_label, mono(9.5, "Bold"), fill=l4_fg)
        # Payload
        dx = lx + l4_w
        d.rectangle((sc(dx), sc(y0), sc(dx + data_w), sc(y0 + h)),
                    fill=WHITE, outline=SLATE_BD, width=max(1, sc(1.3)))
        draw_centered_text(d, dx + data_w / 2, y0 + h / 2, data_label, mono(9.5, "SemiBold"), fill=INK_SUB)

    # --- Helper for 32-bit ruler ---
    def draw_bit_ruler(x0: float, y_base: float) -> None:
        for bit, label in [(0, "0"), (4, "4"), (8, "8"), (16, "16"), (31, "31")]:
            bx = x0 + (bit * 16 if bit < 31 else gw)
            anchor = "mb"
            if bit == 0:
                anchor = "lb"
            elif bit == 31:
                anchor = "rb"
            d.text((sc(bx), sc(y_base - 4)), label, font=mono(9.5, "SemiBold"), fill=INK_MUTED, anchor=anchor)

    def draw_field(x: float, y: float, w: float, h: float, title: str, bits: str | None = None,
                   fill=WHITE, outline=SLATE_BD, title_color=INK, dashed: bool = False) -> None:
        if dashed:
            d.rectangle((sc(x), sc(y), sc(x + w), sc(y + h)), fill=fill)
            dashed_line(d, x, y, x + w, y, color=outline, width=1.4)
            dashed_line(d, x, y + h, x + w, y + h, color=outline, width=1.4)
            dashed_line(d, x, y, x, y + h, color=outline, width=1.4)
            dashed_line(d, x + w, y, x + w, y + h, color=outline, width=1.4)
        else:
            d.rectangle((sc(x), sc(y), sc(x + w), sc(y + h)),
                        fill=fill, outline=outline, width=max(1, sc(1.3)))
        if bits:
            draw_centered_text(d, x + w / 2, y + h / 2 - 7, title, mono(10.5, "Bold"), fill=title_color)
            draw_centered_text(d, x + w / 2, y + h / 2 + 9, bits, mono(9, "Regular"), fill=INK_MUTED)
        else:
            draw_centered_text(d, x + w / 2, y + h / 2, title, mono(10.5, "Bold"), fill=title_color)

    # =====================================================
    # LEFT CARD: UDP Header (8 bytes fixed)
    # =====================================================
    draw_pill(
        d, 326, 48, "UDP Header  (8 bytes)",
        mono(12.5, "Bold"), fill=TEAL_BG, outline=TEAL_BD, text_color=TEAL_DARK, px=14, py=4.5, r=8,
    )
    draw_ip_strip(98, "proto = 17", "UDP 8B", 96, "UDP Payload", TEAL_BG, TEAL, TEAL_DARK)

    # Bit ruler for UDP (0, 16, 31)
    for bit, label, anc in [(0, "0", "lb"), (16, "16", "mb"), (31, "31", "rb")]:
        bx = ux0 + (bit * 16 if bit < 31 else gw)
        d.text((sc(bx), sc(161)), label, font=mono(9.5, "SemiBold"), fill=INK_MUTED, anchor=anc)

    uy = 166
    rh = 52
    # Row 0: Source Port (16) | Destination Port (16)
    draw_field(ux0, uy, 256, rh, "Source Port", "16 bits", fill=TEAL_BG, outline=TEAL_BD, title_color=TEAL_DARK)
    draw_field(ux0 + 256, uy, 256, rh, "Destination Port", "16 bits", fill=TEAL_BG, outline=TEAL_BD, title_color=TEAL_DARK)
    # Row 1: Length (16) | Checksum (16)
    draw_field(ux0, uy + rh, 256, rh, "Length", "16 bits", fill=WHITE, outline=SLATE_BD)
    draw_field(ux0 + 256, uy + rh, 256, rh, "Checksum", "16 bits", fill=WHITE, outline=SLATE_BD)

    # Crisp outer border around 8B UDP header
    d.rectangle((sc(ux0), sc(uy), sc(ux0 + gw), sc(uy + rh * 2)), outline=TEAL, width=max(1, sc(1.8)))

    # Subtle 8B fixed pill below UDP header + ghost scale reference matching TCP 20B height
    d.rectangle((sc(ux0), sc(uy + rh * 2 + 12), sc(ux0 + gw), sc(uy + rh * 5 + 14)),
                fill=BG)
    dashed_line(d, ux0, uy + rh * 2 + 12, ux0 + gw, uy + rh * 2 + 12, color=CARD_BD, width=1.2)
    dashed_line(d, ux0, uy + rh * 5 + 14, ux0 + gw, uy + rh * 5 + 14, color=CARD_BD, width=1.2)
    dashed_line(d, ux0, uy + rh * 2 + 12, ux0, uy + rh * 5 + 14, color=CARD_BD, width=1.2)
    dashed_line(d, ux0 + gw, uy + rh * 2 + 12, ux0 + gw, uy + rh * 5 + 14, color=CARD_BD, width=1.2)
    draw_pill(
        d, ux0 + gw / 2, uy + rh * 3.5 + 13,
        "Fixed 8 bytes  (No Seq / Ack / Window / Options)",
        mono(10.5, "SemiBold"), fill=WHITE, outline=TEAL_BD, text_color=TEAL_DARK, px=12, py=5, r=8,
    )

    # =====================================================
    # RIGHT CARD: TCP Header (20 ~ 60 bytes, RFC 9293)
    # =====================================================
    draw_pill(
        d, 954, 48, "TCP Header  (20 ~ 60 bytes)",
        mono(12.5, "Bold"), fill=BLUE_BG, outline=BLUE_BD, text_color=BLUE_DARK, px=14, py=4.5, r=8,
    )
    draw_ip_strip(706, "proto = 6", "TCP 20B", 110, "TCP Payload", BLUE_BG, BLUE, BLUE_DARK)

    draw_bit_ruler(tx0, 165)

    ty = 166
    # Row 0: Source Port (16) | Destination Port (16)
    draw_field(tx0, ty, 256, rh, "Source Port", "16 bits", fill=BLUE_BG, outline=BLUE_BD, title_color=BLUE_DARK)
    draw_field(tx0 + 256, ty, 256, rh, "Destination Port", "16 bits", fill=BLUE_BG, outline=BLUE_BD, title_color=BLUE_DARK)

    # Row 1: Sequence Number (32)
    draw_field(tx0, ty + rh, 512, rh, "Sequence Number", "32 bits", fill=WHITE, outline=SLATE_BD)

    # Row 2: Acknowledgment Number (32)
    draw_field(tx0, ty + rh * 2, 512, rh, "Acknowledgment Number", "32 bits", fill=WHITE, outline=SLATE_BD)

    # Row 3 (taller for 8 vertical flags): Offset(4) | Rsrvd(4) | 8 Flags(8) | Window(16)
    rh3 = 66
    y3 = ty + rh * 3
    draw_field(tx0, y3, 64, rh3, "Offset", "4b", fill=SLATE_BG, outline=SLATE_BD)
    draw_field(tx0 + 64, y3, 64, rh3, "Rsrvd", "4b", fill=SLATE_BG, outline=SLATE_BD, title_color=INK_MUTED)

    # 8 control flags (RFC 9293: bits 8..15 -> 16px each)
    flags = ["CWR", "ECE", "URG", "ACK", "PSH", "RST", "SYN", "FIN"]
    hi_flags = {"ACK", "RST", "SYN", "FIN"}
    for i, fl in enumerate(flags):
        fx = tx0 + 128 + i * 16
        f_bg = AMBER_BG if fl in hi_flags else SLATE_BG
        f_bd = AMBER_BD if fl in hi_flags else SLATE_BD
        f_fg = AMBER_DARK if fl in hi_flags else INK_SUB
        d.rectangle((sc(fx), sc(y3), sc(fx + 16), sc(y3 + rh3)),
                    fill=f_bg, outline=f_bd, width=max(1, sc(1.1)))
        for ci, ch in enumerate(fl):
            draw_centered_text(d, fx + 8, y3 + 15 + ci * 18, ch, mono(9.5, "Bold"), fill=f_fg)

    draw_field(tx0 + 256, y3, 256, rh3, "Window (rwnd)", "16 bits", fill=TEAL_BG, outline=TEAL_BD, title_color=TEAL_DARK)

    # Row 4: Checksum (16) | Urgent Pointer (16)
    y4 = y3 + rh3
    draw_field(tx0, y4, 256, rh, "Checksum", "16 bits", fill=WHITE, outline=SLATE_BD)
    draw_field(tx0 + 256, y4, 256, rh, "Urgent Pointer", "16 bits", fill=WHITE, outline=SLATE_BD)

    # Crisp outer border around base 20-byte TCP header
    base_end = y4 + rh
    d.rectangle((sc(tx0), sc(ty), sc(tx0 + gw), sc(base_end)), outline=BLUE, width=max(1, sc(1.8)))

    # Row 5 (dashed): Options & Padding (0 ~ 40 bytes)
    y5 = base_end + 4
    rh5 = 50
    draw_field(
        tx0, y5, 512, rh5,
        "Options & Padding  (MSS, Window Scale, SACK, Timestamps)",
        "0 ~ 40 bytes",
        fill=SLATE_BG, outline=BLUE_BD, title_color=BLUE_DARK, dashed=True,
    )

    # Right-side dimension bracket for 20B base and 0~40B options
    bx = tx0 + gw + 14
    # 20B bracket
    d.line((sc(bx - 4), sc(ty + 2), sc(bx), sc(ty + 2)), fill=BLUE, width=max(1, sc(1.6)))
    d.line((sc(bx), sc(ty + 2), sc(bx), sc(base_end - 2)), fill=BLUE, width=max(1, sc(1.6)))
    d.line((sc(bx - 4), sc(base_end - 2), sc(bx), sc(base_end - 2)), fill=BLUE, width=max(1, sc(1.6)))
    draw_centered_text(d, bx + 20, (ty + base_end) / 2, "20B", mono(10.5, "Bold"), fill=BLUE_DARK)

    # Options bracket
    d.line((sc(bx - 4), sc(y5 + 2), sc(bx), sc(y5 + 2)), fill=INK_MUTED, width=max(1, sc(1.4)))
    d.line((sc(bx), sc(y5 + 2), sc(bx), sc(y5 + rh5 - 2)), fill=INK_MUTED, width=max(1, sc(1.4)))
    d.line((sc(bx - 4), sc(y5 + rh5 - 2), sc(bx), sc(y5 + rh5 - 2)), fill=INK_MUTED, width=max(1, sc(1.4)))
    draw_centered_text(d, bx + 20, y5 + rh5 / 2 - 6, "0~", mono(9, "SemiBold"), fill=INK_MUTED)
    draw_centered_text(d, bx + 20, y5 + rh5 / 2 + 8, "40B", mono(9, "SemiBold"), fill=INK_MUTED)

    save_retina(img, OUT / "tcp-udp-header-anatomy.png", W, H)


if __name__ == "__main__":
    render_header_anatomy()
    render_handshakes()
    render_stream_vs_datagram()
    render_flow_vs_congestion()
    print("Rendered 4 TCP/UDP diagrams to", OUT)
