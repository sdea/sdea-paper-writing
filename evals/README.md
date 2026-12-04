# Evals

Two test cases that check the skill keeps its four rules when a model uses it:

| Case | What it checks |
|------|----------------|
| `drafts-abstract-and-results-from-notes` | Drafting an abstract and a results paragraph from notes: no invented numbers or citations, gaps flagged as `\todo`, an outcome number in the abstract, lint clean |
| `revises-generic-paragraph` | Revising a ChatGPT-style paragraph: generic patterns removed, facts kept, no invented citation, changes reported |

Each case has a `prompt.md`, input `files/`, `graders/` (one assertion per file) and a
`place-files.sh` that copies the inputs into the run's working directory. The format is the
one used by the `skill-creator` skill, which can run the cases with and without the skill
and write a benchmark.

## Assumptions

The cases are written for the **example author** in `examples/author-style-example/`
(materials imaging, American spelling, the optional lint rules on). Run them with that
profile installed as `references/author-style.md` and its exemplars, or adapt the prompts,
notes and the `09-american-spelling` grader to your own profile.

## Grading

`grade.py <run-dir>` grades the programmatic assertions of a run directory laid out as
`<run-dir>/<case>/<with_skill|without_skill>/outputs/` and writes `grading.json` per run.
It lints the outputs with `skill/scripts/check_paper.py` and the example author's
`.paperlint` (`examples/author-style-example/paperlint`).

The first benchmark (2026-11-11) predates the example author's learned rules of
2026-11-13 (`colon-in-prose`, `and-joins-statements`, `unconnected-sentence`), so its
drafts fail the stricter lint today. Re-run the cases before quoting numbers.
