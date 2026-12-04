#!/usr/bin/env python3
"""check_paper.py - lint a LaTeX paper for style patterns, references, bibliography and artefacts.

Usage:
    check_paper.py <paper-dir-or-tex-files...> [--submission] [--verify-dois]
                   [--abstract-words N] [--disable id1,id2] [--enable id1,id2]
                   [--strict] [--list-rules]

Findings are prompts to look, not verdicts. Suppress one line with "% lint: ok".
Per-paper settings live in a .paperlint file in the paper directory: one rule id per line
disables that rule; a line "allow: <phrase>" lets that phrase pass every phrase rule;
a line "enable: <id>" switches on an optional rule (personal style rules, off by default).
Exit code: 1 if any error (or any warning with --strict), else 0.
No dependencies beyond the Python standard library.
"""
from __future__ import annotations

import argparse
import json
import re
import statistics
import sys
import urllib.error
import urllib.parse
import urllib.request
from collections import Counter
from pathlib import Path

ERROR, WARN, INFO = "ERROR", "WARN", "INFO"

# --------------------------------------------------------------------------- rules
# id: (severity, advice, [regex alternatives])  - matched case-insensitively on prose lines
PHRASE_RULES: dict[str, tuple[str, str, list[str]]] = {
    "chat-artefact": (ERROR, "assistant chatter left in the manuscript", [
        r"as an ai (language )?model", r"regenerate response", r"as of my (last )?knowledge",
        r"i hope this helps", r"certainly[!,] here", r"here is the (revised|rewritten|updated) (version|text|paragraph)",
        r"i cannot (browse|access)", r"knowledge cutoff",
    ]),
    "marker-vocab": (WARN, "use a plain word or cut", [
        r"\bdelv(e|es|ed|ing)\b", r"\bpivotal\b", r"\bintrica(te|tely|cy|cies)\b", r"\btapestry\b",
        r"\btestament\b", r"\bshowcas(e|es|ed|ing)\b", r"\bleverag(e|es|ed|ing)\b", r"\brealm\b",
        r"\bseamless(ly)?\b", r"\bmultifaceted\b", r"\bmeticulous(ly)?\b", r"\bfoster(s|ed|ing)?\b",
        r"\bunderscor(e|es|ed|ing)\b", r"\bholistic(ally)?\b", r"\bgarner(s|ed|ing)?\b",
        r"\bever-evolving\b", r"\bcutting-edge\b", r"\bgame-chang\w+",
    ]),
    "soft-vocab": (INFO, "often filler; fine if it is a technical term here", [
        r"\bcrucial(ly)?\b", r"\brobust(ly|ness)?\b", r"\blandscape\b", r"\bcomprehensive(ly)?\b", r"\bvital\b", r"\bparamount\b",
        r"\bnuanced?\b", r"\bkey (role|factor|aspect|insight|challenge)s?\b",
    ]),
    "puffery": (WARN, "state the measured effect", [
        r"plays? an? (crucial|key|vital|pivotal|important|significant|central|critical) role",
        r"pav(e|es|ed|ing) the way", r"a (significant|major|important|crucial) step (towards?|forward)",
        r"sheds? (new )?light on", r"of (paramount|utmost|great) importance",
        r"opens? (up )?new (avenues|possibilities|horizons|directions)", r"holds? (great|significant|immense) (promise|potential)",
        r"has (attracted|gained|received|garnered) (considerable|significant|increasing|growing|much|great) (attention|interest)",
        r"in recent years", r"rapidly (evolving|growing|developing) field",
    ]),
    "hype": (WARN, "give the number or the comparison", [
        r"\bnovel\b", r"\bgroundbreaking\b", r"\bremarkabl[ey]\b", r"\bunprecedented\b",
        r"\brevolutionar(y|ise|ize)\w*", r"\bstate-of-the-art\b", r"\bexcellent\b", r"\boutstanding\b",
        r"\bsuperior\b", r"\bdramatic(ally)?\b",
    ]),
    "intensifier": (WARN, "cut, or give the number", [
        r"\bvery\b", r"\bhighly\b", r"\bextremely\b", r"\bgreatly\b", r"\bvastly\b", r"\bquite\b",
    ]),
    "stacked-hedge": (WARN, "keep one hedge", [
        r"\b(may|might|could|can)\s+(potentially|possibly|perhaps|conceivably)\b",
        r"\b(potentially|possibly)\s+(suggests?|indicates?|may|might|could)\b",
        r"\b(seems?|appears?) to (suggest|indicate)\b",
    ]),
    "filler": (WARN, "delete and say the thing", [
        r"it is (worth|important|interesting|noteworthy) (noting|to note|mentioning|to mention)( that)?",
        r"it should be (noted|mentioned|emphasi[sz]ed) that", r"it is well[- ]known that",
        r"it goes without saying", r"needless to say", r"in order to",
    ]),
    "negative-parallelism": (WARN, "state the point directly", [
        r"\bnot only\b", r"\bnot (merely|just|simply)\b[^.;]{0,80}\b(but|it is|rather)\b",
    ]),
    "trailing-participle": (WARN, "end the sentence; give the consequence its own sentence or cut it", [
        r",\s+(thereby\s+|thus\s+)?(highlighting|underscoring|showcasing|demonstrating|emphasi[sz]ing|enabling|paving|"
        r"underlining|reflecting|illustrating|indicating|suggesting|revealing|confirming|making|allowing|leading|"
        r"providing|ensuring|offering|facilitating|contributing|resulting|opening)\b",
    ]),
    "vague-attribution": (WARN, "name the study and cite it", [
        r"(recent|previous|prior|earlier|several|many|numerous) (studies|works?|research|reports|investigations) (have|has) (shown|demonstrated|reported|suggested|found|indicated)",
        r"researchers have (shown|demonstrated|found)", r"it has been (widely )?(shown|reported|demonstrated|suggested)",
        r"is widely (regarded|recogni[sz]ed|considered|accepted)",
    ]),
    "summary-closer": (WARN, "end the paragraph on the last new fact", [
        r"^(overall|in summary|in conclusion|to summari[sz]e|taken together|all in all|in essence|ultimately),",
    ]),
    "evaluative-opener": (WARN, "say what was expected and why", [
        r"^(interestingly|surprisingly|notably|importantly|remarkably|strikingly|intriguingly|crucially),",
    ]),
    "figure-narration": (WARN, "lead with the finding, cite the figure in brackets", [
        r"(figure|fig\.|table|tab\.)\s*~?\s*(\\[a-zA-Z]*ref\{[^}]*\}|\d+[a-z]?)\s+"
        r"(shows?|illustrates?|depicts?|presents?|displays?|demonstrates?|summari[sz]es|reports?)\b",
        r"\\[cC]ref\{(fig|tab):[^}]*\}\s+(shows?|illustrates?|depicts?|presents?|displays?|demonstrates?|summari[sz]es|reports?)\b",
        r"as (can be seen|shown|depicted|illustrated) in",
    ]),
    "em-dash": (INFO, "commas, brackets or two sentences (unless the author uses dashes)", [
        r"(?<!-)---(?!-)", r"\u2014",
    ]),
    "markdown": (ERROR, "markdown syntax in LaTeX", [
        r"\*\*[^*\n]+\*\*", r"^#{1,4} \w", r"^\s*[-*] \w", r"^```",
    ]),
}

