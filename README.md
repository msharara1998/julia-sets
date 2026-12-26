# Julia Sets

> **This project moved to [mathscape](https://github.com/msharara1998/mathscape).**
> It makes the same pictures with `mathscape julia`, and it has more shapes and colors.
> This repo stays online, but new work happens there.

Turn a one-line math formula into a desktop wallpaper.

![White and blue spiral fractal on a dark blue background](images/twin-galaxies.webp)

## What is a Julia set?

Pick a point on a flat plane, square it, add a fixed number `c`, and repeat.
Some points fly away to infinity and others stay close forever.
A Julia set is the border between the two groups, and the colors show how quickly each point flies away.
Change `c` a little and you get a completely different picture.

## What you need

You need [Git](https://git-scm.com/downloads) and [uv](https://docs.astral.sh/uv/), a tool that installs Python and everything else for you.

Install uv on Linux or macOS:

```bash
curl -LsSf https://astral.sh/uv/install.sh | sh
```

Install uv on Windows (PowerShell):

```powershell
powershell -ExecutionPolicy ByPass -c "irm https://astral.sh/uv/install.ps1 | iex"
```

Open a new terminal afterwards. If something goes wrong, see the [uv installation guide](https://docs.astral.sh/uv/getting-started/installation/).

## Quick start

1. Download the project:

   ```bash
   git clone --depth 1 https://github.com/msharara1998/julia-sets.git
   ```

2. Go into its folder:

   ```bash
   cd julia-sets
   ```

3. Make your first wallpaper. The first run also downloads what the tool needs, so it takes longer:

   ```bash
   uv run julia-sets
   ```

4. Open `julia_image.png` in the same folder. That is your wallpaper, 1920x1080 pixels.

5. Try other colors and another shape:

   ```bash
   uv run julia-sets --theme ember --c=-0.8+0.156j
   ```

   This one is saved as `julia_ember.png`.

> **Note:** Running the same theme again replaces the earlier file. Use `--output` to keep both.

## Options

| Option | What it does | Default |
| --- | --- | --- |
| `--theme` | Colors: `image` (purple to yellow), `lorenz` (navy, cyan, gold), `ember` (dark red to cream) or `frost` (dark blue to white) | `image` |
| `--c` | The number that decides the shape | `-0.79+0.15j` |
| `--resolution` | Ready-made size: `1k` (1920x1080), `2k` (2560x1440) or `4k` (3840x2160) | not set |
| `--width` | Image width in pixels. Use it instead of `--resolution` | `1920` |
| `--height` | Image height in pixels. Use it instead of `--resolution` | `1080` |
| `--zoom` | How close to look. `2` is twice as close, `0.5` is further away | `1` |
| `--center` | The point in the middle of the image | `0` |
| `--scale` | Draws the image this many times larger, then shrinks it. Higher gives smoother edges but takes longer | `2` |
| `--output` | Where to save the image | `julia_<theme>.png` |
| `--format` | Image type: `png`, `jpg`, `jpeg` or `webp`. If you leave it out, the ending of `--output` decides | `png` |

Run `uv run julia-sets --help` to see this list in the terminal.

> **Important:** Put an equals sign after `--c` and `--center`, as in `--c=-0.4+0.6j`.
> With a space, a value that starts with a minus is mistaken for another option.

For a 4K screen, saved as a smaller JPG file:

```bash
uv run julia-sets --resolution 4k --format jpg
```

For any other size, such as a phone, set the width and height yourself:

```bash
uv run julia-sets --width 1080 --height 2400
```

PNG keeps every detail but makes the largest files. JPG and WebP files are smaller, and the difference is hard to see.

### Saving your favorite settings

You can keep a default theme and shape in a file named `.env`.
Copy the example, edit it, and pass it to uv:

```bash
cp .env.example .env
uv run --env-file .env julia-sets
```

The file sets `JULIA_THEME` and `JULIA_C`. Options typed in the command still win.

## Gallery

Every image was made with the command below it. The images here are small previews. The command creates the full 1920x1080 picture.

### Twin galaxies

![Two large white spirals on dark blue](images/twin-galaxies.webp)

```bash
uv run julia-sets --theme frost --c=-0.7269+0.2j --output twin-galaxies.png
```

### Seahorses

![Cyan curls with gold centers on navy](images/seahorses.webp)

```bash
uv run julia-sets --theme lorenz --c=0.285+0.01j --zoom 2 --output seahorses.png
```

### Pinwheels

![Cream and red pinwheels on near-black](images/pinwheels.webp)

```bash
uv run julia-sets --theme ember --c=-0.4+0.59j --zoom 0.9 --output pinwheels.png
```

### Snow bloom

![Clusters of pale blue snowflake shapes around a bright center](images/snow-bloom.webp)

```bash
uv run julia-sets --theme frost --c=-0.4+0.6j --center=-0.45+0.2j --zoom 2.5 --output snow-bloom.png
```

### Lanterns

![Glowing orange rings joined by chains of small lights](images/lanterns.webp)

```bash
uv run julia-sets --theme ember --c=-0.194+0.6557j --output lanterns.png
```

### Green spirals

![Yellow and green spirals on purple](images/green-spirals.webp)

```bash
uv run julia-sets --theme image --c=0.36+0.36j --zoom 0.8 --output green-spirals.png
```

## Set it as your wallpaper

- **Windows:** right-click the image and choose **Set as desktop background**.
- **macOS:** right-click the image in Finder and choose **Quick Actions**, then **Set Desktop Picture**.
- **Linux (GNOME):** open **Settings**, then **Appearance**, and add the picture.

For a sharp result, match your screen with `--resolution`, or with `--width` and `--height`.

## Tips for choosing `c`

`c` has two parts. In `-0.4+0.6j`, the first part is `-0.4` and the second is `0.6`. The `j` marks the second part.

- Start from a gallery value and change it by about `0.01`. Small changes make a big difference.
- If the picture has large flat areas of the brightest color, `c` gives a solid shape. Move it a little further from 0.
- If the picture is faint and dusty, you went too far. Move back towards 0.
- Values further than 2 from 0 leave nothing to see, so the tool refuses them.
- Try a small, fast image first: `--width 640 --height 360`.

## For developers

The code is in `src/julia_sets`: `cli.py` reads the options, `rendering.py` does the math and drawing, `output.py` saves the file, and `themes.py` holds the colors.
To add a theme, add one entry to `THEMES` in `themes.py`.

```bash
uv run ruff format   # format the code
uv run ruff check    # look for common mistakes
uv run ty check      # check the types
```

## See also

[lorentz-butterfly](https://github.com/msharara1998/lorentz-butterfly) makes wallpapers from another famous piece of math, the Lorenz attractor.

## License

Free to use, change and share under the [MIT License](LICENSE).
