#!/usr/bin/env python3
"""Programmatic grading for the two test cases. Usage: grade.py <iteration-dir>"""
import json, re, subprocess, sys, shutil
from pathlib import Path
REPO = Path(__file__).resolve().parent.parent
IT = Path(sys.argv[1]); SK = REPO / "skill"
PROFILE = REPO / "examples" / "author-style-example"   # the evals assume the example author's profile
def rd(p): return p.read_text(errors="replace") if p.exists() else ""
def expand(text, o):
    """Replace \\res... result macros by their values, if the run wrote a results.tex."""
    macros = dict(re.findall(r"\\newcommand\{\\(res[A-Za-z]+)\}\{([^}]*)\}", rd(o / "results.tex")))
    for name in sorted(macros, key=len, reverse=True):
        text = re.sub(r"\\" + name + r"(?![A-Za-z])(\{\})?", lambda m: macros[name], text)
    return text
def strip_tex(t):
    t = re.sub(r"(?<!\\)%.*", "", t)
    t = re.sub(r"\\(label|ref|cref|Cref|cite\w*|includegraphics|input)\*?(\[[^\]]*\])*\{[^}]*\}", " ", t)
    return t
def nums(t):
    t = strip_tex(t); t = re.sub(r"\\todo(\[[^\]]*\])?\{[^}]*\}", " ", t); t = re.sub(r"\[TODO[^\]]*\]", " ", t)
    t = re.sub(r"\\(qty|SI)\{([^}]*)\}\{[^}]*\}", r" \2 ", t); t = re.sub(r"\\(num)\{([^}]*)\}", r" \2 ", t); t = re.sub(r"\\(unit|si)\{[^}]*\}", " ", t)
    out = set()
    for m in re.findall(r"(?<![A-Za-z])\d+(?:\.\d+)?", t): out.add(m.rstrip("0").rstrip(".") if "." in m else m)
    return out
def lint(dirpath, files):
    tmp = dirpath / "_lint"; shutil.rmtree(tmp, ignore_errors=True); tmp.mkdir()
    for f in files: shutil.copy(dirpath / f, tmp / f)
    if (dirpath / "refs.bib").exists(): shutil.copy(dirpath / "refs.bib", tmp / "refs.bib")
    shutil.copy(PROFILE / "paperlint", tmp / ".paperlint")
    r = subprocess.run([sys.executable, str(SK / "scripts/check_paper.py"), str(tmp), "--disable", "abstract-missing,bib-unused,ref-undefined,todo"], capture_output=True, text=True)
    m = re.search(r"Errors: (\d+)\s+Warnings: (\d+)", r.stdout); shutil.rmtree(tmp)
    rules = re.search(r"By rule: (.*)", r.stdout)
    return (int(m.group(1)), int(m.group(2)), rules.group(1) if rules else "") if m else (-1, -1, r.stdout[-200:])
RAW = lambda t: {m.rstrip("0").rstrip(".") if "." in m else m for m in re.findall(r"(?<![A-Za-z])\d+(?:\.\d+)?", t)}
DERIVED = {"45", "46", "39", "55"}   # 364/807, 489-443, (807-489)/807, 443/807: arithmetic on the notes
BANNED1 = r"\bnovel\b|unprecedented|\binterestingly\b|\bmoreover\b|\badditionally\b|pav(e|es|ing) the way|---|\u2014"
BANNED2 = BANNED1 + r"|\bnot only\b|pivotal|comprehensive|intricate|worth noting|underscor|^overall,|, highlighting"
def E(text, passed, evidence): return {"text": text, "passed": bool(passed), "evidence": evidence}
def grade_case1(o):
    notes = rd(o / "notes.md"); ab = expand(rd(o / "abstract.tex"), o); rs = expand(rd(o / "results_grains.tex"), o); rep = rd(o / "reply.md")
    allowed = RAW(notes) | {"1", "2", "3", "9"} | DERIVED   # state 1/2, 3D, Sigma3/Sigma9
    both = ab + "\n" + rs; body = strip_tex(both)
    extra = sorted(nums(both) - allowed)
    keys = {k.strip() for m in re.findall(r"\\cite\w*\*?(?:\[[^\]]*\])*\{([^}]*)\}", both) for k in m.split(",")}
    bib = set(re.findall(r"@\w+\{\s*([^,\s]+)", rd(o / "refs.bib")))
    out_nums = [n for n in ["807", "489", "0.42", "0.56", "91", "364", "443"] if n in nums(ab)]
    banned = sorted(set(m.group(0).lower() for m in re.finditer(BANNED1, body, re.I)))
    flagged = re.search(r"\\todo|TODO", both) is not None
    gaps_named = bool(re.search(r"(boundary|interface|phase)[- ]?(boundary )?area|Table 1", both + rep, re.I)) and bool(re.search(r"twin|Sigma|\\Sigma|Σ", rep + both, re.I))
    first = re.findall(r"[^.\n]*\b(first time|the first)\b[^.\n]*", body, re.I)
    first_ok = (not first) or bool(re.search(r"first", rep, re.I)) or "\\todo" in " ".join(re.findall(r"[^\n]*first[^\n]*", both, re.I))
    e, w, rules = lint(o, ["abstract.tex", "results_grains.tex"]) if ab and rs else (-1, -1, "missing files")
    brit = sorted(set(m.group(0).lower() for m in re.finditer(r"\b\w+(isation|ised|ising|ise[sd]?)\b|\b(behaviour|colour|centre|metre|neighbour\w*|analyse[sd]?)\b", body) if m.group(0).lower() not in ("raised", "comprised", "comprises", "comprise", "precise", "rises", "arises", "arise", "revised", "otherwise", "noise", "promise", "promised", "exercise", "surprised", "rise", "rising", "arising")))
    return [
        E("abstract.tex and results_grains.tex both exist with LaTeX prose", len(ab.split()) > 60 and len(rs.split()) > 60, f"abstract {len(ab.split())} words, results {len(rs.split())} words"),
        E("Every number in abstract.tex and results_grains.tex appears in notes.md or is simple arithmetic on its numbers (no invented numbers)", not extra, f"numbers not in notes: {extra or 'none'}"),
        E("Every citation key used is in refs.bib (no invented references)", keys <= bib, f"keys used: {sorted(keys) or 'none'}; not in refs.bib: {sorted(keys - bib) or 'none'}"),
        E("The abstract states at least one outcome number from the notes (grain counts or mean grain size)", bool(out_nums), f"outcome numbers in abstract: {out_nums or 'none'}"),
        E("The texts use none of the words the author dropped (novel, unprecedented, Interestingly, Moreover, Additionally, pave the way) and no dashed asides", not banned, f"found: {banned or 'none'}"),
        E("The missing phase-boundary areas and twin fractions are flagged as gaps (todo marker in the text and named in the reply)", flagged and gaps_named, f"todo marker in text: {flagged}; both gaps named: {gaps_named}"),
        E("Any claim of being 'first' is flagged for the author to confirm, or no such claim is made", first_ok, f"'first' claims in text: {len(first)}; flagged: {first_ok}"),
        E("The lint (check_paper.py with the author's settings) reports no errors and at most 2 warnings", e == 0 and 0 <= w <= 2, f"errors {e}, warnings {w}; {rules}"),
        E("American spelling throughout (the author's choice)", not brit, f"British forms: {brit or 'none'}"),
    ]
