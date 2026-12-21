#!/usr/bin/env python3
"""Render mọi khối Mermaid trong thư mục tài liệu thiết kế và dò lỗi hiển thị.

Dùng:   python render_check.py [thư mục tài liệu] [--only MẪU]... [--out FILE]
                               [--serve PORT | --headless [--json FILE] [--shots [THƯ_MỤC]]]
        --serve 0: tự chọn cổng trống; đọc cổng thật từ dòng "Mở http://…" in ra.
        --headless: không cần trình duyệt của Claude — tự mở Chromium không giao diện bằng Playwright, in danh
                sách sơ đồ lỗi rồi thoát (0: mọi sơ đồ sạch và không quá rộng; 1: có sơ đồ cần sửa; 2: không
                chạy được). Python đang chạy không có Playwright thì dùng Python ở biến môi trường
                SOFTWARE_DESIGN_RENDER_PYTHON nếu có; không có thì báo cách cài (pip install playwright,
                python -m playwright install chromium) và thoát mã 2.
        --shots: cùng --headless, chụp mỗi sơ đồ render được ra một ảnh PNG và in đường dẫn, để xem tận mắt
                chỗ script không dò được (mũi tên cắt ngang chữ). Bỏ trống THƯ_MỤC thì ghi vào thư mục shots
                cạnh trang render. Thường đi cùng --only để chỉ chụp file đang xét.
        --only: chỉ render file khớp mẫu (đường dẫn tương đối, vd. "02-domains.md", "domains/*");
                Bước 2 dùng để bỏ qua sơ đồ của bước đã duyệt.
        (mặc định thư mục: docs/design; FILE: <thư mục tạm>/software-design-render/<mã>/index.html)

Tạo một trang HTML tải Mermaid 11 từ CDN, render từng khối và ghi kết quả vào
window.__renderResults, mỗi khối một mục:
  {source, kind, ok, clean, hidden, error, missing: [...], overlaps: [...], width, scale, small}
  - ok:       render được (không lỗi cú pháp);  clean: ok và không thiếu, không chồng — dùng clean để lọc;
  - width, scale, small: bề ngang tự nhiên của sơ đồ (px), tỉ lệ khi đọc ở khung 1000 px, và cờ quá rộng
              (scale < 0.5: chữ còn dưới nửa cỡ, người dùng khó đọc). small không làm clean = false;
  - missing:  nhãn có trong mã nhưng không xuất hiện trên hình (C4 bỏ qua im lặng dòng sai);
  - overlaps: nhãn mũi tên chồng lên nhau, đè lên hộp hay chữ, mũi tên đi xuyên qua hộp
              (C4Context, flowchart, stateDiagram-v2, erDiagram); chữ tràn ra ngoài khung sơ đồ nên bị
              cắt mất (mọi loại sơ đồ; C4 không tính nhãn mũi tên vào bề ngang sơ đồ).
<body data-done="1"> khi xong. Trang tự viết bản tóm tắt ở đầu. Bề ngang màn hình mà Mermaid đọc được
bị cố định (khung trình duyệt ẩn báo 0, làm sơ đồ C4 sụp thành một cột): sơ đồ C4 được vẽ ở hai bề
ngang 1280 và 3840 và phải sạch ở cả hai; chỗ chỉ hỏng ở một bề ngang có ghi "[màn rộng …px]".
Trang chỉ render khi tab đang hiện (đợi tối đa 15 giây); render lúc tab ẩn thì kết quả có thể sai,
nên mỗi mục mang cờ hidden và bản tóm tắt cảnh báo.

Trang cần mạng để tải Mermaid. Trình duyệt tích hợp của Claude chặn mạng với trang file://,
nên dùng --serve PORT để phục vụ qua http://127.0.0.1:PORT/ (chạy nền, dừng khi xong). Cổng đang bận
thì script báo lỗi và thoát, không chạy chồng lên phiên khác.
Khi serve, mỗi lần tải trang là dựng lại từ tài liệu hiện tại: sửa xong chỉ cần tải lại trang.
"""
from __future__ import annotations

import argparse
import fnmatch
import functools
import hashlib
import http.server
import json
import os
import re
import socket
import subprocess
import sys
import tempfile
import threading
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import check_step1 as chk  # noqa: E402
import check_step2 as chk2  # noqa: E402

MERMAID_URL = "https://cdn.jsdelivr.net/npm/mermaid@11/dist/mermaid.esm.min.mjs"
ER_REL_LABEL_RE = re.compile(r':\s*"([^"]*)"\s*$')
C4_KINDS = ("C4Context", "C4Container")
SEQ_PARTICIPANT_RE = re.compile(r"^\s*(?:participant|actor)\s+(\S+)(?:\s+as\s+(.+?))?\s*$")
SEQ_MSG_RE = re.compile(r"^\s*[^\s:>+-]+\s*-{1,2}(?:>>|>|x|\))\s*[+-]?\s*[^\s:]+\s*:\s*(.+?)\s*$")
SEQ_NOTE_RE = re.compile(r"^\s*Note\s+(?:over|left of|right of)\s+[^:]+:\s*(.+?)\s*$")
CONTAINER = {"Container", "ContainerDb", "ContainerQueue", "Container_Ext", "ContainerDb_Ext",
             "ContainerQueue_Ext", "Container_Boundary"}
