"""Compute Julia sets and turn them into images."""

import os
from concurrent.futures import ThreadPoolExecutor
from dataclasses import dataclass

import numpy as np
from numpy.typing import NDArray
from PIL import Image

from julia_sets.themes import Theme

# Half of the visible width on the real axis at zoom 1. It fits a whole set.
BASE_HALF_WIDTH = 1.6

# Far larger than the 2.0 needed to detect escape: the extra iterations make
# the smooth coloring free of visible bands.
BAILOUT = 256.0

# Small enough for the working arrays to stay in the CPU cache.
CHUNK_PIXELS = 32_768


@dataclass(frozen=True, slots=True)
class View:
    """The part of the complex plane that the image shows.

    Attributes:
        center: Point in the middle of the image.
        zoom: Magnification. 1 shows the whole set, 2 shows half the width.
    """

    center: complex = 0j
    zoom: float = 1.0

    def axes(self, width: int, height: int) -> tuple[NDArray[np.float64], NDArray[np.float64]]:
        """Compute the coordinates of the pixel columns and rows.

        Args:
            width: Number of columns.
            height: Number of rows.

        Returns:
            The real part of each column, and the imaginary part of each row
            from top to bottom.
        """
        half_width = BASE_HALF_WIDTH / self.zoom
        half_height = half_width * height / width
        real = np.linspace(self.center.real - half_width, self.center.real + half_width, width)
        imag = np.linspace(self.center.imag + half_height, self.center.imag - half_height, height)
        return real, imag


def escape_values(
    points: NDArray[np.complex128], c: complex, max_iter: int, *, smooth: bool
) -> NDArray[np.float64]:
    """Measure how quickly each point escapes under z -> z^2 + c.

    Args:
        points: Starting values of z, in any shape.
        c: The Julia constant.
        max_iter: Number of iterations after which a point counts as inside.
        smooth: Return fractional escape times if true, whole counts if false.

    Returns:
        Escape times scaled to [0, 1], in the shape of ``points``. Points that
        never escape are 1.
    """
    values = np.full(points.size, float(max_iter))
    # Only points that have not escaped yet are iterated.
    active = np.arange(points.size)
    z = points.ravel()

    for iteration in range(1, max_iter + 1):
        z = z * z + c
        magnitude = np.abs(z)
        escaped = magnitude > BAILOUT
        if not escaped.any():
            continue

        if smooth:
            values[active[escaped]] = iteration - np.log2(np.log(magnitude[escaped]))
        else:
            values[active[escaped]] = iteration
        active = active[~escaped]
        z = z[~escaped]
        if active.size == 0:
            break

    return np.clip(values / max_iter, 0.0, 1.0).reshape(points.shape)


def render(
    c: complex, theme: Theme, width: int, height: int, *, scale: int = 2, view: View | None = None
) -> Image.Image:
    """Render a Julia set.

    Args:
        c: The Julia constant.
        theme: Colors and iteration settings.
        width: Image width in pixels.
        height: Image height in pixels.
        scale: Supersampling factor. The set is drawn this many times larger in
            each direction and then shrunk, which smooths jagged edges.
        view: Part of the plane to show. Defaults to the whole set.

    Returns:
        An RGB image of the requested size.
    """
    render_width, render_height = width * scale, height * scale
    real, imag = (view or View()).axes(render_width, render_height)
    colormap = theme.colormap()
    # Matplotlib fills the color table on first use, which is not thread-safe.
    colormap(0.0)
    pixels = np.empty((render_height, render_width, 3), dtype=np.uint8)
    rows_per_chunk = max(1, CHUNK_PIXELS // render_width)

    def draw_rows(start: int) -> None:
        rows = slice(start, start + rows_per_chunk)
        points = real + 1j * imag[rows, np.newaxis]
        values = escape_values(points, c, theme.max_iter, smooth=theme.smooth)
        pixels[rows] = colormap(values**theme.gamma)[..., :3] * 255

    # NumPy releases the GIL inside array operations, so threads run in parallel.
    with ThreadPoolExecutor(max_workers=os.cpu_count()) as pool:
        # Consuming the results re-raises any error from a worker.
        list(pool.map(draw_rows, range(0, render_height, rows_per_chunk)))

    return Image.fromarray(pixels).resize((width, height), Image.Resampling.LANCZOS)
