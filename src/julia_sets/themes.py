"""Color themes: how escape-time values are turned into colors."""

from dataclasses import dataclass

import matplotlib
from matplotlib.colors import Colormap, LinearSegmentedColormap

type ColorStop = tuple[float, str]


@dataclass(frozen=True, slots=True)
class Theme:
    """The look of a wallpaper.

    Attributes:
        palette: Name of a built-in matplotlib colormap, or a list of
            (position, hex color) stops running from 0 (far from the set)
            to 1 (inside the set).
        max_iter: Iteration cap. Higher values show finer detail but take longer.
        smooth: Blend colors continuously if true, show discrete bands if false.
        gamma: Brightness curve. Below 1 brightens the glow around the set.
    """

    palette: str | tuple[ColorStop, ...]
    max_iter: int
    smooth: bool
    gamma: float

    def colormap(self) -> Colormap:
        """Build the colormap for this theme.

        Returns:
            A colormap from [0, 1] to colors.
        """
        if isinstance(self.palette, str):
            return matplotlib.colormaps[self.palette]
        return LinearSegmentedColormap.from_list("julia", self.palette, N=1024)


THEMES: dict[str, Theme] = {
    "image": Theme(palette="viridis", max_iter=100, smooth=False, gamma=1.0),
    "lorenz": Theme(
        palette=((0.0, "#0b1020"), (0.3, "#192238"), (0.7, "#00c7d8"), (1.0, "#e5ad00")),
        max_iter=200,
        smooth=True,
        gamma=0.55,
    ),
    "ember": Theme(
        palette=(
            (0.0, "#0d0711"),
            (0.3, "#3a0f2b"),
            (0.55, "#b8323a"),
            (0.8, "#f7a340"),
            (1.0, "#fff1cf"),
        ),
        max_iter=200,
        smooth=True,
        gamma=0.55,
    ),
    "frost": Theme(
        palette=(
            (0.0, "#070b1a"),
            (0.3, "#1c2f63"),
            (0.55, "#5b7fd1"),
            (0.8, "#c3b5f2"),
            (1.0, "#ffffff"),
        ),
        max_iter=200,
        smooth=True,
        gamma=0.55,
    ),
}
