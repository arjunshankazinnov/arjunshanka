#!/usr/bin/env python3
"""
Create a layered PSD for the GCC AI Maturity poster.

- Editable Type layers for all copy
- Pixel layers for the glowing roadmap graphic, icons, and chrome
- Organized into Photoshop groups matching the design structure
"""

from __future__ import annotations

import math
import os
from pathlib import Path

import numpy as np
import photoshopapi as psapi
from PIL import Image, ImageDraw, ImageFilter, ImageFont

ROOT = Path(__file__).resolve().parent
OUTPUT_DIR = ROOT / "output"
ASSETS_DIR = ROOT / "assets"
OUTPUT_DIR.mkdir(parents=True, exist_ok=True)
ASSETS_DIR.mkdir(parents=True, exist_ok=True)

# Canvas — landscape poster with left copy / right roadmap
WIDTH = 1920
HEIGHT = 1080

# Brand colors
BLACK = (0, 0, 0, 255)
WHITE = (255, 255, 255, 255)
CYAN = (0, 163, 255, 255)  # #00A3FF
CYAN_SOFT = (100, 190, 255, 255)
CREDIT_BLUE = (140, 190, 230, 255)
DIVIDER = (40, 70, 100, 255)

# Photoshop text fill colors are [A, R, G, B] floats 0–1
ARGB_WHITE = [1.0, 1.0, 1.0, 1.0]
ARGB_CYAN = [1.0, 0.0, 163 / 255, 1.0]
ARGB_CREDIT = [1.0, 140 / 255, 190 / 255, 230 / 255]
ARGB_SOFT = [1.0, 100 / 255, 190 / 255, 1.0]

FONT_BOLD = "Arial-BoldMT"
FONT_REG = "ArialMT"

INTER_BOLD = "/usr/share/fonts/truetype/macos/Inter-Bold.ttf"
INTER_REG = "/usr/share/fonts/truetype/macos/Inter-Regular.ttf"
INTER_MED = "/usr/share/fonts/truetype/macos/Inter-Medium.ttf"


def load_font(path: str, size: int) -> ImageFont.FreeTypeFont:
    return ImageFont.truetype(path, size)


def rgba_to_channels(img: Image.Image) -> np.ndarray:
    """Convert RGBA PIL image to (4, H, W) uint8 for PhotoshopAPI."""
    arr = np.asarray(img.convert("RGBA"), dtype=np.uint8)
    # (H, W, 4) -> (4, H, W) in R, G, B, A order
    return np.transpose(arr, (2, 0, 1)).copy()


def solid_layer(color_rgb: tuple[int, int, int], name: str, w: int = WIDTH, h: int = HEIGHT) -> psapi.ImageLayer_8bit:
    data = np.zeros((3, h, w), dtype=np.uint8)
    data[0] = color_rgb[0]
    data[1] = color_rgb[1]
    data[2] = color_rgb[2]
    return psapi.ImageLayer_8bit(data, name, width=w, height=h, pos_x=0, pos_y=0)


def image_layer_from_rgba(
    img: Image.Image,
    name: str,
    canvas_x: int,
    canvas_y: int,
) -> psapi.ImageLayer_8bit:
    """
    Place an RGBA image so its top-left is at (canvas_x, canvas_y).

    PhotoshopAPI ImageLayer pos_x/pos_y are offsets of the layer *center*
    relative to the document center.
    """
    w, h = img.size
    data = rgba_to_channels(img)
    center_x = canvas_x + w / 2
    center_y = canvas_y + h / 2
    pos_x = center_x - WIDTH / 2
    pos_y = center_y - HEIGHT / 2
    return psapi.ImageLayer_8bit(
        data,
        name,
        width=w,
        height=h,
        pos_x=float(pos_x),
        pos_y=float(pos_y),
    )


def text_layer(
    name: str,
    text: str,
    *,
    font: str = FONT_REG,
    size: float = 24.0,
    color: list[float] | None = None,
    x: float = 80.0,
    y: float = 100.0,
    box_w: float = 0.0,
    box_h: float = 0.0,
) -> psapi.TextLayer_8bit:
    return psapi.TextLayer_8bit(
        name,
        text,
        font=font,
        font_size=size,
        fill_color=color or ARGB_WHITE,
        position_x=x,
        position_y=y,
        box_width=box_w,
        box_height=box_h,
    )


