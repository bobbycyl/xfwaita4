import math
import os
import sys

from PIL import Image

from geometry import (BORDER_WIDTH, BOTTOM_CORNER_RADIUS, CORNER_SPAN,
                      EDGE_WIDTH, at_scale)

DARK = 0
LIGHT = 1

ACTIVE = 0
INACTIVE = 1

DARK_ACTIVE_BORDER = (62, 62, 62, 255)
DARK_INACTIVE_BORDER = DARK_ACTIVE_BORDER
DARK_ACTIVE_PADDING = (53, 53, 53, 255)
DARK_INACTIVE_PADDING = DARK_ACTIVE_PADDING
# Frame thickness per variant. Both start at the shared metric and stay
# separate names so one variant can be slimmed without touching the other --
# setting these to EDGE_WIDTH gives the borderless look.
DARK_BORDER_WIDTH = BORDER_WIDTH

LIGHT_ACTIVE_BORDER = (255, 255, 255, 255)
LIGHT_INACTIVE_BORDER = LIGHT_ACTIVE_BORDER
LIGHT_ACTIVE_PADDING = (246, 245, 244, 255)
LIGHT_INACTIVE_PADDING = LIGHT_ACTIVE_PADDING
LIGHT_BORDER_WIDTH = BORDER_WIDTH

CORNER_SS = 16  # supersampling factor used to resolve the corner arc

def border_width(variant, scale):
    base = DARK_BORDER_WIDTH if (variant == DARK) else LIGHT_BORDER_WIDTH
    return max(1, at_scale(base, scale))

def border_px(scale):
    return max(1, at_scale(EDGE_WIDTH, scale))

def corner_span(scale):
    return max(4, at_scale(CORNER_SPAN, scale))

def parse_args():
    """--scale <factor> and --dest <dir>, both optional so the plain
    no-argument invocation keeps generating the 1x borders into gen/."""
    scale = 1.0
    dest = "gen/"
    args = sys.argv[1:]
    i = 0
    while i < len(args):
        if args[i] == "--scale" and i + 1 < len(args):
            scale = float(args[i + 1])
            i += 2
        elif args[i] == "--dest" and i + 1 < len(args):
            dest = args[i + 1]
            i += 2
        else:
            i += 1
    return scale, dest

def main():
    scale, dest = parse_args()
    generate_and_save(DARK, scale, dest)
    generate_and_save(LIGHT, scale, dest)

def generate_and_save(variant, scale=1.0, dest="gen/"):
    # Generate
    active_bottom = generate_bottom(variant, ACTIVE, scale)
    inactive_bottom = generate_bottom(variant, INACTIVE, scale)

    active_bottom_right = generate_bottom_right(variant, ACTIVE, scale)
    inactive_bottom_right = generate_bottom_right(variant, INACTIVE, scale)

    active_bottom_left = flip_horizontally(active_bottom_right)
    inactive_bottom_left = flip_horizontally(inactive_bottom_right)

    active_right = generate_right(variant, ACTIVE, scale)
    inactive_right = generate_right(variant, INACTIVE, scale)

    active_left = flip_horizontally(active_right)
    inactive_left = flip_horizontally(inactive_right)

    # Save
    if dest and not dest.endswith("/"):
        dest = dest + "/"
    os.makedirs(dest, exist_ok=True)

    variant_str = "dark"
    if (variant == LIGHT): variant_str = "light"
    
    save_image(active_bottom, dest + variant_str + "_active_bottom.png")
    save_image(inactive_bottom, dest + variant_str + "_inactive_bottom.png")

    save_image(active_right, dest + variant_str + "_active_right.png")
    save_image(inactive_right, dest + variant_str + "_inactive_right.png")

    save_image(active_left, dest + variant_str + "_active_left.png")
    save_image(inactive_left, dest + variant_str + "_inactive_left.png")

    save_image(active_bottom_right, dest + variant_str + "_active_bottom_right.png")
    save_image(inactive_bottom_right, dest + variant_str + "_inactive_bottom_right.png")

    save_image(active_bottom_left, dest + variant_str + "_active_bottom_left.png")
    save_image(inactive_bottom_left, dest + variant_str + "_inactive_bottom_left.png")

