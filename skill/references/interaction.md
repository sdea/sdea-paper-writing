# Interaction: checkpoints and feedback

The author decides claims, scope and emphasis. Ask at those decisions, batch the questions,
and offer multiple choice when the options are known. Do not ask about wording; write it
and let the author react.

## Autonomy levels

Recorded as `autonomy` in `paper.yaml`. Default: `standard`.

| Level | Stops at |
|-------|----------|
| `guided` | Every checkpoint below |
| `standard` | Claims, outline, abstract/title; everything else is reported, not gated |
| `fast` | Nothing; draft everything, then report gaps and additions at the end |

Whatever the level, never skip the gap list or the additions list.

## Checkpoints

1. **Intake.** Skip any item already in `paper.yaml`.
   - Target journal and article type (sets template, limits, reference style).
   - Audience: specialists in the subfield, or a broader readership?
   - The contribution in one sentence. If the author cannot state it yet, help them get
     there before anything else; the rest of the paper hangs on it.
   - What exists: data, figures, `.bib`, notes, earlier drafts.
2. **Claims.** Present a numbered list. For each claim: the statement, the evidence
   (figure, table, number), and the scope (conditions under which it was shown). The
   author approves, edits or strikes out. Only approved claims may appear in the paper.
3. **Figures.** Propose the figure and table list: what each shows and which claim it
   supports. A claim with no figure, table or number needs one, or a citation, or removal.
4. **Outline.** One line per paragraph, each stating the point that paragraph makes.
   This is the last cheap place to change the story, so make sure the author reads it.
5. **Draft.** One section at a time. With each section deliver the gap list and the
   additions list.
6. **Abstract and title.** Written last. Offer two or three variants of each that differ
   in emphasis, not just wording.
7. **Review.** Lint report, claims audit, referee report. The author chooses what to act on.

## Gap interview

While drafting, collect every missing fact instead of interrupting for each one. At the
end of the section ask them together, as specific questions:
"Sample size for the annealed series? Which optimiser and learning rate? Is the baseline
from ref. X re-run or quoted?" Put a `\todo{}` at each location until answered.

## Style feedback loop

The author's edits are the best style data available.

1. When the author rewrites or corrects your text, compare the versions.
2. Name the pattern, if there is one ("removed the closing summary sentence";
   "changed 'utilise' to 'use'"; "split a 40-word sentence").
3. If it has happened before or is clearly a preference, propose a rule in one line and
   ask whether to add it.
4. On approval, append it to the "Learned rules" section of
   `references/author-style.md` with the date and a before/after example.

Do not add a rule from a single ambiguous edit; a wrong rule is worse than a missing one.

## Referee role-play

On request, or in `review`, ask the questions a sceptical referee would ask, one at a
time, and let the author answer. Use the answers to strengthen the discussion and
limitations, and keep them in `paper.yaml` under `referee_notes` for the response letter.
