"""Shared helpers for token-lens: colour maths (OKLCH <-> sRGB), WCAG contrast,
DTCG token I/O, alias resolution, and the canonical contrast-pair spec.
Standard library only."""
import json
import math
import os
import re

# ---------------------------------------------------------------- colour maths

def _srgb_to_linear(c):
    return c / 12.92 if c <= 0.04045 else ((c + 0.055) / 1.055) ** 2.4


def _linear_to_srgb(c):
    return 12.92 * c if c <= 0.0031308 else 1.055 * (c ** (1 / 2.4)) - 0.055


def hex_to_rgb(h):
    h = h.strip().lstrip("#")
    if len(h) == 3:
        h = "".join(c * 2 for c in h)
    if len(h) != 6 or not re.fullmatch(r"[0-9a-fA-F]{6}", h):
        raise ValueError(f"Bad hex colour: #{h}")
    return tuple(int(h[i:i + 2], 16) / 255 for i in (0, 2, 4))


def rgb_to_hex(rgb):
    return "#" + "".join(f"{round(max(0, min(1, c)) * 255):02X}" for c in rgb)


def rgb_to_oklch(rgb):
    r, g, b = (_srgb_to_linear(c) for c in rgb)
    l = 0.4122214708 * r + 0.5363288310 * g + 0.0514459929 * b
    m = 0.2119034982 * r + 0.6806995451 * g + 0.1073969566 * b
    s = 0.0883024619 * r + 0.2817188376 * g + 0.6299787005 * b
    l_, m_, s_ = (math.copysign(abs(v) ** (1 / 3), v) for v in (l, m, s))
    L = 0.2104542553 * l_ + 0.7936177850 * m_ - 0.0040720468 * s_
    a = 1.9779984951 * l_ - 2.4285922050 * m_ + 0.4505937099 * s_
    bb = 0.0259040371 * l_ + 0.7827717662 * m_ - 0.8086757660 * s_
    C = math.hypot(a, bb)
    H = math.degrees(math.atan2(bb, a)) % 360
    return L, C, H


def oklch_to_linear(L, C, H):
    a = C * math.cos(math.radians(H))
    b = C * math.sin(math.radians(H))
    l_ = L + 0.3963377774 * a + 0.2158037573 * b
    m_ = L - 0.1055613458 * a - 0.0638541728 * b
    s_ = L - 0.0894841775 * a - 1.2914855480 * b
    l, m, s = l_ ** 3, m_ ** 3, s_ ** 3
    return (
        4.0767416621 * l - 3.3077115913 * m + 0.2309699292 * s,
        -1.2684380046 * l + 2.6097574011 * m - 0.3413193965 * s,
        -0.0041960863 * l - 0.7034186147 * m + 1.7076147010 * s,
    )


def in_gamut(L, C, H, eps=1e-6):
    return all(-eps <= c <= 1 + eps for c in oklch_to_linear(L, C, H))


def max_chroma(L, H):
    lo, hi = 0.0, 0.4
    for _ in range(30):
        mid = (lo + hi) / 2
        if in_gamut(L, mid, H):
            lo = mid
        else:
            hi = mid
    return lo


def oklch_to_hex(L, C, H):
    C = min(C, max_chroma(L, H))
    return rgb_to_hex(tuple(_linear_to_srgb(max(0, min(1, c))) for c in oklch_to_linear(L, C, H)))


def hex_to_oklch_str(h, alpha=None):
    L, C, H = rgb_to_oklch(hex_to_rgb(h))
    a = f" / {alpha:g}" if alpha is not None and alpha < 1 else ""
    return f"oklch({L:.3f} {C:.3f} {H:.1f}{a})"


def luminance(h):
    r, g, b = (_srgb_to_linear(c) for c in hex_to_rgb(h))
    return 0.2126 * r + 0.7152 * g + 0.0722 * b


def contrast(a, b):
    l1, l2 = sorted((luminance(a), luminance(b)), reverse=True)
    return (l1 + 0.05) / (l2 + 0.05)


# ---------------------------------------------------------------- DTCG I/O

EXT = "io.github.token-lens"


def color_value(hex_, alpha=1.0):
    rgb = hex_to_rgb(hex_)
    v = {"colorSpace": "srgb", "components": [round(c, 4) for c in rgb], "hex": hex_.upper()}
    if alpha < 1:
        v["alpha"] = alpha
    return v


def dim(value, unit="px"):
    return {"value": value, "unit": unit}


def tok(type_, value, desc=None, ext=None):
    t = {"$type": type_, "$value": value}
    if desc:
        t["$description"] = desc
    if ext:
        t["$extensions"] = {EXT: ext}
    return t