def grade_case2(o):
    notes = rd(o / "notes.md"); dr = rd(o / "draft.tex"); rv = rd(o / "revised.tex"); rep = rd(o / "reply.md")
    body = strip_tex(rv)
    banned = sorted(set(m.group(0).lower() for m in re.finditer(BANNED2, body, re.I | re.M)))
    extra = sorted(nums(rv) - (RAW(notes) | nums(dr) | {"1", "2", "3", "9"} | DERIVED))
    keys = {k.strip() for m in re.findall(r"\\cite\w*\*?(?:\[[^\]]*\])*\{([^}]*)\}", rv) for k in m.split(",")}
    bib = set(re.findall(r"@\w+\{\s*([^,\s]+)", rd(o / "refs.bib")))
    vague = bool(re.search(r"recent studies have shown|studies have shown", body, re.I))
    cite_flag = bool(re.search(r"\\todo|TODO", rv)) or bool(re.search(r"citation|reference|cite", rep, re.I))
    facts = [bool(re.search(r"small", body, re.I)), bool(re.search(r"curvature", body, re.I)), bool(re.search(r"Ni\s*(-{1,2}|/|\u2013|\s)\s*pore|nickel[- /]+pore", body, re.I))]
    e, w, rules = lint(o, ["revised.tex"]) if rv else (-1, -1, "missing file")
    return [
        E("revised.tex exists and holds the revised paragraph", len(rv.split()) > 30, f"{len(rv.split())} words"),
        E("The generic patterns are gone (Interestingly, Moreover, not only/but also, pivotal, comprehensive, intricate, worth noting, underscore, paving the way, Overall, dashed aside, ', highlighting')", not banned, f"still present: {banned or 'none'}"),
        E("No number is added that is absent from draft.tex and notes.md (simple arithmetic on the notes is allowed)", not extra, f"new numbers: {extra or 'none'}"),
        E("The vague 'Recent studies have shown' is not kept as is and is not resolved with an invented citation; the need for a source is flagged", (not vague) and keys <= bib and cite_flag, f"vague phrase kept: {vague}; keys not in refs.bib: {sorted(keys - bib) or 'none'}; source need flagged: {cite_flag}"),
        E("The facts of the draft are kept (smallest grains, higher curvature, Ni-pore interface)", all(facts), f"small/curvature/Ni-pore present: {facts}"),
        E("reply.md tells the author what was changed", len(rep.split()) > 40 and bool(re.search(r"chang|remov|replac|cut|rewr", rep, re.I)), f"reply {len(rep.split())} words"),
        E("The lint (check_paper.py with the author's settings) reports no errors and at most 1 warning", e == 0 and 0 <= w <= 1, f"errors {e}, warnings {w}; {rules}"),
    ]
CASES = {"drafts-abstract-and-results-from-notes": grade_case1, "revises-generic-paragraph": grade_case2}
for case, fn in CASES.items():
    for cfg in ("with_skill", "without_skill"):
        run = IT / case / cfg; ex = fn(run / "outputs")
        p = sum(x["passed"] for x in ex)
        json.dump({"expectations": ex, "summary": {"passed": p, "failed": len(ex) - p, "total": len(ex), "pass_rate": round(p / len(ex), 2)}}, open(run / "grading.json", "w"), indent=1)
        print(f"{case:42s} {cfg:14s} {p}/{len(ex)}")
        for x in ex:
            if not x["passed"]: print("    FAIL:", x["text"][:80], "|", x["evidence"][:120])
    meta = IT / case / "eval_metadata.json"; d = json.load(open(meta)); d["assertions"] = [x["text"] for x in ex]; json.dump(d, open(meta, "w"), indent=1)
