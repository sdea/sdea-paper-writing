# Structure: what each section must do

Default order for a full-length journal article. Follow the journal's required order where
it differs (see `venues/`).

## Paragraph rules (all sections)

- One point per paragraph, stated in its first sentence. A reader who reads only first
  sentences should follow the whole argument.
- Paragraph length follows content. Do not pad to a uniform shape or end with a sentence
  that restates the paragraph.
- Prose, not bullets. The contribution list at the end of the introduction is the one
  common exception, and only if the author's papers use it.

## Title

Names the finding or the object of study, with the key terms a searcher would use.
See `abstract.md`.

## Introduction

A funnel in four moves, usually four to six paragraphs:

1. **The problem**, at the level of the journal's readership. Start at the problem
   itself, not at the history of the field.
2. **What is known**, grouped by idea, with citations.
3. **The gap**, stated exactly: what is not known or cannot be done, and what that
   prevents. "Remains poorly understood" is not a gap; name the missing piece.
4. **This paper**: what was done, the main result with its number, and (if the author's
   style uses it) how the paper is organised.

## Related work / Background (if separate)

Organise by idea, not by paper. For each group say what it established and how the present
work differs or builds on it. Cover work that disagrees with the paper's position.

## Methods

Enough for a competent reader to reproduce the work: materials and sources, instruments
and settings, procedures in order, analysis and statistics, software with versions, data
and code availability. Justify choices with a reason or a citation, not an adjective.
Past tense.

## Results

- Order results by the argument, not by the order experiments were done.
- Each paragraph: the finding first, then the number with units and uncertainty, then the
  figure or table in brackets. "The yield rose from 41% to 67% after annealing
  (Fig. 2a)", not "Figure 2a shows the yield".
- Past tense, conditions kept.
- Keep interpretation for the discussion unless the journal merges the two.
- Report negative and null results that bear on the claims.

## Discussion

1. What the results mean for the gap stated in the introduction.
2. How they compare with earlier work, including disagreements and possible reasons.
3. Limitations specific to this study's design, and what each one changes about the
   conclusion. Generic limitations ("more data are needed") do not count.
4. Implications that follow from the evidence. Mark speculation as such.

## Conclusion

What is now known that was not, in a few sentences, with the key number. One concrete next
step if there is one. It is not the abstract reworded.

## Captions

Self-contained: what is plotted (quantities, conditions, sample), what the symbols and
colours mean, error-bar definition and n, then the takeaway if the author's style states
one. Define abbreviations again; readers look at figures first.

## Back matter

Acknowledgements, funding, author contributions, competing interests, data and code
availability, and the AI-use disclosure the journal requires (see `venues/`).