def style_substring(layer: psapi.TextLayer_8bit, full: str, substring: str, color: list[float], bold: bool = True) -> None:
    start = full.find(substring)
    if start < 0:
        return
    end = start + len(substring)
    rng = layer.style_range(start, end)
    rng.set_fill_color(color)
    if bold:
        rng.set_bold(True)


# ---------------------------------------------------------------------------
# Graphic builders
# ---------------------------------------------------------------------------

def roadmap_path_points() -> list[tuple[float, float]]:
    """
    Winding S-curve for the right-side roadmap.
    Coordinates are absolute canvas pixels.
    """
    pts = [
        (1120, 860),  # bottom — TALENT
        (1220, 780),
        (1380, 700),
        (1500, 620),  # TECHNOLOGY
        (1580, 540),
        (1480, 460),
        (1320, 400),  # STRATEGY
        (1220, 330),
        (1360, 260),
        (1520, 210),  # GOVERNANCE
        (1620, 150),
        (1720, 110),  # target
    ]
    return pts


def node_positions() -> list[tuple[str, float, float, str]]:
    """(label, cx, cy, icon_kind)"""
    return [
        ("TALENT", 1120, 860, "people"),
        ("TECHNOLOGY", 1500, 620, "atom"),
        ("STRATEGY", 1320, 400, "knight"),
        ("GOVERNANCE", 1520, 210, "building"),
    ]


def draw_smooth_curve(draw: ImageDraw.ImageDraw, points: list[tuple[float, float]], fill, width: int) -> None:
    """Draw a polyline with short segments approximating a smooth curve."""
    if len(points) < 2:
        return
    # Catmull-Rom-ish dense sampling via linear segments between midpoints
    dense: list[tuple[float, float]] = []
    for i in range(len(points) - 1):
        x0, y0 = points[i]
        x1, y1 = points[i + 1]
        steps = max(12, int(math.hypot(x1 - x0, y1 - y0) / 6))
        for s in range(steps):
            t = s / steps
            # slight ease for organic feel
            tt = t * t * (3 - 2 * t)
            dense.append((x0 + (x1 - x0) * tt, y0 + (y1 - y0) * tt))
    dense.append(points[-1])
    draw.line(dense, fill=fill, width=width, joint="curve")


def build_path_glow() -> Image.Image:
    img = Image.new("RGBA", (WIDTH, HEIGHT), (0, 0, 0, 0))
    draw = ImageDraw.Draw(img)
    pts = roadmap_path_points()
    draw_smooth_curve(draw, pts, (0, 120, 255, 180), 28)
    draw_smooth_curve(draw, pts, (0, 180, 255, 220), 14)
    img = img.filter(ImageFilter.GaussianBlur(18))
    return img


def build_path_line() -> Image.Image:
    img = Image.new("RGBA", (WIDTH, HEIGHT), (0, 0, 0, 0))
    draw = ImageDraw.Draw(img)
    pts = roadmap_path_points()
    draw_smooth_curve(draw, pts, (80, 200, 255, 255), 5)
    draw_smooth_curve(draw, pts, (180, 230, 255, 255), 2)
    return img


def build_path_particles() -> Image.Image:
    rng = np.random.default_rng(42)
    img = Image.new("RGBA", (WIDTH, HEIGHT), (0, 0, 0, 0))
    draw = ImageDraw.Draw(img)
    pts = roadmap_path_points()
    # Sample along path and scatter dots
    for i in range(len(pts) - 1):
        x0, y0 = pts[i]
        x1, y1 = pts[i + 1]
        for _ in range(18):
            t = float(rng.random())
            x = x0 + (x1 - x0) * t + float(rng.normal(0, 28))
            y = y0 + (y1 - y0) * t + float(rng.normal(0, 28))
            r = float(rng.uniform(1.2, 3.5))
            a = int(rng.integers(90, 220))
            draw.ellipse([x - r, y - r, x + r, y + r], fill=(0, 180, 255, a))
    img = img.filter(ImageFilter.GaussianBlur(0.6))
    return img


