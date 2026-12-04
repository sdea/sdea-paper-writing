---
name: sdea-paper-writing
description: Write, revise, review and check scientific journal papers in LaTeX, in the author's own voice and to fixed rules for structure, abstract, figures, citations and prose style. Use this skill whenever the user works on a scientific manuscript or any part of one - outlining a paper, drafting or rewriting a section, abstract, title, caption or cover text, making or checking paper figures, cleaning a bibliography, getting a referee-style review, or preparing a submission - even if they only say "help me with my paper", "tighten this paragraph" or "is this ready to submit". Also use it to learn the author's writing style from their previous papers.
---

# Paper writing

This skill produces journal papers that are true, specific, and sound like the author.
Paths below are relative to this skill's directory.

## Division of labour

The author decides the science: which claims the paper makes, their scope, and the emphasis.
You decide the prose. This split matters because the author must be able to defend every
sentence to a referee, and because a model left to choose claims drifts towards broader
statements than the data support. So stop and ask at decisions; do not ask about wording.

## Four rules that hold in every mode

1. **Cite only what is verified.** Use entries from the paper's `.bib`, or add an entry only
   after resolving its DOI and confirming the paper says what the sentence claims.
   Citations recalled from memory are often wrong in ways that look right, and fabricated
   references are now a leading cause of corrections and retractions.
2. **Numbers come from the author's data.** Use the result macros (`\res...`) or values the
   author supplied. When a fact is missing (sample size, a parameter, a baseline), write
   `\todo{...}` and add it to the gap list. A plausible guess is worse than a visible gap.
3. **Keep the scope of each claim.** Report findings in the past tense with their
   conditions (material, range, sample, dataset). Do not turn "X increased Y in these
   samples" into "X increases Y".
4. **Say what you added.** If a draft contains anything beyond the approved outline
   (an interpretation, a comparison, a citation), list it after the draft so the author can
   accept or reject it.

## Start of every session

1. Read `paper.yaml` in the paper's repository. It holds the venue, contribution, approved
   claims, outline, terminology and open todos. If it does not exist, create it from
   `assets/paper.yaml` during the intake step.
2. Read `references/author-style.md`. If it says the profile is not built, tell the
   author once and suggest `learn-style`; until then follow `references/style.md` alone.
   Its "Decisions" table says which of the author's habits to keep and which to drop.
3. Pick the mode from the request. If unclear, ask.

## Modes

| Mode | Use when | Read first |
|------|----------|------------|
| `outline` | Starting a paper or restructuring one | `references/interaction.md`, `references/structure.md` |
| `draft <section>` | Writing a section from the approved outline | `references/structure.md`, `references/style.md`, author style + exemplars |
| `revise <section>` | Improving text that exists (the author's or yours) | `references/style.md`, `references/pitfalls.md`, author style |
| `figures` | Planning, making or checking figures | `references/figures.md` |
| `review` | Referee-style critique before submission or on request | `references/review.md` |
| `check` | Build and lint, pre-submission checks | `references/latex.md` |
| `learn-style` | Building or updating the author's style profile | `references/learn-style.md` |

For the abstract and title, also read `references/abstract.md`. For venue limits and
template choice, read the matching file in `references/venues/`.

### outline

Follow the checkpoints in `references/interaction.md`: intake, claims, figures, outline.
Each is approved by the author before the next begins. Record every approved item in
`paper.yaml`. For a new paper, copy `assets/templates/article/` into the repository
(or adapt the journal's own class, see `references/latex.md`).

### draft

Write one section at a time from the approved outline; each outline line becomes one
paragraph. Before writing, re-read the author's exemplars for that section type. After
writing, run the lint (below) on the new text and fix what it flags, then present:
the section, the gap list (`\todo` items), and the list of additions (rule 4).

### revise

Change what the rules call for and leave the rest. Preserve the author's meaning, terms
and claims; if a sentence seems wrong on the science, flag it instead of rewriting it.
Show the result as a diff or as before/after pairs with a one-line reason for each
non-trivial change, so the author can learn from and veto individual edits. When the author
rewrites your text, compare the two versions and propose a rule for
`references/author-style.md` (see "Style feedback loop" in `references/interaction.md`).

### review and check

`check` is mechanical; `review` is judgement. Run `check` first in both cases:

```bash
bash scripts/build.sh <paper-dir>              # compile, fail on undefined refs/citations
python3 scripts/check_paper.py <paper-dir>     # style lint, refs, bib, abstract, artefacts
python3 scripts/check_paper.py <paper-dir> --submission --verify-dois   # before submitting
```

Lint findings are prompts to look, not verdicts: some hits are legitimate (a technical
"robust estimator", an em dash the author always uses). Fix the real ones; suppress a
deliberate one with `% lint: ok` on that line, or disable a rule for the paper in
`.paperlint`. Then, for `review`, follow `references/review.md`.

## Writing principles (summary; details in `references/style.md`)

- Every sentence carries a fact, a number, or a step in the argument. If a sentence could
  appear unchanged in another paper, cut it or make it specific.
- Lead with the finding; cite the figure in brackets. Quantify every comparison.
- One term per concept, defined at first use, recorded in `paper.yaml`.
- The author's profile and exemplars override the generic style rules where they differ.
- The aim is clear prose in the author's voice. It is not to evade AI detectors, and the
  skill should say so if asked to do that.

## Reference files

- `references/interaction.md` - checkpoints, gap interview, autonomy levels, style feedback loop
- `references/structure.md` - what each section must do, paragraph recipes
- `references/abstract.md` - abstract and title rules
- `references/style.md` - generic prose rules
- `references/author-style.md` - the author's measured style profile (built by `learn-style`)
- `references/exemplars/` - short excerpts of the author's writing per section type
- `references/pitfalls.md` - catalogue of AI-writing failure patterns with fixes
- `references/figures.md` - matplotlib, Inkscape/Illustrator and Blender figure rules
- `references/latex.md` - project layout, packages, macros, bibliography, build
- `references/review.md` - claims audit and referee report
- `references/learn-style.md` - how to extract the style profile from the author's papers
- `references/venues/` - per-venue limits and policies (`journal-generic.md` to start)
- `assets/templates/article/` - LaTeX skeleton; `assets/paper.mplstyle`; `assets/paper.yaml`
- `scripts/` - `build.sh`, `check_paper.py`, `fig_utils.py`
