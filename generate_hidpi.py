#!/usr/bin/env python3
"""Render the theme's artwork at a chosen scale from the 1x design in src/.

The 1x design is flat-colour geometry -- solid title bands, rounded-rectangle
button backgrounds and 8x8 glyphs -- with its anti-aliasing baked into RGB
values. Resampling it only smears those edges, so at 1.5x and 2x each asset is
redrawn from the metrics in geometry.py and rasterised with 8x supersampling.
At 1x the design is reused as it is, apart from the top corners, which are
redrawn to match the bottom corners generate_borders.py produces.

One constraint drives the colour handling: img2xpm.py maps every pixel
with alpha < 127 to "None", so the XPM output cannot carry partial
transparency. Edge coverage is therefore baked into RGB against the
colour that sits underneath (the title band under a button background,
the button background under a glyph), which is what the 1x artwork does
as well.

Usage: generate_hidpi.py <scale> <src_dir> <dest_dir>
"""

import argparse
import os
import re
import shutil

from PIL import Image, ImageDraw

from geometry import (BUTTON_RADIUS, EDGE_WIDTH, GLYPH_STROKE,
                      WINDOW_CORNER_RADIUS, at_scale)

SS = 8                 # supersampling factor for rebuilt shapes
# Gradients are quantised to this many levels so img2xpm.py stays on its
# one-character colour codes (62 max).
LEVELS = 32

FALLBACK_DARK = (48, 48, 48, 255)
FALLBACK_LIGHT = (255, 255, 255, 255)


# --------------------------------------------------------------------------
# helpers
# --------------------------------------------------------------------------

def size_at(im, scale):
    return max(1, round(im.width * scale)), max(1, round(im.height * scale))


def opaque_items(im):
    counts = im.getcolors(maxcolors=1 << 22) or []
    items = [(n, c) for n, c in counts if c[3] > 200]
    items.sort(key=lambda t: -t[0])
    return items


def dominant(im):
    items = opaque_items(im)
    return items[0][1] if items else (0, 0, 0, 255)


def supersample_mask(w, h, painter):
    big = Image.new("L", (w * SS, h * SS), 0)
    painter(ImageDraw.Draw(big), SS)
    return big.resize((w, h), Image.BOX)


def bake(mask, color, beneath, threshold=127):
    """Composite `color` over `beneath` by mask coverage, then make alpha
    binary so the result survives the XPM conversion unchanged.

    The threshold is the complement of img2xpm.py, which drops every pixel
    with alpha < 127. Using "any coverage above zero" here instead would
    turn the 1/64 fringe of the supersampled edge into solid pixels and
    grow every shape by roughly one pixel."""
    layer = Image.new("RGBA", mask.size, color)
    base = Image.new("RGBA", mask.size, beneath)
    out = Image.composite(layer, base, mask)
    out.putalpha(mask.point(lambda v: 255 if v >= threshold else 0))
    return out


# --------------------------------------------------------------------------
# per-asset rebuilders
# --------------------------------------------------------------------------

def rebuild_title(im, scale):
    """Solid horizontal bands: every source row keeps its colour and just
    gains proportionally more rows."""
    nw, nh = size_at(im, scale)
    out = Image.new("RGBA", (nw, nh), (0, 0, 0, 0))
    d = ImageDraw.Draw(out)
    for y in range(im.height):
        y0 = round(y * nh / im.height)
        y1 = round((y + 1) * nh / im.height)
        if y1 > y0:
            d.rectangle([0, y0, nw - 1, y1 - 1], fill=im.getpixel((0, y)))
    return out