def draw_rotated_ellipse(
    base: Image.Image,
    cx: float,
    cy: float,
    rx: float,
    ry: float,
    angle: float,
    outline,
    width: int = 2,
) -> None:
    """Draw a rotated ellipse outline centered at (cx, cy)."""
    # Local tile large enough for the rotated ellipse
    pad = int(max(rx, ry) * 2 + width * 4 + 8)
    size = pad * 2
    tmp = Image.new("RGBA", (size, size), (0, 0, 0, 0))
    tdraw = ImageDraw.Draw(tmp)
    tdraw.ellipse(
        [pad - rx, pad - ry, pad + rx, pad + ry],
        outline=outline,
        width=width,
    )
    tmp = tmp.rotate(angle, resample=Image.BICUBIC, center=(pad, pad))
    base.alpha_composite(tmp, (int(cx - pad), int(cy - pad)))


def draw_icon_on(img: Image.Image, kind: str, cx: float, cy: float, scale: float = 1.0) -> None:
    draw = ImageDraw.Draw(img)
    c = (230, 245, 255, 255)
    if kind == "people":
        for dx, s in [(-17, 0.82), (0, 1.0), (17, 0.82)]:
            hx, hy = cx + dx * scale, cy - 8 * scale * s
            r = 6.5 * scale * s
            draw.ellipse([hx - r, hy - r, hx + r, hy + r], outline=c, width=2)
            body_w, body_h = 11 * s * scale, 14 * s * scale
            draw.arc(
                [hx - body_w, hy + r - 2, hx + body_w, hy + r - 2 + body_h * 2],
                start=200,
                end=340,
                fill=c,
                width=2,
            )
    elif kind == "atom":
        r = 20 * scale
        draw.ellipse([cx - 4, cy - 4, cx + 4, cy + 4], fill=c)
        for angle in (0, 60, 120):
            draw_rotated_ellipse(img, cx, cy, r, r * 0.38, angle, c, width=2)
    elif kind == "knight":
        # Chess knight silhouette (facing right)
        s = scale
        pts = [
            (cx - 10 * s, cy + 18 * s),
            (cx + 10 * s, cy + 18 * s),
            (cx + 10 * s, cy + 10 * s),
            (cx + 4 * s, cy + 10 * s),
            (cx + 8 * s, cy + 2 * s),
            (cx + 12 * s, cy - 4 * s),
            (cx + 6 * s, cy - 8 * s),
            (cx + 10 * s, cy - 14 * s),
            (cx + 2 * s, cy - 18 * s),
            (cx - 6 * s, cy - 14 * s),
            (cx - 10 * s, cy - 6 * s),
            (cx - 14 * s, cy - 2 * s),
            (cx - 8 * s, cy - 2 * s),
            (cx - 10 * s, cy + 6 * s),
            (cx - 10 * s, cy + 18 * s),
        ]
        draw.line(pts, fill=c, width=2, joint="curve")
        draw.ellipse([cx - 2 * s, cy - 12 * s, cx + 2 * s, cy - 8 * s], fill=c)  # eye
    elif kind == "building":
        top = cy - 14 * scale
        base_y = cy + 16 * scale
        left = cx - 18 * scale
        right = cx + 18 * scale
        draw.line(
            [(cx, top - 8 * scale), (left - 3, top + 2 * scale), (right + 3, top + 2 * scale), (cx, top - 8 * scale)],
            fill=c,
            width=2,
        )
        draw.rectangle([left, top + 2 * scale, right, base_y - 4 * scale], outline=c, width=2)
        for i in range(4):
            x = left + 5 * scale + i * 8 * scale
            draw.line([(x, top + 5 * scale), (x, base_y - 6 * scale)], fill=c, width=2)
        draw.rectangle([left - 4 * scale, base_y - 4 * scale, right + 4 * scale, base_y], outline=c, width=2)


def build_nodes_layer() -> Image.Image:
    img = Image.new("RGBA", (WIDTH, HEIGHT), (0, 0, 0, 0))
    glow = Image.new("RGBA", (WIDTH, HEIGHT), (0, 0, 0, 0))
    gdraw = ImageDraw.Draw(glow)
    draw = ImageDraw.Draw(img)
    for _label, cx, cy, kind in node_positions():
        r = 44
        gdraw.ellipse([cx - r - 12, cy - r - 12, cx + r + 12, cy + r + 12], fill=(0, 140, 255, 100))
        draw.ellipse([cx - r, cy - r, cx + r, cy + r], outline=(0, 190, 255, 255), width=3)
        draw.ellipse([cx - r + 5, cy - r + 5, cx + r - 5, cy + r - 5], outline=(140, 220, 255, 160), width=1)
        draw_icon_on(img, kind, cx, cy, scale=1.05)
    glow = glow.filter(ImageFilter.GaussianBlur(12))
    return Image.alpha_composite(glow, img)


