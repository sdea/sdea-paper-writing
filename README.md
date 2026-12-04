# sdea-paper-writing: a Claude Code skill for scientific papers

A [Claude Code](https://claude.com/claude-code) skill that helps you write, revise, review
and check journal papers in LaTeX, in your own voice.

**You decide the science; Claude writes the prose.** You approve the claims, their scope and
the outline. Claude drafts the text and never invents what only you can know:

1. **Citations are verified.** Only entries from your `.bib`, or ones whose DOI was resolved and checked.
2. **Numbers come from your data**, through `\res...` macros. A missing fact becomes a visible `\todo{}`.
3. **Claims keep their scope.** "X increased Y in these samples" never becomes "X increases Y".
4. **Additions are listed.** Every draft comes with a gap list and a list of anything beyond the outline.

## Install

Requirements: Claude Code, Python 3.9+, TeX Live with `latexmk` (a full TeX Live or MacTeX;
on BasicTeX add `siunitx`, `todonotes` and `cleveref` with `tlmgr`).

```bash
git clone https://github.com/sdea/sdea-paper-writing.git
cd sdea-paper-writing
./install.sh
```

Then start a new Claude Code session in the repository and say:

> read HANDOVER.md and help me set up the skill

[`HANDOVER.md`](HANDOVER.md) is written for Claude: it walks you through building your style
profile, trying the demo paper, and starting a real paper.

Update with `git pull && ./install.sh`; your style profile, exemplars and venue files are kept.

## Modes

| Mode | Use when |
|------|----------|
| `outline` | Starting a paper or restructuring one: intake, claims, figures, outline |
| `draft <section>` | Writing a section from the approved outline |
| `revise <section>` | Improving existing text, with a reason for each change |
| `figures` | Planning, making or checking figures |
| `check` | Build (`latexmk`) and lint (`check_paper.py`) |
| `review` | Referee-style critique: claims audit and referee report |
| `learn-style` | Building your style profile from your own papers |

## Repository layout

```
skill/          what gets installed: SKILL.md, references/, assets/, scripts/
examples/
  author-style-example/   a complete style profile built from one author's papers (format example)
  demo-paper/             a small paper to try build, lint and revise on
evals/          test cases that check the four rules hold
docs/           design notes
install.sh      installs or updates the skill
HANDOVER.md     onboarding guide, written for Claude
```

## The lint

`skill/scripts/check_paper.py` checks a paper for broken citations and references, unverified
DOIs, AI-writing patterns, vague or inflated prose and abstract problems. Run
`python3 skill/scripts/check_paper.py --list-rules` for all rules. Per-paper settings go in a
`.paperlint` file; see `skill/references/latex.md`.

## Contributing

Improvements that hold for everyone belong here: venue files (`skill/references/venues/`),
pitfalls, lint rules, eval cases. Personal preferences belong in your own profile and `.paperlint`.
