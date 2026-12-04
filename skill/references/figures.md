# Figures

The author's stack: matplotlib for plots, Inkscape or Illustrator for schematics and panel
assembly, Blender for 3D renders. You can produce matplotlib figures directly. For
Inkscape, Illustrator and Blender work you mostly specify and check, unless the step is
scripted (Inkscape command line, Blender Python).

## Rules for every figure

- **One message per figure.** State it in a sentence before making the figure; if you
  cannot, the figure is not ready. Figure 1 should let a skimming reader grasp the paper.
- **Final size from the start.** Design at the printed width: single column (about
  85 to 90 mm) or double column (about 170 to 180 mm). Check the journal in `venues/`.
  Never rely on scaling in LaTeX; `\includegraphics` uses the natural size.
- **Text** at 7 to 9 pt at final size, sans-serif unless the journal says otherwise, the
  same family in every figure. Panel labels (a, b, c) bold, 9 to 10 pt, top left.
- **Lines** 0.5 to 1.5 pt; no hairlines.
- **Colour**: colourblind-safe palette (Okabe-Ito is the default in `paper.mplstyle`);
  one colour per sample/method/condition across the whole paper, recorded in
  `paper.yaml`; readable in greyscale where possible (vary marker or line style too).
  Perceptually uniform colour maps (viridis, cividis); no rainbow/jet. Diverging maps only
  for data with a meaningful centre.
- **Honest axes**: labelled with quantity and unit; bars start at zero; breaks and log
  scales marked; error bars defined in the caption with n.
- **No title inside the plot**; the caption does that. Direct labels in place of a legend
  when there are few series.
- **Formats**: vector PDF for plots and schematics; raster (TIFF/PNG) at 300 dpi or more
  at final size for micrographs and renders, 600 dpi for line art if raster is required.
- **Integrity**: figures of data come from the data. No generative-AI images of data; no
  selective adjustments to images (apply brightness/contrast to the whole image and say
  so in the methods).

## matplotlib

- One script per figure: `figures/fig2_yield.py` reads saved data from `data/` and writes
  `figures/fig2_yield.pdf`. No figure is made by hand or from a notebook cell that cannot
  be re-run.
- Use the helpers, so sizes and fonts are the same everywhere:

```python
import sys; sys.path.insert(0, "<skill-dir>/scripts")   # or copy fig_utils.py into the repo
from fig_utils import use_style, figsize, panel_label, save, COLORS

use_style()
fig, axes = plt.subplots(1, 2, figsize=figsize("double", aspect=0.4))
...
panel_label(axes[0], "a"); panel_label(axes[1], "b")
save(fig, "figures/fig2_yield")      # writes PDF (and PNG preview)
```

- Copy `fig_utils.py` and `paper.mplstyle` into the paper repository so the figures stay
  reproducible without the skill.
- After making a figure, open the PNG preview and check it at final size: text legible,
  nothing clipped, colours distinct.
- Scripts can also write result macros (see `latex.md`) so numbers in the text match the plot.

## Inkscape / Illustrator (schematics and assembly)

- Set the document width to the final column width in mm before drawing.
- Import matplotlib panels as PDF and do not rescale them; if a panel must change size,
  regenerate it at the new size. Rescaling changes font sizes and line weights.
- Keep text as text with the same font as the plots; convert to outlines only in the
  exported copy if the journal requires it.
- Align panels to a grid; consistent gaps; panel labels in the same position and style.
- Keep the source (`.svg`/`.ai`) in the repository next to the exported PDF.
- Scripted export: `inkscape fig1.svg --export-type=pdf --export-filename=fig1.pdf`.
- Checks you can run on an SVG: document width, font families and sizes used, stroke
  widths below 0.5 pt, embedded raster resolution.

## Blender (3D renders)

- Render at final size and at least 300 dpi (for a 180 mm wide figure: about 2130 px
  wide; render at 2x and downsample for cleaner edges).
- Same camera style, lighting and materials for all renders in a paper; save the `.blend`
  and a render script so the image can be reproduced.
- Transparent or plain white background; no decorative effects that could be mistaken
  for data (glow, depth-of-field on regions of interest).
- Colours for components follow the paper's colour assignments.
- Add labels, arrows and scale bars in Inkscape/Illustrator as vector text, not in the render.
- A render that illustrates a concept is a schematic and should be captioned as such
  ("Schematic of..."), so readers do not take it for a measurement or simulation output.

## Captions

See `structure.md`. Write the caption when the figure is made, while the details
(n, error-bar definition, conditions) are at hand.

## Figure checklist

- [ ] Message stated in one sentence
- [ ] Final width set; text 7 to 9 pt; lines 0.5 pt or more
- [ ] Colours match the paper's assignments; colourblind-safe
- [ ] Axes labelled with units; error bars defined
- [ ] Vector PDF (or raster at 300 dpi or more)
- [ ] Script or source file in the repository
- [ ] Referenced in the text, in order; caption self-contained
