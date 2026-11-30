# Colour Reduction (Volume 1)

Reduces a scanned or photographed textile design to a set number of flat colours, the first step before screen making, weaving or colour separation.

## What it produces

- The reduced design as a PNG
- A palette swatch card with each colour's hex code and coverage (%)
- One black-and-white separation per colour, ready for screens or plates

## How to use

1. Install Python 3, then install the one requirement:

   ```
   pip install -r requirements.txt
   ```

2. Run it on a design:

   ```
   python colour-reduction/reduce_colours.py my_design.jpg --colours 6
   ```

Options:

| Option | Meaning |
|---|---|
| `--colours 6` | Number of colours to keep (2 to 256) |
| `--out results` | Folder for the results (default: `output`) |
| `--dither` | Blend colours with dots instead of flat areas |
| `--no-separations` | Skip the per-colour separation files |

## Next steps

- Let the user lock or pick specific colours (e.g. matching dye recipes)
- Clean up small specks after reduction
- A simple window-based interface