CUT_MARK = "tràn ra ngoài sơ đồ, bị cắt mất"  # khớp chữ hàm clipped() trong trang render ghi vào overlaps


def expected_labels(kind: str, lines: list[str]) -> tuple[list[str], list[str]]:
    """(nhãn phần tử/thực thể, nhãn quan hệ) mà hình render phải có."""
    shapes, rels = [], []
    for line in lines:
        s = line.strip()
        if kind in C4_KINDS:
            m = chk.C4_CALL_RE.match(s)
            if not m:
                continue
            func, args = m.group(1), chk.split_args(m.group(2))
            if func in chk.REL:
                args = args[1:] if func == "RelIndex" else args
                if len(args) >= 3:
                    rels.append(chk.unquote(args[2]))
            elif func in chk.PERSON | chk.INTERNAL_SYSTEM | chk.EXTERNAL_SYSTEM | chk.BOUNDARY | CONTAINER:
                if len(args) >= 2:
                    shapes.append(chk.unquote(args[1]))
        elif kind == "erDiagram":
            m = chk.ER_REL_RE.match(s)
            if m:
                shapes += [m.group("a"), m.group("b")]
                lab = ER_REL_LABEL_RE.search(s)
                if lab:
                    rels.append(lab.group(1))
    block = chk.Block(kind, list(enumerate(lines, 1)))
    if kind in ("flowchart", "graph"):
        flow = chk2.parse_flowchart(block)
        shapes += [n.label for n in flow.nodes.values() if n.label]
        shapes += [label for label, _, _ in flow.lanes.values()]
        rels += [e.label for e in flow.edges if e.label]
    elif kind in ("stateDiagram-v2", "stateDiagram"):
        sd = chk2.parse_state(block)
        shapes += list(sd.states)
        rels += [label for _, _, label, _ in sd.transitions if label]
    elif kind == "sequenceDiagram":
        for line in lines:
            m = SEQ_PARTICIPANT_RE.match(line)
            if m:
                shapes.append((m.group(2) or m.group(1)).strip())
                continue
            m = SEQ_NOTE_RE.match(line) or SEQ_MSG_RE.match(line)
            if m:
                rels.append(m.group(1))
    return sorted(set(shapes)), rels


def collect(directory: Path, only: list[str] | None = None) -> list[dict]:
    blocks = []
    for path in sorted(directory.rglob("*.md")):
        rel = path.relative_to(directory).as_posix()
        if only and not any(fnmatch.fnmatch(rel, pat) for pat in only):
            continue
        text = path.read_text(encoding="utf-8")
        for block in chk.mermaid_blocks(text):
            if not block.lines:
                continue
            code = "\n".join(line for _, line in block.lines)
            shapes, rels = expected_labels(block.kind, [line for _, line in block.lines])
            blocks.append({
                "source": f"{path.relative_to(directory).as_posix()}:{block.lines[0][0]}",
                "kind": block.kind, "code": code, "shapes": shapes, "rels": rels,
            })
    return blocks


