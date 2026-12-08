"""Render minimalist, editorial-grade diagrams for the Linux epoll, Go netpoller, and Zero-Copy post.

Strict visual principle: diagrams use icons, arrows, kernel/user zones, and short labels only.
Explanatory prose stays in the article body.
"""
from __future__ import annotations

import math
from pathlib import Path
from PIL import Image, ImageDraw, ImageFilter, ImageFont

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "assets/images/network/epoll-netpoller-zerocopy"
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


# ============================================================
# 1. Linux epoll + Go Runtime netpoller Architecture
# ============================================================
def render_epoll_netpoller() -> None:
    W, H = 1280, 480
    img = new_canvas(W, H)

    # Top Zone: User Space (Go Runtime) y=24..210 (h=186)
    shadow_box(img, 28, 24, 1224, 186, r=14, fill=WHITE, outline=BLUE_BD, width=1.6)
    # Bottom Zone: Kernel Space (Linux epoll) y=268..456 (h=188)
    shadow_box(img, 28, 268, 1224, 188, r=14, fill=WHITE, outline=TEAL_BD, width=1.6)

    d = ImageDraw.Draw(img)

    # Zone boundary dashed line & label
    dashed_line(d, 48, 239, 1232, 239, color=SLATE_BD, width=1.5, dash=7, gap=5)
    draw_pill(d, 108, 239, "Syscall Boundary", mono(9.5, "Bold"), fill=BG, outline=SLATE_BD, text_color=INK_MUTED, px=9, py=3)

    # --- Top Zone: Go Runtime ---
    d.rounded_rectangle((sc(42), sc(42), sc(48), sc(192)), radius=sc(3), fill=BLUE)
    draw_centered_text(d, 118, 106, "User Space", mono(12.5, "Bold"), fill=BLUE_DARK)
    draw_centered_text(d, 118, 130, "Go Runtime", mono(10, "SemiBold"), fill=INK_MUTED)

    # Goroutines Card (x=206..478, y=50..186)
    d.rounded_rectangle((sc(206), sc(50), sc(478), sc(186)), radius=sc(11), fill=SLATE_BG, outline=BLUE_BD, width=max(1, sc(1.4)))
    draw_centered_text(d, 342, 72, "Goroutines (2KB Stack)", mono(10.5, "Bold"), fill=BLUE_DARK)
    draw_pill(d, 278, 112, "G1 : Read()", mono(9.8, "Bold"), fill=AMBER_BG, outline=AMBER_BD, text_color=AMBER_DARK, px=10, py=4)
    draw_pill(d, 408, 112, "Parked", mono(9.5, "Bold"), fill=WHITE, outline=AMBER_BD, text_color=AMBER_DARK, px=10, py=4)
    draw_pill(d, 278, 156, "G2 : Active", mono(9.8, "SemiBold"), fill=GREEN_BG, outline=GREEN_BD, text_color=GREEN, px=10, py=4)
    draw_pill(d, 408, 156, "G3..G10k", mono(9.5, "SemiBold"), fill=WHITE, outline=SLATE_BD, text_color=INK_SUB, px=10, py=4)

    # Go Scheduler Card (x=554..816, y=50..186)
    d.rounded_rectangle((sc(554), sc(50), sc(816), sc(186)), radius=sc(11), fill=BLUE_BG, outline=BLUE_BD, width=max(1, sc(1.4)))
    draw_centered_text(d, 685, 76, "M:N Scheduler", mono(11.5, "Bold"), fill=BLUE_DARK)
    draw_pill(d, 685, 116, "Run Queue (P)", mono(10, "SemiBold"), fill=WHITE, outline=BLUE_BD, text_color=BLUE_DARK, px=14, py=4.5)
    draw_pill(d, 685, 158, "OS Threads (M1..Mn)", mono(9.5, "SemiBold"), fill=WHITE, outline=SLATE_BD, text_color=INK_SUB, px=10, py=4)

    # Go netpoller Card (x=902..1212, y=50..186)
    d.rounded_rectangle((sc(902), sc(50), sc(1212), sc(186)), radius=sc(11), fill=GREEN_BG, outline=GREEN_BD, width=max(1, sc(1.5)))
    draw_centered_text(d, 1057, 76, "Go netpoller", mono(12, "Bold"), fill=GREEN)
    draw_pill(d, 1057, 116, "Non-Blocking ET", mono(10, "SemiBold"), fill=WHITE, outline=GREEN_BD, text_color=GREEN, px=12, py=4.5)
    draw_pill(d, 1057, 158, "Wake G1 -> Run Queue", mono(9.5, "Bold"), fill=WHITE, outline=GREEN_BD, text_color=GREEN, px=10, py=4)

    # Arrows inside User Space
    draw_arrow(d, (482, 118), (548, 118), color=BLUE, width=2.0)
    draw_arrow(d, (898, 118), (822, 118), color=GREEN, width=2.2)
    draw_pill(d, 860, 96, "Wake", mono(9.2, "Bold"), fill=GREEN_BG, outline=GREEN_BD, text_color=GREEN, px=7, py=2.5)

    # --- Bottom Zone: Kernel Space (Linux epoll) ---
    d.rounded_rectangle((sc(42), sc(286), sc(48), sc(438)), radius=sc(3), fill=TEAL)
    draw_centered_text(d, 118, 350, "Kernel Space", mono(12.5, "Bold"), fill=TEAL_DARK)
    draw_centered_text(d, 118, 374, "Linux epoll", mono(10, "SemiBold"), fill=INK_MUTED)

    # Interest List (RB-Tree) Card (x=206..522, y=296..432)
    d.rounded_rectangle((sc(206), sc(296), sc(522), sc(432)), radius=sc(11), fill=SLATE_BG, outline=TEAL_BD, width=max(1, sc(1.4)))
    draw_centered_text(d, 364, 318, "Interest List  (RB-Tree)", mono(10.8, "Bold"), fill=TEAL_DARK)
    draw_pill(d, 268, 362, "fd 10", mono(9.8, "Bold"), fill=AMBER_BG, outline=AMBER, text_color=AMBER_DARK, px=10, py=4)
    draw_pill(d, 364, 362, "fd 11", mono(9.8, "SemiBold"), fill=WHITE, outline=SLATE_BD, text_color=INK_SUB, px=10, py=4)
    draw_pill(d, 460, 362, "fd 12", mono(9.8, "SemiBold"), fill=WHITE, outline=SLATE_BD, text_color=INK_SUB, px=10, py=4)
    draw_centered_text(d, 364, 406, "Add / Del : O(log N)", mono(9.5, "SemiBold"), fill=INK_MUTED)

    # NIC RX Trigger (x=598..818, y=318..410)
    d.rounded_rectangle((sc(598), sc(318), sc(818), sc(410)), radius=sc(11), fill=AMBER_BG, outline=AMBER_BD, width=max(1, sc(1.4)))
    draw_centered_text(d, 708, 346, "NIC RX Event", mono(11, "Bold"), fill=AMBER_DARK)
    draw_pill(d, 708, 382, "Callback on fd 10", mono(9.5, "Bold"), fill=WHITE, outline=AMBER_BD, text_color=AMBER_DARK, px=10, py=3.5)

    # Ready List (Linked List) Card (x=902..1212, y=296..432)
    d.rounded_rectangle((sc(902), sc(296), sc(1212), sc(432)), radius=sc(11), fill=TEAL_BG, outline=TEAL_BD, width=max(1, sc(1.5)))
    draw_centered_text(d, 1057, 318, "Ready List  (Linked List)", mono(10.8, "Bold"), fill=TEAL_DARK)
    draw_pill(d, 1057, 362, "[ fd 10 : EPOLLIN ]", mono(10.2, "Bold"), fill=WHITE, outline=TEAL, text_color=TEAL_DARK, px=14, py=5)
    draw_centered_text(d, 1057, 406, "Return Ready Only : O(1)", mono(9.5, "Bold"), fill=TEAL_DARK)

    # Arrows inside Kernel Space
    draw_arrow(d, (526, 364), (594, 364), color=AMBER, width=2.0, dashed=True)
    draw_arrow(d, (822, 364), (898, 364), color=TEAL, width=2.2)

    # --- Cross-Boundary Syscall Arrows ---
    # epoll_ctl(ADD) down from Goroutines/netpoller to Interest List
    draw_arrow(d, (342, 190), (342, 292), color=BLUE, width=2.1)
    draw_pill(d, 444, 239, "epoll_ctl(ADD, fd 10)", mono(9.6, "Bold"), fill=BLUE_BG, outline=BLUE_BD, text_color=BLUE_DARK, px=10, py=3.5)

    # epoll_wait() up from Ready List to Go netpoller
    draw_arrow(d, (1057, 292), (1057, 190), color=GREEN, width=2.3)
    draw_pill(d, 930, 239, "epoll_wait() -> fd 10", mono(9.6, "Bold"), fill=GREEN_BG, outline=GREEN_BD, text_color=GREEN, px=10, py=3.5)

    save_retina(img, OUT / "epoll-and-go-netpoller.png", W, H)


