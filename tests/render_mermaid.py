"""Gom mọi khối ```mermaid trong skill thành một trang HTML render bằng Mermaid thật.

Chạy:  python tests/render_mermaid.py      → ghi scratch/render.html
Mở trang đó trong trình duyệt: mỗi khối hiện sơ đồ hoặc lỗi; kết quả tổng nằm ở
window.__renderResults (danh sách {source, ok, error}) và thuộc tính data-done của <body>.
"""
from __future__ import annotations

import html
import json
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "scratch" / "render.html"
MERMAID_URL = "https://cdn.jsdelivr.net/npm/mermaid@11/dist/mermaid.esm.min.mjs"
FENCE_RE = re.compile(r"^```+\s*mermaid\s*\n(.*?)^```", re.MULTILINE | re.DOTALL)


def collect() -> list[dict]:
    files = [ROOT / "SKILL.md", *sorted((ROOT / "references").glob("*.md")),
             *sorted((ROOT / "assets").rglob("*.md"))]
    blocks = []
    for path in files:
        text = path.read_text(encoding="utf-8")
        for m in FENCE_RE.finditer(text):
            line = text.count("\n", 0, m.start()) + 2
            blocks.append({"source": f"{path.relative_to(ROOT).as_posix()}:{line}", "code": m.group(1)})
    return blocks


PAGE = """<!DOCTYPE html>
<html lang="vi"><head><meta charset="utf-8"><title>Mermaid render check</title>
<style>
 body {{ font-family: system-ui, sans-serif; margin: 16px; background: #fff; }}
 section {{ border: 1px solid #ccc; margin: 12px 0; padding: 8px; }}
 h2 {{ font-size: 14px; margin: 0 0 6px; }}
 .ok h2::before {{ content: "OK  "; color: #080; }}
 .err h2::before {{ content: "ERR  "; color: #c00; }}
 pre.error {{ color: #c00; white-space: pre-wrap; }}
</style></head>
<body data-done="0">
<h1>Mermaid render check — {count} khối</h1>
<div id="summary">Đang render…</div>
<div id="out"></div>
<script type="module">
import mermaid from "{url}";
const blocks = {data};
mermaid.initialize({{ startOnLoad: false, securityLevel: "strict" }});
const results = [];
const out = document.getElementById("out");
for (let i = 0; i < blocks.length; i++) {{
  const b = blocks[i];
  const sec = document.createElement("section");
  sec.innerHTML = `<h2>${{b.source}}</h2>`;
  out.appendChild(sec);
  try {{
    await mermaid.parse(b.code);
    const {{ svg }} = await mermaid.render("d" + i, b.code);
    const holder = document.createElement("div");
    holder.innerHTML = svg;
    sec.appendChild(holder);
    sec.className = "ok";
    results.push({{ source: b.source, ok: true }});
  }} catch (e) {{
    sec.className = "err";
    const pre = document.createElement("pre");
    pre.className = "error";
    pre.textContent = String(e && e.message || e);
    sec.appendChild(pre);
    results.push({{ source: b.source, ok: false, error: String(e && e.message || e) }});
  }}
}}
window.__renderResults = results;
const bad = results.filter(r => !r.ok).length;
document.getElementById("summary").textContent =
  `${{results.length - bad}}/${{results.length}} khối render được; ${{bad}} lỗi. Mermaid ${{mermaid.version || ""}}`;
document.body.dataset.done = "1";
</script>
</body></html>
"""


def main() -> None:
    blocks = collect()
    OUT.parent.mkdir(exist_ok=True)
    data = json.dumps(blocks, ensure_ascii=False).replace("</", "<\\/")
    OUT.write_text(PAGE.format(count=len(blocks), url=html.escape(MERMAID_URL), data=data),
                   encoding="utf-8")
    print(f"{len(blocks)} blocks -> {OUT}")


if __name__ == "__main__":
    main()