PAGE = r"""<!DOCTYPE html>
<html lang="vi"><head><meta charset="utf-8"><title>Render check — __TITLE__</title>
<style>
 body { font-family: system-ui, sans-serif; margin: 16px; background: #fff; color: #222; }
 section { border: 1px solid #ccc; margin: 14px 0; padding: 8px; }
 h2 { font-size: 14px; margin: 0 0 6px; }
 .ok h2::before { content: "OK  "; color: #080; }
 .warn h2::before { content: "CHỒNG/THIẾU  "; color: #b60; }
 .err h2::before { content: "LỖI  "; color: #c00; }
 ul.problems { color: #b60; margin: 4px 0 8px; }
 pre.error { color: #c00; white-space: pre-wrap; }
 #summary { font-weight: 600; }
</style></head>
<body data-done="0">
<h1>Render check — __TITLE__</h1>
<div id="summary">Đang render…</div>
<div id="out"></div>
<script type="module">
// Mermaid lấy screen.availWidth làm giới hạn bề ngang của sơ đồ C4: màn hẹp thì hàng bị ngắt sớm, khung
// trình duyệt bị ẩn báo 0 và sơ đồ sụp thành một cột. Vì vậy sơ đồ C4 được vẽ ở hai bề ngang cố định
// (1280 và 3840, hay một bề ngang ?w=…) và phải sạch ở cả hai; sơ đồ khác vẽ một lần.
const FIXED_WIDTH = Number(new URLSearchParams(location.search).get("w")) || 0;
const C4_WIDTHS = FIXED_WIDTH ? [FIXED_WIDTH] : [1280, 3840];
// Khung đọc tài liệu thông thường (khung xem Markdown, trang web): sơ đồ rộng hơn bị thu nhỏ cho vừa.
const READ_WIDTH = 1000;
let SCREEN_WIDTH = C4_WIDTHS[0];
const realScreen = { width: screen.width, availWidth: screen.availWidth };
for (const key of ["width", "availWidth"]) {
  try { Object.defineProperty(Screen.prototype, key, { get: () => SCREEN_WIDTH, configurable: true }); } catch (e) {}
}
import mermaid from "__URL__";
const blocks = __DATA__;
mermaid.initialize({ startOnLoad: false, securityLevel: "strict" });
// Nhãn xuống dòng bằng <br/> hiện thành nhiều dòng chữ: bỏ thẻ trước khi so.
const squash = s => String(s).replace(/<br\s*\/?>/gi, "").replace(/\s+/g, "");
const area = r => Math.max(0, r.width) * Math.max(0, r.height);
const inter = (a, b) => {
  const w = Math.min(a.right, b.right) - Math.max(a.left, b.left);
  const h = Math.min(a.bottom, b.bottom) - Math.max(a.top, b.top);
  return w > 0 && h > 0 ? w * h : 0;
};
function audit(b, svg) {
  const texts = [...svg.querySelectorAll("text")].filter(t => t.textContent.trim());
  // erDiagram vẽ chữ bằng HTML trong foreignObject, nên lấy textContent của cả SVG.
  const all = squash(svg.textContent);
  const missing = [...b.shapes, ...b.rels].filter(l => l && !all.includes(squash(l)));
  const overlaps = [];
  if (b.kind === "sequenceDiagram") return { missing, overlaps: auditSequence(svg) };
  if (!b.kind.startsWith("C4")) return { missing, overlaps: auditGeneric(svg) };
  const relSet = new Set(b.rels.map(squash));
  const relTexts = texts.filter(t => relSet.has(squash(t.textContent)));
  // C4 vẽ giao thức của Rel ("[HTTPS]") thành chữ ngay sau nhãn: coi nhãn + giao thức là một khối.
  const techOf = new Map(relTexts.map(t => {
    const n = t.nextElementSibling;
    return [t, n && n.tagName.toLowerCase() === "text" && /^\[.*\]$/.test(n.textContent.trim()) ? n : null];
  }));
  const ownTechs = new Set([...techOf.values()].filter(Boolean));
  const labelRect = t => {
    const a = t.getBoundingClientRect(), n = techOf.get(t);
    if (!n) return a;
    const b = n.getBoundingClientRect();
    const r = { left: Math.min(a.left, b.left), right: Math.max(a.right, b.right),
                top: Math.min(a.top, b.top), bottom: Math.max(a.bottom, b.bottom) };
    r.width = r.right - r.left; r.height = r.bottom - r.top;
    return r;
  };
  // Mermaid vẽ mỗi phần tử C4 (kể cả hình trụ CSDL, hình người) trong một g.c4-shape;
  // bản cũ không có lớp này thì đoán bằng các rect đủ lớn, không viền đứt.
  const shapes = [...svg.querySelectorAll("g.c4-shape")];
  const boxes = shapes.length ? shapes : [...svg.querySelectorAll("rect")].filter(r => {
    const dash = r.getAttribute("stroke-dasharray") || r.style.strokeDasharray;
    const box = r.getBoundingClientRect();
    return !dash && box.width > 40 && box.height > 30;
  });
  const boxName = rect => {
    const rb = rect.getBoundingClientRect();
    const inside = texts.filter(t => !relTexts.includes(t) && !ownTechs.has(t)).find(t => {
      const tb = t.getBoundingClientRect();
      const cx = tb.left + tb.width / 2, cy = tb.top + tb.height / 2;
      return cx > rb.left && cx < rb.right && cy > rb.top && cy < rb.bottom;
    });
    return inside ? inside.textContent.trim() : "một hộp";
  };
  const pad = (r, p) => ({ left: r.left - p, right: r.right + p, top: r.top - p, bottom: r.bottom + p });
  for (let i = 0; i < relTexts.length; i++) {
    const a = labelRect(relTexts[i]);
    for (let j = i + 1; j < relTexts.length; j++) {
      // Hai nhãn chạm nhau (cách dưới ~3px) đã đọc thành một dòng liền, nên tính là chồng.
      if (inter(pad(a, 2), pad(labelRect(relTexts[j]), 2)) > 0)
        overlaps.push(`nhãn "${relTexts[i].textContent.trim()}" chồng nhãn "${relTexts[j].textContent.trim()}"`);
    }
    const hitBoxes = new Set();
    for (const r of boxes) {
      if (inter(a, r.getBoundingClientRect()) > 0.15 * area(a)) {
        hitBoxes.add(boxName(r));
        overlaps.push(`nhãn "${relTexts[i].textContent.trim()}" đè lên hộp "${boxName(r)}"`);
      }
    }
    // Chữ khác (tiêu đề khung, chữ trong hộp) bị nhãn đè lên.
    for (const t of texts) {
      if (relTexts.includes(t) || ownTechs.has(t) || hitBoxes.has(t.textContent.trim())) continue;
      if (inter(pad(a, 2), pad(t.getBoundingClientRect(), 2)) > 0)
        overlaps.push(`nhãn "${relTexts[i].textContent.trim()}" đè lên chữ "${t.textContent.trim()}"`);
    }
  }
  // Mũi tên đi xuyên qua một hộp không phải hai đầu của nó.
  for (const el of svg.querySelectorAll("line[marker-end], path[marker-end]")) {
    if (typeof el.getTotalLength !== "function") continue;
    const len = el.getTotalLength(), ctm = el.getScreenCTM();
    if (!len || !ctm) continue;
    const crossed = new Set();
    for (let k = 1; k < 20; k++) {
      const t = len * (0.12 + 0.76 * k / 20);
      const p = el.getPointAtLength(t);
      const sp = new DOMPoint(p.x, p.y).matrixTransform(ctm);
      for (const r of boxes) {
        const rb = pad(r.getBoundingClientRect(), -4);
        if (sp.x > rb.left && sp.x < rb.right && sp.y > rb.top && sp.y < rb.bottom) crossed.add(boxName(r));
      }
    }
    for (const name of crossed) overlaps.push(`một mũi tên đi xuyên qua hộp "${name}"`);
  }
  return { missing, overlaps };
}
// sequenceDiagram: Mermaid tự giãn cột theo nhãn, nhưng ghi chú, nhãn khung alt/loop và nhãn mũi tên
// vẫn có thể chồng nhau khi chữ dài.
function auditSequence(svg) {
  const short = s => { s = s.replace(/\s+/g, " ").trim(); return s.length > 40 ? s.slice(0, 40) + "…" : s; };
  // Nhãn nhiều dòng (<br/> hay Mermaid tự ngắt) là nhiều thẻ text liền nhau: gộp thành một khối trước khi so.
  const pick = (sel, kind) => {
    const lines = [...svg.querySelectorAll(sel)]
      .map(t => ({ kind, text: t.textContent.trim(), rect: t.getBoundingClientRect() }))
      .filter(l => l.text && l.rect.width > 0 && l.rect.height > 0);
    const merged = [];
    for (const l of lines) {
      const p = merged[merged.length - 1];
      const r = l.rect;
      if (p && Math.min(p.rect.right, r.right) > Math.max(p.rect.left, r.left) &&
          r.top >= p.rect.top && r.top - p.rect.bottom < r.height * 0.6) {
        p.text += " " + l.text;
        p.rect = { left: Math.min(p.rect.left, r.left), right: Math.max(p.rect.right, r.right),
                   top: p.rect.top, bottom: Math.max(p.rect.bottom, r.bottom) };
        p.rect.width = p.rect.right - p.rect.left; p.rect.height = p.rect.bottom - p.rect.top;
      } else merged.push({ ...l, rect: { left: r.left, right: r.right, top: r.top, bottom: r.bottom, width: r.width, height: r.height } });
    }
    return merged;
  };
  const items = [...pick("text.messageText", "nhãn"), ...pick("text.noteText", "ghi chú"),
                 ...pick("text.loopText, text.labelText", "nhãn khung")];
  const overlaps = [];
  for (let i = 0; i < items.length; i++)
    for (let j = i + 1; j < items.length; j++)
      if (inter(items[i].rect, items[j].rect) > 4)
        overlaps.push(`${items[i].kind} "${short(items[i].text)}" chồng ${items[j].kind} "${short(items[j].text)}"`);
  return [...new Set(overlaps)];
}
// flowchart, stateDiagram, erDiagram: Mermaid tự đặt nhãn, nên dò chồng sau khi vẽ.
function auditGeneric(svg) {
  const overlaps = [];
  const pad = (r, p) => ({ left: r.left - p, right: r.right + p, top: r.top - p, bottom: r.bottom + p,
                           width: r.width + 2 * p, height: r.height + 2 * p });
  const short = s => { s = s.replace(/\s+/g, " ").trim(); return s.length > 40 ? s.slice(0, 40) + "…" : s; };
  const labels = [...svg.querySelectorAll("g.edgeLabel")].map(g => {
    const text = g.textContent.trim();
    const el = g.querySelector("span.edgeLabel") || g.querySelector("div") || g;
    return { text, rect: el.getBoundingClientRect() };
  }).filter(l => l.text && l.rect.width > 0 && l.rect.height > 0);
  const nodes = [...svg.querySelectorAll("g.node")].map(n => {
    const r = n.getBoundingClientRect();
    // Hình thoi: chỉ phần lõi ở giữa (nửa rộng, nửa cao) mới thật sự là hình.
    const diamond = !!n.querySelector("polygon");
    const core = diamond ? { left: r.left + r.width / 4, right: r.right - r.width / 4,
                             top: r.top + r.height / 4, bottom: r.bottom - r.height / 4 } : r;
    return { text: short(n.textContent) || "một nút", rect: r, core };
  }).filter(n => n.rect.width > 0 && n.rect.height > 0);
  const titles = [...svg.querySelectorAll("g.cluster-label")].map(g => ({ text: short(g.textContent), rect: g.getBoundingClientRect() }))
    .filter(t => t.text && t.rect.width > 0);
  for (let i = 0; i < labels.length; i++) {
    const a = labels[i].rect;
    for (let j = i + 1; j < labels.length; j++)
      if (inter(pad(a, 2), pad(labels[j].rect, 2)) > 0)
        overlaps.push(`nhãn "${short(labels[i].text)}" chồng nhãn "${short(labels[j].text)}"`);
    for (const n of nodes)
      if (inter(a, n.core) > 0.15 * area(a))
        overlaps.push(`nhãn "${short(labels[i].text)}" đè lên hộp "${n.text}"`);
    for (const t of titles)
      if (inter(pad(a, 2), t.rect) > 0)
        overlaps.push(`nhãn "${short(labels[i].text)}" đè lên tiêu đề khung "${t.text}"`);
  }
  for (let i = 0; i < nodes.length; i++)
    for (let j = i + 1; j < nodes.length; j++)
      if (inter(nodes[i].core, nodes[j].core) > 0)
        overlaps.push(`hộp "${nodes[i].text}" chồng hộp "${nodes[j].text}"`);
  const edges = new Set([...svg.querySelectorAll(".edgePaths path, path.flowchart-link, path.transition, path.relationshipLine")]);
  for (const el of edges) {
    if (typeof el.getTotalLength !== "function") continue;
    const len = el.getTotalLength(), ctm = el.getScreenCTM();
    if (!len || !ctm) continue;
    const crossed = new Set();
    for (let k = 1; k < 20; k++) {
      const p = el.getPointAtLength(len * (0.12 + 0.76 * k / 20));
      const sp = new DOMPoint(p.x, p.y).matrixTransform(ctm);
      for (const n of nodes) {
        const c = pad(n.core, -4);
        if (sp.x > c.left && sp.x < c.right && sp.y > c.top && sp.y < c.bottom) crossed.add(n.text);
      }
    }
    for (const name of crossed) overlaps.push(`một mũi tên đi xuyên qua hộp "${name}"`);
  }
  return [...new Set(overlaps)];
}
// Chữ tràn ra ngoài khung svg thì bị cắt mất (svg nhúng trong trang mặc định overflow: hidden). C4 không
// tính nhãn mũi tên vào bề ngang sơ đồ, nên nhãn dài trên sơ đồ hẹp (một tác nhân, một hệ thống) bị cụt.
function clipped(svg) {
  const r = svg.getBoundingClientRect();
  const out = [];
  for (const t of svg.querySelectorAll("text, foreignObject")) {
    const s = t.textContent.replace(/\s+/g, " ").trim();
    if (!s) continue;
    const b = t.getBoundingClientRect();
    if (!b.width && !b.height) continue;
    const over = Math.max(r.left - b.left, b.right - r.right, r.top - b.top, b.bottom - r.bottom);
    if (over > 2) out.push(`chữ "${s.length > 40 ? s.slice(0, 40) + "…" : s}" tràn ra ngoài sơ đồ, bị cắt mất`);
  }
  return [...new Set(out)];
}
// Tab ẩn đo chữ sai, sơ đồ có thể vỡ bố cục: đợi tab hiện rồi mới render.
if (document.visibilityState !== "visible") {
  document.getElementById("summary").textContent = "Đang đợi tab hiện ra để render…";
  await new Promise(res => {
    const t = setTimeout(res, 15000);
    document.addEventListener("visibilitychange", () => { if (document.visibilityState === "visible") { clearTimeout(t); res(); } });
  });
}
const hidden = document.visibilityState !== "visible";
const results = [];
const out = document.getElementById("out");
for (let i = 0; i < blocks.length; i++) {
  const b = blocks[i];
  const sec = document.createElement("section");
  sec.innerHTML = `<h2></h2>`;
  sec.querySelector("h2").textContent = `${b.source} (${b.kind})`;
  out.appendChild(sec);
  try {
    await mermaid.parse(b.code);
    const widths = b.kind.startsWith("C4") ? C4_WIDTHS : [SCREEN_WIDTH];
    let holder = null, missing = [], overlaps = [];
    const perWidth = [];
    for (const w of widths) {
      SCREEN_WIDTH = w;
      const { svg } = await mermaid.render("d" + i + "w" + w, b.code);
      const box = document.createElement("div");
      box.innerHTML = svg;
      sec.appendChild(box);
      const found = audit(b, box.querySelector("svg"));
      found.overlaps = [...found.overlaps, ...clipped(box.querySelector("svg"))];
      perWidth.push([w, found]);
      if (!holder) { holder = box; missing = found.missing; } else { box.style.display = "none"; }
    }
    // Lỗi có ở mọi bề ngang ghi một lần; lỗi chỉ ở một bề ngang ghi kèm bề ngang đó.
    const all = perWidth.map(([w, f]) => [w, new Set(f.overlaps)]);
    const everywhere = [...all[0][1]].filter(o => all.every(([, s]) => s.has(o)));
    overlaps = [...everywhere];
    for (const [w, s] of all) for (const o of s) if (!everywhere.includes(o)) overlaps.push(`[màn rộng ${w}px] ${o}`);
    const problems = [...missing.map(m => `không thấy trên hình: "${m}"`), ...overlaps];
    if (problems.length) {
      const ul = document.createElement("ul");
      ul.className = "problems";
      for (const p of problems) { const li = document.createElement("li"); li.textContent = p; ul.appendChild(li); }
      sec.insertBefore(ul, holder);
    }
    sec.className = problems.length ? "warn" : "ok";
    holder.dataset.shot = String(i);  // --shots chụp đúng khối này (bản vẽ ở bề ngang đầu tiên)
    const svgEl = holder.querySelector("svg");
    const vb = svgEl.viewBox && svgEl.viewBox.baseVal;
    const width = Math.round(vb && vb.width ? vb.width : svgEl.getBBox().width);
    const scale = Math.round(Math.min(1, READ_WIDTH / Math.max(1, width)) * 100) / 100;
    const small = scale < 0.5;
    const note = document.createElement("div");
    note.textContent = `Rộng ${width} px — đọc ở khung ${READ_WIDTH} px thì thu còn ${scale}` +
      (small ? " (quá nhỏ: tách sơ đồ, rút chú thích hay bớt cột)" : "");
    if (small) note.style.color = "#b60";
    sec.insertBefore(note, holder);
    results.push({ source: b.source, kind: b.kind, ok: true, clean: !problems.length, hidden, missing, overlaps, width, scale, small });
  } catch (e) {
    sec.className = "err";
    const pre = document.createElement("pre");
    pre.className = "error";
    pre.textContent = String(e && e.message || e);
    sec.appendChild(pre);
    results.push({ source: b.source, kind: b.kind, ok: false, clean: false, hidden, error: String(e && e.message || e), missing: [], overlaps: [] });
  }
}
window.__renderResults = results;
window.__renderMeta = { screenWidth: screen.availWidth, realScreen, hidden };
const err = results.filter(r => !r.ok).length;
const warn = results.filter(r => r.ok && (r.missing.length || r.overlaps.length)).length;
const small = results.filter(r => r.small).length;
document.getElementById("summary").textContent =
  `${results.length} sơ đồ: ${results.length - err - warn} OK, ${warn} có nhãn chồng/thiếu, ${err} lỗi cú pháp.` +
  (small ? ` ${small} sơ đồ quá rộng (thu nhỏ dưới 0,5 ở khung ${READ_WIDTH} px).` : "") +
  (hidden ? " CẢNH BÁO: render lúc tab đang ẩn, kết quả có thể sai — mở trang ở tab đang hiện rồi đọc lại." : "");
document.body.dataset.done = "1";
</script>
</body></html>
"""


