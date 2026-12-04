# Handover: the sdea-paper-writing skill

This document is written for **Claude**, running in a colleague's Claude Code session.
The colleague has cloned this repository and asked for help getting started.
Read the whole document, then guide them through the onboarding in Section 3 one step at a time.
Ask before running anything that installs software or writes outside the repository.

If you are a human reading this: open Claude Code in the cloned repository and say
"read HANDOVER.md and help me set up the skill". Claude will take it from there.

---

## 1. What the skill is

A Claude Code skill for writing, revising, reviewing and checking scientific journal papers in LaTeX.
It is built on one idea: **the author decides the science, Claude writes the prose.**
The author approves the claims, their scope and the outline.
Claude drafts the text, in the author's own voice, and never invents what only the author can know.

Four rules hold in every mode. Explain them to the colleague early, because they shape every interaction:

1. **Cite only what is verified.** Citations come from the paper's `.bib`, or are added only after the DOI is resolved and the paper is checked to support the sentence.
2. **Numbers come from the author's data.** Results live in `\res...` macros in `results.tex`. A missing fact becomes a visible `\todo{}`, never a plausible guess.
3. **Keep the scope of each claim.** "X increased Y in these samples" never becomes "X increases Y".
4. **Say what was added.** Every draft comes with a gap list (open `\todo`s) and an additions list (anything beyond the approved outline).

What the skill does **not** do: choose claims, invent results or references, or try to evade AI detectors.

## 2. Repository layout

```
skill/                      what install.sh copies to ~/.claude/skills/sdea-paper-writing/
  SKILL.md                  entry point: rules, session start, modes
  references/               loaded on demand per mode
    author-style.md         the user's style profile; ships as "Status: NOT BUILT"
    exemplars/              excerpts of the user's own writing; ships with only a README
    venues/                 one file per journal (journal-generic.md to start)
    structure.md, style.md, abstract.md, pitfalls.md, figures.md, latex.md, review.md,
    interaction.md, learn-style.md
  assets/                   LaTeX article template (with .paperlint), paper.yaml, paper.mplstyle
  scripts/                  build.sh (latexmk), check_paper.py (lint), fig_utils.py
examples/
  author-style-example/     a complete, real profile built from one author's papers,
                            with exemplars and the matching paperlint
  demo-paper/               a small paper to try build, lint and revise on
evals/                      test cases that check the four rules hold (see evals/README.md)
docs/design-notes.md        how the skill was designed
install.sh                  installs or updates the skill
```

The profile in `examples/author-style-example/` belongs to the skill's original author.
It shows what a finished profile looks like: measured numbers, rules that can be acted on, a "Decisions" table, learned rules with before/after examples.
**It is not the colleague's style.** Do not copy it into their installation, and do not draft in it unless they explicitly choose to borrow it.

## 3. Onboarding (guide the colleague through these in order)

### Step 1: check prerequisites

Check each one and report what is missing, with the install command for their platform:

- Claude Code, logged in.
- Python 3.9 or later (`python3 --version`). The lint uses only the standard library.
- TeX Live with `latexmk` (`latexmk -v`). Needed for `check` and `build.sh`.
  The template uses `siunitx`, `todonotes`, `cleveref`, `booktabs`, `microtype` and `natbib`.
  A full TeX Live or MacTeX has them all. A minimal install (BasicTeX, `texlive-base`) does not:
  check with `kpsewhich siunitx.sty todonotes.sty cleveref.sty` (one path per package found) and add
  the missing ones with `sudo tlmgr install siunitx todonotes cleveref` (MacTeX/TeX Live) or
  `sudo apt install texlive-science texlive-latex-extra` (Debian/Ubuntu).
- Optional: network access to Crossref, for `check_paper.py --verify-dois`.
- Optional: matplotlib, if Claude will produce plots with `fig_utils.py` and `paper.mplstyle`.

### Step 2: install

```bash
./install.sh
```

This copies `skill/` to `~/.claude/skills/sdea-paper-writing/`.
If a *different* skill already uses that name, the script stops and shows its description.
Let the colleague choose:

- `./install.sh --name my-paper-writing` installs this one under another name (then it is `/my-paper-writing`).
- `./install.sh --force` replaces the other skill; the old one is kept as `sdea-paper-writing.bak`.

Two skills with the same name conflict, and `/sdea-paper-writing` would load the wrong one.
After installing, the colleague must start a **new** Claude Code session so the skill is picked up.

### Step 3: build their style profile (recommended, about 30 minutes)

Without a profile the skill follows the generic rules in `references/style.md`, which work but sound generic.
With one, drafts follow the colleague's own sentence length, voice, connectors, hedging and section habits.

1. Ask for a folder of 4 to 8 of their papers. LaTeX source is best; PDFs work.
2. Ask which papers and sections they wrote themselves. Exclude sections written by co-authors or heavily edited by a journal, or the profile becomes an average of several people.
3. Run the `learn-style` mode (`references/learn-style.md`). It measures, reads, fills `references/author-style.md` in the **installed** skill and picks exemplars for `references/exemplars/`.
4. **Show the profile to the colleague before relying on it.** Some measured habits are ones they would rather drop; record those decisions in the profile.
5. If they want to see what a finished profile looks like, show `examples/author-style-example/author-style.md` side by side.

The profile keeps growing: when the colleague rewrites Claude's text, the skill proposes a "learned rule", and on approval adds it to the profile with a date and an example.