STOCK_TRANSITIONS = r"^(moreover|furthermore|additionally|in addition|besides|likewise|consequently|hence|thus|therefore),"
UNQUANTIFIED = re.compile(
    r"\b(substantial(ly)?|significant(ly)?|considerabl[ey]|marked(ly)?|notabl[ey]|drastic(ally)?|"
    r"dramatic(ally)?|much|far|vastly)\s+(\w+\s+)?(outperform\w*|improv\w+|increas\w+|decreas\w+|reduc\w+|enhanc\w+|"
    r"higher|lower|better|worse|faster|slower|larger|smaller|greater)\b", re.I)

OTHER_RULES = {
    "stock-transition": (WARN, "many stock transitions (Moreover, Furthermore, ...): let the logic link sentences"),
    "unquantified": (WARN, "comparison without a number: give value, unit and baseline"),
    "sentence-rhythm": (INFO, "sentence lengths are uniform: vary with content"),
    "long-sentence": (INFO, "sentence over 45 words: consider splitting"),
    "cite-undefined": (ERROR, "citation key not in any .bib file"),
    "ref-undefined": (ERROR, "reference to a label that is not defined"),
    "label-duplicate": (ERROR, "label defined more than once"),
    "float-unreferenced": (WARN, "figure or table label never referenced in the text"),
    "bib-no-doi": (WARN, "article entry without a DOI: cannot be verified"),
    "bib-unused": (INFO, "bibliography entry never cited"),
    "doi-unresolved": (ERROR, "DOI not found at Crossref: the reference may not exist"),
    "doi-title-mismatch": (WARN, "title at Crossref differs from the .bib title: check the entry"),
    "doi-check-failed": (INFO, "could not reach Crossref to verify this DOI"),
    "abstract-missing": (INFO, "no abstract found"),
    "abstract-long": (WARN, "abstract over the word limit"),
    "abstract-cite": (WARN, "citation in the abstract"),
    "abstract-no-number": (WARN, "abstract has no number: state the key quantitative result"),
    "todo": (INFO, r"unresolved \todo (error with --submission)"),
    # optional rules: personal style rules, off unless switched on with "enable: <id>"
    # in .paperlint or with --enable (see OPT_IN below)
    "colon-in-prose": (ERROR, 'no colon in running prose: use "which means that", "Therefore," or a relative clause'),
    "and-joins-statements": (ERROR, '"and" only between list items: use "with", "which", "while" or a new sentence with a connector'),
    "unconnected-sentence": (WARN, "short sentence with no link to the previous one: open with a connector or attach it with which/while"),
}