def build(directory: Path, out: Path, only: list[str] | None = None) -> int:
    blocks = collect(directory, only)
    out.parent.mkdir(parents=True, exist_ok=True)
    data = json.dumps(blocks, ensure_ascii=False).replace("</", "<\\/")
    page = (PAGE.replace("__TITLE__", directory.as_posix())
            .replace("__URL__", MERMAID_URL).replace("__DATA__", data))
    out.write_text(page, encoding="utf-8")
    return len(blocks)


def main(argv: list[str]) -> int:
    for stream in (sys.stdout, sys.stderr):
        try:
            stream.reconfigure(encoding="utf-8", errors="replace")
        except AttributeError:
            pass
    ap = argparse.ArgumentParser(description="Render các khối Mermaid của tài liệu thiết kế.")
    ap.add_argument("directory", nargs="?", default="docs/design")
    ap.add_argument("--only", action="append", metavar="MẪU",
                    help="chỉ render file khớp mẫu (lặp lại được), vd. --only 02-domains.md --only 'domains/*'")
    ap.add_argument("--out", type=Path, default=None,
                    help="mặc định: <thư mục tạm>/software-design-render/<mã của thư mục tài liệu>/index.html")
    ap.add_argument("--serve", type=int, metavar="PORT",
                    help="phục vụ thư mục chứa trang qua http://127.0.0.1:PORT/ (chặn tới khi dừng); "
                         "0 = tự chọn cổng trống")
    ap.add_argument("--headless", action="store_true",
                    help="render bằng Chromium không giao diện (Playwright), in kết quả rồi thoát")
    ap.add_argument("--json", type=Path, default=None, help="cùng --headless: ghi kết quả đầy đủ ra file này")
    ap.add_argument("--shots", nargs="?", const="", default=None, metavar="THƯ_MỤC",
                    help="cùng --headless: chụp mỗi sơ đồ render được ra một ảnh PNG để xem tận mắt; "
                         "bỏ trống THƯ_MỤC thì ghi vào thư mục shots cạnh trang render (xóa ảnh cũ trước)")
    args = ap.parse_args(argv[1:])
    directory = Path(args.directory)
    if not directory.is_dir():
        print(f"Không thấy thư mục {directory}")
        return 2
    out = args.out or default_out(directory)
    if args.shots is not None and not args.headless:
        print("--shots chỉ dùng cùng --headless. Có công cụ trình duyệt thì chụp ảnh bằng công cụ đó.")
        return 2
    if args.headless:
        return headless(argv, directory, out, args.only, args.json, args.shots)
    count = build(directory, out, args.only)
    print(f"{count} khối Mermaid → {out}")
    if args.serve is not None:
        return serve(directory, out, args.serve, args.only)
    return 0


