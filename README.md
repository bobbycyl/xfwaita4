## Adwaita Theme (GNOME 40+) for Xfwm4

This is an Adwaita "port" for Xfwm4 made with screenshots from GNOME applications. [View on xfce-look.org](https://www.xfce-look.org/p/2263355). See GNOME 3 version [here](https://github.com/yusacetin/xfwaita).

### Screenshots

![Xfwaita4-dark](screenshots/dark_screenshot.png)
![Xfwaita4-light](screenshots/light_screenshot.png)

### Build and Installation

The build files are already included so you can directly install them using `install.sh`. You can install only a specific variant using `install.sh [variant name]`. Variant names are "dark", "light", "dark-hdpi", "light-hdpi", "dark-xhdpi" and "light-xhdpi".

Building requires ImageMagick and Python with PIL. Run `build.sh` in the root directory to generate the build files followed by `install.sh` to copy them to your local themes folder, then select one of the variants from Xfce window manager settings under the style tab. You can also do `build.sh [variant name]` to build only a specific variant.

### HiDPI variants

The plain variants are drawn for a 1x (96 dpi) display, where the titlebar is 37 px tall. Under a display scale of 1.5 or 2 that becomes a thin strip with buttons too small to hit comfortably. Two extra variants are built from the same sources:

- `dark-hdpi`, `light-hdpi` — titlebar 56 px, buttons 33 px, 1.5x artwork
- `dark-xhdpi`, `light-xhdpi` — titlebar 74 px, buttons 44 px, 2x artwork

Pick the one matching your display scale from the window manager settings. Xfwm4 does not switch between them on its own, so the choice is yours.

These are not upscaled bitmaps. Every 1x source is flat-colour geometry — solid title bands, rounded-rectangle button backgrounds, 8x8 glyphs — and resampling that only smears the edges. `generate_hidpi.py` redraws each asset at the target size with 8x supersampling instead, and bakes the edge coverage into RGB because `img2xpm.py` cannot store partial alpha. The derived assets land in `build/.assets/` and are rebuilt by `build.sh` every time.

### Uninstallation

Run `uninstall.sh` in the project directory to uninstall all installed variants. Don't forget to select a different theme from settings before you log out.

### Off-center title workaround

Menu, stick, and shade buttons are represented as completely transparent images, so if you place these buttons to one side of the title and the other buttons to the other side, the window title will be centered.

### Design metrics

Every measurement the theme is drawn from lives in `geometry.py`, in 1x pixels: the window corner radius, the button radius, the glyph stroke, the frame thickness and the size of a corner tile. `generate_borders.py` and `generate_hidpi.py` both import from there.

They are shared rather than duplicated because two generators draw the same window. The bottom corners come out of `generate_borders.py` and the top corners out of `generate_hidpi.py`, and nothing in the build compares the two — a radius written down twice stays in sync only for as long as someone remembers to update both. One definition per metric removes the question.

The metrics are whole pixels so that 1x, 1.5x and 2x are the same shape: a 10 px radius renders as 10, 15 and 20 device pixels. A fractional radius has to be rounded at 1x and 1.5x, and two generators rounding the same fraction on their own is how a window ends up with a rounder top than bottom.

At 1x the theme reuses the artwork in `src/` as it is, with one exception: the top corners are redrawn. They are the only asset that has to agree with a tile `generate_hidpi.py` never produces — the bottom corners come from `generate_borders.py` — and the arc in the 1x artwork sits a pixel off that shared radius.

### Rounded window corners

All four corners are rounded with the same radius, so a window matches libadwaita's look rather than only being rounded along the titlebar. The radius is `WINDOW_CORNER_RADIUS` in `geometry.py` — 10 px at 1x, which renders as 15 px at 1.5x and 20 px at 2x. Xfwm4 applies the frame shape to the client window, so the client area is clipped to the arc as well.

Setting `WINDOW_CORNER_RADIUS` to 0 squares all four corners on the next build.

### Remove border padding

To get the borderless version, set `BORDER_WIDTH` to 1 in `geometry.py` and rebuild.

### License

Screenshots and source images are the same licenses as GNOME and Xfce. Everything else is GNU General Public License version 3.
