# Abstract and title

Write both last, when the claims and numbers are fixed. Offer two or three variants that
differ in emphasis (for example: leading with the problem, with the method, or with the
result) and let the author choose.

## Abstract

Five moves, one or two sentences each, in a single paragraph unless the journal requires a
structured abstract:

1. **Context**: the problem, in terms the journal's readers already care about.
2. **Gap**: what was unknown or not possible.
3. **Approach**: what was done, and on what.
4. **Result**: the main finding with at least one number and its unit.
5. **Implication**: what this enables or changes, sized to the evidence.

Constraints:

- Within the journal's word limit (`venues/`); if unknown, 150 to 250 words.
- No citations, no undefined abbreviations, no references to figures.
- Every number matches the results section (use the same `\res...` macros).
- Stands alone: it is read by many who never open the paper.

Avoid the generic opening ("In recent years, X has attracted considerable attention") and
the generic close ("These findings pave the way for..."). Start at the problem; end on the
concrete implication.

### Shape example (invented content, for structure only)

> Solid electrolytes fail early when lithium filaments grow along grain boundaries, but
> which boundary types are vulnerable has been unclear. [context + gap] We mapped filament
> paths in 214 boundaries of garnet-type electrolyte using correlative electron
> backscatter diffraction and operando X-ray tomography. [approach] Filaments followed
> high-angle boundaries above 35° misorientation in 83% of cases, and low-angle
> boundaries in 4%. [result] Texturing the electrolyte to reduce the high-angle fraction
> from 61% to 22% raised the critical current density from 0.6 to 1.4 mA cm⁻².
> [result] Boundary engineering is therefore a route to dendrite-resistant electrolytes
> that needs no change in composition. [implication]

When the author's exemplars exist (`exemplars/abstract-*.md`), follow their shape over this one.

## Title

- States the finding or the object of study; includes the terms a searcher would type.
- No "novel", "towards", "a study of", and no question unless the author prefers it.
- Check the journal's length limit and whether it allows colons and abbreviations.
- Offer variants: one result-stating ("High-angle grain boundaries guide lithium
  filaments in garnet electrolytes"), one descriptive ("Grain-boundary dependence of
  lithium filament growth in garnet electrolytes").