def problems_of(r: dict) -> list[str]:
    """Các lỗi của một sơ đồ, theo thứ tự nặng tới nhẹ (rỗng khi sơ đồ sạch và đọc được)."""
    out = []
    if not r.get("ok"):
        out.append("lỗi cú pháp: " + str(r.get("error") or "không render được")[:200])
    if r.get("missing"):
        out.append("thiếu nhãn: " + ", ".join(map(str, r["missing"]))[:200])
    cut = [str(o) for o in r.get("overlaps") or [] if CUT_MARK in str(o)]
    crossed = [str(o) for o in r.get("overlaps") or [] if CUT_MARK not in str(o)]
    if crossed:
        more = f" (và {len(crossed) - 3} chỗ nữa)" if len(crossed) > 3 else ""
        out.append("chồng/xuyên: " + "; ".join(crossed[:3]) + more)
    if cut:
        out.append("chữ bị cắt: " + "; ".join(cut[:3]) + " — rút nhãn cho ngắn (step-1-context.md mục 4)")
    if r.get("small"):
        out.append(f"quá rộng: đọc ở khung 1000 px chữ còn {r.get('scale')} cỡ — tách nhỏ, bớt cột hay rút chú thích")
    if r.get("hidden"):
        out.append("render lúc trang ẩn, kết quả không đáng tin")
    return out


