#!/usr/bin/env python3
"""Generate a complete, WCAG-checked DTCG token set from a brand config.

Usage:
  python3 generate.py config.json --out tokens/
Writes primitives, semantic light/dark, foundations, typography per platform,
component tokens, a manifest, and report.md (every adjustment and contrast result).
"""
import argparse
import json
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from tokenlib import (EXT, Resolver, check_contrast, color_value, contrast, dim,
                      hex_to_rgb, oklch_to_hex, rgb_to_oklch, set_path, tok)

STEPS = [50, 100, 200, 300, 400, 500, 600, 700, 800, 900, 950]
STEP_L = {50: 0.97, 100: 0.935, 200: 0.87, 300: 0.79, 400: 0.70, 500: 0.62,
          600: 0.53, 700: 0.45, 800: 0.37, 900: 0.29, 950: 0.22}
NEUTRAL_L = {0: 1.0, 25: 0.985, 50: 0.97, 100: 0.94, 150: 0.915, 200: 0.89, 300: 0.83,
             400: 0.71, 500: 0.62, 550: 0.54, 600: 0.50, 700: 0.42, 800: 0.33, 850: 0.28,
             900: 0.245, 925: 0.215, 950: 0.185, 975: 0.155}
STATUS_HUE = {"success": (148, 0.15), "warning": (65, 0.16), "error": (27, 0.20), "info": (250, 0.16)}
STATUS_RAMP = {"success": "green", "warning": "amber", "error": "red", "info": "blue"}
DATAVIZ_HUES = [250, 27, 148, 65, 305, 195, 350, 110]

RADIUS = {
    "sharp": {"none": 0, "xs": 1, "sm": 2, "md": 4, "lg": 6, "xl": 8, "2xl": 12},
    "soft": {"none": 0, "xs": 2, "sm": 4, "md": 8, "lg": 12, "xl": 16, "2xl": 24},
    "round": {"none": 0, "xs": 4, "sm": 8, "md": 12, "lg": 16, "xl": 24, "2xl": 32},
    "pill": {"none": 0, "xs": 4, "sm": 8, "md": 12, "lg": 16, "xl": 24, "2xl": 32},
}
CONTROL_H = {"compact": (32, 36, 40), "comfortable": (36, 40, 48), "spacious": (40, 48, 56)}
SPACE = {"0": 0, "025": 1, "050": 2, "100": 4, "150": 6, "200": 8, "300": 12, "400": 16, "500": 20,
         "600": 24, "800": 32, "1000": 40, "1200": 48, "1600": 64, "2000": 80, "2400": 96}

# role: (size, lineHeight, weight, letterSpacing px) ; ios adds Dynamic Type style ; android adds M3 role
TYPE = {
    "web": {
        "display": (48, 56, 700, -0.5), "heading-1": (36, 44, 700, -0.25), "heading-2": (28, 36, 600, 0),
        "heading-3": (22, 30, 600, 0), "title": (18, 26, 600, 0), "body-large": (18, 28, 400, 0),
        "body": (16, 24, 400, 0), "body-small": (14, 20, 400, 0), "label": (14, 20, 500, 0.1),
        "caption": (12, 16, 400, 0.2), "code": (14, 20, 400, 0),
    },
    "ios": {
        "display": (34, 41, 700, 0.4, "largeTitle"), "heading-1": (28, 34, 700, 0.38, "title1"),
        "heading-2": (22, 28, 700, -0.26, "title2"), "heading-3": (20, 25, 600, -0.45, "title3"),
        "title": (17, 22, 600, -0.43, "headline"), "body-large": (17, 22, 400, -0.43, "body"),
        "body": (17, 22, 400, -0.43, "body"), "body-small": (15, 20, 400, -0.23, "subheadline"),
        "label": (13, 18, 600, -0.08, "footnote"), "caption": (12, 16, 400, 0, "caption1"),
        "code": (16, 21, 400, -0.31, "callout"),
    },
    "android": {
        "display": (36, 44, 400, 0, "displaySmall"), "heading-1": (32, 40, 400, 0, "headlineLarge"),
        "heading-2": (28, 36, 400, 0, "headlineMedium"), "heading-3": (24, 32, 400, 0, "headlineSmall"),
        "title": (22, 28, 400, 0, "titleLarge"), "body-large": (16, 24, 400, 0.5, "bodyLarge"),
        "body": (14, 20, 400, 0.25, "bodyMedium"), "body-small": (12, 16, 400, 0.4, "bodySmall"),
        "label": (14, 20, 500, 0.1, "labelLarge"), "caption": (11, 16, 500, 0.5, "labelSmall"),
        "code": (14, 20, 400, 0, "bodyMedium"),
    },
}
DEFAULT_FONTS = {
    "web": {"sans": ["Inter", "system-ui", "-apple-system", "Segoe UI", "Roboto", "sans-serif"],
            "mono": ["JetBrains Mono", "ui-monospace", "SFMono-Regular", "Menlo", "monospace"]},
    "ios": {"sans": ["SF Pro"], "mono": ["SF Mono"]},
    "android": {"sans": ["Roboto"], "mono": ["Roboto Mono"]},
}