ALL_RULES = {**{k: (v[0], v[1]) for k, v in PHRASE_RULES.items()}, **OTHER_RULES}

# Rules that encode one author's preferences rather than general advice. They are off by
# default; an author whose profile includes them switches them on per paper.
OPT_IN = {"colon-in-prose", "and-joins-statements", "unconnected-sentence"}

# --------------------------------------------------------------------------- text helpers
COMMENT = re.compile(r"(?<!\\)%.*")
SKIP_LINE = re.compile(r"^\s*\\(newcommand|renewcommand|providecommand|def|let|usepackage|documentclass|"
                       r"DeclareMathOperator|graphicspath|bibliographystyle|bibliography|input|include|"
                       r"setlength|title|author|date|affil|email|begin|end|label|includegraphics|centering|"
                       r"toprule|midrule|bottomrule|hline|maketitle|tableofcontents)\b")
NONPROSE_CMD = re.compile(r"\\(label|ref|cref|Cref|eqref|autoref|pageref|cite[a-zA-Z]*|includegraphics|input|"
                          r"include|url|href|qty|num|unit|SI|si)\*?(\[[^\]]*\])*\{[^}]*\}(\{[^}]*\})?")
INLINE_MATH = re.compile(r"\$[^$]*\$|\\\([^)]*\\\)")
ANY_CMD = re.compile(r"\\[a-zA-Z@]+\*?(\[[^\]]*\])?")
MATH_ENV = re.compile(r"\\begin\{(equation|align|gather|multline|eqnarray|displaymath|tabular|tabularx|tikzpicture|"
                      r"lstlisting|verbatim)\*?\}")
MATH_ENV_END = re.compile(r"\\end\{(equation|align|gather|multline|eqnarray|displaymath|tabular|tabularx|tikzpicture|"
                          r"lstlisting|verbatim)\*?\}")
SENT_SPLIT = re.compile(r"(?<=[.!?])\s+(?=[A-Z])")

# author rules: colons, "and" between statements, sentence connection
HEADING = re.compile(r"^\s*\\(part|chapter|section|subsection|subsubsection|paragraph|subparagraph)\*?\b")
COLON_STRIP = re.compile(
    r"\\\[.*?\\\]"                                              # display maths on one line
    r"|\\(texttt|path|lstinline|nolinkurl)\*?\{[^}]*\}"            # code and paths
    r"|\\todo\*?(\[[^\]]*\])?\{[^}]*\}"                          # author notes
    r"|\\[a-zA-Z]+\*?\[[^\]]*\]"                                  # optional arguments (\item[..], \hyperref[sec:x])
    r"|\b[a-z][a-z0-9+.\-]*://\S+|\b(doi|arxiv|mailto):\S+", re.I)  # bare URLs and identifiers
