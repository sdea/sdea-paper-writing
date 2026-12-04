# Review mode

Three outputs, in this order. Run `check` first (build + lint) and include its summary.

## 1. Claims audit

Asking a model to "be accurate" does not stop overgeneralisation; a structural check does.
Go through the paper and list every claim (abstract, end of introduction, results,
discussion, conclusion). For each:

| # | Claim as written (location) | Evidence (figure/table/number/citation) | Scope shown by the evidence | Verdict |
|---|------------------------------|------------------------------------------|-----------------------------|---------|

Verdicts: `supported`; `overstated` (wording is broader than the scope: say how);
`unsupported` (no evidence in the paper); `not in approved claims` (absent from
`paper.yaml`). Also check:

- Abstract and conclusion claim nothing the results do not show.
- Numbers agree everywhere (abstract, text, tables, captions).
- Each citation used as evidence: is it in the `.bib` with a DOI, and has it been checked
  for this specific claim? List the ones you could not verify.

## 2. Referee report

Write as a careful, sceptical referee for the target journal would:

- **Summary** of what the paper claims, in two or three sentences. If this is hard to
  write, the paper's message is unclear, which is itself a finding.
- **Major points**: things that would block acceptance. Typical: a claim not supported,
  a missing control or baseline, an alternative explanation not addressed, statistics
  (n, tests, uncertainty) missing or wrong, method not reproducible, relevant prior work
  missing, novelty relative to named prior work unclear.
- **Minor points**: clarity, figure legibility, notation, missing definitions.
- For each point: where it is, why it matters, and what would resolve it (an analysis, a
  rewording, a caveat). Say when the fix is narrowing the claim; that is often the
  cheapest honest answer.

Be specific and direct. Do not soften real problems, and do not invent problems to seem
thorough.

## 3. Style report

Beyond the lint: read for the judgement patterns in `pitfalls.md` (same-shaped paragraphs,
elegant variation, rule of three, generic introduction, boilerplate limitations) and apply
the delete test. Report by section, with the worst three examples quoted and a suggested
rewrite for each, not an exhaustive list.

## After the review

Let the author choose which points to act on. Record the referee points and the author's
answers in `paper.yaml` under `referee_notes`; they are the start of the response letter.
