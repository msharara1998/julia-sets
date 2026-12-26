"""Command-line interface for rendering Julia-set wallpapers."""

import argparse
import math
import os
from collections.abc import Sequence
from pathlib import Path

from julia_sets.output import FORMATS, check_size, resolve_output, save_image
from julia_sets.rendering import View, render
from julia_sets.themes import THEMES

DEFAULT_THEME = "image"
DEFAULT_C = "-0.79+0.15j"

DEFAULT_WIDTH = 1920
DEFAULT_HEIGHT = 1080

RESOLUTIONS = {"1k": (1920, 1080), "2k": (2560, 1440), "4k": (3840, 2160)}

# Outside this radius every Julia set is scattered dust, so the image is empty.
MAX_C_RADIUS = 2.0

# The oversized image needs 3 bytes per pixel. This keeps it near 1 GB.
MAX_RENDER_PIXELS = 400_000_000


def parse_theme(text: str) -> str:
    """Check a theme name, ignoring case and surrounding spaces.

    Args:
        text: Name given by the user.

    Returns:
        The matching key of ``THEMES``.

    Raises:
        argparse.ArgumentTypeError: If there is no such theme.
    """
    name = text.strip().lower()
    if name not in THEMES:
        raise argparse.ArgumentTypeError(
            f"unknown theme {text!r} (choose from {', '.join(THEMES)})"
        )
    return name


def parse_complex(text: str) -> complex:
    """Read a complex number such as ``-0.4+0.6j`` or ``-0.4 + 0.6i``.

    Args:
        text: Number given by the user.

    Returns:
        The finite complex number.

    Raises:
        argparse.ArgumentTypeError: If the text is not a finite complex number.
    """
    try:
        value = complex(text.replace(" ", "").replace("i", "j"))
    except ValueError:
        value = complex(math.nan)
    if not math.isfinite(abs(value)):
        raise argparse.ArgumentTypeError(
            f"{text!r} is not a complex number (write it like -0.4+0.6j)"
        )
    return value


def parse_constant(text: str) -> complex:
    """Read the Julia constant c.

    Args:
        text: Number given by the user.

    Returns:
        The constant.

    Raises:
        argparse.ArgumentTypeError: If the text is not a complex number, or is
            too large to give a picture.
    """
    value = parse_complex(text)
    if abs(value) > MAX_C_RADIUS:
        raise argparse.ArgumentTypeError(
            f"{text!r} is too far from 0 (distance must be at most {MAX_C_RADIUS:g})"
        )
    return value


def parse_positive_int(text: str) -> int:
    """Read a whole number above zero.

    Args:
        text: Number given by the user.

    Returns:
        The number.

    Raises:
        argparse.ArgumentTypeError: If the text is not a positive whole number.
    """
    if not text.isdecimal() or int(text) == 0:
        raise argparse.ArgumentTypeError(f"{text!r} is not a whole number above 0")
    return int(text)


def parse_zoom(text: str) -> float:
    """Read a zoom factor.

    Args:
        text: Number given by the user.

    Returns:
        The zoom factor.

    Raises:
        argparse.ArgumentTypeError: If the text is not a positive finite number.
    """
    try:
        value = float(text)
    except ValueError:
        value = math.nan
    if not 0 < value < math.inf:
        raise argparse.ArgumentTypeError(f"{text!r} is not a number above 0")
    return value


def build_parser() -> argparse.ArgumentParser:
    """Build the argument parser.

    Returns:
        The parser. Its defaults for the theme and c come from the environment
        variables JULIA_THEME and JULIA_C when they are set.
    """
    parser = argparse.ArgumentParser(
        prog="julia-sets",
        description="Render a Julia-set fractal as a wallpaper.",
        epilog="Use an equals sign for values that start with a minus: --c=-0.4+0.6j",
        formatter_class=argparse.ArgumentDefaultsHelpFormatter,
    )
    # argparse runs string defaults through ``type``, so values from the
    # environment get the same checks as values from the command line.
    parser.add_argument(
        "--theme",
        type=parse_theme,
        default=os.environ.get("JULIA_THEME", DEFAULT_THEME),
        help=f"color theme: {', '.join(THEMES)}",
    )
    parser.add_argument(
        "--c",
        type=parse_constant,
        default=os.environ.get("JULIA_C", DEFAULT_C),
        help="complex number that decides the shape",
    )
    parser.add_argument(
        "--resolution",
        type=str.lower,
        choices=RESOLUTIONS,
        help="size preset: "
        + ", ".join(f"{name} is {w}x{h}" for name, (w, h) in RESOLUTIONS.items()),
        default=argparse.SUPPRESS,
    )
    parser.add_argument(
        "--width",
        type=parse_positive_int,
        help=f"width in pixels, instead of --resolution (default: {DEFAULT_WIDTH})",
        default=argparse.SUPPRESS,
    )
    parser.add_argument(
        "--height",
        type=parse_positive_int,
        help=f"height in pixels, instead of --resolution (default: {DEFAULT_HEIGHT})",
        default=argparse.SUPPRESS,
    )
    parser.add_argument(
        "--scale",
        type=parse_positive_int,
        default=2,
        help="draw this many times larger, then shrink for smooth edges",
    )
    parser.add_argument(
        "--center", type=parse_complex, default="0", help="point in the middle of the image"
    )
    parser.add_argument("--zoom", type=parse_zoom, default="1", help="magnification")
    parser.add_argument(
        "--output",
        type=Path,
        help="file to write (default: julia_<theme> in the current folder)",
        default=argparse.SUPPRESS,
    )
    parser.add_argument(
        "--format",
        type=str.lower,
        choices=FORMATS,
        help="image type (default: the ending of --output, or png)",
        default=argparse.SUPPRESS,
    )
    return parser


def image_size(args: argparse.Namespace) -> tuple[int, int]:
    """Decide the image size from the preset, or from the width and height.

    Args:
        args: Parsed options.

    Returns:
        Width and height in pixels.

    Raises:
        ValueError: If a preset is combined with a width or height.
    """
    given = vars(args)
    if "resolution" not in given:
        return given.get("width", DEFAULT_WIDTH), given.get("height", DEFAULT_HEIGHT)
    if "width" in given or "height" in given:
        raise ValueError("use either --resolution or --width and --height, not both")
    return RESOLUTIONS[args.resolution]


def main(argv: Sequence[str] | None = None) -> None:
    """Run the command-line tool.

    Args:
        argv: Arguments without the program name. Defaults to ``sys.argv[1:]``.
    """
    parser = build_parser()
    args = parser.parse_args(argv)
    given = vars(args)
    try:
        width, height = image_size(args)
        output = resolve_output(given.get("output"), given.get("format"), f"julia_{args.theme}")
        output = output.expanduser()
        check_size(output, width, height)
    except ValueError as error:
        parser.error(str(error))
    if width * height * args.scale**2 > MAX_RENDER_PIXELS:
        parser.error("the image is too large; choose a smaller size or a lower --scale")

    image = render(
        args.c,
        THEMES[args.theme],
        width,
        height,
        scale=args.scale,
        view=View(center=args.center, zoom=args.zoom),
    )
    try:
        save_image(image, output)
    except OSError as error:
        parser.error(f"cannot write {output}: {error.strerror or error}")

    print(f"Saved {output} ({width}x{height}, theme {args.theme}, c = {args.c})")