COLON = re.compile(r"(?<!\d):|:(?!\d)")                           # not between digits (ratios, times)
AND_JOIN = re.compile(r",\s+and\b\s*", re.I)
AND_START = re.compile(r"(?:^|(?<=[.!?])\s+)And\b")
AND_SUBJECT = re.compile(r"^(we|it|they|this|these|those|there)\b", re.I)
FINITE_VERB = re.compile(
    r"\b(is|are|was|were|has|have|had|can|could|may|might|must|shall|should|will|would|do|does|did|"
    r"shows?|showed|gives?|gave|yields?|yielded|becomes?|became|remains?|remained|follows?|followed|holds?|held|"
    r"leads?|led|provides?|provided|requires?|required|allows?|allowed|depends?|depended|increases?|increased|"
    r"decreases?|decreased|contains?|contained|uses?|used|obtains?|obtained|finds?|found|observes?|observed|"
    r"reports?|reported|meets?|met|reduces?|reduced|produces?|produced|results?|resulted|means?|meant|"
    r"appears?|appeared|occurs?|occurred|takes?|took|makes?|made|needs?|needed|agrees?|agreed)\b", re.I)
CONNECTED_START = re.compile(
    r"^(therefore|furthermore|however|in particular|as a (consequence|result)|finally|subsequently|first|second|third|"
    r"then|thus|consequently|in addition|in contrast|by contrast|instead|similarly|conversely|nevertheless|"
    r"for (example|instance|this reason|these|this)|specifically|here|while|whereas|although|since|because|after|"
    r"before|once|when|if|to this end|in (this|that|these|both|all|each|the same)|on the other hand|"
    r"at the same time|as (shown|expected|before|in)|note that|this|these|those|such|the (same|latter|former)|"
    r"its?|they|their|both|each|with (this|these)|from (this|these)|under (this|these))\b", re.I)
CONNECTED_INSIDE = re.compile(r"\b(which|while|whereas)\b", re.I)


def strip_comment(line: str) -> str:
    return COMMENT.sub("", line)


def to_prose(line: str) -> str:
    """Remove command arguments that are not prose, and inline maths."""
    line = NONPROSE_CMD.sub(" ", line)
    line = INLINE_MATH.sub(" MATH ", line)
    return line


def plain_words(text: str) -> list[str]:
    text = ANY_CMD.sub(" ", to_prose(text))
    text = re.sub(r"[{}~\\]", " ", text)
    return re.findall(r"[A-Za-z][A-Za-z'\-]*|\d[\d.,]*", text)


def and_joins(prose: str, prev: str, nxt: str) -> str | None:
    """Return the offending text if "and" joins two statements on this line, else None.

    Heuristic: ", and" followed by a clause with a finite verb (or a pronoun subject), unless the
    words before it look like the last item of a comma-separated list ("A, B, and C are ...").
    """
    m = AND_START.search(prose)
    if m:
        return "And"
    text = prose + " " + nxt
    for m in AND_JOIN.finditer(text):
        if m.start() > len(prose):
            break
        before = re.split(r"[.!?;:]\s", prev + " " + text[:m.start()])[-1]
        if "," in before:
            item = before.rsplit(",", 1)[1]
            if len(item.split()) <= 4 and not FINITE_VERB.search(item):
                continue  # serial comma in a list
        tail = re.split(r"[,.;:!?]", text[m.end():])[0]
        if AND_SUBJECT.match(tail) or FINITE_VERB.search(tail):
            return ", and " + " ".join(tail.split()[:6])
    return None


def check_connection(para: list[tuple[int, str]], f: "Findings", rel: str, suppressed: set[int]):
    """Flag short sentences inside a paragraph that do not link to the sentence before (judgement)."""
    if not para:
        return
    text, starts = "", []
    for n, chunk in para:
        starts.append((len(text), n))
        text += re.sub(r"[{}~]", " ", ANY_CMD.sub(" ", chunk)).replace("MATH", "math") + " "
    pos = [0] + [m.end() for m in SENT_SPLIT.finditer(text)] + [len(text)]
    for a, b in list(zip(pos, pos[1:]))[1:]:  # the first sentence opens the paragraph
        sent = text[a:b].strip()
        k = len(re.findall(r"[A-Za-z][A-Za-z'\-]*", sent))
        line = max(n for off, n in starts if off <= a)
        if 3 <= k <= 14 and line not in suppressed and not CONNECTED_START.match(sent) \
                and not CONNECTED_INSIDE.search(sent):
            f.add("unconnected-sentence", rel, line, sent)


class Findings:
    def __init__(self, disabled: set[str], allow: list[str] | None = None):
        self.items: list[tuple[str, int, str, str, str, str]] = []
        self.disabled = disabled
        self.allow = [a.lower() for a in (allow or [])]

    def allowed(self, matched: str) -> bool:
        """True if the matched text contains a phrase the author has allowed in .paperlint."""
        m = matched.lower()
        return any(a in m for a in self.allow)

    def add(self, rule: str, path: str, line: int, excerpt: str = "", severity: str | None = None, extra: str = ""):
        if rule in self.disabled:
            return
        sev, advice = ALL_RULES[rule]
        self.items.append((path, line, severity or sev, rule, advice + (f" ({extra})" if extra else ""), excerpt.strip()[:110]))


