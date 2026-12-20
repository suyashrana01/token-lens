#!/usr/bin/env python3
"""Validate a token directory: naming, layering, aliases and WCAG contrast.

Usage:
  python3 validate.py tokens/ [--aaa] [--strict]
Checks
  1. Naming    lowercase kebab segments, known category, no colour words in semantic names
  2. Layering  semantic tokens alias primitives; component tokens alias semantic/foundation tokens;
               no raw colour values outside primitives (dataviz, alpha and shadows excepted)
  3. Aliases   every reference resolves, no cycles, in every theme
  4. Contrast  every required text / non-text pair in light and dark
Exit code 1 if any error (or warning with --strict).
"""
import argparse
import json
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from tokenlib import ALIAS, CATEGORIES, COLOUR_WORDS, SEGMENT, Resolver, check_contrast, flatten, load_dir


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("dir")
    ap.add_argument("--aaa", action="store_true", help="require 7:1 for text")
    ap.add_argument("--strict", action="store_true", help="treat warnings as errors")
    a = ap.parse_args()

    sets = load_dir(a.dir)
    errors, warnings = [], []
    themes = sorted(k.split(".", 1)[1] for k in sets if k.startswith("semantic."))
    platforms = sorted(k.split(".", 1)[1] for k in sets if k.startswith("typography."))
    if not themes:
        errors.append("No semantic.<theme>.json files found")

    # 1. naming + 2. layering
    for name, tree in sets.items():
        layer = name.split(".")[0]
        for path, t in flatten(tree):
            segs = path.split(".")
            if segs[0] not in CATEGORIES:
                warnings.append(f"{name}: '{path}' — unknown category '{segs[0]}'")
            for s in segs:
                if not SEGMENT.match(s):
                    errors.append(f"{name}: '{path}' — segment '{s}' must be lowercase kebab-case")
            v = t.get("$value")
            is_alias = isinstance(v, str) and ALIAS.match(v)
            if layer == "semantic":
                if segs[0] == "color" and len(segs) > 1 and segs[1] not in ("dataviz",) and set(x for seg in segs[1:] for x in seg.split('-')) & (COLOUR_WORDS - {'brand'}):
                    warnings.append(f"{name}: '{path}' — semantic names should describe the role, not the colour")
                if t.get("$type") == "color" and not is_alias and segs[1:2] != ["dataviz"]:
                    errors.append(f"{name}: '{path}' — semantic colour must alias a primitive, found a raw value")
                if is_alias and is_alias.group(1).split(".")[0:2] == ["color", "text"] and segs[1] != "icon":
                    pass
            if layer == "components" and is_alias:
                target = is_alias.group(1)
                if target.startswith("color.") and target.split(".")[1] in {"neutral", "brand", "red", "green", "blue", "amber", "secondary"}:
                    errors.append(f"components: '{path}' — component tokens must use semantic tokens, not primitive '{target}'")
            if layer == "components" and t.get("$type") == "color" and not is_alias:
                errors.append(f"components: '{path}' — raw colour in a component token")

    # 3. aliases
    base = [sets[k] for k in ("primitives", "foundations") if k in sets]
    for theme in themes or [None]:
        for pl in platforms or [None]:
            stack = base + ([sets[f"semantic.{theme}"]] if theme else []) + ([sets[f"typography.{pl}"]] if pl else []) + ([sets["components"]] if "components" in sets else [])
            r = Resolver(stack)
            for p in r.flat:
                try:
                    r.resolve(p)
                except (KeyError, ValueError) as e:
                    errors.append(f"[{theme}/{pl}] {e}")
                v = r.flat[p]["$value"]
                if isinstance(v, dict):
                    for sub in v.values():
                        if isinstance(sub, str) and ALIAS.match(sub):
                            try:
                                r.resolve(ALIAS.match(sub).group(1))
                            except (KeyError, ValueError) as e:
                                errors.append(f"[{theme}/{pl}] {p}: {e}")
    errors = sorted(set(errors))

    # 4. contrast
    text_min = 7.0 if a.aaa else 4.5
    contrast_rows = {}
    for theme in themes:
        r = Resolver(base + [sets[f"semantic.{theme}"]])
        rows = check_contrast(r, text_min)
        contrast_rows[theme] = rows
        for fg, bg, ratio, m, kind, res in rows:
            if res == "FAIL":
                errors.append(f"[{theme}] contrast {fg} on {bg}: {ratio:.2f}:1 < {m}:1")
            elif res.startswith("missing"):
                warnings.append(f"[{theme}] contrast pair skipped — {res}")
            elif res == "warn":
                warnings.append(f"[{theme}] advisory: {fg} on {bg} is {ratio:.2f}:1 — add a border or outline so the control's shape is visible")

    total = sum(len(rows) for rows in contrast_rows.values())
    print(f"Themes: {', '.join(themes) or '—'} · Platforms: {', '.join(platforms) or '—'} · Contrast pairs checked: {total}")
    for e in errors:
        print("ERROR  ", e)
    for w in warnings:
        print("WARN   ", w)
    print(f"\n{len(errors)} error(s), {len(warnings)} warning(s)")
    sys.exit(1 if errors or (a.strict and warnings) else 0)


if __name__ == "__main__":
    main()