class Log:
    def __init__(self):
        self.notes = []

    def __call__(self, msg):
        self.notes.append(msg)


def ramp(hue, chroma, anchor_hex=None):
    out = {}
    for s in STEPS:
        L = STEP_L[s]
        taper = max(0.3, 1 - ((L - 0.58) / 0.48) ** 2)
        out[s] = oklch_to_hex(L, chroma * taper, hue)
    anchor = None
    if anchor_hex:
        L, _, _ = rgb_to_oklch(hex_to_rgb(anchor_hex))
        anchor = min(STEPS, key=lambda s: abs(STEP_L[s] - L))
        out[anchor] = anchor_hex.upper()
    return out, anchor


def neutral_ramp(hue, tint):
    return {s: oklch_to_hex(L, tint * (1 - abs(L - 0.6)) if tint else 0, hue) for s, L in NEUTRAL_L.items()}


def walk(steps, start, direction):
    """Steps from start towards darker (+1) or lighter (-1)."""
    keys = sorted(steps)
    i = keys.index(start)
    seq = keys[i:] if direction > 0 else list(reversed(keys[:i + 1]))
    return seq


def pick(prims, ramp_name, pref, against, minimum, direction, log, label):
    for s in walk(prims[ramp_name], pref, direction):
        h = prims[ramp_name][s]
        if all(contrast(h, b) >= minimum for b in against):
            if s != pref:
                log(f"{label}: moved {ramp_name}.{pref} → {ramp_name}.{s} to reach {minimum}:1")
            return s
    log(f"{label}: no step in {ramp_name} reaches {minimum}:1 — used the extreme; review manually")
    return walk(prims[ramp_name], pref, direction)[-1]


