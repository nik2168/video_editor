"""tmux `capture-pane -p -e` output -> HTML lines (xterm-256 / truecolor SGR), for real-terminal shots.

usage: python3 build/ansi.py assets/term/hi.ansi [--drop 3,24] > assets/term/hi.json
--drop: 0-based line numbers to leave out (private paths, usage notices). Trailing blank lines are trimmed.
"""
import html
import json
import re
import sys

BASE16 = ["#000000", "#cd3131", "#0dbc79", "#e5e510", "#2472c8", "#bc3fbc", "#11a8cd", "#e5e5e5",
          "#666666", "#f14c4c", "#23d18b", "#f5f543", "#3b8eea", "#d670d6", "#29b8db", "#ffffff"]


def x256(n: int) -> str:
    if n < 16:
        return BASE16[n]
    if n < 232:
        n -= 16
        v = [0, 95, 135, 175, 215, 255]
        return "#%02x%02x%02x" % (v[n // 36], v[n // 6 % 6], v[n % 6])
    g = 8 + (n - 232) * 10
    return "#%02x%02x%02x" % (g, g, g)


def line_html(line: str) -> str:
    st = {"fg": None, "bg": None, "b": False, "dim": False}
    out, pos = [], 0
    for m in re.finditer(r"\x1b\[([0-9;]*)m", line):
        out.append((dict(st), line[pos:m.start()]))
        codes = [int(c) if c else 0 for c in m.group(1).split(";")]
        i = 0
        while i < len(codes):
            c = codes[i]
            if c == 0:
                st = {"fg": None, "bg": None, "b": False, "dim": False}
            elif c == 1:
                st["b"] = True
            elif c == 2:
                st["dim"] = True
            elif c == 22:
                st["b"] = st["dim"] = False
            elif c in (38, 48) and i + 2 < len(codes) and codes[i + 1] == 5:
                st["fg" if c == 38 else "bg"] = x256(codes[i + 2]); i += 2
            elif c in (38, 48) and i + 4 < len(codes) and codes[i + 1] == 2:
                st["fg" if c == 38 else "bg"] = "#%02x%02x%02x" % tuple(codes[i + 2:i + 5]); i += 4
            elif c == 39:
                st["fg"] = None
            elif c == 49:
                st["bg"] = None
            elif 30 <= c <= 37 or 90 <= c <= 97:
                st["fg"] = BASE16[c - 30 if c < 90 else c - 82]
            elif 40 <= c <= 47 or 100 <= c <= 107:
                st["bg"] = BASE16[c - 40 if c < 100 else c - 92]
            i += 1
        pos = m.end()
    out.append((dict(st), line[pos:]))
    parts = []
    for s, txt in out:
        if not txt:
            continue
        css = []
        if s["fg"]: css.append(f"color:{s['fg']}")
        if s["bg"]: css.append(f"background:{s['bg']}")
        if s["b"]: css.append("font-weight:700")
        if s["dim"]: css.append("opacity:.6")
        t = html.escape(txt)
        parts.append(f'<span style="{";".join(css)}">{t}</span>' if css else t)
    return "".join(parts)


def main() -> None:
    a = sys.argv[1:]
    drop = set()
    if "--drop" in a:
        drop = {int(x) for x in a[a.index("--drop") + 1].split(",")}
    raw = open(a[0], encoding="utf-8").read()
    # OSC sequences (e.g. OSC 8 file hyperlinks) carry private absolute paths: drop them, keep the visible link text
    raw = re.sub(r"\x1b\][^\x07\x1b]*(?:\x07|\x1b\\)", "", raw)
    lines = raw.split("\n")
    rows = [line_html(l) for i, l in enumerate(lines) if i not in drop]
    while rows and not re.sub(r"<[^>]+>", "", rows[-1]).strip():
        rows.pop()
    print(json.dumps(rows, ensure_ascii=False, indent=0))


if __name__ == "__main__":
    main()