def set_path(tree, path, token):
    node = tree
    parts = path.split(".")
    for p in parts[:-1]:
        node = node.setdefault(p, {})
    node[parts[-1]] = token


def flatten(tree, prefix=""):
    """Yield (path, token) for every token (dict with $value) in a DTCG tree."""
    for k, v in tree.items():
        if k.startswith("$"):
            continue
        path = f"{prefix}.{k}" if prefix else k
        if isinstance(v, dict) and "$value" in v:
            yield path, v
        elif isinstance(v, dict):
            yield from flatten(v, path)


def load_dir(d):
    sets = {}
    for f in sorted(os.listdir(d)):
        if f.endswith(".json") and f != "manifest.json":
            with open(os.path.join(d, f)) as fh:
                sets[f[:-5]] = json.load(fh)
    return sets


ALIAS = re.compile(r"^\{([^{}]+)\}$")


class Resolver:
    """Resolve aliases across a list of token sets (later sets win)."""

    def __init__(self, sets):
        self.flat = {}
        for s in sets:
            for p, t in flatten(s):
                self.flat[p] = t

    def resolve(self, path, seen=None):
        seen = seen or []
        if path in seen:
            raise ValueError("Alias cycle: " + " -> ".join(seen + [path]))
        if path not in self.flat:
            raise KeyError(f"Missing token: {path}" + (f" (referenced by {seen[-1]})" if seen else ""))
        v = self.flat[path]["$value"]
        if isinstance(v, str):
            m = ALIAS.match(v)
            if m:
                return self.resolve(m.group(1), seen + [path])
        return v

    def hex(self, path):
        v = self.resolve(path)
        return v["hex"] if isinstance(v, dict) else v

    def alpha(self, path):
        v = self.resolve(path)
        return v.get("alpha", 1) if isinstance(v, dict) else 1


# ---------------------------------------------------------------- contrast spec
# (foreground, [backgrounds], minimum, kind). kind: text | non-text | advisory
SURFACES = ["color.bg.canvas", "color.bg.surface", "color.bg.surface-raised", "color.bg.surface-sunken"]
STATUSES = ["success", "warning", "error", "info"]


def contrast_pairs(text_min=4.5):
    pairs = []
    for t in ["color.text.primary", "color.text.secondary", "color.text.tertiary", "color.text.link", "color.text.link-hover"]:
        pairs.append((t, SURFACES, text_min, "text"))
    pairs.append(("color.text.inverse", ["color.bg.inverse"], text_min, "text"))
    pairs.append(("color.text.primary", ["color.action.secondary", "color.action.secondary-hover"], text_min, "text"))
    pairs.append(("color.text.on-accent", ["color.action.primary", "color.action.primary-hover", "color.action.primary-pressed"], text_min, "text"))
    pairs.append(("color.action.on-primary-subtle", ["color.action.primary-subtle"], text_min, "text"))
    pairs.append(("color.action.on-destructive", ["color.action.destructive", "color.action.destructive-hover"], text_min, "text"))
    for s in STATUSES:
        pairs.append((f"color.status.{s}", ["color.bg.surface", f"color.status.{s}-subtle"], text_min, "text"))
        pairs.append((f"color.status.on-{s}-solid", [f"color.status.{s}-solid"], text_min, "text"))
    for t in ["color.border.default", "color.border.strong", "color.border.focus", "color.icon.primary", "color.icon.secondary"]:
        pairs.append((t, ["color.bg.canvas", "color.bg.surface"], 3.0, "non-text"))
    pairs.append(("color.action.primary", ["color.bg.surface"], 3.0, "advisory"))
    return pairs


def check_contrast(resolver, text_min=4.5):
    rows = []
    for fg, bgs, minimum, kind in contrast_pairs(text_min):
        for bg in bgs:
            try:
                r = contrast(resolver.hex(fg), resolver.hex(bg))
            except KeyError as e:
                rows.append((fg, bg, None, minimum, kind, f"missing: {e}"))
                continue
            rows.append((fg, bg, r, minimum, kind, "pass" if r >= minimum else ("warn" if kind == "advisory" else "FAIL")))
    return rows


# ---------------------------------------------------------------- naming rules
CATEGORIES = {"color", "space", "size", "radius", "border", "shadow", "opacity", "z", "motion",
              "breakpoint", "font", "type", "layout", "control", "dataviz",
              # component tokens
              "button", "input", "card", "badge", "dialog", "tooltip", "tab", "nav", "toast", "table", "chip"}
SEGMENT = re.compile(r"^[a-z0-9]+(-[a-z0-9]+)*$")
COLOUR_WORDS = {"red", "blue", "green", "yellow", "orange", "purple", "pink", "gray", "grey", "black", "white", "teal", "amber", "neutral", "brand"}
