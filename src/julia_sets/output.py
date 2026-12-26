"""Image file types and output file names."""

from dataclasses import dataclass, field
from pathlib import Path

from PIL import Image

DEFAULT_FORMAT = "png"


@dataclass(frozen=True, slots=True)
class ImageFormat:
    """How to save one type of image file.

    Attributes:
        name: Name of the file type in Pillow.
        max_side: Largest width or height that the file type can store.
        save_options: Extra settings for Pillow.
    """

    name: str
    max_side: int
    save_options: dict[str, int | bool] = field(default_factory=dict)


# Full color detail (subsampling 0) keeps thin colored shapes sharp in JPEG.
_JPEG = ImageFormat("JPEG", max_side=65_500, save_options={"quality": 95, "subsampling": 0})

FORMATS = {
    "png": ImageFormat("PNG", max_side=2**31 - 1, save_options={"optimize": True}),
    "jpg": _JPEG,
    "jpeg": _JPEG,
    "webp": ImageFormat("WEBP", max_side=16_383, save_options={"quality": 95}),
}


def resolve_output(output: Path | None, format_name: str | None, default_stem: str) -> Path:
    """Decide the name of the output file.

    Args:
        output: Path given by the user, if any.
        format_name: Key of ``FORMATS`` given by the user, if any.
        default_stem: File name without ending, used when there is no path.

    Returns:
        A path whose ending is a key of ``FORMATS``.

    Raises:
        ValueError: If the path has an unknown ending, or one that does not
            match the chosen format.
    """
    ending = format_name or DEFAULT_FORMAT
    if output is None:
        return Path(f"{default_stem}.{ending}")
    if not output.suffix:
        return output.with_name(f"{output.name}.{ending}")

    suffix = output.suffix[1:].lower()
    if suffix not in FORMATS:
        raise ValueError(f"{output} must end in one of: {', '.join(FORMATS)}")
    if format_name and FORMATS[format_name] is not FORMATS[suffix]:
        raise ValueError(f"{output} does not match --format {format_name}")
    return output


def check_size(output: Path, width: int, height: int) -> None:
    """Check that the file type can store an image of this size.

    Args:
        output: Path from ``resolve_output``.
        width: Image width in pixels.
        height: Image height in pixels.

    Raises:
        ValueError: If the image is too wide or too high.
    """
    suffix = output.suffix[1:].lower()
    limit = FORMATS[suffix].max_side
    if max(width, height) > limit:
        raise ValueError(f"{suffix} images can be at most {limit} pixels wide or high")


def save_image(image: Image.Image, output: Path) -> None:
    """Save the image, and create the folder if it does not exist.

    Args:
        image: Image to save.
        output: Path from ``resolve_output``.
    """
    output.parent.mkdir(parents=True, exist_ok=True)
    file_type = FORMATS[output.suffix[1:].lower()]
    image.save(output, format=file_type.name, **file_type.save_options)