def title_band_color(im):
    """The colour the title band shows in its middle -- what a button
    background is composited over."""
    return im.getpixel((im.width // 2, im.height // 2))


def rebuild_bg(im, scale, beneath):
    nw, nh = size_at(im, scale)
    color = dominant(im)
    r = at_scale(BUTTON_RADIUS, scale)

    def painter(d, ss):
        d.rounded_rectangle([0, 0, nw * ss - 1, nh * ss - 1],
                            radius=r * ss, fill=255)

    return bake(supersample_mask(nw, nh, painter), color, beneath)


def rebuild_corner(im, scale):
    """Top-right corner of a window: a rectangle with its top-right corner
    rounded, wearing the edge colour in a 1 px ring and the titlebar's darker
    band along the bottom.

    The left edge is left un-inset because it butts against the tiled title
    artwork; drawing an edge there would put a seam through the middle of the
    titlebar."""
    nw, nh = size_at(im, scale)
    fill = im.getpixel((0, im.height // 2))
    edge = im.getpixel((im.width - 1, im.height // 2))
    top = im.getpixel((0, 0))
    bottom = im.getpixel((0, im.height - 1))
    rr = at_scale(WINDOW_CORNER_RADIUS, scale)
    # The ring and the bottom band follow the same scale as the frame in
    # generate_borders.py, so the frame stays an even width all the way round.
    inset = max(1, at_scale(EDGE_WIDTH, scale))

    def shape(d, ss, depth):
        i = round(depth * ss)
        # Shrinking the radius along with the depth keeps the edge ring an
        # even width all the way around the arc.
        radius = max(rr - depth, 0) * ss
        x1 = nw * ss - 1 - i
        y1 = nh * ss - 1 - i
        radius = min(radius, x1)
        d.rectangle([0, i, x1 - radius, y1], fill=255)
        if radius > 0:
            d.rectangle([x1 - radius, i + radius, x1, y1], fill=255)
            d.pieslice([x1 - 2 * radius, i, x1, i + 2 * radius], 270, 360, fill=255)

    outer = supersample_mask(nw, nh, lambda d, ss: shape(d, ss, 0))
    inner = supersample_mask(nw, nh, lambda d, ss: shape(d, ss, inset))

    # The ring takes the edge colour; pixels on the arc blend towards the
    # fill, which is what the source artwork shows (its edge pixels sit between
    # the edge and fill values). Blending towards transparency instead would
    # darken the light theme's arc into a visible grey halo.
    out = bake(outer, edge, fill)
    fill_layer = Image.new("RGBA", (nw, nh), fill)
    fill_layer.putalpha(inner.point(lambda v: 255 if v >= 127 else 0))
    out = Image.alpha_composite(out, fill_layer)

    # Recolour the top and bottom rows without disturbing the alpha channel:
    # drawing over the rounded-away area would fill it back in.
    alpha = out.getchannel("A")
    d = ImageDraw.Draw(out)
    d.rectangle([0, 0, nw - 1, inset - 1], fill=top)
    d.rectangle([0, nh - inset, nw - 1, nh - 1], fill=bottom)
    out.putalpha(alpha)
    return out


def coverage_map(im, color, beneath):
    """Recover per-pixel coverage from artwork whose anti-aliasing is baked
    into RGB.

    img2xpm.py cannot store partial alpha, so the 1x glyphs mark every pixel
    they touch with alpha 255 and encode the coverage as a blend towards the
    colour underneath. Recovering that number gives a continuous image that
    can be resampled, which a redrawn shape cannot reproduce: the source X
    fades from 255 through 211 to 83 across three pixels, not from solid to
    nothing."""
    cov = Image.new("L", im.size, 0)
    px = cov.load()
    span = color[0] - beneath[0]
    for y in range(im.height):
        for x in range(im.width):
            r, g, b, a = im.getpixel((x, y))
            if a == 0:
                continue
            if span:
                c = (r - beneath[0]) / span
            else:
                c = 1.0 if r >= color[0] else 0.0
            px[x, y] = max(0, min(255, round(c * 255)))
    return cov


def rebuild_glyph(im, scale, kind, beneath):
    """Flat-frame glyphs (minimize/maximize/unmaximize) are pure rectangles,
    so they are redrawn for sharp edges. The close glyph is not: its whole
    appearance lives in the baked coverage gradient, so that one is resampled.
    """
    nw, nh = size_at(im, scale)
    color = dominant(im)
    sx = nw / im.width
    sy = nh / im.height

    if kind == "close":
        cov = coverage_map(im, color, beneath)
        alpha = cov.resize((nw, nh), Image.LANCZOS)
        alpha = alpha.point(lambda v: 255 if v >= 4 else 0)
        # Lanczos on a 8x8 source produces ~100 distinct levels, which pushes
        # img2xpm.py onto its two-character colour codes. Quantising to 32
        # levels keeps the single-character path (the 1x art only uses 23
        # colours) and is far below the visible banding threshold here.
        big = cov.resize((nw, nh), Image.LANCZOS)
        big = big.point(lambda v: round(v * LEVELS / 255) * 255 // LEVELS)
        out = Image.composite(Image.new("RGBA", (nw, nh), color),
                              Image.new("RGBA", (nw, nh), beneath), big)
        # Keep every pixel the glyph actually touches, exactly as the 1x
        # artwork does; the gradient itself lives in the RGB values.
        out.putalpha(alpha)
        return out

    box = im.getchannel("A").getbbox() or (0, 0, im.width, im.height)
    b = (box[0] * sx, box[1] * sy, box[2] * sx, box[3] * sy)
    if kind == "minimize":
        def painter(d, ss):
            d.rectangle([round(b[0] * ss), round(b[1] * ss),
                         round(b[2] * ss) - 1, round(b[3] * ss) - 1],
                        fill=255)
    else:
        stroke = max(1, at_scale(GLYPH_STROKE, scale))

        def painter(d, ss):
            x0, y0 = round(b[0] * ss), round(b[1] * ss)
            x1, y1 = round(b[2] * ss) - 1, round(b[3] * ss) - 1
            d.rectangle([x0, y0, x1, y1], fill=255)
            ix0, iy0 = x0 + stroke * ss, y0 + stroke * ss
            ix1, iy1 = x1 - stroke * ss, y1 - stroke * ss
            if ix1 > ix0 and iy1 > iy0:
                d.rectangle([ix0, iy0, ix1, iy1], fill=0)

    return bake(supersample_mask(nw, nh, painter), color, beneath)


def rebuild_transparent(im, scale):
    nw, nh = size_at(im, scale)
    return Image.new("RGBA", (nw, nh), (0, 0, 0, 0))


# --------------------------------------------------------------------------
# themerc
# --------------------------------------------------------------------------

NUMERIC_KEYS = (
    "button_offset", "button_spacing", "frame_border_top", "maximized_offset",
    "title_horizontal_offset", "title_vertical_offset_active",
    "title_vertical_offset_inactive", "shadow_delta_height",
    "shadow_delta_width", "shadow_delta_x", "shadow_delta_y",
)


def write_themerc(src, dest, scale):
    if abs(scale - 1.0) < 1e-9:
        shutil.copy(src, dest)
        return
    with open(src) as fh, open(dest, "w") as out:
        for line in fh:
            stripped = line.rstrip("\n")
            key, sep, value = stripped.partition("=")
            if sep and key in NUMERIC_KEYS:
                try:
                    # Round half up, matching scale_px() in build.sh.
                    out.write("%s=%d\n" % (key, int(float(value) * scale + 0.5)))
                    continue
                except ValueError:
                    pass
            out.write(stripped + "\n")


# --------------------------------------------------------------------------
# main
# --------------------------------------------------------------------------

ASSET_RE = re.compile(
    r"^(?P<variant>dark|light)_(?P<state>active|inactive)_"
    r"(?P<rest>.+)\.png$")
GLYPH_RE = re.compile(r"^button_(?P<kind>close|maximize|minimize|unmaximize)_fg$")


def classify(rest):
    if rest == "title":
        return "title", None
    if rest == "topright":
        return "corner", None
    match = GLYPH_RE.match(rest)
    if match:
        return "glyph", match.group("kind")
    if rest.startswith("button_") and rest.endswith("_bg"):
        return "bg", None
    return None, None


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("scale", type=float)
    ap.add_argument("src")
    ap.add_argument("dest")
    args = ap.parse_args()

    scale = args.scale
    os.makedirs(args.dest, exist_ok=True)
    names = sorted(n for n in os.listdir(args.src) if n.endswith(".png"))

    # Pass 1: learn the colour stack (title band -> button background).
    title_fill = {}
    bg_fill = {}
    for name in names:
        im = Image.open(os.path.join(args.src, name)).convert("RGBA")
        if name == "transparent.png":
            continue
        match = ASSET_RE.match(name)
        if not match:
            continue
        key = (match.group("variant"), match.group("state"))
        kind, _ = classify(match.group("rest"))
        if kind == "title":
            title_fill[key] = title_band_color(im)
        elif kind == "bg" and match.group("rest") == "button_default_bg":
            bg_fill[key] = dominant(im)

    if scale == 1.0:
        for name in names:
            match = ASSET_RE.match(name)
            kind = classify(match.group("rest"))[0] if match else None
            if kind == "corner":
                # The one asset that has to agree with a tile this script
                # never sees: the bottom corners drawn by generate_borders.py.
                # Both read WINDOW_CORNER_RADIUS, but copying the 1x artwork
                # would keep its hand-drawn arc and leave the window a pixel
                # rounder on top than underneath.
                im = Image.open(os.path.join(args.src, name)).convert("RGBA")
                rebuild_corner(im, scale).save(os.path.join(args.dest, name), "PNG")
            else:
                shutil.copy(os.path.join(args.src, name),
                            os.path.join(args.dest, name))
    else:
        for name in names:
            path = os.path.join(args.src, name)
            im = Image.open(path).convert("RGBA")
            if name == "transparent.png":
                out = rebuild_transparent(im, scale)
            else:
                match = ASSET_RE.match(name)
                if not match:
                    continue
                key = (match.group("variant"), match.group("state"))
                kind, detail = classify(match.group("rest"))
                if kind == "title":
                    out = rebuild_title(im, scale)
                elif kind == "corner":
                    out = rebuild_corner(im, scale)
                elif kind == "bg":
                    beneath = title_fill.get(
                        key, FALLBACK_DARK if key[0] == "dark" else FALLBACK_LIGHT)
                    out = rebuild_bg(im, scale, beneath)
                elif kind == "glyph":
                    beneath = bg_fill.get(
                        key, FALLBACK_DARK if key[0] == "dark" else FALLBACK_LIGHT)
                    out = rebuild_glyph(im, scale, detail, beneath)
                else:
                    continue
            out.save(os.path.join(args.dest, name), "PNG")

    for variant in ("dark", "light"):
        src = os.path.join(args.src, "%s_themerc" % variant)
        if os.path.exists(src):
            write_themerc(src, os.path.join(args.dest, "%s_themerc" % variant), scale)

    print("generated %d assets at scale %s -> %s" % (len(names), scale, args.dest))


if __name__ == "__main__":
    main()