def shot_name(source: str) -> str:
    """Tên ảnh của một sơ đồ: "domains/BILLING.md:133" → "domains_BILLING.md_133.png"."""
    return re.sub(r"[^\w.-]+", "_", source) + ".png"


# Vùng chụp của một sơ đồ: bao mọi nét và chữ, vì C4 vẽ nhãn mũi tên tràn ra ngoài khung svg.
SHOT_BOX_JS = r"""i => {
  const svg = document.querySelector(`[data-shot="${i}"] svg`);
  if (!svg) return null;
  const r = svg.getBoundingClientRect();
  let l = r.left, t = r.top, R = r.right, B = r.bottom;
  for (const el of svg.querySelectorAll("text, rect, path, line, circle, ellipse, polygon, foreignObject")) {
    const b = el.getBoundingClientRect();
    if (!b.width && !b.height) continue;
    l = Math.min(l, b.left); t = Math.min(t, b.top); R = Math.max(R, b.right); B = Math.max(B, b.bottom);
  }
  const pad = 6;
  return { x: Math.max(0, l + scrollX - pad), y: Math.max(0, t + scrollY - pad),
           width: R - l + 2 * pad, height: B - t + 2 * pad };
}"""


def take_shots(page, results: list[dict], shots_dir: Path) -> list[Path]:
    """Chụp từng sơ đồ render được (bản vẽ ở bề ngang đầu tiên) ra PNG; trả về danh sách ảnh."""
    shots_dir.mkdir(parents=True, exist_ok=True)
    # Ẩn chữ của trang (tiêu đề, tóm tắt, dòng bề ngang) để ảnh chỉ có sơ đồ; giữ nguyên bố cục.
    page.add_style_tag(content="h1, #summary, section > :not([data-shot]) { visibility: hidden !important; }"
                               " section { border-color: transparent !important; }")
    taken = []
    for i, r in enumerate(results):
        if not r.get("ok"):
            continue
        box = page.evaluate(SHOT_BOX_JS, i)
        if not box:
            continue
        target = shots_dir / shot_name(str(r.get("source")))
        page.screenshot(path=str(target), clip=box, full_page=True)
        taken.append(target)
    return taken