Suggest the colleague keeps a copy of their built profile somewhere safe (a private repo or a backup folder). `install.sh` keeps it across updates, but it lives only in `~/.claude/skills/`.

### Step 4: try it on the demo paper

Let the colleague see each part working before they use it on a real paper:

```bash
bash ~/.claude/skills/sdea-paper-writing/scripts/build.sh examples/demo-paper
python3 ~/.claude/skills/sdea-paper-writing/scripts/check_paper.py examples/demo-paper
```

The demo paper has many `\todo`s on purpose: it shows how gaps stay visible.
Then suggest a short `revise` on one paragraph of `examples/demo-paper/sections/introduction.tex`, so they see the before/after format and the reason given for each change.
Afterwards, `git checkout examples/demo-paper` restores it.

### Step 5: start or adopt a real paper

- **New paper:** run `outline`. Claude asks for the journal, audience, the contribution in one sentence and what material exists, then proposes claims, figures and a paragraph-level outline for approval. It copies the LaTeX template into the paper folder and creates `paper.yaml`.
- **Existing paper:** create `paper.yaml` from `assets/paper.yaml` in the installed skill and fill in venue, contribution and approved claims with the colleague. Add a `.paperlint` (Section 5). Then `check`, then `review` or `revise`.
- **Journal:** copy `references/venues/journal-generic.md` to `<journal>.md` and fill it from the journal's current guide for authors. Never fill it from memory.

## 4. Day-to-day use

Every session starts by reading `paper.yaml` in the paper folder and the colleague's profile.
`paper.yaml` is the memory of the paper: venue, contribution, approved claims, figures, outline, terminology, todos, dated decisions and referee notes.
Keep it up to date after every decision, so decisions are not reopened.

| Mode | Use when |
|------|----------|
| `outline` | Starting a paper or restructuring one |
| `draft <section>` | Writing a section from the approved outline, one paragraph per outline line |
| `revise <section>` | Improving existing text; changes are shown with a reason each |
| `figures` | Planning, making or checking figures |
| `check` | Build and lint; add `--submission --verify-dois` before submitting |
| `review` | Referee-style critique: claims audit and referee report |
| `learn-style` | Building or updating the style profile |

The colleague does not need to name a mode: "tighten this paragraph" is `revise`, "is this ready to submit" is `check` then `review`.

Typical order for a new paper: `outline` → `figures` → `draft` methods and results → `draft` introduction, discussion and conclusion → abstract and title (two or three variants) → `check` → `review`.

How often Claude stops to ask is set by `autonomy` in `paper.yaml`:

- `guided`: stops at every checkpoint. Good for the first paper.
- `standard` (the default): stops at claims, outline, and abstract/title.
- `fast`: drafts everything, then reports.

Whatever the level, the gap list and the additions list are always delivered.

## 5. The lint and how to tune it

`scripts/check_paper.py` flags broken citations and references, unverified DOIs, AI-writing patterns, vague or inflated prose, and abstract problems.
Its findings are prompts to look, not verdicts.

- `python3 check_paper.py --list-rules` lists every rule with its severity.
- `.paperlint` in the paper folder holds the settings for that paper:
  - `<rule-id>` on its own line disables that rule;
  - `allow: <phrase>` lets a phrase pass (a field term such as "state-of-the-art");
  - `enable: <rule-id>` switches on an optional rule.
- `% lint: ok` at the end of a line suppresses findings on that line.

Three rules are **optional and off by default**, because they are one author's preferences rather than general advice:
`colon-in-prose`, `and-joins-statements` and `unconnected-sentence`.
After the colleague's profile is built, help them write their `.paperlint`:
disable rules their field legitimately breaks, allow their field terms, and enable an optional rule only if they want it.
If their own papers trigger a rule constantly and they are happy with that writing, the rule is a candidate for disabling, not a reason to rewrite their papers.
`examples/author-style-example/paperlint` shows a filled-in example.

## 6. Updating

```bash
git pull
./install.sh
```

`install.sh` replaces the skill files and keeps the colleague's own:
a built `author-style.md`, their exemplars, and venue files they added.
The previous installation is kept as `~/.claude/skills/sdea-paper-writing.bak`.
Other edits made inside the installed skill (for example to `style.md`) are overwritten; suggest they contribute those back to the repository instead (Section 8).

## 7. Troubleshooting

| Symptom | Likely cause and fix |
|---------|----------------------|
| `/sdea-paper-writing` loads a different skill | Another skill uses the name. Reinstall with `--name` (Step 2) |
| The skill does not show up | Start a new Claude Code session after installing |
| Drafts sound like someone else | The example profile was copied in, or no profile is built. Check the title and status line of the installed `references/author-style.md` |
| `latexmk not found` | Install TeX Live with latexmk |
| Lint flags the colleague's normal phrasing | Tune `.paperlint` (Section 5) |
| `doi-check-failed` | No network to Crossref; the check was skipped, not failed |
| The journal class conflicts with template packages | Keep the journal class in `main.tex`, keep the project layout, drop the conflicting packages (`references/latex.md`) |

## 8. Contributing back

Improvements that hold for everyone belong in the repository, not only in one installation:
a new venue file, a new entry in `references/pitfalls.md`, a lint rule that catches a real failure, a new eval case.
Personal preferences belong in the colleague's own profile and `.paperlint`.
When in doubt, ask whether the rule would be right for someone in a different field.