def build(cfg):
    log = Log()
    text_min = 7.0 if cfg.get("accessibility", "AA").upper() == "AAA" else 4.5
    brand_hex = cfg["brand"]["primary"]
    bL, bC, bH = rgb_to_oklch(hex_to_rgb(brand_hex))

    prims = {}
    prims["brand"], anchor = ramp(bH, max(bC, 0.04), brand_hex)
    log(f"Brand {brand_hex.upper()} anchored at brand.{anchor} (exact value kept)")
    if cfg["brand"].get("secondary"):
        sh = cfg["brand"]["secondary"]
        _, sC, sH = rgb_to_oklch(hex_to_rgb(sh))
        prims["secondary"], s_anchor = ramp(sH, max(sC, 0.04), sh)
        log(f"Secondary {sh.upper()} anchored at secondary.{s_anchor}")
    prims["neutral"] = neutral_ramp(bH, 0.012 if cfg.get("neutral_tint", True) else 0)
    for status, (h, c) in STATUS_HUE.items():
        prims[STATUS_RAMP[status]], _ = ramp(h, c)

    themes = {}
    for theme in ("light", "dark"):
        L = theme == "light"
        d = +1 if L else -1          # direction that increases contrast against the background
        sem = {}
        n = prims["neutral"]
        bg = {
            "canvas": 25 if L else 950, "surface": 0 if L else 925, "surface-raised": 0 if L else 900,
            "surface-sunken": 50 if L else 975, "inverse": 900 if L else 50, "disabled": 100 if L else 850,
        }
        for k, s in bg.items():
            sem[f"color.bg.{k}"] = ("neutral", s)
        surfaces = [n[bg[k]] for k in ("canvas", "surface", "surface-raised", "surface-sunken")]
        lab = f"[{theme}]"

        sem["color.text.primary"] = ("neutral", pick(prims, "neutral", 900 if L else 25, surfaces, text_min, d, log, f"{lab} text.primary"))
        sem["color.text.secondary"] = ("neutral", pick(prims, "neutral", 700 if L else 300, surfaces, text_min, d, log, f"{lab} text.secondary"))
        sem["color.text.tertiary"] = ("neutral", pick(prims, "neutral", 550 if L else 400, surfaces, text_min, d, log, f"{lab} text.tertiary"))
        sem["color.text.disabled"] = ("neutral", 400 if L else 600)
        sem["color.text.inverse"] = ("neutral", 0 if L else 950)
        link = pick(prims, "brand", 600 if L else 300, surfaces, text_min, d, log, f"{lab} text.link")
        sem["color.text.link"] = ("brand", link)
        sem["color.text.link-hover"] = ("brand", pick(prims, "brand", walk(prims["brand"], link, d)[1] if len(walk(prims["brand"], link, d)) > 1 else link, surfaces, text_min, d, log, f"{lab} text.link-hover"))

        sem["color.icon.primary"] = ("alias", "color.text.primary")
        sem["color.icon.secondary"] = ("neutral", pick(prims, "neutral", 500 if L else 400, surfaces[:2], 3.0, d, log, f"{lab} icon.secondary"))
        sem["color.border.subtle"] = ("neutral", 150 if L else 850)
        bd = pick(prims, "neutral", 400 if L else 600, surfaces[:2], 3.0, d, log, f"{lab} border.default")
        sem["color.border.default"] = ("neutral", bd)
        sem["color.border.strong"] = ("neutral", pick(prims, "neutral", walk(n, bd, d)[1], surfaces[:2], 3.0, d, log, f"{lab} border.strong"))
        sem["color.border.focus"] = ("brand", pick(prims, "brand", 600 if L else 300, surfaces[:2], 3.0, d, log, f"{lab} border.focus"))

        # primary action: keep the exact brand where an accessible text colour exists
        white, black = n[0], n[950]
        b = prims["brand"]
        pref = anchor if L else 400
        pref_on = cfg.get("on_accent", "auto")
        if pref_on == "light":
            order = [white]
        elif pref_on == "dark":
            order = [black]
        else:
            order = [white, black] if L else [black, white]
        chosen = None
        # 1) keep the preferred step if any allowed text colour works on it
        for fg in order:
            if contrast(fg, b[pref]) >= text_min:
                chosen = (pref, fg)
                break
        # 2) otherwise move the fill the fewest steps needed (white text -> darker fill, dark text -> lighter)
        if not chosen:
            best = None
            for rank, fg in enumerate(order):
                away = +1 if fg == white else -1
                for dist, s in enumerate(walk(b, pref, away)):
                    if contrast(fg, b[s]) >= text_min:
                        if best is None or (dist, rank) < best[0]:
                            best = ((dist, rank), (s, fg))
                        break
            chosen = best[1] if best else None
        if not chosen:
            chosen = (walk(b, pref, +1)[-1], white)
            log(f"{lab} action.primary: no brand step reaches {text_min}:1 with white or dark text — review manually")
        p_step, on = chosen
        if p_step != pref:
            log(f"{lab} action.primary: brand.{pref} can't carry readable text (needs {text_min}:1) — "
                f"using brand.{p_step}; brand.{anchor} stays available as color.brand.accent for large or decorative areas")
        sem["color.action.primary"] = ("brand", p_step)
        sem["color.text.on-accent"] = ("neutral", 0 if on == white else 950)
        if L and on == black and pref_on == "auto":
            log(f"{lab} text.on-accent: dark text used so the exact brand colour can stay on buttons. "
                f"Set \"on_accent\": \"light\" in the config for white text on a darker brand step")
        d_on = +1 if on == white else -1   # hover/pressed move away from the text colour
        steps_after = walk(b, p_step, d_on)
        hov = steps_after[1] if len(steps_after) > 1 else p_step
        prs = steps_after[2] if len(steps_after) > 2 else hov
        for name, s in (("hover", hov), ("pressed", prs)):
            if contrast(on, b[s]) < text_min:
                s = p_step
                log(f"{lab} action.primary-{name}: kept at brand.{p_step} so on-accent text stays readable")
            sem[f"color.action.primary-{name}"] = ("brand", s)
        sem["color.action.primary-subtle"] = ("brand", 50 if L else 900)
        sem["color.action.on-primary-subtle"] = ("brand", pick(prims, "brand", 700 if L else 200, [b[50 if L else 900]], text_min, d, log, f"{lab} action.on-primary-subtle"))
        sem["color.action.secondary"] = ("neutral", 100 if L else 850)
        sem["color.action.secondary-hover"] = ("neutral", 150 if L else 800)
        sem["color.brand.accent"] = ("brand", anchor)

        r = prims["red"]
        ds = 600 if L else 400
        for s in walk(r, ds, d):
            fg = white if L else black
            if contrast(fg, r[s]) >= text_min:
                ds = s
                break
        sem["color.action.destructive"] = ("red", ds)
        nxt = walk(r, ds, d)
        sem["color.action.destructive-hover"] = ("red", nxt[1] if len(nxt) > 1 and contrast(white if L else black, r[nxt[1]]) >= text_min else ds)
        sem["color.action.on-destructive"] = ("neutral", 0 if L else 950)

        for status in ("success", "warning", "error", "info"):
            rn = STATUS_RAMP[status]
            subtle = 50 if L else 900
            sem[f"color.status.{status}-subtle"] = (rn, subtle)
            sem[f"color.status.{status}"] = (rn, pick(prims, rn, 700 if L else 300, [n[bg["surface"]], prims[rn][subtle]], text_min, d, log, f"{lab} status.{status}"))
            solid = 600 if L else 400
            on_s = None
            for s in walk(prims[rn], solid, d):
                for fg in (white, black):
                    if contrast(fg, prims[rn][s]) >= text_min:
                        on_s = (s, fg)
                        break
                if on_s:
                    break
            on_s = on_s or (solid, white)
            sem[f"color.status.{status}-solid"] = (rn, on_s[0])
            sem[f"color.status.on-{status}-solid"] = ("neutral", 0 if on_s[1] == white else 950)
        themes[theme] = sem

    # data viz categorical palette, 3:1 against the surface in each theme
    dataviz = {}
    for theme in ("light", "dark"):
        surf = prims["neutral"][0 if theme == "light" else 925]
        cols = []
        for h in DATAVIZ_HUES:
            Ls = [0.62, 0.56, 0.50, 0.45] if theme == "light" else [0.72, 0.78, 0.84]
            for Lv in Ls:
                c = oklch_to_hex(Lv, 0.16, h)
                if contrast(c, surf) >= 3.0:
                    break
            cols.append(c)
        dataviz[theme] = cols

    return prims, themes, dataviz, anchor, log, text_min


