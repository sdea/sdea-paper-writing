# Generic style rules

**Author override:** the learned rules in `author-style.md` on colons, "and" and sentence
connection override anything in this file.

These apply when the author's profile (`author-style.md`) is silent. Where the profile
says otherwise, the profile wins: the goal is the author's voice, not a house style.

Why these rules: a language model writes the most probable sentence, which is the average
of all papers. Average prose is fluent, generic and recognisable. The remedy is specific
content in every sentence, in plain words.

## Content first

- Every sentence carries a fact, a number, or a step in the argument.
- **Delete test**: if a sentence could appear unchanged in a different paper, cut it or
  make it specific to this one.
- Quantify comparisons: "reduced the error from 4.1% to 1.3%", not "substantially reduced".
- Name sources: "Smith et al. measured...", not "recent studies have shown".
- State significance by what follows from the result, not with adjectives.

## Words

- Plain over ornate: use, show, help, about; not utilise, demonstrate (when "show" works),
  facilitate, approximately (when "about" works and precision is not at issue).
- One term per concept. Do not vary terms for elegance; readers assume a new word means a
  new thing. Record terms in `paper.yaml`.
- Define abbreviations at first use in the abstract and again in the main text; avoid
  abbreviations used fewer than three times.
- No hype (novel, remarkable, unprecedented, groundbreaking). No intensifiers (very,
  highly, extremely). "Significant" only with a statistical test.
- One hedge per claim, matched to the evidence: "suggests" for indirect evidence,
  "shows" for direct. Not "may potentially suggest".

## Sentences

- Verbs over nominalisations: "X improves Y", not "the utilisation of X enables an
  improvement in Y".
- Active voice by default ("we measured"); passive where the actor is irrelevant and in
  methods if the author's field expects it.
- Tense: past for what was done and found; present for established facts and for what the
  paper itself says ("Section 3 describes").
- End the sentence at its point. Do not append a participle clause that comments on it
  (", highlighting the importance of..."). If the consequence matters, give it its own
  sentence with evidence.
- State things directly instead of through contrast frames ("not only X but also Y",
  "this is not merely X; it is Y").
- List as many items as are true. Do not reach for three.
- Vary sentence length as the content requires; avoid a run of same-length sentences.
- Links between sentences should come from the logic (this, therefore, because, but).
  Use "Moreover/Furthermore/Additionally" sparingly; delete "It is worth noting that".
- Punctuation: commas, brackets, or two sentences in place of dashed asides, unless the
  author's profile shows they use dashes.

## Paragraphs

- Point first. End on the last new fact, not on a summary ("Overall, these results...").
- Lead with the finding and put the figure in brackets; do not narrate the figure
  ("Figure 3 shows...").
- No evaluative openers (Interestingly, Surprisingly, Notably, Importantly). If it is
  surprising, say what was expected and why.

## Mechanics

- SI units via `siunitx`; a number and its unit never separated.
- Consistent spelling variant (British or American) per the author's profile and journal.
- Numbers: same precision as the uncertainty supports; uncertainty stated and defined.
- Equations are part of sentences and are punctuated as such; define every symbol at
  first use.

See `pitfalls.md` for the full catalogue of patterns with examples and fixes.
