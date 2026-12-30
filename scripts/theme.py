"""Recolours the generated SVGs with one of the THEMES below.

Usage: python3 scripts/theme.py burgundy file.svg [more.svg ...]   Standard library only; safe to re-run.
"""
import re
import sys

THEMES = {
    "burgundy": {
        "ivory": "#FFF0DC", "bg": ["#790B13", "#560810", "#33050a"], "sky": "#470710", "night": "#240306",
        "soft": "#f3dcc6", "muted": "#ecd2bd", "dim": "#e3bfab", "faint": "#d3a596", "warm": "#ffd3a8",
        "acc": ["#f3b9a2", "#ffd3a8", "#f7c6bd"], "teal": "#a3182a", "ink": "#5a080e",
        "blobs": ["#c4283a", "#e8917a"], "shimmer": "#f08a7a", "empty": (356, 75, 5), "tower": (34, 45, 85, 32),
    },
    "sage": {
        "ivory": "#E5E8CE", "bg": ["#4a694c", "#32492f", "#1d2e20"], "sky": "#2a3f2b", "night": "#142117",
        "soft": "#dadfc4", "muted": "#d0d7bb", "dim": "#c6cfb2", "faint": "#b9c5a8", "warm": "#eef0c9",
        "acc": ["#c3d3b0", "#eef0c9", "#d8d3a4"], "teal": "#789575", "ink": "#22341f",
        "blobs": ["#789575", "#a9b98a"], "shimmer": "#9fc09a", "empty": (118, 20, 8), "tower": (66, 22, 38, 27),
    },
}


def mix(a, b, t):
    pa, pb = ([int(h[i:i + 2], 16) for i in (1, 3, 5)] for h in (a, b))
    return "#" + "".join(f"{round(y + (x - y) * t):02x}" for x, y in zip(pa, pb))


def build_map(t):
    iv, (b1, b2, b3) = t["ivory"], t["bg"]
    m = {
        "#d7ff3c": iv, "#8b6cff": t["acc"][0], "#3de0ff": t["acc"][1], "#ff7a45": t["acc"][2], "#1aa6c4": t["teal"],
        # backgrounds: panels, city, tank
        "#161c4e": b1, "#0b1030": b2, "#060a16": b3, "#1a1f48": b1, "#0a0b1f": t["sky"], "#03030a": t["night"],
        "#121a46": b1, "#0a1230": b2, "#05141c": b3, "#0f0f16": t["night"], "#0b1630": t["night"],
        # text
        "#ffffff": iv, "#e8e8ef": iv, "#c9c9d3": t["soft"], "#c9cde6": t["soft"], "#d0d0da": t["soft"],
        "#b4b4c0": t["muted"], "#a9adc6": t["muted"], "#9aa0c4": t["dim"], "#8f9bc4": t["dim"],
        "#6d7190": t["faint"], "#5d6890": t["faint"], "#111": t["ink"],
        # small details
        "#3ddc84": t["warm"], "#4ea3ff": iv, "#9fe8ff": t["warm"], "#bfefff": t["warm"],
    }
    for k in (.22, .42, .68):  # fish tank contribution levels
        m[mix("#d7ff3c", "#0b1230", k)] = mix(iv, b1, k)
    return m


def recolour(s, name):
    t = THEMES[name]
    m = build_map(t)
    eh, es, el = t["empty"]
    th, lo, hi, tl = t["tower"]

    def building(x):
        light = int(x[1])
        if light <= 16:  # empty day
            return f"hsl({eh},{es}%,{light + el}%)"
        return f"hsl({th},{lo if light < 50 else hi}%,{min(light + tl, 96)}%)"

    s = s.replace('fill="#8b6cff" opacity=".55"', 'fill="' + t["blobs"][0] + '" opacity=".55"')
    s = s.replace('fill="#d7ff3c" opacity=".55"', 'fill="' + t["blobs"][1] + '" opacity=".45"')
    s = s.replace('<stop offset=".55" stop-color="#d7ff3c">', '<stop offset=".55" stop-color="' + t["shimmer"] + '">')
    keys = "|".join(re.escape(k) + r"\b" for k in sorted(m, key=len, reverse=True))
    s = re.sub(keys, lambda x: m[x[0]], s)
    return re.sub(rf"hsl\((?!{eh},|{th},)\d+,72%,(\d+)%\)|hsl\((?!{eh},|{th},)\d+,100%,(\d+)%\)",
                  lambda x: building([None, x[1] or x[2]]), s)


if __name__ == "__main__":
    name, paths = sys.argv[1], sys.argv[2:]
    for path in paths:
        with open(path) as f:
            text = f.read()
        with open(path, "w") as f:
            f.write(recolour(text, name))
        print(f"themed {path}")
