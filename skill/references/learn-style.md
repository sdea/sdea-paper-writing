# learn-style: building the author's profile

Goal: turn the author's past papers into (a) a profile of concrete rules in
`author-style.md` and (b) exemplar excerpts in `exemplars/`. The papers themselves are not
copied into the skill.

## Inputs

- A folder of the author's papers. LaTeX source is best; PDFs work (extract text with
  `pdftotext -layout` or the PDF skill, then drop headers, footers, references, equations).
- From the author: which papers they mostly wrote themselves, and which sections were
  written by co-authors or heavily edited by a journal. Ask; do not assume.

Weight recent, self-written papers most. Exclude sections the author did not write, or the
profile becomes an average of several people.

## Pass 1: measure

Compute per paper and per section type, then summarise across papers (a short script is
fine; keep it in the scratchpad):

- Sentence length: mean, median, standard deviation, share of sentences under 12 and over
  35 words.
- Paragraph length in sentences.
- Person and voice: rate of "we"/"our"; passive rate by section.
- Tense by section.
- Spelling variant; serial comma; dash, semicolon, colon and bracket rates.
- Sentence openers: the most frequent first words; rate of Moreover/Furthermore/However.
- Hedges and boosters: which ones, how often.
- Abstract: word count, number of sentences, which of the five moves appear and in what
  order, whether numbers appear.
- Captions: length, whether they state a takeaway.
- Figure references: "Fig. 2a" in brackets, or "As shown in Figure 2a, ..."?
- Run `scripts/check_paper.py` on the author's text. Rules that fire often in the author's
  own writing are candidates for overrides.

## Pass 2: read

For each section type, read several examples and describe habits in plain words:

- How does the introduction open? How is the gap phrased? Is there a contribution list?
- How is a results paragraph built? Where does the number go?
- How are limitations handled? How does the paper end?
- Characteristic phrases and words; words the author never uses.

## Write the outputs

1. Fill `author-style.md`. Write rules that can be acted on ("abstracts are 170 to 210
   words, open with the problem, and give two numbers"), not descriptions ("the style is
   concise").
2. Choose two or three exemplars per section type: typical, self-written, 80 to 200 words.
   Save them in `exemplars/` in the format given in its README.
3. List the overrides: generic rules the author's writing breaks on purpose, with lint
   rule ids for `.paperlint` (a rule id to disable, `allow: <phrase>` for a field term).
   If the author confirms one of the optional preferences (no colons in prose, "and" only
   between list items, every sentence linked to the previous one), add `enable: <id>`.
   Put these in the paper's `.paperlint` and record them in the profile's "Decisions" table.

## Review with the author

Show the profile before relying on it. Some measured habits are ones the author would
rather drop; let them strike those out. Record such decisions in the profile ("author
uses 'utilise' in older papers; prefers 'use' now").

## Validate

Hold one paper out of the analysis. Give the skill only that paper's results, figures and
outline; draft one section; compare with what the author published. Differences that the
author cares about become rules.