# --------------------------------------------------------------------------- file scanning
def collect_files(targets: list[str]) -> tuple[list[Path], list[Path], Path]:
    tex, bib = [], []
    root = Path(targets[0]) if Path(targets[0]).is_dir() else Path(targets[0]).parent
    for t in targets:
        p = Path(t)
        if p.is_dir():
            tex += sorted(q for q in p.rglob("*.tex") if not any(part.startswith(".") for part in q.parts))
            bib += sorted(p.rglob("*.bib"))
        elif p.suffix == ".tex":
            tex.append(p)
        elif p.suffix == ".bib":
            bib.append(p)
    if not bib:
        bib = sorted(root.rglob("*.bib"))
    return tex, bib, root


def scan_tex(path: Path, rel: str, f: Findings, state: dict):
    raw_lines = path.read_text(encoding="utf-8", errors="replace").splitlines()
    has_document = any(r"\begin{document}" in l for l in raw_lines)
    in_body = not has_document
    in_math = False
    prose_chunks: list[str] = []
    transitions = 0
    caption_depth = 0                     # brace depth inside a \caption{...}
    in_display = False                    # inside \[ ... \]
    para: list[tuple[int, str]] = []      # (line, prose) of the current paragraph
    suppressed_lines: set[int] = set()
    prev_prose = ""

    for n, raw in enumerate(raw_lines, 1):
        suppressed = bool(re.search(r"%\s*lint:\s*ok", raw))
        line = strip_comment(raw)

        # structure facts are collected everywhere, including the preamble
        for m in re.finditer(r"\\label\{([^}]*)\}", line):
            state["labels"].setdefault(m.group(1), []).append((rel, n))
        for m in re.finditer(r"\\(?:ref|cref|Cref|eqref|autoref|pageref)\*?\{([^}]*)\}", line):
            for key in m.group(1).split(","):
                state["refs"].append((key.strip(), rel, n))
        for m in re.finditer(r"\\cite[a-zA-Z]*\*?(?:\[[^\]]*\])*\{([^}]*)\}", line):
            for key in m.group(1).split(","):
                state["cites"].append((key.strip(), rel, n))
        if re.search(r"\\todo\b", line):
            state["todos"].append((rel, n, line))

        if r"\begin{document}" in line:
            in_body = True
            continue
        if not in_body:
            continue
        if MATH_ENV.search(line):
            in_math = True
        if in_math:
            if MATH_ENV_END.search(line):
                in_math = False
            continue
        stripped = line.strip()
        if not stripped:
            prose_chunks.append("\n")
            check_connection(para, f, rel, suppressed_lines)
            para, prev_prose = [], ""
            continue
        if suppressed:
            suppressed_lines.add(n)
        # captions and display maths are not running prose for the author rules
        in_caption = caption_depth > 0 or r"\caption" in stripped
        if in_caption:
            part = stripped if caption_depth > 0 else stripped[stripped.index(r"\caption"):]
            caption_depth = max(0, caption_depth + part.count("{") - part.count("}"))
        was_display = in_display
        if in_display:
            in_display = r"\]" not in stripped
        elif r"\[" in stripped and r"\]" not in stripped.split(r"\[")[-1]:
            in_display = True
        heading = bool(HEADING.match(stripped))
        if heading:
            check_connection(para, f, rel, suppressed_lines)
            para, prev_prose = [], ""

        # markdown and figure narration need the raw (comment-free) line
        if not suppressed:
            for rule in ("markdown", "figure-narration"):
                for pat in PHRASE_RULES[rule][2]:
                    if re.search(pat, stripped, re.I):
                        f.add(rule, rel, n, stripped)
                        break

        if SKIP_LINE.match(stripped) and not re.match(r"^\s*\\(begin|end)\{abstract\*?\}", stripped):
            continue
        prose = to_prose(stripped).strip()
        if not prose:
            continue
        prose_chunks.append(prose)
        running = not (in_caption or heading or was_display or in_display)
        if running:
            para.append((n, prose))
        if suppressed:
            prev_prose = prose
            continue

        # author rules
        if running and COLON.search(COLON_STRIP.sub(" ", prose)):
            f.add("colon-in-prose", rel, n, prose)
        if not heading and not was_display:
            nxt = strip_comment(raw_lines[n]).strip() if n < len(raw_lines) else ""
            nxt = "" if SKIP_LINE.match(nxt) or HEADING.match(nxt) else to_prose(nxt)
            joined = and_joins(prose, prev_prose, nxt)
            if joined:
                f.add("and-joins-statements", rel, n, prose, extra=f"'{joined}'")
        prev_prose = prose

        for rule, (_, _, patterns) in PHRASE_RULES.items():
            if rule in ("markdown", "figure-narration"):
                continue
            hit = None
            for pat in patterns:
                hit = next((m for m in re.finditer(pat, prose, re.I) if not f.allowed(m.group(0))), None)
                if hit:
                    f.add(rule, rel, n, prose, extra=f"'{hit.group(0).strip()}'")
                    break
        # sentence-start rules also apply to sentences that start mid-line
        for sent in SENT_SPLIT.split(prose)[1:]:
            for rule in ("summary-closer", "evaluative-opener"):
                for pat in PHRASE_RULES[rule][2]:
                    if re.search(pat, sent, re.I):
                        f.add(rule, rel, n, sent)
        for sent in SENT_SPLIT.split(prose):
            if re.search(STOCK_TRANSITIONS, sent, re.I):
                transitions += 1
        m = UNQUANTIFIED.search(prose)
        if m and not re.search(r"\d|\\res[A-Za-z]+|MATH", prose):
            f.add("unquantified", rel, n, prose, extra=f"'{m.group(0)}'")

    check_connection(para, f, rel, suppressed_lines)

    # per-file statistics
    text = " ".join(c for c in prose_chunks if c != "\n")
    words = plain_words(text)
    state["words"] += len(words)
    lengths = []
    for sent in SENT_SPLIT.split(ANY_CMD.sub(" ", text)):
        k = len(re.findall(r"[A-Za-z][A-Za-z'\-]*", sent))
        if k >= 3:
            lengths.append(k)
            if k > 45:
                f.add("long-sentence", rel, 0, sent, extra=f"{k} words")
    state["sentence_lengths"] += lengths
    if len(words) >= 150 and transitions and transitions / len(words) * 1000 > 4:
        f.add("stock-transition", rel, 0, extra=f"{transitions} in {len(words)} words")
    if len(lengths) >= 12:
        mean, sd = statistics.mean(lengths), statistics.pstdev(lengths)
        if sd / mean < 0.30:
            f.add("sentence-rhythm", rel, 0, extra=f"mean {mean:.0f} words, sd {sd:.1f}")
    return "\n".join(strip_comment(l) for l in raw_lines)


