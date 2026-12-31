# EDSDI - Elite Dangerous Stream Deck Icon Renderer

This project automatically renders PNG icons for the [Elite Dangerous Stream Deck Plugin](https://github.com/mhwlng/streamdeck-elite) for the Elgato Stream Deck and similar devices from a master template and a CSV file.

![Elgato Stream Deck XL](./docs/StreamDeckXL.jpg)

For each CSV row, 6 PNGs with **256 × 256 pixels** are generated:

- Amber `#ff9900`
- Blue `#9fe6e6`
- Red `#ff4d4d`

Each colour also gets a dark (disabled) version, e.g. for the off state of toggle switches:

- Dark Amber `#7D4B00`
- Dark Blue `#466666`
- Dark Red `#521818`

**Example:**

![Deploy Cargo Scoop](./docs/cargo_scoop_deploy_blue.png)
![Retract Cargo Scoop](./docs/cargo_scoop_retract_amber.png)

## Download

Don't want to render the icons yourself? Ready-to-use icons in all colour variants are available as a ZIP file on the [latest release page](https://github.com/Nugman/EDSDI/releases/latest).

## Requirements

- Python 3.9 or newer
- The Python package [`resvg-py`](https://pypi.org/project/resvg-py/) (SVG renderer)
- The font `Euro Caps` installed (or passed with `--font`). The font can be obtained here: https://www.dafont.com/euro-caps.font

Tested on Microsoft Windows 11, but should run on Linux as well.

Install:

```bash
python -m pip install -r requirements.txt
```

## Files

Recommended structure:

```text
EDSDI/
├── render_icons.py
├── requirements.txt
├── run.ps1
├── Template.svg
├── icons.csv
├── LICENSE
└── output/
```

The output directory is created automatically if not present.

## CSV File

The CSV requires the following columns:

```csv
filename,label1,label2,action,label1_size,label2_size,action_size
```

An example `icons.csv` file is included. It can be extended or changed as needed.

### Columns

| Column | Description |
|---|---|
| `filename` | Base name of the generated files |
| `label1` | First upper text line |
| `label2` | Second upper text line; may be empty |
| `action` | Text in the lower Action area |
| `label1_size` | Font size of `label1` |
| `label2_size` | Font size of `label2` |
| `action_size` | Font size of `action` |

The font family is **not** read from the CSV. It comes from the master SVG and is currently `Euro Caps`.

## Usage

Basic command:

```bash
python render_icons.py --template Template.svg --csv icons.csv --output output
```

On Windows PowerShell:

```powershell
python .\render_icons.py `
  --template .\Template.svg `
  --csv .\icons.csv `
  --output .\output
```

Please see `run.ps1` for an example.

For an entry such as:

```csv
drop_cargo,CARGO,,DROP,48,48,48
```

the following files are generated:

```text
output/
├── drop_cargo_amber.png
├── drop_cargo_dark-amber.png
├── drop_cargo_blue.png
├── drop_cargo_dark-blue.png
├── drop_cargo_red.png
└── drop_cargo_dark-red.png
```

## Font Not Installed

If `Euro Caps` is not installed system-wide, you can pass the font file directly:

```powershell
python .\render_icons.py `
  --template .\Template.svg `
  --csv .\icons.csv `
  --output .\output `
  --font .\EUROCAPS.TTF
```

## Keep Generated SVG Files

Normally, no SVG files are written; the modified SVG is rendered directly in memory.

Use:

```bash
python render_icons.py --template Template.svg --csv icons.csv --output output --keep-svg
```

to also write the generated SVGs to the output directory.

## Master SVG

The script uses the master SVG as the central design template and does not modify the original file.

Expected text IDs:

```text
label1
label2
action
```

Expected colour layer IDs:

```text
layer-amber
layer-darkamber
layer-blue
layer-darkblue
layer-red
layer-darkred
```

For each CSV row and colour, only the following are changed in an in-memory copy of the template:

1. The contents of `label1`, `label2`, and `action`
2. Their `font-size` values
3. The visibility of the six colour layers

Geometry, masks, positions, colours, and all other design elements continue to come from the master SVG.

## Colour Variants

| Layer ID | File suffix | Colour | Use |
|---|---|---|---|
| `layer-amber` | `_amber` | `#ff9900` | active |
| `layer-darkamber` | `_dark-amber` | `#7D4B00` | inactive / off |
| `layer-blue` | `_blue` | `#9fe6e6` | active |
| `layer-darkblue` | `_dark-blue` | `#466666` | inactive / off |
| `layer-red` | `_red` | `#ff4d4d` | active |
| `layer-darkred` | `_dark-red` | `#521818` | inactive / off |

Exactly one colour layer is activated for each icon. The dark variants are meant as the "off" state of toggle buttons: for example, use `_blue` for the on state and `_dark-blue` for the off state of the same button.

## Output

All PNGs are rendered by resvg at 256×256px. Existing files in the output directory are automatically overwritten, but only if their content has changed; unchanged icons are left untouched.

At the end, the renderer prints a summary, e.g.:

```text
Done. 12 written, 690 unchanged, 0 skipped (in use).
```

Icons that are locked by another program are skipped (see [Icon Files Locked](#icon-files-locked)).

## Typical Workflow

1. Edit the master SVG in Inkscape (or take it as is).
2. Save the master SVG.
3. Enter the icon data in `icons.csv`.
4. Run the renderer:

```bash
python render_icons.py --template Template.svg --csv icons.csv --output output
```

5. Use the PNGs from `output/` for Stream Deck.

## Troubleshooting

### resvg-py Not Installed

If you receive:

```text
ERROR: resvg-py is not installed.
```

run:

```bash
python -m pip install -r requirements.txt
```

### Icon Files Locked

This applies to Windows. While the Stream Deck software is running, the Elite Dangerous plugin keeps the icons that are currently shown on the device locked. Windows does not allow these files to be overwritten. If such an icon has changed, the renderer does not abort but skips it and reports:

```text
WARNING: output\fsd_engage_blue.png is in use by another program, skipped.
Close the Stream Deck software (or the Elite Dangerous plugin) and run again to update:
  output\fsd_engage_blue.png
```

In this case the script exits with code `2`. All other icons are updated normally. To update the skipped icons as well, quit the Stream Deck software and run the renderer again. Since unchanged icons are never rewritten, the second run only touches the icons that were skipped.

### Wrong Font in the Icons

If the text is rendered in a fallback font, `Euro Caps` was not found. Install it or use `--font PATH`.

### Element Not Found

If you receive:

```text
ERROR: Element 'label1' not found in template.
```

check that the master SVG contains these IDs:

```text
label1
label2
action
layer-amber
layer-darkamber
layer-blue
layer-darkblue
layer-red
layer-darkred
```

### Missing CSV Columns

The CSV must contain these columns:

```csv
filename,label1,label2,action,label1_size,label2_size,action_size
```

## Attributions

- Inspired by [Rob Manders' Icon Set for Elite Dangerous](https://github.com/Rob-Manders/elite-dangerous-stream-deck-icons)

- [Euro Caps Font](https://www.dafont.com/euro-caps.font), the font used by the template.

- [Elite Dangerous Stream Deck Plugin](https://github.com/mhwlng/streamdeck-elite) by mhwlng, for the awesome plugin.

- [Frontier Developments](https://www.frontier.co.uk/), creators of such a wonderful game.

- [Inkscape](https://github.com/inkscape/inkscape), the Open Source Vector Drawing Software used to design the template

- [resvg](https://github.com/linebender/resvg), the SVG renderer used to create the PNGs

- [Elgato](https://www.elgato.com/), for the hardware.

- OpenAI's ChatGPT and Anthropic's Claude Code for assisting in template creation and scripting

## License

This software is released under the [GNU General Public License v3.0 or later](LICENSE) (GPL-3.0-or-later).

You are welcome and encouraged to download, modify and customise the script and the icon template to your liking. If you distribute modified versions, they must also be released under the GPL-3.0-or-later, together with their source.

The generated icons are based on the GPL-licensed template. You may redistribute them under the terms of the GPL-3.0-or-later: include a copy of the license and tell recipients where to get the source (for example, a link to this repository).

This program comes with ABSOLUTELY NO WARRANTY; see the [license](LICENSE) for details. It contains AI generated content. Use at your own risk!