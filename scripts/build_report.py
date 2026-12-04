"""Assemble papers/report/report.md from the section sources in papers/report/src/ (in file-name order).

Placeholders, each on its own line:
  {{TABLE <path> | <marker>}}  -> the first markdown table at or after the line containing <marker> in <path>
  {{FIGURE <png> | <caption>}} -> an image link, relative to papers/report/
Tables are copied from the verified papers and outputs, never retyped. Run from the repo root:
    .venv\\Scripts\\python scripts\\build_report.py
"""
import re
from pathlib import Path

SRC = Path("papers/report/src")
OUT = Path("papers/report/report.md")
PAT = re.compile(r"^\{\{(TABLE|FIGURE) (.+?) \| (.+?)\}\}\s*$")


FIX = {"Section 4.1": "Section 1.D", "Section 4.2": "Section 1.E", "Section 4.4": "Section 1.F"}  # WP-1 numbering -> this report
CELL = re.compile("(?<!" + re.escape(chr(92)) + ")" + re.escape("|"))


def table(path: str, marker: str) -> list[str]:
    lines = Path(path).read_text(encoding="utf-8").split("\n")
    i = next(k for k, l in enumerate(lines) if marker in l)
    a = next(k for k in range(i, len(lines)) if lines[k].lstrip().startswith("|"))
    b = a
    while b < len(lines) and lines[b].lstrip().startswith("|"):
        b += 1
    rows = [l.strip() for l in lines[a:b]]
    for k, v in FIX.items():
        rows = [r.replace(k, v) for r in rows]
    widths = {len(CELL.findall(r)) for r in rows}
    assert len(widths) == 1, f"table at '{marker}' in {path} has rows with different numbers of cells: {sorted(widths)}"
    return rows


def main() -> None:
    out = []
    for f in sorted(SRC.glob("*.md")):
        for line in f.read_text(encoding="utf-8").split("\n"):
            m = PAT.match(line.strip())
            if not m:
                out.append(line)
            elif m.group(1) == "TABLE":
                out.extend(table(m.group(2).strip(), m.group(3).strip()))
            else:
                out.append(f"![{m.group(3).strip()}]({m.group(2).strip()})")
                out.append("")
                out.append(f"*{m.group(3).strip()}*")
        out.append("")
    text = "\n".join(out).rstrip() + "\n"
    assert not re.search("[\u2014\u2013]", text), "em or en dash in the report"
    OUT.write_text(text, encoding="utf-8")
    print(f"{OUT}: {len(text.splitlines())} lines")


if __name__ == "__main__":
    main()
