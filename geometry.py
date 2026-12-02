"""The theme's geometry, in 1x pixels -- the one place each number lives.

Every asset is rendered from these metrics: generate_borders.py draws the
window frame and its two bottom corners, generate_hidpi.py draws the titlebar
artwork and the two top corners. Both import from here.

The numbers are whole pixels on purpose. 10 px at 1x becomes 15 at 1.5x and
20 at 2x, so all three variants are the same shape. A radius with a
fractional part has to be rounded at 1x and 1.5x, and whoever rounds it gets
to decide which way the corner leans.
"""

# Radius of the two top corners of a window.
TOP_CORNER_RADIUS = 10

# Radius of the two bottom corners. GTK3's Adwaita rounds the top of a window
# and squares the bottom, because a window sits on a dock or a screen edge far
# more often than it floats. Zero is what generate_borders.py draws from -- the
# corner code takes the radius as an argument and a zero radius is a right
# angle, so the squared corners are the same code path as the rounded ones.
BOTTOM_CORNER_RADIUS = 0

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