def build_target() -> Image.Image:
    img = Image.new("RGBA", (WIDTH, HEIGHT), (0, 0, 0, 0))
    glow = Image.new("RGBA", (WIDTH, HEIGHT), (0, 0, 0, 0))
    cx, cy = 1720, 110
    gdraw = ImageDraw.Draw(glow)
    draw = ImageDraw.Draw(img)
    gdraw.ellipse([cx - 75, cy - 75, cx + 75, cy + 75], fill=(0, 150, 255, 110))
    for r, w in [(50, 3), (34, 2), (18, 2)]:
        draw.ellipse([cx - r, cy - r, cx + r, cy + r], outline=(0, 200, 255, 255), width=w)
    draw.ellipse([cx - 5, cy - 5, cx + 5, cy + 5], fill=(210, 240, 255, 255))
    # arrow striking the bullseye from below
    draw.polygon(
        [
            (cx - 2, cy + 46),
            (cx + 2, cy + 46),
            (cx + 2, cy + 10),
            (cx + 11, cy + 18),
            (cx, cy - 4),
            (cx - 11, cy + 18),
            (cx - 2, cy + 10),
        ],
        fill=(190, 235, 255, 255),
    )
    glow = glow.filter(ImageFilter.GaussianBlur(14))
    return Image.alpha_composite(glow, img)


def build_footer_divider() -> Image.Image:
    img = Image.new("RGBA", (WIDTH, HEIGHT), (0, 0, 0, 0))
    draw = ImageDraw.Draw(img)
    y = 980
    draw.line([(80, y), (WIDTH - 80, y)], fill=DIVIDER, width=2)
    return img


