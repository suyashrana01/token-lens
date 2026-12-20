#!/usr/bin/env bash
# token-lens automated evals. Run from the repo root: bash evals/run_evals.sh
set -u
cd "$(dirname "$0")/.."
T=$(mktemp -d); pass=0; fail=0
ok()   { echo "PASS  $1"; pass=$((pass+1)); }
bad()  { echo "FAIL  $1"; fail=$((fail+1)); }
gen()  { echo "$2" > "$T/$1.json"; python3 scripts/generate.py "$T/$1.json" --out "$T/$1" >/dev/null 2>&1; }
val()  { python3 scripts/validate.py "$T/$1" $2 >/dev/null 2>&1; }
ref()  { python3 -c "import json,sys;print(json.load(open('$T/$1/semantic.$2.json'))$3['\$value'])"; }

# E1 Light brand (yellow): exact brand kept on buttons with dark text; validation passes with an advisory
gen e1 '{"name":"E1","brand":{"primary":"#FACC15"}}'
[ "$(ref e1 light "['color']['action']['primary']")" = "{color.brand.200}" ] && [ "$(ref e1 light "['color']['text']['on-accent']")" = "{color.neutral.950}" ] && val e1 "" \
  && python3 scripts/validate.py "$T/e1" | grep -q advisory && ok "E1 yellow brand keeps exact colour, dark text, advisory raised" || bad "E1 yellow brand"

# E2 White text forced on orange: button darkens, report explains, no failures
gen e2 '{"name":"E2","brand":{"primary":"#E8590C"},"on_accent":"light"}'
[ "$(ref e2 light "['color']['text']['on-accent']")" = "{color.neutral.0}" ] && grep -q "can't carry readable text" "$T/e2/report.md" && val e2 "" \
  && ok "E2 on_accent=light darkens the fill and explains why" || bad "E2 on_accent=light"

# E3 Deep brand: white text, hover/pressed get darker
gen e3 '{"name":"E3","brand":{"primary":"#2563EB"}}'
[ "$(ref e3 light "['color']['action']['primary-hover']")" = "{color.brand.700}" ] && val e3 "" && ok "E3 deep brand: hover moves darker, all pairs pass" || bad "E3 deep brand"

# E4 AAA target
gen e4 '{"name":"E4","brand":{"primary":"#0F766E"},"accessibility":"AAA"}'
val e4 "--aaa" && ok "E4 AAA: every text pair ≥ 7:1" || bad "E4 AAA"

# E5 Broken fixture: validator must catch every planted problem
out=$(python3 scripts/validate.py evals/fixtures/broken-tokens 2>&1)
for pat in "Alias cycle" "Missing token" "must be lowercase kebab-case" "must use semantic tokens" "raw colour in a component" "color.text.secondary on" "color.status.error on" "describe the role"; do
  echo "$out" | grep -q "$pat" && ok "E5 catches: $pat" || bad "E5 misses: $pat"
done

# E6 Every exporter runs and CSS has no undefined or self-referencing variables
python3 scripts/export.py "$T/e3" --out "$T/build" --targets css,tailwind,shadcn,mui,swiftui,compose,flutter,react-native,figma,docs >/dev/null 2>&1 && ok "E6 all exporters run" || bad "E6 exporters"
python3 - "$T/build" <<'P' && ok "E6 no undefined/self-referencing CSS variables" || bad "E6 CSS variables"
import re, sys, os
d = sys.argv[1]; css = open(os.path.join(d, "tokens.css")).read()
defined = set(re.findall(r"(--[\w-]+)\s*:", css)); bad = []
for f in ("tailwind.css", "shadcn-globals.css", "docs.html"):
    t = open(os.path.join(d, f)).read(); own = set(re.findall(r"(--[\w-]+)\s*:", t))
    bad += [v for v in set(re.findall(r"var\((--[\w-]+)\)", t)) if v not in defined | own]
    bad += [l for l in t.splitlines() if re.match(r"\s*(--[\w-]+):\s*var\(\1\)", l)]
sys.exit(1 if bad else 0)
P

# E7 Optional: compile with real Tailwind v4 if available (npm i -D tailwindcss@4 @tailwindcss/cli@4)
if npx --no-install @tailwindcss/cli --help >/dev/null 2>&1; then
  npx --no-install @tailwindcss/cli -i "$T/build/tailwind.css" -o "$T/tw.css" >/dev/null 2>&1 && ok "E7 Tailwind v4 compiles" || bad "E7 Tailwind compile"
else echo "SKIP  E7 Tailwind CLI not installed"; fi

echo; echo "$pass passed, $fail failed"; rm -rf "$T"; [ $fail -eq 0 ]