# ============================================================
# 2. Standard read()/write() vs Zero-Copy splice() Proxy Relay
# ============================================================
def render_zerocopy() -> None:
    W, H = 1280, 470
    img = new_canvas(W, H)

    # Top Card: Standard read() + write() (y=24..224, h=200)
    shadow_box(img, 28, 24, 1224, 200, r=14)
    # Bottom Card: Zero-Copy splice() (y=246..446, h=200)
    shadow_box(img, 28, 246, 1224, 200, r=14)

    d = ImageDraw.Draw(img)

    # --- Top Card: Standard read() + write() ---
    d.rounded_rectangle((sc(42), sc(42), sc(48), sc(206)), radius=sc(3), fill=AMBER)
    draw_centered_text(d, 130, 108, "read + write", mono(12.5, "Bold"), fill=AMBER_DARK)
    draw_centered_text(d, 130, 132, "Standard Copy", mono(10, "SemiBold"), fill=INK_MUTED)

    # User / Kernel horizontal divider inside top card
    dashed_line(d, 214, 124, 1016, 124, color=SLATE_BD, width=1.4)
    d.text((sc(218), sc(108)), "User Space", font=mono(9, "Bold"), fill=INK_MUTED, anchor="lm")
    d.text((sc(218), sc(140)), "Kernel Space", font=mono(9, "Bold"), fill=INK_MUTED, anchor="lm")

    # Kernel Socket A (x=284..456, y=154..206)
    d.rounded_rectangle((sc(284), sc(154), sc(456), sc(206)), radius=sc(9), fill=BLUE_BG, outline=BLUE_BD, width=max(1, sc(1.4)))
    draw_centered_text(d, 370, 180, "Socket A Recv", mono(10.5, "Bold"), fill=BLUE_DARK)

    # User Space Buffer (x=520..732, y=44..98)
    d.rounded_rectangle((sc(520), sc(44), sc(732), sc(98)), radius=sc(9), fill=RED_BG, outline=RED_BD, width=max(1, sc(1.5)))
    draw_centered_text(d, 626, 71, "User Buffer (App)", mono(10.5, "Bold"), fill=RED_DARK)

    # Kernel Socket B (x=796..968, y=154..206)
    d.rounded_rectangle((sc(796), sc(154), sc(968), sc(206)), radius=sc(9), fill=BLUE_BG, outline=BLUE_BD, width=max(1, sc(1.4)))
    draw_centered_text(d, 882, 180, "Socket B Send", mono(10.5, "Bold"), fill=BLUE_DARK)

    # Copy 1: Socket A -> User Buffer (read)
    draw_arrow(d, (370, 152), (514, 76), color=RED, width=2.2)
    draw_pill(d, 412, 82, "1. read() Copy", mono(9.5, "Bold"), fill=RED_BG, outline=RED_BD, text_color=RED_DARK, px=8, py=3)

    # Copy 2: User Buffer -> Socket B (write)
    draw_arrow(d, (738, 76), (882, 152), color=RED, width=2.2)
    draw_pill(d, 840, 82, "2. write() Copy", mono(9.5, "Bold"), fill=RED_BG, outline=RED_BD, text_color=RED_DARK, px=8, py=3)

    # Right summary pills
    draw_pill(d, 1132, 98, "2 CPU Copies", mono(10.2, "Bold"), fill=RED_BG, outline=RED_BD, text_color=RED_DARK, px=12, py=5)
    draw_pill(d, 1132, 146, "4 Context Switches", mono(9.5, "SemiBold"), fill=AMBER_BG, outline=AMBER_BD, text_color=AMBER_DARK, px=9, py=4.5)

    # --- Bottom Card: Zero-Copy splice() ---
    d.rounded_rectangle((sc(42), sc(264), sc(48), sc(428)), radius=sc(3), fill=TEAL)
    draw_centered_text(d, 130, 330, "splice()", mono(13, "Bold"), fill=TEAL_DARK)
    draw_centered_text(d, 130, 354, "Zero-Copy", mono(10, "SemiBold"), fill=INK_MUTED)

    # User / Kernel horizontal divider inside bottom card
    dashed_line(d, 214, 342, 1016, 342, color=SLATE_BD, width=1.4)
    d.text((sc(218), sc(326)), "User Space", font=mono(9, "Bold"), fill=INK_MUTED, anchor="lm")
    d.text((sc(218), sc(358)), "Kernel Space", font=mono(9, "Bold"), fill=INK_MUTED, anchor="lm")

    # User Space control only badge (x=514..738, y=268..314)
    d.rounded_rectangle((sc(514), sc(268), sc(738), sc(314)), radius=sc(9), fill=SLATE_BG, outline=SLATE_BD, width=max(1, sc(1.3)))
    draw_centered_text(d, 626, 291, "App : splice() Control", mono(10, "SemiBold"), fill=INK_SUB)

    # Dashed control arrow down to Kernel Pipe
    draw_arrow(d, (626, 316), (626, 368), color=SLATE_BD, width=1.8, dashed=True)

    # Kernel Socket A (x=284..456, y=372..424)
    d.rounded_rectangle((sc(284), sc(372), sc(456), sc(424)), radius=sc(9), fill=TEAL_BG, outline=TEAL_BD, width=max(1, sc(1.4)))
    draw_centered_text(d, 370, 398, "Socket A Recv", mono(10.5, "Bold"), fill=TEAL_DARK)

    # Kernel Pipe (Page References) (x=526..726, y=372..424)
    d.rounded_rectangle((sc(526), sc(372), sc(726), sc(424)), radius=sc(9), fill=GREEN_BG, outline=GREEN_BD, width=max(1, sc(1.6)))
    draw_centered_text(d, 626, 390, "Kernel Pipe", mono(10.5, "Bold"), fill=GREEN)
    draw_centered_text(d, 626, 409, "Page Ref Only", mono(9, "SemiBold"), fill=INK_SUB)

    # Kernel Socket B (x=796..968, y=372..424)
    d.rounded_rectangle((sc(796), sc(372), sc(968), sc(424)), radius=sc(9), fill=TEAL_BG, outline=TEAL_BD, width=max(1, sc(1.4)))
    draw_centered_text(d, 882, 398, "Socket B Send", mono(10.5, "Bold"), fill=TEAL_DARK)

    # Direct in-kernel arrows
    draw_arrow(d, (460, 398), (522, 398), color=GREEN, width=2.4)
    draw_arrow(d, (730, 398), (792, 398), color=GREEN, width=2.4)

    # Right summary pills
    draw_pill(d, 1132, 320, "0 User Copies", mono(10.2, "Bold"), fill=GREEN_BG, outline=GREEN_BD, text_color=GREEN, px=12, py=5)
    draw_pill(d, 1132, 368, "Stays in Kernel", mono(9.5, "SemiBold"), fill=TEAL_BG, outline=TEAL_BD, text_color=TEAL_DARK, px=12, py=4.5)

    save_retina(img, OUT / "read-write-vs-zerocopy.png", W, H)


if __name__ == "__main__":
    render_epoll_netpoller()
    render_zerocopy()
    print("Rendered 2 epoll/Zero-Copy diagrams to", OUT)