def build_email_icon() -> Image.Image:
    # small circular envelope icon near footer
    size = 56
    img = Image.new("RGBA", (size, size), (0, 0, 0, 0))
    draw = ImageDraw.Draw(img)
    draw.ellipse([0, 0, size - 1, size - 1], fill=(0, 140, 230, 255))
    # envelope
    m = 14
    draw.rectangle([m, m + 4, size - m, size - m - 2], outline=WHITE, width=2)
    draw.line([(m, m + 4), (size // 2, size // 2 + 2), (size - m, m + 4)], fill=WHITE, width=2)
    return img


def save_asset(img: Image.Image, name: str) -> Path:
    path = ASSETS_DIR / name
    img.save(path)
    return path


# ---------------------------------------------------------------------------
# PSD assembly
# ---------------------------------------------------------------------------

def build_psd() -> Path:
    document = psapi.LayeredFile_8bit(psapi.enum.ColorMode.rgb, WIDTH, HEIGHT)

    # --- Background ---
    bg = solid_layer((0, 0, 0), "Background")
    document.add_layer(bg)

    # --- Graphic Roadmap group ---
    roadmap_group = psapi.GroupLayer_8bit("Graphic Roadmap", is_collapsed=False)

    path_glow = build_path_glow()
    path_line = build_path_line()
    particles = build_path_particles()
    nodes = build_nodes_layer()
    target = build_target()

    save_asset(path_glow, "path_glow.png")
    save_asset(path_line, "path_line.png")
    save_asset(particles, "path_particles.png")
    save_asset(nodes, "nodes.png")
    save_asset(target, "target.png")

    # Add bottom-up within group so topmost is last added? In PSAPI, add order
    # follows document stack: later additions appear above. Groups: last added child is top.
    for name, img in [
        ("Path Glow", path_glow),
        ("Path Line", path_line),
        ("Path Particles", particles),
        ("Maturity Nodes", nodes),
        ("Target", target),
    ]:
        layer = image_layer_from_rgba(img, name, 0, 0)
        roadmap_group.add_layer(document, layer)

    # Node labels as editable text (below each node)
    label_font_size = 14.0
    for label, cx, cy, _kind in node_positions():
        # baseline roughly under the circle
        tx = cx - (len(label) * label_font_size * 0.32)
        ty = cy + 62
        lbl = text_layer(
            f"Label — {label}",
            label,
            font=FONT_BOLD,
            size=label_font_size,
            color=ARGB_WHITE,
            x=tx,
            y=ty,
            box_w=160,
            box_h=30,
        )
        roadmap_group.add_layer(document, lbl)

    document.add_layer(roadmap_group)

    # --- Text Content group ---
    text_group = psapi.GroupLayer_8bit("Text Content", is_collapsed=False)

    # Headline — two editable layers to match the poster line break / color split
    headline_l1 = text_layer(
        "Headline Line 1",
        "Where does your GCC stand on",
        font=FONT_BOLD,
        size=44.0,
        color=ARGB_WHITE,
        x=80,
        y=100,
        box_w=920,
        box_h=60,
    )
    text_group.add_layer(document, headline_l1)

    headline_l2 = text_layer(
        "Headline Line 2 — AI maturity?",
        "AI maturity?",
        font=FONT_BOLD,
        size=44.0,
        color=ARGB_CYAN,
        x=80,
        y=155,
        box_w=500,
        box_h=60,
    )
    text_group.add_layer(document, headline_l2)

    # Large statistic
    stat = text_layer(
        "Statistic — 70%",
        "70%",
        font=FONT_BOLD,
        size=170.0,
        color=ARGB_CYAN,
        x=80,
        y=380,
        box_w=520,
        box_h=220,
    )
    text_group.add_layer(document, stat)

    # Stat supporting line
    roadmap_line = "of GCCs already have an AI roadmap."
    roadmap_layer = text_layer(
        "Statistic Subtext",
        roadmap_line,
        font=FONT_REG,
        size=28.0,
        color=ARGB_WHITE,
        x=80,
        y=450,
        box_w=820,
        box_h=50,
    )
    style_substring(roadmap_layer, roadmap_line, "AI roadmap.", ARGB_CYAN, bold=True)
    text_group.add_layer(document, roadmap_layer)

    # Description with cyan keywords
    desc = "Leading GCCs are aligning strategy, talent, technology, and governance to drive AI at scale."
    desc_layer = text_layer(
        "Description",
        desc,
        font=FONT_REG,
        size=24.0,
        color=ARGB_WHITE,
        x=80,
        y=580,
        box_w=860,
        box_h=120,
    )
    for word in ("strategy", "talent", "technology", "governance"):
        idx = desc.find(word)
        if idx >= 0:
            rng = desc_layer.style_range(idx, idx + len(word))
            rng.set_fill_color(ARGB_CYAN)
            rng.set_bold(True)
    text_group.add_layer(document, desc_layer)

    # Study credit
    credit = "Owning the AI Agenda: GCC AI Maturity Study | J.P. Morgan + Zinnov + Tiger Analytics"
    credit_layer = text_layer(
        "Study Credit",
        credit,
        font=FONT_REG,
        size=14.0,
        color=ARGB_CREDIT,
        x=80,
        y=910,
        box_w=920,
        box_h=40,
    )
    text_group.add_layer(document, credit_layer)

    document.add_layer(text_group)

    # --- Footer group ---
    footer_group = psapi.GroupLayer_8bit("Footer", is_collapsed=False)

    divider = build_footer_divider()
    save_asset(divider, "footer_divider.png")
    footer_group.add_layer(document, image_layer_from_rgba(divider, "Footer Divider", 0, 0))

    email_icon = build_email_icon()
    save_asset(email_icon, "email_icon.png")
    footer_group.add_layer(document, image_layer_from_rgba(email_icon, "Email Icon", 80, 1000))

    footer_text = "Is your organization AI-ready? Talk to our team at: info@zinnov.com"
    footer_layer = text_layer(
        "Footer Contact",
        footer_text,
        font=FONT_REG,
        size=18.0,
        color=ARGB_WHITE,
        x=150,
        y=1038,
        box_w=1000,
        box_h=40,
    )
    style_substring(footer_layer, footer_text, "info@zinnov.com", ARGB_CYAN, bold=True)
    footer_group.add_layer(document, footer_layer)

    document.add_layer(footer_group)

    out_path = OUTPUT_DIR / "GCC_AI_Maturity_Poster.psd"
    document.write(str(out_path))
    return out_path


def build_preview_png(psd_path: Path) -> Path:
    """
    Composite a visual preview approximating the poster for review.
    (PhotoshopAPI does not embed a merged image; we rebuild from assets + PIL text.)
    """
    canvas = Image.new("RGBA", (WIDTH, HEIGHT), BLACK)

    for name in ("path_glow.png", "path_line.png", "path_particles.png", "nodes.png", "target.png", "footer_divider.png"):
        layer = Image.open(ASSETS_DIR / name).convert("RGBA")
        canvas = Image.alpha_composite(canvas, layer)

    email = Image.open(ASSETS_DIR / "email_icon.png").convert("RGBA")
    canvas.paste(email, (80, 1000), email)

    draw = ImageDraw.Draw(canvas)
    bold44 = load_font(INTER_BOLD, 44)
    bold170 = load_font(INTER_BOLD, 170)
    reg28 = load_font(INTER_REG, 28)
    bold28 = load_font(INTER_BOLD, 28)
    reg24 = load_font(INTER_REG, 24)
    bold24 = load_font(INTER_BOLD, 24)
    reg14 = load_font(INTER_REG, 14)
    reg18 = load_font(INTER_REG, 18)
    bold18 = load_font(INTER_BOLD, 18)
    bold14 = load_font(INTER_BOLD, 14)

    draw.text((80, 58), "Where does your GCC stand on", font=bold44, fill=WHITE)
    draw.text((80, 112), "AI maturity?", font=bold44, fill=CYAN)

    draw.text((80, 220), "70%", font=bold170, fill=CYAN)

    s1 = "of GCCs already have an "
    s2 = "AI roadmap."
    draw.text((80, 420), s1, font=reg28, fill=WHITE)
    draw.text((80 + draw.textlength(s1, font=reg28), 420), s2, font=bold28, fill=CYAN)

    desc_parts = [
        ("Leading GCCs are aligning ", WHITE, reg24),
        ("strategy", CYAN, bold24),
        (", ", WHITE, reg24),
        ("talent", CYAN, bold24),
        (", ", WHITE, reg24),
        ("technology", CYAN, bold24),
        (", and ", WHITE, reg24),
        ("governance", CYAN, bold24),
        (" to drive AI at scale.", WHITE, reg24),
    ]
    x, y = 80, 540
    max_w = 860
    for text, color, font in desc_parts:
        tw = draw.textlength(text, font=font)
        if x + tw > 80 + max_w and text.strip():
            x = 80
            y += 34
        draw.text((x, y), text, font=font, fill=color)
        x += tw

    credit = "Owning the AI Agenda: GCC AI Maturity Study | J.P. Morgan + Zinnov + Tiger Analytics"
    draw.text((80, 890), credit, font=reg14, fill=CREDIT_BLUE)

    for label, cx, cy, _ in node_positions():
        bbox = draw.textbbox((0, 0), label, font=bold14)
        tw = bbox[2] - bbox[0]
        draw.text((cx - tw / 2, cy + 52), label, font=bold14, fill=WHITE)

    f1 = "Is your organization AI-ready? Talk to our team at: "
    f2 = "info@zinnov.com"
    draw.text((150, 1015), f1, font=reg18, fill=WHITE)
    draw.text((150 + draw.textlength(f1, font=reg18), 1015), f2, font=bold18, fill=CYAN)

    preview = OUTPUT_DIR / "GCC_AI_Maturity_Poster_preview.png"
    canvas.convert("RGB").save(preview, quality=95)
    return preview


def validate_psd(psd_path: Path) -> None:
    from psd_tools import PSDImage

    psd = PSDImage.open(str(psd_path))
    print(f"PSD: {psd_path}")
    print(f"Size: {psd.width}x{psd.height}, mode={psd.color_mode}")
    print("Layer tree:")

    def walk(layers, indent=0):
        for layer in layers:
            kind = getattr(layer, "kind", type(layer).__name__)
            name = layer.name.replace("\x00", "")
            extra = ""
            if kind == "type":
                extra = f' text={layer.text!r}'
            print(f"{'  ' * indent}- [{kind}] {name}{extra}")
            if hasattr(layer, "__iter__") and kind == "group":
                walk(list(layer), indent + 1)

    walk(list(psd))


def main() -> None:
    psd_path = build_psd()
    preview = build_preview_png(psd_path)
    validate_psd(psd_path)
    print(f"\nWrote PSD: {psd_path} ({psd_path.stat().st_size:,} bytes)")
    print(f"Wrote preview: {preview}")


if __name__ == "__main__":
    main()