# --------------------------------------------------------------------------- bibliography
def parse_bib(paths: list[Path]) -> dict[str, dict]:
    entries: dict[str, dict] = {}
    for p in paths:
        text = p.read_text(encoding="utf-8", errors="replace")
        starts = [m for m in re.finditer(r"@(\w+)\s*\{\s*([^,\s]+)\s*,", text)]
        for i, m in enumerate(starts):
            kind = m.group(1).lower()
            if kind in ("string", "comment", "preamble"):
                continue
            body = text[m.end(): starts[i + 1].start() if i + 1 < len(starts) else len(text)]
            doi = re.search(r"\bdoi\s*=\s*[{\"]\s*([^}\"]+?)\s*[}\"]", body, re.I)
            title = re.search(r"(?<![a-z])title\s*=\s*[{\"](.+?)[}\"]\s*,?\s*(\n|$)", body, re.I | re.S)
            line = text[: m.start()].count("\n") + 1
            entries[m.group(2)] = {
                "type": kind, "file": str(p), "line": line,
                "doi": re.sub(r"^https?://(dx\.)?doi\.org/", "", doi.group(1)) if doi else None,
                "title": re.sub(r"[{}\\]", "", title.group(1)) if title else None,
            }
    return entries


def title_tokens(s: str) -> set[str]:
    return {w for w in re.findall(r"[a-z0-9]+", s.lower()) if len(w) > 3}