def write(cfg, out):
    prims, themes, dataviz, anchor, log, text_min = build(cfg)
    os.makedirs(out, exist_ok=True)
    ext_note = {"generator": "token-lens", "config": cfg.get("name", "")}

    # primitives
    p = {}
    for rn, steps in prims.items():
        for s, h in steps.items():
            set_path(p, f"color.{rn}.{s}", tok("color", color_value(h)))
    set_path(p, "color.black-alpha.50", tok("color", color_value("#000000", 0.5)))
    set_path(p, "color.black-alpha.60", tok("color", color_value("#000000", 0.6)))
    p["$description"] = "Primitive palette. Never use directly in designs or components — use semantic tokens."

    # semantic per theme
    for theme, sem in themes.items():
        t = {}
        for path, (rn, s) in sem.items():
            ref = "{" + s + "}" if rn == "alias" else "{color." + rn + "." + str(s) + "}"
            set_path(t, path, tok("color", ref))
        set_path(t, "color.bg.overlay", tok("color", "{color.black-alpha.50}" if theme == "light" else "{color.black-alpha.60}", "Scrim behind dialogs and sheets"))
        for i, c in enumerate(dataviz[theme], 1):
            set_path(t, f"color.dataviz.categorical-{i}", tok("color", color_value(c), "Chart series; always pair with labels or patterns"))
        sh = (0.08, 0.12, 0.16) if theme == "light" else (0.30, 0.40, 0.50)
        for name, (y, blur, a) in zip(("raised", "overlay", "modal"), ((1, 3, sh[0]), (4, 12, sh[1]), (12, 32, sh[2]))):
            set_path(t, f"shadow.{name}", tok("shadow", {"color": color_value("#000000", a), "offsetX": dim(0), "offsetY": dim(y), "blur": dim(blur), "spread": dim(0)}))
        t["$description"] = f"Semantic tokens — {theme} theme. Same names in every theme; only values change."
        with open(os.path.join(out, f"semantic.{theme}.json"), "w") as f:
            json.dump(t, f, indent=2)

    with open(os.path.join(out, "primitives.json"), "w") as f:
        json.dump(p, f, indent=2)

    # foundations
    fnd = {}
    for k, v in SPACE.items():
        set_path(fnd, f"space.{k}", tok("dimension", dim(v)))
    rs = RADIUS[cfg.get("radius_style", "soft")]
    for k, v in rs.items():
        set_path(fnd, f"radius.{k}", tok("dimension", dim(v)))
    set_path(fnd, "radius.full", tok("dimension", dim(9999)))
    for k, v in {"thin": 1, "thick": 2}.items():
        set_path(fnd, f"border.width.{k}", tok("dimension", dim(v)))
    set_path(fnd, "border.focus.width", tok("dimension", dim(2)))
    set_path(fnd, "border.focus.offset", tok("dimension", dim(2)))
    for k, v in {"sm": 16, "md": 20, "lg": 24, "xl": 32}.items():
        set_path(fnd, f"size.icon.{k}", tok("dimension", dim(v)))
    for k, v in {"web": 24, "ios": 44, "android": 48}.items():
        set_path(fnd, f"size.touch-target.{k}", tok("dimension", dim(v), "Minimum hit area (web: WCAG 2.5.8; aim for 44 on touch screens)"))
    h = CONTROL_H[cfg.get("density", "comfortable")]
    for k, v in zip(("sm", "md", "lg"), h):
        set_path(fnd, f"control.height.{k}", tok("dimension", dim(v)))
    for k, v in {"disabled": 0.38, "hover-overlay": 0.08, "pressed-overlay": 0.12}.items():
        set_path(fnd, f"opacity.{k}", tok("number", v))
    for k, v in {"base": 0, "dropdown": 1000, "sticky": 1100, "overlay": 1200, "modal": 1300, "popover": 1400, "toast": 1500, "tooltip": 1600}.items():
        set_path(fnd, f"z.{k}", tok("number", v))
    for k, v in {"instant": 0, "fast": 100, "base": 200, "slow": 300, "slower": 500}.items():
        set_path(fnd, f"motion.duration.{k}", tok("duration", {"value": v, "unit": "ms"}))
    for k, v in {"standard": [0.2, 0, 0, 1], "enter": [0, 0, 0, 1], "exit": [0.3, 0, 1, 1]}.items():
        set_path(fnd, f"motion.easing.{k}", tok("cubicBezier", v))
    for k, v in {"sm": 640, "md": 768, "lg": 1024, "xl": 1280, "2xl": 1536}.items():
        set_path(fnd, f"breakpoint.{k}", tok("dimension", dim(v)))
    set_path(fnd, "layout.content-max", tok("dimension", dim(1200)))
    set_path(fnd, "layout.gutter", tok("dimension", "{space.600}"))
    for k, v in {"regular": 400, "medium": 500, "semibold": 600, "bold": 700}.items():
        set_path(fnd, f"font.weight.{k}", tok("fontWeight", v))
    with open(os.path.join(out, "foundations.json"), "w") as f:
        json.dump(fnd, f, indent=2)

    # typography per platform
    fonts = {pl: dict(DEFAULT_FONTS[pl]) for pl in DEFAULT_FONTS}
    for pl, v in (cfg.get("fonts") or {}).items():
        if isinstance(v, dict):
            fonts[pl].update({k: ([x.strip() for x in s.split(",")] if isinstance(s, str) else s) for k, s in v.items()})
    for pl in cfg.get("platforms", ["web", "ios", "android"]):
        tp = {}
        set_path(tp, "font.family.sans", tok("fontFamily", fonts[pl]["sans"]))
        set_path(tp, "font.family.mono", tok("fontFamily", fonts[pl]["mono"]))
        unit = {"web": "rem", "ios": "pt", "android": "sp"}[pl]
        for role, spec in TYPE[pl].items():
            size, lh, w, ls = spec[:4]
            ext = {"platformUnit": unit}
            if pl == "ios":
                ext["dynamicTypeStyle"] = spec[4]
            if pl == "android":
                ext["materialRole"] = spec[4]
            fam = "{font.family.mono}" if role == "code" else "{font.family.sans}"
            val = {"fontFamily": fam, "fontSize": dim(size) if pl != "web" else dim(round(size / 16, 4), "rem"),
                   "fontWeight": w, "lineHeight": round(lh / size, 4), "letterSpacing": dim(ls)}
            set_path(tp, f"type.{role}", tok("typography", val, ext=ext))
        tp["$description"] = f"Typography — {pl}. Same role names on every platform."
        with open(os.path.join(out, f"typography.{pl}.json"), "w") as f:
            json.dump(tp, f, indent=2)

    # component tokens (reference semantic only)
    comp = {}
    pill = cfg.get("radius_style") == "pill"
    for state, ref in (("default", "primary"), ("hover", "primary-hover"), ("pressed", "primary-pressed")):
        set_path(comp, f"button.primary.bg.{state}", tok("color", "{color.action." + ref + "}"))
    set_path(comp, "button.primary.fg", tok("color", "{color.text.on-accent}"))
    set_path(comp, "button.secondary.bg.default", tok("color", "{color.action.secondary}"))
    set_path(comp, "button.secondary.bg.hover", tok("color", "{color.action.secondary-hover}"))
    set_path(comp, "button.secondary.fg", tok("color", "{color.text.primary}"))
    set_path(comp, "button.destructive.bg.default", tok("color", "{color.action.destructive}"))
    set_path(comp, "button.destructive.fg", tok("color", "{color.action.on-destructive}"))
    set_path(comp, "button.radius", tok("dimension", "{radius.full}" if pill else "{radius.md}"))
    set_path(comp, "button.height.md", tok("dimension", "{control.height.md}"))
    set_path(comp, "input.bg", tok("color", "{color.bg.surface}"))
    set_path(comp, "input.border.default", tok("color", "{color.border.default}"))
    set_path(comp, "input.border.focus", tok("color", "{color.border.focus}"))
    set_path(comp, "input.border.error", tok("color", "{color.status.error}"))
    set_path(comp, "input.radius", tok("dimension", "{radius.md}"))
    set_path(comp, "input.height.md", tok("dimension", "{control.height.md}"))
    set_path(comp, "card.bg", tok("color", "{color.bg.surface}"))
    set_path(comp, "card.border", tok("color", "{color.border.subtle}"))
    set_path(comp, "card.radius", tok("dimension", "{radius.lg}"))
    set_path(comp, "card.padding", tok("dimension", "{space.600}"))
    with open(os.path.join(out, "components.json"), "w") as f:
        json.dump(comp, f, indent=2)

    manifest = {
        "name": cfg.get("name", "Design system"),
        "generator": "token-lens",
        "format": "DTCG 2025.10",
        "sets": {
            "primitives": "primitives.json", "foundations": "foundations.json", "components": "components.json",
            "semantic": {"light": "semantic.light.json", "dark": "semantic.dark.json"},
            "typography": {pl: f"typography.{pl}.json" for pl in cfg.get("platforms", ["web", "ios", "android"])},
        },
        "resolve_order": ["primitives", "foundations", "semantic.<theme>", "typography.<platform>", "components"],
        "accessibility": cfg.get("accessibility", "AA"),
        "config": cfg,
    }
    with open(os.path.join(out, "manifest.json"), "w") as f:
        json.dump(manifest, f, indent=2)

    # report
    lines = [f"# Token report — {cfg.get('name', '')}", "", f"Accessibility target: WCAG 2.2 {cfg.get('accessibility', 'AA')} (text {text_min}:1, non-text 3:1)", "",
             "## Adjustments made", ""] + [f"- {n}" for n in log.notes] + [""]
    fails = 0
    for theme in ("light", "dark"):
        sets = [json.load(open(os.path.join(out, "primitives.json"))), json.load(open(os.path.join(out, f"semantic.{theme}.json")))]
        rows = check_contrast(Resolver(sets), text_min)
        lines += [f"## Contrast — {theme}", "", "| Foreground | Background | Ratio | Min | Result |", "|---|---|---|---|---|"]
        for fg, bg, r, m, kind, res in rows:
            if res == "FAIL":
                fails += 1
            lines.append(f"| {fg} | {bg} | {r:.2f} | {m} | {res} |" if r else f"| {fg} | {bg} | — | {m} | {res} |")
        lines.append("")
    with open(os.path.join(out, "report.md"), "w") as f:
        f.write("\n".join(lines))
    return fails, log.notes


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("config")
    ap.add_argument("--out", default="tokens")
    a = ap.parse_args()
    cfg = json.load(open(a.config))
    fails, notes = write(cfg, a.out)
    print(f"Wrote tokens to {a.out}/ — {len(notes)} adjustment note(s), {fails} contrast failure(s). See {a.out}/report.md")
    sys.exit(1 if fails else 0)


if __name__ == "__main__":
    main()
