# LaTeX conventions

## Project layout

```
paper/
├── main.tex            # preamble, \input of sections, bibliography
├── macros.tex          # notation and helper macros
├── results.tex         # \res... macros with result numbers (generated where possible)
├── sections/           # abstract.tex, introduction.tex, methods.tex, results.tex, ...
├── figures/            # figN_name.py / .svg / .blend sources and exported PDFs
├── data/               # processed data the figure scripts read
├── refs.bib
├── paper.yaml          # venue, contribution, claims, outline, terminology, todos
└── .paperlint          # lint settings for this paper (disabled, allowed, enabled)
```

Start from `assets/templates/article/`. If the journal supplies a class (`elsarticle`,
`revtex4-2`, `achemso`, `sn-jnl`, ...), use that class in `main.tex` and keep the rest of
the layout; drop template packages the class already provides or conflicts with.

## Source conventions

- **One sentence per line.** Diffs then show exactly which sentence changed, and the lint
  reports useful line numbers.
- One file per section, `\input` from `main.tex`.
- Labels with prefixes: `fig:`, `tab:`, `eq:`, `sec:`. Refer with `\cref`/`\Cref`
  (`cleveref`) so "Fig." and "Eq." are consistent, unless the journal class forbids it.
- Non-breaking spaces before citations and in "Fig.~2" when not using `cleveref`.
- Units with `siunitx`: `\qty{1.4}{mA.cm^{-2}}`, `\num{2.5e-3}`, `\qtyrange{10}{20}{K}`.
- Tables with `booktabs`: no vertical rules; `\toprule`, `\midrule`, `\bottomrule`.
- Float placement left to LaTeX until the final pass.
- Notes to resolve: `\todo{...}` (from `todonotes`). They must all be gone at submission.

## Macros

- Notation that recurs gets a macro in `macros.tex` (`\Tc`, `\vect{x}`), so a change of
  notation is one edit.
- **Result numbers get macros in `results.tex`**, prefixed `\res`:
  `\newcommand{\resYieldAnnealed}{67}`. The abstract, text and captions all use the macro,
  so the numbers cannot disagree. Best: the analysis or figure script writes
  `results.tex`. LaTeX macro names take letters only (no digits or underscores).

## Bibliography

- Only entries the author supplied, or that were verified by resolving the DOI and
  checking the paper supports the sentence it is cited in.
- Get BibTeX from the DOI (`curl -LH "Accept: application/x-bibtex" https://doi.org/<doi>`)
  instead of typing it; then check title capitalisation and special characters.
- Keys: `firstauthorYEARword` (`smith2021grain`). Every article entry has a `doi`.
- Protect capitals that must survive the style: `{L}i`, `{XRD}`.
- Cite the primary source for a claim, not a review that mentions it, unless the review is
  the point.
- Reference style comes from the journal's `.bst` or class; do not format references by hand.

## Build and checks

```bash
bash <skill-dir>/scripts/build.sh <paper-dir>            # latexmk; fails on undefined refs/citations
python3 <skill-dir>/scripts/check_paper.py <paper-dir>   # lint
```

`check_paper.py` options:

- `--submission`: remaining `\todo` become errors.
- `--verify-dois`: look up each DOI at Crossref and compare titles (needs network).
- `--abstract-words N`: abstract limit (default 250).
- `--disable id1,id2`: turn rules off for this run.
- `--enable id1,id2`: turn optional rules on for this run.
- `.paperlint` in the paper directory holds persistent settings: a rule id per line disables
  it; `allow: <phrase>` lets a phrase pass; `enable: <id>` switches on an optional rule.
  Optional rules encode personal preferences (`colon-in-prose`, `and-joins-statements`,
  `unconnected-sentence`) and are off by default. The template ships a commented
  `.paperlint`; fill it in from the author's profile ("Decisions" table) once it is built.
- `% lint: ok` at the end of a line suppresses findings on that line.
- Exit code 1 if any error (or any warning with `--strict`).

A draft is "done" when the build passes with no undefined references and the lint shows
no errors. Before submission also check: page or word limits, required sections and
statements (`venues/`), figure formats, anonymisation if the journal is double-blind.