def verify_dois(entries: dict[str, dict], f: Findings, root: Path):
    for key, e in entries.items():
        if not e["doi"]:
            continue
        rel = relpath(Path(e["file"]), root)
        url = "https://api.crossref.org/works/" + urllib.parse.quote(e["doi"], safe="/")
        req = urllib.request.Request(url, headers={"User-Agent": "check_paper/1.0 (paper lint)"})
        try:
            with urllib.request.urlopen(req, timeout=15) as resp:
                data = json.load(resp)
        except urllib.error.HTTPError as err:
            if err.code == 404:
                f.add("doi-unresolved", rel, e["line"], f"{key}: {e['doi']}")
            else:
                f.add("doi-check-failed", rel, e["line"], f"{key}: HTTP {err.code}")
            continue
        except Exception as err:  # network down, timeout
            f.add("doi-check-failed", rel, e["line"], f"{key}: {err}")
            continue
        found = " ".join(data.get("message", {}).get("title", []) or [])
        if e["title"] and found:
            a, b = title_tokens(e["title"]), title_tokens(found)
            if a and b and len(a & b) / len(a | b) < 0.5:
                f.add("doi-title-mismatch", rel, e["line"], f"{key}: Crossref has '{found[:70]}'")


# --------------------------------------------------------------------------- whole-paper checks
def relpath(p: Path, root: Path) -> str:
    try:
        return str(p.resolve().relative_to(root.resolve()))
    except ValueError:
        return str(p)


def check_structure(state: dict, bib: dict[str, dict], bib_found: bool, f: Findings, root: Path, submission: bool):
    labels = state["labels"]
    for name, places in labels.items():
        if len(places) > 1:
            for rel, n in places[1:]:
                f.add("label-duplicate", rel, n, name)
    referenced = set()
    for key, rel, n in state["refs"]:
        referenced.add(key)
        if key and key not in labels:
            f.add("ref-undefined", rel, n, key)
    for name, places in labels.items():
        if name.startswith(("fig:", "tab:")) and name not in referenced:
            f.add("float-unreferenced", places[0][0], places[0][1], name)
    cited = set()
    for key, rel, n in state["cites"]:
        cited.add(key)
        if bib_found and key and key not in bib:
            f.add("cite-undefined", rel, n, key)
    for key, e in bib.items():
        rel = relpath(Path(e["file"]), root)
        if key in cited and e["type"] == "article" and not e["doi"]:
            f.add("bib-no-doi", rel, e["line"], key)
        if key not in cited:
            f.add("bib-unused", rel, e["line"], key)
    for rel, n, line in state["todos"]:
        f.add("todo", rel, n, line, severity=ERROR if submission else INFO)


def check_abstract(full_text: str, limit: int, f: Findings, where: str):
    m = re.search(r"\\begin\{abstract\*?\}(.*?)\\end\{abstract\*?\}", full_text, re.S)
    if not m:
        f.add("abstract-missing", where, 0)
        return
    body = m.group(1)
    if re.search(r"\\input\{", body):
        return  # abstract lives in another file whose text is not inlined here
    n_words = len(plain_words(body))
    if n_words > limit:
        f.add("abstract-long", where, 0, extra=f"{n_words} words, limit {limit}")
    if re.search(r"\\cite", body):
        f.add("abstract-cite", where, 0)
    if n_words > 30 and not re.search(r"\d|\\res[A-Za-z]+|\\(qty|num|SI)\b", body):
        f.add("abstract-no-number", where, 0)


def inline_inputs(main_text: str, texts: dict[str, str]) -> str:
    """Replace \\input{sections/x} by the file's text when we have it (one level is enough for abstracts)."""
    def repl(m):
        name = m.group(1)
        for rel, text in texts.items():
            stem = rel[:-4] if rel.endswith(".tex") else rel
            if stem == name or rel == name or stem.endswith("/" + name):
                return text
        return m.group(0)
    return re.sub(r"\\input\{([^}]*)\}", repl, main_text)