def save_image(pixels, fpath):
    rows = len(pixels)
    cols = len(pixels[0])
    image = Image.new("RGBA", (cols, rows))
    image_pixels = image.load()
    for row in range(rows):
        for col in range(cols):
            image_pixels[col, row] = pixels[row][col]
    image.save(fpath, "PNG")

def colors_for(variant, mode):
    if (variant == DARK):
        if (mode == ACTIVE):
            return DARK_ACTIVE_BORDER, DARK_ACTIVE_PADDING
        else: # inactive
            return DARK_INACTIVE_BORDER, DARK_INACTIVE_PADDING
    else: # light
        if (mode == ACTIVE):
            return LIGHT_ACTIVE_BORDER, LIGHT_ACTIVE_PADDING
        else: # inactive
            return LIGHT_INACTIVE_BORDER, LIGHT_INACTIVE_PADDING

def generate_bottom(variant, mode, scale=1.0):
    width = border_width(variant, scale)
    border, padding = colors_for(variant, mode)
    edge = min(border_px(scale), width)
    return [[padding] for row in range(width - edge)] + [[border] for row in range(edge)]

def corner_depth(x, y, span, radius):
    """Distance from a point to the inside of a bottom-right corner; positive
    values are inside the shape. Continuous coordinates in 0..span.

    A radius of zero describes a right angle, which is why the squared-corner
    design needs no branch of its own."""
    if radius <= 0:
        return min(span - x, span - y)
    cx = cy = span - radius
    if x > cx and y > cy:
        return radius - math.hypot(x - cx, y - cy)
    return min(span - x, span - y)

def generate_bottom_right(variant, mode, scale=1.0):
    """Bottom-right corner: an L-shaped frame, square by design.

    The outer corner is drawn from BOTTOM_CORNER_RADIUS, which the Adwaita
    look leaves at zero -- a window touches a dock or a screen edge far more
    often than it floats, so only the top of the window is rounded. Raising
    it rounds the bottom corners through the same rasteriser.

    Edge coverage is mixed into RGB because img2xpm.py turns every pixel below
    alpha 127 into "None", which would otherwise leave a jagged stair-step
    along an arc. Mixing towards the padding colour keeps the result in the
    same two-colour palette the top corners use, instead of inventing a third
    shade along the arc.
    """
    width = border_width(variant, scale)
    span = corner_span(scale)
    border, padding = colors_for(variant, mode)
    edge = min(border_px(scale), span)
    pad = min(width, span)
    radius = min(at_scale(BOTTOM_CORNER_RADIUS, scale), span)

    samples = CORNER_SS * CORNER_SS
    pixels = []
    for row in range(span):
        line = []
        for col in range(span):
            outer = inner = core = 0
            for sy in range(CORNER_SS):
                for sx in range(CORNER_SS):
                    x = col + (sx + 0.5) / CORNER_SS
                    y = row + (sy + 0.5) / CORNER_SS
                    d = corner_depth(x, y, span, radius)
                    if d > 0:
                        outer += 1
                    if d > edge:
                        inner += 1
                    if d > pad:
                        core += 1

            # Everything past the padding is the client area, so the frame is
            # only the ring between the outer shape and the core.
            covered = (outer - core) / samples
            if covered < 0.5:
                line.append((0, 0, 0, 0))
                continue

            weight = (outer - inner) / samples / covered
            weight = min(1.0, max(0.0, weight))
            line.append((
                round(border[0] * weight + padding[0] * (1 - weight)),
                round(border[1] * weight + padding[1] * (1 - weight)),
                round(border[2] * weight + padding[2] * (1 - weight)),
                255,
            ))
        pixels.append(line)
    return pixels

def generate_right(variant, mode, scale=1.0):
    width = border_width(variant, scale)
    border, padding = colors_for(variant, mode)
    edge = min(border_px(scale), width)
    return [[padding for col in range(width - edge)] + [border for col in range(edge)]]

def flip_horizontally(original_array):
    rows = len(original_array)
    cols = len(original_array[0])
    pixels = [[(0,0,0,0) for col in range(cols)] for row in range(rows)]
    for row in range(rows):
        for col in range(cols):
            pixels[row][col] = original_array[row][cols - col - 1]
    return pixels

if __name__ == "__main__":
    main()
