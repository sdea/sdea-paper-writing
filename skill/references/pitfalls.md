# Pitfalls of AI-written papers

**Author override:** the learned rules in `author-style.md` on colons, "and" and sentence
connection override anything in this file.

Read this in `revise` and `review`. Rule ids in brackets are those reported by
`scripts/check_paper.py`; patterns marked "judgement" need a human-style read.

These are signs of generic writing, not proof of AI; people write them too. The author's
profile overrides any item here.

## Contents

1. Truth problems
2. Word-level patterns
3. Sentence-level patterns
4. Paragraph-level patterns
5. Section-level patterns
6. Integrity and policy

## 1. Truth problems (the serious ones)

| Pitfall | What it looks like | Guard |
|---------|--------------------|-------|
| Fabricated or misattributed citation | A reference that does not exist, or a real paper cited for something it does not say | Cite from the `.bib` only; resolve DOIs [`cite-undefined`, `bib-no-doi`, `doi-unresolved`, `doi-title-mismatch`]; read the source for the specific claim |
| Overgeneralised claim | Conditions dropped; past-tense finding turned into present-tense law; description turned into recommendation | Past tense + conditions; claims audit in `review.md` |
| Invented detail | Plausible sample size, parameter or step filled in | `\todo{}` and the gap list |
| Inconsistency | Notation or terms drift; abstract numbers differ from tables | Macros for notation and results; terminology in `paper.yaml` |

## 2. Word level

| Pattern | Examples | Fix |
|---------|----------|-----|
| Marker vocabulary [`marker-vocab`] | delve, pivotal, intricate, tapestry, testament, showcase, leverage, realm, seamless, multifaceted, meticulous, foster, underscore | Plain word, or cut |
| Soft markers [`soft-vocab`] | crucial, comprehensive, robust, key, vital, landscape | Fine as technical terms ("robust estimator", "energy landscape"); otherwise cut |
| Puffery [`puffery`] | plays a crucial role, paves the way, a significant step towards, sheds light on, of paramount importance | State the measured effect |
| Hype [`hype`] | novel, groundbreaking, remarkable, unprecedented, state-of-the-art (without a number) | The number or the comparison |
| Intensifiers [`intensifier`] | very, highly, extremely, greatly | Cut |
| Stacked hedges [`stacked-hedge`] | may potentially, could possibly, might perhaps | One hedge |
| Elegant variation (judgement) | method / approach / framework / technique for one thing | One term per concept |

## 3. Sentence level

| Pattern | Example | Fix |
|---------|---------|-----|
| Trailing participle [`trailing-participle`] | "..., highlighting the importance of X" | End the sentence. Give the consequence its own sentence with evidence, or cut it |
| Negative parallelism [`negative-parallelism`] | "not only X but also Y"; "not merely X; it is Y" | State Y |
| Rule of three (judgement) | "fast, robust, and scalable" | List what is true |
| Nominalisation (judgement) | "the utilisation of X enables the achievement of Y" | "X achieves Y" |
| Filler [`filler`] | It is worth noting that; It is important to note; It should be noted | Delete |
| Stock transitions [`stock-transition`] | Moreover, Furthermore, Additionally | Let the logic link; keep few |
| Evaluative opener [`evaluative-opener`] | Interestingly, Surprisingly, Notably, Importantly | Say what was expected and why |
| Dashed aside [`em-dash`] | "X --- a key factor --- drives Y" | Commas, brackets, or two sentences |
| Vague attribution [`vague-attribution`] | Recent studies have shown; It is well known that | Name the study and cite it |
| Unquantified comparison [`unquantified`] | "substantially outperforms" | Number, unit, baseline |
| Uniform rhythm [`sentence-rhythm`] | Every sentence 20 to 25 words | Vary with content; compare with the author's profile |
| *The three optional rows below are personal preferences, off in the lint unless the author's `.paperlint` enables them. Apply them only if the author's profile includes them.* | | |
| Colon in prose [`colon-in-prose`] (optional rule) | "... of degree n: its Fourier series ..." | "which means that", "Therefore," or a relative clause |
| "and" joining statements [`and-joins-statements`] (optional rule) | "X meets Y, and the sinogram is ..."; a sentence starting with "And" | "with ...", "which ...", "while ...", or a new sentence with a connector |
| Unconnected sentence [`unconnected-sentence`] (optional rule, judgement) | "The cost is one pass over the data." | Open with Therefore, Furthermore, However, Finally, ..., or attach it with "which"/"while" |

## 4. Paragraph level

| Pattern | Fix |
|---------|-----|
| Closing summary sentence [`summary-closer`]: "Overall, these results demonstrate..." | End on the last new fact |
| Narrating the figure [`figure-narration`]: "Figure 3 shows the results of..." | Finding first, figure in brackets |
| Same shape every paragraph (judgement): claim, three supports, wrap-up | Length and shape follow content |
| Markdown habits [`markdown`]: bold lead-ins, bullets, `**` in LaTeX | Prose |

## 5. Section level (judgement)

| Section | Pattern | Fix |
|---------|---------|-----|
| Abstract | "In recent years..." opening; no numbers [`abstract-no-number`]; "paves the way" close | Problem first; key number; concrete implication |
| Introduction | Could open any paper in the field; gap is "remains underexplored" | Name exactly what is unknown and what it blocks |
| Related work | "A did X. B did Y. C did Z." | Group by idea; relate each group to this paper |
| Methods | Choices justified by adjectives | Reason or citation |
| Results | Interpretation mixed in | Finding, number, figure |
| Discussion | Results restated; generic limitations | Limitations specific to the design, and their effect on the conclusion |
| Conclusion | Abstract reworded; broad-impact promise | What is now known; one concrete next step |
| Captions | Title only | What is plotted, symbols, n, then the takeaway |

## 6. Integrity and policy

| Pitfall | Guard |
|---------|-------|
| Chat artefacts left in the text [`chat-artefact`] | Lint; never paste assistant chatter into `.tex` |
| Unresolved `\todo` at submission [`todo`] | `--submission` makes these errors |
| Undisclosed AI use | Draft the disclosure the journal requires (`venues/`) |
| AI-generated or AI-altered images of data | Figures come from real data via script; schematics are drawn, and disclosed if a generative tool was used |
| Hidden text aimed at AI reviewers | Never add it |
| Author cannot defend the text | Claims and outline checkpoints; additions list |