# --------------------------------------------------------------------------- main
def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("targets", nargs="*", default=["."])
    ap.add_argument("--submission", action="store_true", help=r"remaining \todo are errors")
    ap.add_argument("--verify-dois", action="store_true", help="look up DOIs at Crossref (network)")
    ap.add_argument("--abstract-words", type=int, default=250)
    ap.add_argument("--disable", default="", help="comma-separated rule ids to turn off")
    ap.add_argument("--enable", default="", help="comma-separated optional rule ids to turn on")
    ap.add_argument("--strict", action="store_true", help="warnings also give exit code 1")
    ap.add_argument("--list-rules", action="store_true")
    args = ap.parse_args()

    if args.list_rules:
        for rule, (sev, advice) in sorted(ALL_RULES.items()):
            tag = " [optional, off by default]" if rule in OPT_IN else ""
            print(f"{rule:22s} {sev:5s} {advice}{tag}")
        return 0

    tex_files, bib_files, root = collect_files(args.targets)
    if not tex_files:
        print("No .tex files found.", file=sys.stderr)
        return 2

    disabled = {r.strip() for r in args.disable.split(",") if r.strip()}
    enabled = {r.strip() for r in args.enable.split(",") if r.strip()}
    allow: list[str] = []
    lint_file = root / ".paperlint"
    if lint_file.exists():
        for line in lint_file.read_text().splitlines():
            line = line.split("#")[0].strip()
            if line.lower().startswith("allow:"):
                phrase = line.split(":", 1)[1].strip()
                if phrase:
                    allow.append(phrase)
            elif line.lower().startswith("enable:"):
                rule = line.split(":", 1)[1].strip()
                if rule:
                    enabled.add(rule)
            elif line:
                disabled.add(line)
    unknown = (disabled | enabled) - set(ALL_RULES)
    if unknown:
        print(f"Unknown rule id(s) ignored: {', '.join(sorted(unknown))}", file=sys.stderr)
    not_optional = enabled - OPT_IN - unknown
    if not_optional:
        print(f"Already on by default (enable: not needed): {', '.join(sorted(not_optional))}", file=sys.stderr)
    enabled_optional = (enabled & OPT_IN) - disabled

    f = Findings(disabled | (OPT_IN - enabled_optional), allow)
    state = {"labels": {}, "refs": [], "cites": [], "todos": [], "words": 0, "sentence_lengths": []}
    texts: dict[str, str] = {}
    for p in tex_files:
        rel = relpath(p, root)
        texts[rel] = scan_tex(p, rel, f, state)

    bib = parse_bib(bib_files)
    check_structure(state, bib, bool(bib_files), f, root, args.submission)

    main_rel = next((r for r, t in texts.items() if r"\begin{document}" in t), None)
    combined = inline_inputs(texts[main_rel], texts) if main_rel else "\n".join(texts.values())
    if r"\begin{abstract" not in combined:
        combined = "\n".join(texts.values())
    check_abstract(combined, args.abstract_words, f, main_rel or "(paper)")

    doi_note = ""
    if args.verify_dois:
        cited = {k: e for k, e in bib.items() if any(k == c[0] for c in state["cites"])}
        verify_dois(cited, f, root)
        with_doi = sum(1 for e in cited.values() if e["doi"])
        doi_note = f"DOIs looked up: {with_doi} of {len(cited)} cited entries ({len(cited) - with_doi} have no DOI and were not verified)"

    # ----------------------------------------------------------------------- report
    order = {ERROR: 0, WARN: 1, INFO: 2}
    f.items.sort(key=lambda x: (x[0], x[1], order[x[2]]))
    current = None
    for path, line, sev, rule, advice, excerpt in f.items:
        if path != current:
            print(f"\n{path}")
            current = path
        loc = f"{line:>5}" if line else "    -"
        print(f"  {loc}  {sev:5s} {rule}: {advice}")
        if excerpt:
            print(f"         > {excerpt}")

    counts = Counter(sev for _, _, sev, _, _, _ in f.items)
    by_rule = Counter(rule for _, _, _, rule, _, _ in f.items)
    print("\n" + "-" * 60)
    lengths = state["sentence_lengths"]
    if lengths:
        print(f"Words: {state['words']}   Sentences: {len(lengths)}   "
              f"Sentence length: mean {statistics.mean(lengths):.1f}, sd {statistics.pstdev(lengths):.1f}")
    print(f"Files: {len(tex_files)} tex, {len(bib_files)} bib ({len(bib)} entries)   "
          f"Citations: {len(set(c[0] for c in state['cites']))} keys")
    if doi_note:
        print(doi_note)
    if by_rule:
        print("By rule: " + ", ".join(f"{r} {c}" for r, c in by_rule.most_common()))
    print(f"Errors: {counts[ERROR]}   Warnings: {counts[WARN]}   Info: {counts[INFO]}")
    if disabled & set(ALL_RULES):
        print(f"Disabled rules: {', '.join(sorted(disabled & set(ALL_RULES)))}")
    if enabled_optional:
        print(f"Optional rules on: {', '.join(sorted(enabled_optional))}")
    if allow:
        print(f"Allowed phrases: {', '.join(allow)}")

    if counts[ERROR] or (args.strict and counts[WARN]):
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