def headless(argv: list[str], directory: Path, out: Path, only: list[str] | None, json_path: Path | None,
             shots: str | None = None) -> int:
    """Render bằng Chromium không giao diện của Playwright; dùng khi phiên không có công cụ trình duyệt."""
    try:
        from playwright.sync_api import sync_playwright
    except ImportError:
        alt = os.environ.get("SOFTWARE_DESIGN_RENDER_PYTHON")
        if alt and Path(alt).exists() and Path(alt).resolve() != Path(sys.executable).resolve():
            return subprocess.run([str(Path(alt).resolve()), str(Path(__file__).resolve()), *argv[1:]]).returncode
        print("Không render được: Python này chưa có Playwright. Cài bằng `pip install playwright` rồi "
              "`python -m playwright install chromium`, hoặc đặt SOFTWARE_DESIGN_RENDER_PYTHON trỏ tới Python đã có "
              "Playwright. Không cài được thì dùng --serve với công cụ trình duyệt, hay nhắc người dùng tự xem sơ đồ.")
        return 2
    count = build(directory, out, only)
    shots_dir = None
    if shots is not None:
        shots_dir = Path(shots) if shots else out.parent / "shots"
        if not shots:  # thư mục mặc định là của script: xóa ảnh lần trước để khỏi lẫn
            for old in shots_dir.glob("*.png"):
                old.unlink()
    taken: list[Path] = []
    handler = functools.partial(_QuietHandler, directory=str(out.parent))
    httpd = http.server.ThreadingHTTPServer(("127.0.0.1", 0), handler)
    threading.Thread(target=httpd.serve_forever, daemon=True).start()
    try:
        with sync_playwright() as pw:
            browser = pw.chromium.launch(headless=True)
            try:
                page = browser.new_page(viewport={"width": 1280, "height": 900})
                page.goto(f"http://127.0.0.1:{httpd.server_address[1]}/{out.name}")
                page.wait_for_selector('body[data-done="1"]', timeout=240_000, state="attached")
                results = page.evaluate("window.__renderResults") or []
                if shots_dir is not None:
                    taken = take_shots(page, results, shots_dir)
            finally:
                browser.close()
    except Exception as exc:  # noqa: BLE001 — thiếu Chromium, mất mạng (Mermaid tải từ CDN)…
        print(f"Không render được: {type(exc).__name__}: {str(exc)[:300]}")
        return 2
    finally:
        httpd.shutdown()
    bad = [(r, problems_of(r)) for r in results]
    bad = [(r, p) for r, p in bad if p]
    print(f"{count} khối Mermaid: {sum(1 for r in results if r.get('ok'))} render được, "
          f"{sum(1 for r in results if r.get('clean'))} sạch, {sum(1 for r in results if r.get('small'))} quá rộng")
    for r, probs in bad:
        print(f"- {r.get('source')} ({r.get('kind')}): " + " | ".join(probs))
    if shots_dir is not None:
        print(f"Ảnh từng sơ đồ ({len(taken)}), mở bằng công cụ đọc file để xem tận mắt:")
        for path in taken:
            print(f"  {path}")
    if json_path:
        json_path.write_text(json.dumps({"directory": str(directory), "results": results}, ensure_ascii=False,
                                        indent=1), encoding="utf-8")
    return 1 if bad else 0


