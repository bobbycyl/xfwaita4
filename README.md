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

These are not upscaled bitmaps. Every 1x source is flat-colour geometry — solid title bands, rounded-rectangle button backgrounds, 8x8 glyphs — and resampling that only smears the edges. `generate_hidpi.py` rebuilds each asset from its geometry with 8x supersampling instead, and bakes the edge coverage into RGB because `img2xpm.py` cannot store partial alpha. The derived assets land in `build/.assets/` and are rebuilt by `build.sh` every time.

### Uninstallation

Run `uninstall.sh` in the project directory to uninstall all installed variants. Don't forget to select a different theme from settings before you log out.

### Off-center title workaround

Menu, stick, and shade buttons are represented as completely transparent images, so if you place these buttons to one side of the title and the other buttons to the other side, the window title will be centered.

### Remove border padding

To get the borderless version, open generate_borders.py and set DARK_BORDER_WIDTH and LIGHT_BORDER_WIDTH to 1 and then build and install.

### License

Screenshots and source images are the same licenses as GNOME and Xfce. Everything else is GNU General Public License version 3.
