from PIL import Image
import os
import sys

DARK = 0
LIGHT = 1

ACTIVE = 0
INACTIVE = 1

DARK_ACTIVE_BORDER = (62, 62, 62, 255)
DARK_INACTIVE_BORDER = DARK_ACTIVE_BORDER
DARK_ACTIVE_PADDING = (53, 53, 53, 255)
DARK_INACTIVE_PADDING = DARK_ACTIVE_PADDING
DARK_BORDER_WIDTH = 5

LIGHT_ACTIVE_BORDER = (255, 255, 255, 255)
LIGHT_INACTIVE_BORDER = LIGHT_ACTIVE_BORDER
LIGHT_ACTIVE_PADDING = (246, 245, 244, 255)
LIGHT_INACTIVE_PADDING = LIGHT_ACTIVE_PADDING
LIGHT_BORDER_WIDTH = 5

CORNER_SPAN = 16

def border_width(variant, scale):
    base = DARK_BORDER_WIDTH if (variant == DARK) else LIGHT_BORDER_WIDTH
    return max(1, round(base * scale))

def border_px(scale):
    return max(1, round(1 * scale))

def corner_span(scale):
    return max(4, round(CORNER_SPAN * scale))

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

def generate_bottom_right(variant, mode, scale=1.0):
    width = border_width(variant, scale)
    span = corner_span(scale)
    border, padding = colors_for(variant, mode)
    edge = min(border_px(scale), span)
    pad = min(width, span)

    pixels = [[(0,0,0,0) for col in range(span)] for row in range(span)]
    for row in range(span):
        for col in range(span):
            if (col >= span - edge) or (row >= span - edge):
                pixels[row][col] = border
            elif (col >= span - pad) or (row >= span - pad):
                pixels[row][col] = padding
            else:
                pass # leave at transparent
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
