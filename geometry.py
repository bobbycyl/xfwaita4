"""The theme's geometry, in 1x pixels -- the one place each number lives.

Every asset is rendered from these metrics: generate_borders.py draws the
window frame and its two bottom corners, generate_hidpi.py draws the titlebar
artwork and the two top corners at 1.5x and 2x. Both import from here, so no
corner of a window can come out rounder than another.

The numbers are whole pixels on purpose. 10 px at 1x becomes 15 at 1.5x and
20 at 2x, so all three variants are the same shape. A radius with a
fractional part has to be rounded at 1x and 1.5x, and two generators rounding
the same fraction on their own is exactly how the four corners of a window
start to disagree.
"""

# Radius of all four corners of a window.
WINDOW_CORNER_RADIUS = 10

# Radius of the titlebar button backgrounds.
BUTTON_RADIUS = 10

# Thickness of the maximize/unmaximize frame, drawn as a hollow rectangle.
GLYPH_STROKE = 2.0

# Thickness of the frame along the bottom and sides of a window. The outermost
# EDGE_WIDTH of it takes the border colour, the rest the padding colour.
BORDER_WIDTH = 5
EDGE_WIDTH = 1

# Side length of the square tile that carries a bottom corner.
CORNER_SPAN = 16


def at_scale(metric, scale):
    """`metric` in whole device pixels at `scale`, rounded half up.

    Half up rather than Python's round(), which sends .5 to the nearest even
    number: 2.5 would become 2 here while scale_px() in build.sh makes it 3,
    and the frame would end up a pixel thinner than the titlebar edge it is
    supposed to continue.
    """
    return int(metric * scale + 0.5)