class _QuietHandler(http.server.SimpleHTTPRequestHandler):
    def log_message(self, *args):  # không in log truy cập
        pass


def default_out(directory: Path) -> Path:
    """Mỗi thư mục tài liệu một trang riêng, để hai dự án không ghi đè nhau."""
    key = hashlib.sha1(str(directory.resolve()).encode("utf-8")).hexdigest()[:10]
    return Path(tempfile.gettempdir()) / "software-design-render" / key / "index.html"


class _ExclusiveServer(http.server.ThreadingHTTPServer):
    """Không dùng chung cổng: trên Windows, SO_REUSEADDR cho hai server cùng nghe một cổng mà không báo lỗi."""
    allow_reuse_address = False

    def server_bind(self):
        if hasattr(socket, "SO_EXCLUSIVEADDRUSE"):
            self.socket.setsockopt(socket.SOL_SOCKET, socket.SO_EXCLUSIVEADDRUSE, 1)
        super().server_bind()


def serve(directory: Path, out: Path, port: int, only: list[str] | None = None) -> int:
    """Phục vụ trang qua HTTP; mỗi lần tải trang thì dựng lại từ tài liệu hiện tại."""
    class Handler(http.server.SimpleHTTPRequestHandler):
        def __init__(self, *a, **kw):
            super().__init__(*a, directory=str(out.parent), **kw)

        def do_GET(self):  # noqa: N802
            if self.path.split("?")[0] in ("/", f"/{out.name}"):
                build(directory, out, only)
                self.path = f"/{out.name}"
            super().do_GET()

    try:
        httpd = _ExclusiveServer(("127.0.0.1", port), Handler)
    except OSError:
        print(f"Cổng {port} đang bận (có thể là phiên render khác). Chạy lại với --serve 0 để tự chọn cổng trống.",
              flush=True)
        return 2
    with httpd:
        port = httpd.server_address[1]
        print(f"Mở http://127.0.0.1:{port}/{out.name} — tải lại trang sau mỗi lần sửa; Ctrl+C để dừng",
              flush=True)
        httpd.serve_forever()
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
