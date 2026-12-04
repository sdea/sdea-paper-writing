#!/usr/bin/env bash
# build.sh - compile a paper with latexmk and fail on undefined references or citations.
# Usage: build.sh [paper-dir] [main-file]     (defaults: current directory, main.tex)
set -u

dir="${1:-.}"
main="${2:-main.tex}"

if ! command -v latexmk >/dev/null 2>&1; then
  echo "ERROR: latexmk not found. Install TeX Live (e.g. 'sudo apt install texlive-full latexmk')." >&2
  exit 2
fi

cd "$dir" || { echo "ERROR: cannot enter $dir" >&2; exit 2; }
[ -f "$main" ] || { echo "ERROR: $main not found in $dir" >&2; exit 2; }

base="${main%.tex}"
latexmk -pdf -interaction=nonstopmode -halt-on-error -file-line-error "$main" >"$base.build.out" 2>&1
status=$?

log="$base.log"
if [ $status -ne 0 ]; then
  echo "BUILD FAILED. First errors:"
  grep -n -E "^[^ ]+:[0-9]+: |^! " "$base.build.out" | head -20
  echo "(full output: $dir/$base.build.out)"
  exit 1
fi

fail=0
undefined_refs=$(grep -c "LaTeX Warning: Reference .* undefined" "$log" || true)
undefined_cites=$(grep -c -E "Citation .* undefined" "$log" || true)
multiply=$(grep -c "multiply defined" "$log" || true)
overfull=$(grep -c "^Overfull \\\\hbox" "$log" || true)

echo "Build OK: $dir/$base.pdf"
if [ "$undefined_refs" -gt 0 ]; then
  echo "ERROR: $undefined_refs undefined reference(s):"
  grep "LaTeX Warning: Reference .* undefined" "$log" | sort -u | head -20
  fail=1
fi
if [ "$undefined_cites" -gt 0 ]; then
  echo "ERROR: $undefined_cites undefined citation(s):"
  grep -E "Citation .* undefined" "$log" | sort -u | head -20
  fail=1
fi
if [ "$multiply" -gt 0 ]; then
  echo "ERROR: multiply defined labels:"
  grep "multiply defined" "$log" | sort -u | head -20
  fail=1
fi
if [ "$overfull" -gt 0 ]; then
  echo "WARN: $overfull overfull hbox(es); check the PDF margins."
fi
exit $fail
