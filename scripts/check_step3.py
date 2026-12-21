#!/usr/bin/env python3
"""Kiểm phần đo được của checklist 8 tiêu chí Bước 3 — Kiến trúc tổng thể (skill software-design).

Dùng:   python check_step3.py [thư mục tài liệu] [--gate]   (mặc định: docs/design)
        --gate: lúc xin duyệt cuối Bước 3.  -h, --help: in trợ giúp này.
Đọc:    03-architecture.md, adr.md, README.md, open-questions.md, 01-context.md, 02-domains.md,
        domains/*.md, glossary.md
In:     PASS / FAIL / WARN cho từng tiêu chí, kèm file:dòng; INFO không ảnh hưởng kết quả.
Mã thoát: 0 = không có FAIL, 1 = còn FAIL, 2 = thiếu file bắt buộc.

Độ chặt theo mục "Tiến độ Bước 3" trong README.md: phần của một bước con chưa làm thì không báo,
đang làm thì WARN, đã chốt (hoặc --gate) thì FAIL. Chỗ trống {{…}} của file mẫu theo cùng luật, tính
theo mục chứa nó (Phương án, C4Container: 3.1; Cư trú: 3.2; Ma trận: 3.3). Script chạy lại script
kiểm Bước 2.
"""
from __future__ import annotations

import re
import sys
from dataclasses import dataclass, field
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import check_step1 as s1  # noqa: E402
import check_step2 as s2  # noqa: E402

ARCH_FILE = "03-architecture.md"
ADR_FILE = "adr.md"
STATE_FILE = s1.STATE_FILE
OQ_FILE = s1.OQ_FILE
CONTEXT_FILE = s1.CONTEXT_FILE
DOMAINS_FILE = s2.DOMAINS_FILE

SUBSTEPS = ("3.1", "3.2", "3.3", "3.4")
SUB_STATUS_RE = re.compile(r"^(Chưa làm|Đang làm|Chờ người dùng chọn|Đã chốt)$")
APP_CONTAINER = {"Container"}
DB_CONTAINER = {"ContainerDb", "ContainerQueue"}
EXT_CONTAINER = {"Container_Ext", "ContainerDb_Ext", "ContainerQueue_Ext"}
ALL_CONTAINER = APP_CONTAINER | DB_CONTAINER | EXT_CONTAINER
C4_ALLOWED = (s1.PERSON | s1.EXTERNAL_SYSTEM | s1.BOUNDARY | s1.REL | s1.STYLE | ALL_CONTAINER)
AUX_TECH_RE = re.compile(
    r"(?i)\b(redis|memcached|kafka|rabbitmq|nats|activemq|pulsar|elasticsearch|opensearch|solr|"
    r"meilisearch|minio|s3|object storage|mongodb|cassandra|dynamodb|clickhouse|api gateway|kong)\b")
ADR_ID_RE = re.compile(r"^ADR-\d{2,}$")
ADR_REF_RE = re.compile(r"\bADR-\d{2,}\b")
EMPTY_ANCHOR_RE = re.compile(r"(?i)^(—|–|-|không|không có)\.?$")
STORE_KEY_RE = re.compile(r"(?i)\b(?:schema|database)\s+`?([A-Za-z0-9_]+)`?")
SECTION_SUB = (("cân nhắc", "3.1"), ("khối thực thi", "3.1"), ("c4container", "3.1"),
               ("cư trú", "3.2"), ("ma trận", "3.3"), ("giao tiếp", "3.3"))
ADR_STEP_RE = re.compile(r"^[34]\.\d$")
LEVELS = ("In-Process", "Inter-Container", "External")
CHANNEL_RE = re.compile(r"`([^`]+?)\s*(?:→|->)\s*([^`]+?)`")
OQ_REF_RE = re.compile(r"\bOQ-\d{2,}\b")
SEED_RE = re.compile(r"\b[A-Z][A-Z0-9]*(?:_[A-Z0-9]+)+\b")
BOUNDARY_RULE_RE = re.compile(r"^\s*Luật biên dữ liệu:(?P<rest>.*)$", re.MULTILINE)
WAITING_LINE_RE = re.compile(r"^\s*Đang chờ người dùng:", re.MULTILINE)
NOTE_LINE_RE = re.compile(r"^\s*Ghi chú cho bước con sau:", re.MULTILINE)
INIT_RE = re.compile(r"%%\{\s*init.*c4ShapeMargin")
LAYOUT_RE = re.compile(r'\$c4ShapeInRow\s*=\s*"(\d+)".*\$c4BoundaryInRow\s*=\s*"(\d+)"')
NFR_HEADING_RE = re.compile(r"(?im)^#{1,6}\s.*(phi chức năng|non-functional|\bNFR\b|quy ước code|deployment)")

CRITERIA = {
    1: "Đã dừng ở 3.1 để người dùng chọn phong cách kiến trúc",
    2: "C4Container giữ đủ Person, System_Ext của Bước 1, Rel có giao thức",
    3: "Mọi vùng có container thực thi và vách ngăn lưu trữ (bảng Cư trú)",
    4: "Luật cấm khóa ngoại, JOIN, ghi xuyên vùng cho _REF đã khóa",
    5: "Ma trận Giao tiếp phủ kênh 1B, hệ thống ngoài, câu hỏi kiến trúc",
    6: "Không có kho phụ trợ, broker thiếu ADR",
    7: "ADR đủ 3.1–3.3, có Phương án đã loại và Ràng buộc xuống Bước 4",
    8: "erDiagram vẫn Chặng 2; việc vật lý hóa đã bàn giao cho Bước 4",
    9: "Khác: giả định còn sót, chỗ trống mẫu, trạng thái",
}
MANUAL = {
    1: "Người dùng tự chọn phương án ở 3.1, Claude không chọn ngầm.",
    2: "Mỗi luồng của Bước 1 trỏ đúng container tiếp nhận.",
    3: "Module của mỗi vùng chỉ ghi schema của chính vùng đó (Single-Writer ở mức mã).",
    5: "Mẫu hình chịu lỗi hợp với bài toán của từng kênh.",
    6: "Lý do của mỗi kho phụ trợ là bài toán cụ thể của Bước 2 hay Câu hỏi treo.",
    7: "Lý do trong ADR nêu đánh đổi thật.",
}


@dataclass
class Report:
    issues: dict[int, list[s1.Issue]] = field(default_factory=lambda: {k: [] for k in CRITERIA})
    missing: list[str] = field(default_factory=list)

    def add(self, level: str | None, crit: int, where: str, msg: str) -> None:
        if level:
            self.issues[crit].append(s1.Issue(level, where, msg))

    def fail(self, crit: int, where: str, msg: str) -> None:
        self.add("FAIL", crit, where, msg)

    def warn(self, crit: int, where: str, msg: str) -> None:
        self.add("WARN", crit, where, msg)

    def info(self, crit: int, where: str, msg: str) -> None:
        self.add("INFO", crit, where, msg)

    def status(self, crit: int) -> str:
        levels = {i.level for i in self.issues[crit]}
        return "FAIL" if "FAIL" in levels else "WARN" if "WARN" in levels else "PASS"

    def count(self, level: str) -> int:
        return sum(1 for items in self.issues.values() for i in items if i.level == level)


@dataclass
class C4El:
    func: str
    args: list[str]
    line: int
    boundaries: tuple[str, ...]

    @property
    def alias(self) -> str:
        return self.args[0] if self.args else ""

    @property
    def label(self) -> str:
        return s1.strip_tags(s1.unquote(self.args[1])) if len(self.args) > 1 else ""

    def arg(self, i: int) -> str:
        return s1.unquote(self.args[i]) if len(self.args) > i else ""


@dataclass
class Ctx:
    directory: Path
    gate: bool
    rep: Report
    sub: dict[str, str] = field(default_factory=dict)
    sub_adr: dict[str, str] = field(default_factory=dict)
    codes: dict[str, str] = field(default_factory=dict)  # mã vùng → tên vùng
    edges_1b: list[tuple[str, str]] = field(default_factory=list)
    step1_persons: dict[str, int] = field(default_factory=dict)  # nhãn → dòng
    step1_exts: dict[str, int] = field(default_factory=dict)
    step1_diagrams: int = 0  # số sơ đồ C4Context của Bước 1 (> 1: bối cảnh đã tách theo nhóm)
    containers: dict[str, C4El] = field(default_factory=dict)  # alias → phần tử
    residency: dict[str, set[str]] = field(default_factory=dict)  # mã vùng → tên container
    adr_text: str = ""
    adr_steps: set[str] = field(default_factory=set)
    adr_rows: dict[str, dict[str, str]] = field(default_factory=dict)  # mã ADR → cột → ô
    ext_labels: set[str] = field(default_factory=set)  # nhãn System_Ext (Bước 1 và C4Container)
    oq_ids: set[str] = field(default_factory=set)  # mã câu hỏi treo đang có
    matrix_channels: list[tuple[str, str, str]] = field(default_factory=list)  # (nguồn, đích, cấp)
    matrix_kenh: str = ""
    approved: bool = False  # Bước 3 đã duyệt (README)

    def level(self, sub: str) -> str | None:
        """Mức báo cho phần của bước con `sub` còn thiếu hay sai."""
        if self.gate:
            return "FAIL"
        status = self.sub.get(sub, "Chưa làm")
        if status == "Đã chốt":
            return "FAIL"
        if status in ("Đang làm", "Chờ người dùng chọn"):
            return "WARN"
        if sub == "3.4" and self.sub.get("3.3") == "Đã chốt":
            return "WARN"
        return None

    def container_names(self, funcs: set[str] = ALL_CONTAINER) -> dict[str, C4El]:
        return {el.label: el for el in self.containers.values() if el.func in funcs}


# ---------------------------------------------------------------- loaders
def load_progress(ctx: Ctx, text: str) -> None:
    rep = ctx.rep
    t = s2.find(s2.tables(s2.section(text, "Tiến độ Bước 3") or text), "Bước con", "Trạng thái")
    if t is None:
        rep.fail(1, STATE_FILE, "thiếu mục 'Tiến độ Bước 3' (bảng cột 'Bước con', 'Trạng thái', 'ADR')")
        return
    sc, vc, ac = s2.col(t, "Bước con"), s2.col(t, "Trạng thái"), s2.col(t, "ADR")
    for line, cells in t.rows:
        sub, status = s2.cell(cells, sc), s2.cell(cells, vc)
        if sub not in SUBSTEPS:
            continue
        if not SUB_STATUS_RE.match(status):
            rep.warn(1, f"{STATE_FILE}:{line}", f"{sub}: trạng thái '{status}' không hợp lệ "
                     "(Chưa làm / Đang làm / Chờ người dùng chọn / Đã chốt)")
        ctx.sub[sub] = status
        ctx.sub_adr[sub] = s2.cell(cells, ac)
    for sub in SUBSTEPS:
        if sub not in ctx.sub:
            rep.fail(1, STATE_FILE, f"bảng tiến độ Bước 3 thiếu dòng {sub}")
    st = s2.find(s2.tables(text), "Bước", "Trạng thái")
    if st is not None:
        bc, vc = s2.col(st, "Bước"), s2.col(st, "Trạng thái")
        ctx.approved = any(s2.cell(c, bc) == "3" and s2.cell(c, vc).startswith("Đã duyệt") for _, c in st.rows)
    if not WAITING_LINE_RE.search(s2.section(text, "Tiến độ Bước 3")):
        rep.warn(9, STATE_FILE, "thiếu dòng 'Đang chờ người dùng: …' dưới bảng tiến độ Bước 3")
    if not NOTE_LINE_RE.search(s2.section(text, "Tiến độ Bước 3")):
        rep.warn(9, STATE_FILE, "thiếu dòng 'Ghi chú cho bước con sau: …' dưới bảng tiến độ Bước 3 — "
                 "phiên sau dựa vào nó để không hỏi lại điều người dùng đã nói")


def load_step2(ctx: Ctx, text: str) -> None:
    t = s2.find(s2.tables(text), "Mã vùng", "Vai trò")
    if t is not None:
        cc, nc = s2.col(t, "Mã vùng"), s2.col(t, "Tên vùng")
        for _, cells in t.rows:
            code = s1.strip_tags(s2.cell(cells, cc))
            if code:
                ctx.codes[code] = s2.cell(cells, nc)
    # Hạng Mở rộng vẽ 1B theo nhóm: gộp mọi Sơ đồ 1B, mỗi kênh một lần.
    for loc in s2.blocks_with_heading(text):
        if loc.block.kind in ("flowchart", "graph") and "1B" in loc.heading:
            for e in s2.parse_flowchart(loc.block).edges:
                if e.src != e.dst and (e.src, e.dst) not in ctx.edges_1b:
                    ctx.edges_1b.append((e.src, e.dst))


def c4_elements(block: s1.Block, where: str, rep: Report, crit: int) -> list[C4El]:
    elements: list[C4El] = []
    stack: list[str] = []
    start = s1.first_content_index(block)
    for no, line in block.lines[start + 1:]:
        s = line.strip()
        if not s or s.startswith("%%") or s.startswith("title "):
            continue
        if s == "}":
            if stack:
                stack.pop()
            continue
        m = s1.C4_CALL_RE.match(s)
        if not m or s.count('"') % 2:
            rep.fail(crit, f"{where}:{no}", f"dòng C4 sai cú pháp (thiếu ngoặc hoặc dấu \"?) — Mermaid sẽ bỏ qua im lặng: {s[:60]}")
            continue
        el = C4El(m.group(1), s1.split_args(m.group(2)), no, tuple(stack))
        elements.append(el)
        if m.group(3):
            stack.append(el.func)
    return elements


def load_step1(ctx: Ctx, text: str) -> None:
    for block in s1.mermaid_blocks(text):
        if block.kind != "C4Context":
            continue
        ctx.step1_diagrams += 1
        for el in c4_elements(block, CONTEXT_FILE, Report(), 2):
            if el.func in s1.PERSON:
                ctx.step1_persons.setdefault(el.label, el.line)
            elif el.func in s1.EXTERNAL_SYSTEM:
                ctx.step1_exts.setdefault(el.label, el.line)


def load_adr(ctx: Ctx, text: str) -> None:
    rep = ctx.rep
    ctx.adr_text = text
    t = s2.find(s2.tables(text), "Mã ADR", "Phương án đã loại")
    if t is None:
        rep.add(ctx.level("3.1"), 7, ADR_FILE, "thiếu bảng ADR (cột 'Mã ADR', 'Bước', …, 'Phương án đã loại', 'Ràng buộc xuống Bước 4')")
        return
    want = ("Mã ADR", "Bước", "Điểm rẽ", "Quyết định", "Phương án đã loại", "Lý do", "Ràng buộc")
    ci = {k: s2.col(t, k) for k in want}
    for key, idx in ci.items():
        if idx is None:
            rep.fail(7, f"{ADR_FILE}:{t.line}", f"bảng ADR thiếu cột '{key}'")
    if None in ci.values():
        return
    seen: dict[str, int] = {}
    for line, cells in t.rows:
        at = f"{ADR_FILE}:{line}"
        code, step = s2.cell(cells, ci["Mã ADR"]), s2.cell(cells, ci["Bước"])
        if not ADR_ID_RE.match(code):
            rep.fail(7, at, f"mã '{code}' không đúng dạng ADR-01")
        elif code in seen:
            rep.fail(7, at, f"mã {code} bị trùng (dòng {seen[code]})")
        seen.setdefault(code, line)
        if not ADR_STEP_RE.match(step):
            rep.fail(7, at, f"{code}: cột Bước '{step}' phải là bước con (3.1, 3.2, 3.3, 3.4 hay 4.x)")
        ctx.adr_steps.add(step)
        ctx.adr_rows.setdefault(code, {k: s2.cell(cells, ci[k]) for k in want})
        for key in want[2:]:
            value = s2.cell(cells, ci[key])
            if not value:
                rep.fail(7, at, f"{code}: ô '{key}' trống")
            elif key in ("Phương án đã loại", "Ràng buộc") and EMPTY_ANCHOR_RE.match(value):
                rep.fail(7, at, f"{code}: ô '{key}' ghi '{value}' — cột này là mỏ neo, phải nêu phương án đã loại "
                         "hay ràng buộc cụ thể (không có thì nói rõ vì sao)")
    for sub in ("3.1", "3.2", "3.3"):
        if sub not in ctx.adr_steps and not NO_FORK_RE.search(ctx.sub_adr.get(sub, "")):
            level = "FAIL" if ctx.gate or ctx.sub.get(sub) == "Đã chốt" else None
            rep.add(level, 7, ADR_FILE, f"chưa có ADR nào cho bước {sub} dù bước đó đã chốt")
    for sub, ref in ctx.sub_adr.items():
        for code in re.findall(r"ADR-\d{2,}", ref):
            if code not in seen:
                rep.warn(7, STATE_FILE, f"bảng tiến độ trỏ tới {code} ({sub}) nhưng adr.md không có")


# ---------------------------------------------------------------- criterion 1
def check_stop_31(ctx: Ctx) -> None:
    rep = ctx.rep
    order = [ctx.sub.get(s, "Chưa làm") for s in SUBSTEPS]
    for i in range(1, len(SUBSTEPS)):
        if order[i] != "Chưa làm" and order[i - 1] != "Đã chốt":
            msg = (f"{SUBSTEPS[i]} đã bắt đầu khi {SUBSTEPS[i - 1]} chưa chốt"
                   + (" — 3.1 là điểm chọn bắt buộc của người dùng" if i == 1 else ""))
            rep.fail(1, STATE_FILE, msg)
    if ctx.sub.get("3.1") == "Đã chốt" or ctx.gate:
        if "3.1" not in ctx.adr_steps:
            rep.fail(1, ADR_FILE, "3.1 đã chốt nhưng chưa có ADR bước 3.1 ghi phương án người dùng chọn")


# ---------------------------------------------------------------- criterion 2–3: C4Container
def check_c4(ctx: Ctx, text: str) -> None:
    rep = ctx.rep
    blocks = [b for b in s1.mermaid_blocks(text) if b.kind == "C4Container"]
    for b in s1.mermaid_blocks(text):
        if b.kind.startswith("C4Deployment") or b.kind.startswith("C4Component"):
            rep.fail(9, f"{ARCH_FILE}:{b.lines[0][0]}", f"{b.kind} không thuộc Bước 3")
    if not blocks:
        rep.add(ctx.level("3.1"), 2, ARCH_FILE, "chưa có sơ đồ C4Container")
        return
    import scale
    split = scale.expanded_splits(ctx.directory)[1]
    # Biên ngoài đông (mục 7, đoạn "Biên ngoài đông"): quá 4 tác nhân hay quá 3 hệ thống ngoài thì một sơ đồ
    # không vẽ sạch được; chia theo nhóm như sơ đồ bối cảnh.
    crowded = (ctx.step1_diagrams > 1 or len(ctx.step1_persons) > s1.MAX_PERSONS_PER_DIAGRAM
               or len(ctx.step1_exts) > s1.MAX_EXTS_PER_DIAGRAM)
    if len(blocks) > 1 and not split and not crowded:
        rep.warn(2, ARCH_FILE, f"có {len(blocks)} sơ đồ C4Container — chỉ chia khi hạng Mở rộng (≥ 8 container ứng "
                 f"dụng, chia theo hệ thống con) hay biên ngoài đông (quá {s1.MAX_PERSONS_PER_DIAGRAM} tác nhân hay "
                 f"{s1.MAX_EXTS_PER_DIAGRAM} hệ thống ngoài, chia theo nhóm như sơ đồ bối cảnh); còn lại vẽ một sơ đồ "
                 "cho cả hệ thống")
    at = lambda el: f"{ARCH_FILE}:{el.line}"  # noqa: E731
    # Hạng Mở rộng: mỗi hệ thống con một sơ đồ; phần tử vẽ lại ở sơ đồ khác phải khai báo y hệt.
    els: list[C4El] = []
    declared: dict[str, C4El] = {}
    rels: set[tuple[str, ...]] = set()
    for block in blocks:
        block_els = c4_elements(block, ARCH_FILE, rep, 2)
        check_layout(ctx, block, block_els)
        apps = {el.alias for el in block_els if el.func in APP_CONTAINER}
        if split and len(blocks) == 1 and len(apps) >= scale.EXPANDED_MIN["containers"]:
            rep.add(ctx.level("3.4") or "WARN", 2, f"{ARCH_FILE}:{block.lines[0][0]}",
                    f"hạng Mở rộng: sơ đồ có {len(apps)} container ứng dụng — chia sơ đồ khối theo hệ thống con "
                    "(step-3-architecture.md mục 7, đoạn 'Nhiều hệ thống con')")
        for el in block_els:
            if el.func in s1.REL:
                key = tuple(el.args)
                if key not in rels:
                    rels.add(key)
                    els.append(el)
                continue
            if el.func not in s1.PERSON | s1.EXTERNAL_SYSTEM | ALL_CONTAINER or not el.args:
                els.append(el)
                continue
            prev = declared.get(el.alias)
            if prev is None:
                declared[el.alias] = el
                els.append(el)
            elif (prev.func, prev.label, prev.arg(2)) != (el.func, el.label, el.arg(2)):
                rep.fail(2, at(el), f"{el.func}({el.alias}) khác khai báo ở dòng {prev.line} — phần tử vẽ lại ở sơ đồ "
                         "hệ thống con khác phải giữ đúng loại, nhãn, công nghệ")
    aliases: dict[str, C4El] = {}
    for el in els:
        if el.func in s1.PERSON | s1.EXTERNAL_SYSTEM | s1.BOUNDARY | ALL_CONTAINER and el.args:
            aliases[el.alias] = el
        if el.func in ALL_CONTAINER:
            ctx.containers[el.alias] = el
    level34 = ctx.level("3.4")
    for el in els:
        if el.func in s1.INTERNAL_SYSTEM:
            rep.fail(2, at(el), f"{el.func}({el.alias}): hệ thống trung tâm là System_Boundary, bên trong chỉ có container")
        elif el.func.startswith(("Component", "Deployment_Node", "Node")):
            rep.fail(2, at(el), f"{el.func} là chi tiết của bước khác, không thuộc C4Container")
        elif el.func not in C4_ALLOWED:
            rep.warn(2, at(el), f"phần tử C4 lạ: {el.func}")
        if el.func in APP_CONTAINER | DB_CONTAINER:
            if "System_Boundary" not in el.boundaries:
                rep.fail(2, at(el), f"{el.func}({el.alias}) nằm ngoài System_Boundary")
            if not el.arg(2).strip():
                rep.warn(2, at(el), f"{el.func}({el.alias}) thiếu công nghệ (tham số thứ 3)")
        if el.func in s1.PERSON | s1.EXTERNAL_SYSTEM and "System_Boundary" in el.boundaries:
            rep.fail(2, at(el), f"{el.func}({el.alias}) là phần tử bên ngoài nhưng nằm trong System_Boundary")
    related: set[str] = set()
    for el in els:
        if el.func not in s1.REL:
            continue
        args = el.args[1:] if el.func == "RelIndex" else el.args
        if any("{{" in a for a in args):
            continue  # Rel mẫu chưa điền: báo theo luật chỗ trống
        if len(args) < 3:
            rep.fail(2, at(el), f"{el.func} thiếu nhãn")
            continue
        src, dst = args[0], args[1]
        related.update({src, dst})
        for alias in (src, dst):
            if alias not in aliases:
                rep.fail(2, at(el), f"{el.func} trỏ tới alias chưa khai báo: {alias}")
        if src == dst:
            rep.fail(2, at(el), f"{el.func}({src} → {dst}) tự vòng — lời gọi trong cùng tiến trình không vẽ")
        if len(args) < 4 or not s1.unquote(args[3]).strip():
            rep.fail(2, at(el), f"{el.func}({src} → {dst}) thiếu giao thức (tham số thứ 4, vd. \"JSON/HTTPS\")")
        if len(s1.strip_tags(s1.unquote(args[2])).split()) > 8:
            rep.warn(2, at(el), f"nhãn {src} → {dst} dài hơn 8 từ — dễ chồng chữ; chi tiết để ở ma trận Giao tiếp")
    persons = {el.label: el for el in els if el.func in s1.PERSON}
    exts = {el.label: el for el in els if el.func in s1.EXTERNAL_SYSTEM}
    ctx.ext_labels |= {label for label in exts if "{{" not in label}
    for label, line in ctx.step1_persons.items():
        if label not in persons:
            rep.add(level34, 2, f"{CONTEXT_FILE}:{line}", f"Person \"{label}\" của Bước 1 chưa có trên C4Container")
    for label, line in ctx.step1_exts.items():
        if label not in exts:
            rep.add(level34, 2, f"{CONTEXT_FILE}:{line}", f"System_Ext \"{label}\" của Bước 1 chưa có trên C4Container")
    for label, el in {**persons, **exts}.items():
        if label not in ctx.step1_persons and label not in ctx.step1_exts:
            if "{{" in label:
                continue
            rep.warn(2, at(el), f"\"{label}\" không có trên C4Context của Bước 1 — tác nhân, hệ thống ngoài mới thì hỏi mở lại Bước 1")
        if el.alias not in related:
            rep.add(level34, 2, at(el), f"\"{label}\" chưa có Rel nào")
    for alias, el in ctx.containers.items():
        if alias not in related:
            rep.add(level34, 2, at(el), f"container \"{el.label}\" chưa có Rel nào")
    # --- tiêu chí 3: mỗi mã vùng nằm trong Module: của một container
    hosted: dict[str, list[str]] = {}
    for el in ctx.containers.values():
        m = re.search(r"Module:\s*([^;]+)", s1.PLACEHOLDER_RE.sub("", el.arg(3)))
        if m:
            for code in re.findall(r"[A-Z][A-Z0-9_]*", m.group(1)):
                hosted.setdefault(code, []).append(el.label)
        desc = el.arg(3)
        aux = AUX_TECH_RE.search(f"{el.label} {el.arg(2)}")
        if el.func == "ContainerDb" and not aux and "{{" not in desc and not re.search(r"Schema:|Database:|DB riêng", desc):
            rep.add(ctx.level("3.2") or "WARN", 3, at(el), f"ContainerDb \"{el.label}\": mô tả phải liệt kê 'Schema: …' "
                    "của các vùng (MySQL: 'Database: …') để đối chiếu với bảng Cư trú")
        if el.func == "ContainerDb" and aux and re.search(r"Schema:|Database:", desc):
            rep.warn(3, at(el), f"ContainerDb \"{el.label}\" là kho phụ trợ ({aux.group(0)}) nhưng ghi 'Schema:' — kho phụ trợ "
                     "không giữ schema của vùng; mô tả dữ liệu nó giữ và vùng dùng nó")
    chosen31 = "FAIL" if ctx.gate or ctx.sub.get("3.1") == "Đã chốt" else None
    for code in ctx.codes:
        if code not in hosted:
            rep.add(chosen31, 3, ARCH_FILE, f"vùng {code} chưa nằm trong 'Module: …' của container nào trên C4Container")
    for code in hosted:
        if code not in ctx.codes:
            rep.fail(3, ARCH_FILE, f"'Module: {code}' trên C4Container không phải mã vùng nào của Bước 2")


def adr_decides(ctx: Ctx, tech: str) -> list[str]:
    pat = re.compile(rf"(?i)\b{re.escape(tech)}\b")
    return [c for c, row in ctx.adr_rows.items() if pat.search(row.get("Quyết định", ""))]


def adr_rejects(ctx: Ctx, tech: str) -> list[str]:
    pat = re.compile(rf"(?i)\b{re.escape(tech)}\b")
    return [c for c, row in ctx.adr_rows.items() if pat.search(row.get("Phương án đã loại", ""))]


def host_names(cell: str) -> list[str]:
    """Tên container trong ô 'Container thực thi': bỏ phần trong ngoặc, tách theo '+', ',', ';'."""
    bare = re.sub(r"\([^)]*\)", "", s1.strip_tags(cell)).replace("`", "")
    return [p.strip() for p in re.split(r"[+,;]| và ", bare) if p.strip()]


def check_layout(ctx: Ctx, block: s1.Block, els: list[C4El]) -> None:
    """Phần đo được của bố cục chuẩn (mục 7): dòng thu lề, thứ tự khai báo, N, Rel ngược chiều, nhãn trùng."""
    rep = ctx.rep
    level = ctx.level("3.4")
    soft = "WARN" if level else None
    where = f"{ARCH_FILE}:{block.lines[0][0]}"
    raw = "\n".join(line for _, line in block.lines)
    if not INIT_RE.search(raw):
        rep.add(level, 2, where, "sơ đồ thiếu dòng đầu %%{init: {\"c4\": {\"diagramMarginX\": 20, \"c4ShapeMargin\": 40}}}%% "
                "— không có thì màn 1280 px chỉ chứa 3 khối một hàng và hình đổi theo màn")
    m = LAYOUT_RE.search(raw)
    if not m:
        rep.add(soft, 2, where, "thiếu UpdateLayoutConfig($c4ShapeInRow=\"N\", $c4BoundaryInRow=\"1\")")
    else:
        n, b = int(m.group(1)), int(m.group(2))
        if b != 1:
            rep.add(level, 2, where, f"$c4BoundaryInRow=\"{b}\" — đặt \"1\" để khung hệ thống ngoài nằm dưới, hình không đổi theo màn")
        if not 2 <= n <= 4:
            rep.add(soft, 2, where, f"$c4ShapeInRow=\"{n}\" — N nằm trong 2–4 (mục 7)")
    first_sys = next((i for i, el in enumerate(els) if el.func == "System_Boundary"), None)
    if first_sys is not None:
        for i, el in enumerate(els):
            if el.func in s1.PERSON and i > first_sys:
                rep.add(level, 2, f"{ARCH_FILE}:{el.line}", f"Person({el.alias}) khai báo sau System_Boundary — mọi Person khai báo trước")
                break
        for i, el in enumerate(els):
            if el.func in s1.EXTERNAL_SYSTEM and i < first_sys:
                rep.add(level, 2, f"{ARCH_FILE}:{el.line}", f"{el.func}({el.alias}) khai báo trước System_Boundary — khung hệ thống ngoài khai báo sau")
                break
    pairs: dict[tuple[str, str], C4El] = {}
    labels: dict[str, C4El] = {}
    for el in els:
        if el.func not in s1.REL or len(el.args) < 3 or any("{{" in a for a in el.args):
            continue
        args = el.args[1:] if el.func == "RelIndex" else el.args
        src, dst, label = args[0], args[1], s1.strip_tags(s1.unquote(args[2]))
        if (dst, src) in pairs:
            rep.add(level, 2, f"{ARCH_FILE}:{el.line}", f"hai Rel ngược chiều giữa {dst} và {src} vẽ chồng lên một đường — "
                    "gộp thành một Rel, nhãn nêu cả hai việc, chiều gọi lại ghi ở ma trận")
        pairs[(src, dst)] = el
        if label in labels:
            rep.add(soft, 2, f"{ARCH_FILE}:{el.line}", f"nhãn \"{label}\" trùng với Rel ở dòng {labels[label].line} — "
                    "đổi chữ để thông báo của script render chỉ đúng một mũi tên")
        labels.setdefault(label, el)


def check_residency(ctx: Ctx, text: str) -> None:
    rep = ctx.rep
    level = ctx.level("3.2")
    t = s2.find(s2.tables(text), "Mã vùng", "Container")
    if t is None:
        rep.add(level, 3, ARCH_FILE, "chưa có bảng Cư trú theo vùng (cột 'Mã vùng', 'Container thực thi', 'Lưu trữ gốc', …)")
        return
    cc, kc, sc = s2.col(t, "Mã vùng"), s2.col(t, "Container"), s2.col(t, "Lưu trữ")
    names = ctx.container_names()
    dbs = ctx.container_names(DB_CONTAINER)
    rows: dict[str, int] = {}
    stores: dict[tuple[str, str], str] = {}
    for line, cells in t.rows:
        at = f"{ARCH_FILE}:{line}"
        code = s1.strip_tags(s2.cell(cells, cc))
        if "{{" in code:
            continue  # dòng mẫu chưa điền: đã báo ở mục Khác
        if code not in ctx.codes:
            rep.fail(3, at, f"'{code}' không phải mã vùng nào của Bước 2")
            continue
        rows[code] = line
        host = s2.cell(cells, kc)
        found: set[str] = set()
        for piece in host_names(host):
            if piece in names:
                found.add(piece)
            else:
                rep.fail(3, at, f"{code}: '{piece}' trong cột Container không phải tên container nào trên C4Container")
        if not found and not host_names(host):
            rep.fail(3, at, f"{code}: cột Container phải ghi đúng tên container trên C4Container")
        ctx.residency[code] = found
        store = s2.cell(cells, sc) if sc is not None else ""
        db_hits = [n for n in dbs if n in store]
        if dbs and not db_hits:
            rep.fail(3, at, f"{code}: cột Lưu trữ phải ghi đúng tên ContainerDb trên C4Container")
        aux_cell = s2.cell(cells, s2.col(t, "Kho phụ trợ")) if s2.col(t, "Kho phụ trợ") is not None else ""
        if aux_cell and not re.match(r"(?i)\s*không\b", aux_cell):
            for tech in dict.fromkeys(m.group(0) for m in AUX_TECH_RE.finditer(aux_cell)):
                rejected = adr_rejects(ctx, tech)
                if rejected and not adr_decides(ctx, tech):
                    rep.fail(6, at, f"{code}: cột Kho phụ trợ dùng {tech} nhưng {', '.join(rejected)} đã loại {tech}")
        for key in STORE_KEY_RE.findall(store):
            slot = (db_hits[0] if db_hits else "", key.lower())
            if slot in stores and not level1_chosen(ctx):
                rep.fail(3, at, f"{code} và {stores[slot]} cùng ghi vào schema `{key}` — phá Single-Writer: "
                         "mỗi vùng một schema riêng (hay ghi ADR 3.2 chọn mức cô lập 1, chung schema)")
            stores.setdefault(slot, code)
    for code in ctx.codes:
        if code not in rows:
            rep.add(level, 3, ARCH_FILE, f"bảng Cư trú thiếu dòng của vùng {code}")


# ---------------------------------------------------------------- criterion 4
def check_boundary_rule(ctx: Ctx, text: str) -> None:
    level = ctx.level("3.2")
    folder = ctx.directory / s2.DOMAINS_DIR
    domain_texts = [p.read_text(encoding="utf-8") for p in sorted(folder.glob("*.md"))] if folder.is_dir() else []
    if domain_texts and not any("_REF" in t for t in domain_texts):
        return  # không vùng nào tham chiếu vùng khác (thường là dự án một vùng): luật biên _REF không áp dụng
    m = BOUNDARY_RULE_RE.search(text)
    if not m or "_REF" not in m.group("rest"):
        ctx.rep.add(level, 4, ARCH_FILE, "thiếu dòng 'Luật biên dữ liệu: khối _REF …' ngay dưới bảng Cư trú")
    elif not re.search(r"(?i)khóa ngoại|foreign key", m.group("rest")) or "JOIN" not in m.group("rest"):
        ctx.rep.add(level, 4, ARCH_FILE, "dòng 'Luật biên dữ liệu' phải cấm cả khóa ngoại và JOIN xuyên vùng")
    if "_REF" not in ctx.adr_text:
        ctx.rep.add("WARN" if level else None, 4, ADR_FILE, "chưa có ADR nào nêu luật biên dữ liệu cho _REF (cột Ràng buộc xuống Bước 4)")


# ---------------------------------------------------------------- criterion 5
def check_matrix(ctx: Ctx, text: str, oq_text: str) -> set[str]:
    rep = ctx.rep
    level = ctx.level("3.3")
    t = s2.find(s2.tables(text), "Kênh", "Cấp ranh giới")
    seeds: set[str] = set()
    if t is None:
        nothing = not ctx.edges_1b and not (set(ctx.step1_exts) | ctx.ext_labels)
        if not (nothing and s2.na_in(s2.section_like(text, "Ma trận"))):
            rep.add(level, 5, ARCH_FILE, "chưa có ma trận Giao tiếp (cột 'Kênh / Bài toán', 'Cấp ranh giới & cơ chế', …)"
                    + ("" if not nothing else " — không có kênh nào thì ghi 'Không áp dụng: <lý do>' dưới tiêu đề ma trận"))
        return seeds
    kc, lc, sc = s2.col(t, "Kênh"), s2.col(t, "Cấp ranh giới"), s2.col(t, "Mầm")
    channels: set[tuple[str, str]] = set()
    kenh_text = ""
    exts = set(ctx.step1_exts) | ctx.ext_labels
    ext_rows: set[str] = set()
    strict = "FAIL" if ctx.gate or ctx.sub.get("3.3") == "Đã chốt" else "WARN"
    for line, cells in t.rows:
        at = f"{ARCH_FILE}:{line}"
        raw_kenh = cells[kc] if kc is not None and kc < len(cells) else ""
        kenh_text += " " + raw_kenh
        lvl = s2.cell(cells, lc)
        if "{{" in raw_kenh + lvl:
            continue  # dòng mẫu chưa điền: báo theo luật chỗ trống
        if not lvl.startswith(LEVELS):
            rep.add(strict, 5, at, f"cột Cấp ranh giới phải bắt đầu bằng {', '.join(LEVELS)} (đang là '{lvl[:30]}')")
        row_text = " ".join(cells)
        if lvl.startswith("In-Process") and SHARED_TX_RE.search(row_text) and not re.search(r"ADR-\d+", row_text):
            rep.add("WARN" if level else None, 5, at, "kênh In-Process ghi chung một giao dịch: nêu mã ADR chốt nó "
                    "(bất biến nào cần, hai schema nào) — Bước 4 vẽ giao dịch theo ADR này")
        for m in CHANNEL_RE.finditer(raw_kenh):
            a, b = m.group(1).strip(), m.group(2).strip()
            channels.add((a, b))
            ctx.matrix_channels.append((a, b, lvl))
            outside = [x for x in exts if x and (x in a or x in b)]
            ext_rows.update(outside)
            if outside and not lvl.startswith("External"):
                rep.fail(5, at, f"kênh {a} → {b} đi tới hệ thống ngoài nên cấp ranh giới phải là External (đang là '{lvl[:30]}')")
            if lvl.startswith("In-Process") and a in ctx.residency and b in ctx.residency:
                if ctx.residency[a] and ctx.residency[b] and not (ctx.residency[a] & ctx.residency[b]):
                    rep.fail(5, at, f"kênh {a} → {b} ghi In-Process nhưng hai vùng ở hai container khác nhau trong bảng Cư trú")
                elif "Inter-Container" not in lvl and not any(h in lvl for h in ctx.residency[a] & ctx.residency[b]):
                    for host in sorted(ctx.residency[a] - ctx.residency[b]):
                        rep.add(strict, 5, at, f"kênh {a} → {b} ghi In-Process nhưng \"{host}\" chạy {a} mà không có module {b} — "
                                "ghi rõ lời gọi xảy ra trong container nào (`In-Process — trong <tên container>`); "
                                f"nếu \"{host}\" cũng gọi {b} thì phần đó là Inter-Container, hay thêm module (đọc) {b} vào nó")
        if sc is not None:
            seed_cell = s2.cell(cells, sc)
            found = SEED_RE.findall(seed_cell)
            seeds |= set(found)
            if seed_cell and not found and not re.match(r"(?i)\s*không\b", seed_cell):
                rep.add("WARN" if level else None, 5, at, f"cột Mầm Nhóm 3 nên là tên UPPER_SNAKE_CASE kèm schema, hoặc 'Không' "
                        f"(đang là '{seed_cell[:30]}') — Bước 4 đọc cột này để vật lý hóa")
    ctx.matrix_kenh = kenh_text
    for a, b in ctx.edges_1b:
        if (a, b) not in channels:
            rep.add(level, 5, ARCH_FILE, f"kênh 1B `{a} → {b}` chưa có dòng trong ma trận Giao tiếp")
    for label in ctx.step1_exts:
        if label not in ext_rows:
            rep.add(level, 5, ARCH_FILE, f"hệ thống ngoài \"{label}\" chưa có dòng trong ma trận Giao tiếp "
                    f"(cột Kênh dạng `MÃ_VÙNG → {label}`)")
    ot = s2.find(s2.tables(oq_text), "Mã")
    if ot is not None:
        ctx.oq_ids = {s1.clean_cell(cells[0]) for _, cells in ot.rows if cells}
        stc, chc, oc = s2.col(ot, "Trạng thái"), s2.col(ot, "Chặng"), s2.col(ot, "Phát sinh")
        for line, cells in ot.rows:
            qid, stage = s1.clean_cell(cells[0]), s2.cell(cells, chc)
            status = s2.cell(cells, stc)
            if not re.search(r"Bước\s*3\b", stage):
                continue
            later = ctx.approved and re.search(r"Bước\s*4\b", s2.cell(cells, oc))
            if status == "Mở" and qid not in kenh_text and later:
                # Câu kiến trúc phát sinh sau khi Bước 3 đã duyệt: Bước 4 không sửa tài liệu Bước 3,
                # người dùng quyết ở cuối Bước 4 (mở lại Bước 3 hay Hoãn).
                rep.info(5, f"{OQ_FILE}:{line}", f"{qid}: câu kiến trúc phát sinh ở Bước 4, chờ người dùng quyết "
                         "mở lại Bước 3 hay Hoãn")
            elif status == "Mở" and qid not in kenh_text:
                rep.add(level, 5, f"{OQ_FILE}:{line}", f"{qid} (chặng Bước 3) chưa có dòng trong ma trận Giao tiếp")
            elif status.startswith("Đã giải quyết") and not closed_ref_ok(ctx, qid, status):
                rep.add(strict, 5, f"{OQ_FILE}:{line}", f"{qid} đã đóng nhưng không trỏ tới chỗ giải quyết có thật — "
                        "ghi 'Đã giải quyết — adr.md: ADR-xx' (ADR có trong bảng) hay "
                        "'— 03-architecture.md: <kênh>' (dòng có trong ma trận; cả dạng 'sửa chữ 03-architecture.md: "
                        "`<kênh>`' của Bước 4)")
    return {s for s in seeds if s not in ctx.codes}


REMAINDER_RE = re.compile(r"phần còn lại:\s*`?(OQ-\d+)")


def closed_ref_ok(ctx: Ctx, qid: str, status: str) -> bool:
    if any(code in ctx.adr_rows for code in ADR_REF_RE.findall(status)):
        return True
    # Câu hai chặng (step-2-domains.md mục 11): phần của bước trước đã giải, phần còn lại sang câu mới.
    m = REMAINDER_RE.search(status)
    if m and m.group(1) in ctx.oq_ids and m.group(1) != qid:
        return True
    m = re.search(r"03-architecture\.md\s*:?\s*(.*)$", status)
    if not m:
        return False
    target = m.group(1).strip(" `.")
    if target:
        return target in ctx.matrix_kenh
    return qid in ctx.matrix_kenh


# ---------------------------------------------------------------- criterion 6
def check_aux(ctx: Ctx) -> None:
    level = ctx.level("3.4") or ("WARN" if ctx.containers else None)
    for el in ctx.containers.values():
        hay = f"{el.label} {el.arg(2)}"
        techs: dict[str, str] = {}
        for m in AUX_TECH_RE.finditer(hay):
            techs.setdefault(m.group(0).lower(), m.group(0))
        for tech in techs.values():
            decided, rejected = adr_decides(ctx, tech), adr_rejects(ctx, tech)
            if decided:
                continue
            if rejected:
                ctx.rep.fail(6, f"{ARCH_FILE}:{el.line}", f"\"{el.label}\" dùng {tech} nhưng {', '.join(rejected)} đã loại "
                             f"{tech} — muốn dùng lại thì ghi ADR mới thay quyết định cũ")
            else:
                ctx.rep.add(level, 6, f"{ARCH_FILE}:{el.line}", f"\"{el.label}\" dùng {tech} nhưng chưa có ADR nào "
                            "chốt nó (cột Quyết định đã chốt) kèm lý do")


# ---------------------------------------------------------------- criterion 8
def check_step2_still_ok(ctx: Ctx, seeds: set[str], oq_text: str) -> None:
    rep = ctx.rep
    rep2, code = s2.run(ctx.directory)
    if code == 2:
        rep.fail(8, DOMAINS_FILE, "thiếu tài liệu Bước 2")
    elif rep2.count("FAIL"):
        rep.fail(8, DOMAINS_FILE, f"tài liệu Bước 2 không còn đạt script kiểm Bước 2 ({rep2.count('FAIL')} FAIL) — chạy check_step2.py để xem")
    elif rep2.count("WARN"):
        rep.info(8, DOMAINS_FILE, f"tài liệu Bước 2 còn {rep2.count('WARN')} WARN — chạy check_step2.py để xem")
    entities: dict[str, str] = {}
    folder = ctx.directory / s2.DOMAINS_DIR
    for path in sorted(folder.glob("*.md")) if folder.is_dir() else []:
        for block in s1.mermaid_blocks(path.read_text(encoding="utf-8")):
            if block.kind != "erDiagram":
                continue
            for _, line in block.lines:
                for m in (s1.ER_REL_RE.match(line.strip()), s1.ER_BLOCK_START_RE.match(line.strip())):
                    if m:
                        for g in ("a", "b", "name"):
                            if g in m.groupdict() and m.group(g):
                                entities.setdefault(m.group(g), path.name)
    for seed in sorted(seeds):
        if seed in entities:
            rep.fail(8, f"{s2.DOMAINS_DIR}/{entities[seed]}", f"mầm Nhóm 3 {seed} đã bị vẽ vào erDiagram — Bước 3 giữ Chặng 2, để Bước 4 vật lý hóa")
    ot = s2.find(s2.tables(oq_text), "Mã")
    if ot is None:
        return
    stc, chc = s2.col(ot, "Trạng thái"), s2.col(ot, "Chặng")
    step4 = False
    step4_text = ""
    for line, cells in ot.rows:
        qid, stage, status = s1.clean_cell(cells[0]), s2.cell(cells, chc), s2.cell(cells, stc)
        if re.search(r"Bước\s*4\b", stage):
            # Bước 4 đã chạy thì câu bàn giao có thể đã đóng: tính cả câu đã giải quyết hay hoãn.
            step4 = True
            step4_text += " " + " ".join(cells)
        all_chosen = all(ctx.sub.get(s) == "Đã chốt" for s in ("3.1", "3.2", "3.3"))
        if (ctx.gate or all_chosen) and status == "Mở" and re.search(r"Bước\s*3\b", stage):
            rep.add("FAIL" if ctx.gate else "WARN", 8, f"{OQ_FILE}:{line}",
                    f"{qid}: dự kiến giải quyết ở Bước 3 nhưng còn 'Mở' — ADR nào đã trả lời thì ghi 'Đã giải quyết — "
                    "adr.md: ADR-xx'; chưa thì giải quyết hay dời bước kèm lý do")
        earlier = sorted(set(re.findall(r"Bước\s*([12])\b", stage)))
        if ctx.gate and status == "Mở" and earlier:
            steps = " và ".join(f"Bước {n}" for n in earlier)
            rep.info(8, f"{OQ_FILE}:{line}", f"{qid}: câu chặng {steps} (bước đã duyệt) còn 'Mở' — câu mới thì hỏi người dùng "
                     "có mở lại không; câu đã để treo ở cổng trước thì nhắc một dòng")
    if ctx.gate and not step4:
        rep.fail(8, OQ_FILE, "chưa có câu hỏi treo chặng 'Bước 4 — Thiết kế chi tiết (Chặng 3 Entity)' nào "
                 "để bàn giao việc vật lý hóa mầm Nhóm 3, khóa đồng thời, hợp đồng hàm")
    elif ctx.gate:
        for seed in sorted(seeds):
            if not re.search(rf"\b{re.escape(seed)}\b", step4_text):
                rep.fail(8, OQ_FILE, f"mầm Nhóm 3 {seed} chưa có trong câu hỏi treo chặng Bước 4 nào — "
                         "thêm vào dòng bàn giao để Bước 4 vật lý hóa")


# ---------------------------------------------------------------- criterion 9
def section_sub(heading: str) -> str:
    low = heading.lower()
    return next((sub for key, sub in SECTION_SUB if key in low), "3.4")


NO_FORK_RE = re.compile(r"(?i)không áp dụng\s*:|không có ngã rẽ")
LEVEL1_RE = re.compile(r"(?i)mức\s*(?:cô lập\s*)?1\b|chung (?:một )?schema")
def level1_chosen(ctx: "Ctx") -> bool:
    """ADR 3.2 chọn mức cô lập 1 (chung schema) ở ô Quyết định — không tính chữ ở ô Phương án đã loại."""
    return any(row.get("Bước") == "3.2" and LEVEL1_RE.search(row.get("Quyết định", ""))
               for row in ctx.adr_rows.values())


STEP4_ADR_ROW_RE = re.compile(r"^\|\s*`?ADR-\d+`?\s*\|\s*4\.")
# "Một giao dịch CSDL", "chung một giao dịch", "giao dịch chung"; không bắt "ghi cùng giao dịch" (Outbox).
SHARED_TX_RE = re.compile(r"(?i)(?:\bmột|chung một|cùng một)\s+giao\s+dịch|giao\s+dịch\s+chung")


def check_common(ctx: Ctx, texts: dict[str, str], state_text: str) -> None:
    rep = ctx.rep
    t = s2.find(s2.tables(state_text), "Bước", "Trạng thái")
    steps: dict[str, tuple[str, int]] = {}
    if t is not None:
        sc, vc = s2.col(t, "Bước"), s2.col(t, "Trạng thái")
        for line, cells in t.rows:
            steps[s2.cell(cells, sc)] = (s2.cell(cells, vc), line)
    s3_status, line3 = steps.get("3", ("", 0))
    approved = s3_status.startswith("Đã duyệt")
    pending: dict[tuple[str, str], list[int]] = {}
    for name, text in texts.items():
        heading = ""
        for no, line in enumerate(text.splitlines(), 1):
            if line.startswith("#"):
                heading = line
            if name == ADR_FILE and STEP4_ADR_ROW_RE.match(line):
                continue  # dòng ADR 4.x thuộc Bước 4, script Bước 4 xét nhãn của nó
            for m in s1.PLACEHOLDER_RE.finditer(line):
                sub = section_sub(heading) if name == ARCH_FILE else "3.1"
                if "ContainerDb(" in line:
                    sub = "3.2"  # kho dữ liệu điền ở 3.2
                level = ctx.level(sub)
                if level == "WARN" and ctx.sub.get(sub) == "Chờ người dùng chọn":
                    continue  # chưa chọn thì chưa vẽ (mục 4 Phần 3): chỗ trống là đúng
                if level == "WARN":
                    pending.setdefault((name, sub), []).append(no)
                else:
                    rep.add(level, 9, f"{name}:{no}", f"chỗ trống của file mẫu chưa điền ({sub}): {m.group(0)}")
            if s1.ASSUMPTION_RE.search(line):
                rep.warn(9, f"{name}:{no}", "còn [Giả định] — hỏi người dùng hoặc được họ chấp nhận để lại")
            if s1.KEPT_ASSUMPTION_RE.search(line):
                rep.info(9, f"{name}:{no}", s1.KEPT_MSG)
            if s1.PROPOSAL_RE.search(line):
                if approved:
                    rep.warn(9, f"{name}:{no}", "Bước 3 đã duyệt nhưng còn nhãn (Claude đề xuất) — bỏ nhãn, ghi điểm "
                             "đó vào Ghi chú của dòng Duyệt (foundations.md mục 4.6)")
                else:
                    rep.info(9, f"{name}:{no}", "điểm chốt theo đề xuất của Claude — liệt kê ở cổng duyệt")
    for (name, sub), lines in pending.items():
        rep.warn(9, f"{name}:{lines[0]}", f"bước con {sub} đang làm: còn {len(lines)} chỗ trống của file mẫu "
                 f"(dòng {', '.join(map(str, sorted(set(lines))[:8]))}{'…' if len(set(lines)) > 8 else ''}) — điền hay xóa trước khi chốt {sub}")
    for m in NFR_HEADING_RE.finditer(texts.get(ARCH_FILE, "")):
        rep.warn(9, ARCH_FILE, f"mục '{m.group(0).strip()[:50]}' thuộc hạng mục Bước 3 đã bỏ (NFR, quy ước code, triển khai)")
    s2_status, line2 = steps.get("2", ("", 0))
    if not s2_status.startswith("Đã duyệt") and s3_status == "Cần rà lại":
        rep.info(9, f"{STATE_FILE}:{line2}", f"Bước 2 đang '{s2_status}' — rà lại Bước 3 sau khi Bước 2 duyệt lại")
    elif not s2_status.startswith("Đã duyệt"):
        rep.fail(9, f"{STATE_FILE}:{line2}", f"Bước 2 đang '{s2_status or '(không rõ)'}' — chỉ làm Bước 3 khi Bước 2 đã duyệt")
    if ctx.gate and not (s3_status in ("Chờ duyệt", "Cần rà lại") or approved):
        rep.warn(9, f"{STATE_FILE}:{line3}", f"đang xin duyệt nhưng Bước 3 là '{s3_status}' — đặt 'Chờ duyệt' trước khi trình")
    if (ctx.gate or s3_status == "Chờ duyệt") and ctx.sub.get("3.4", "Chưa làm") != "Đã chốt":
        rep.add("FAIL" if ctx.gate else "WARN", 9, STATE_FILE,
                f"xin duyệt khi 3.4 đang '{ctx.sub.get('3.4', 'Chưa làm')}' — làm xong 3.4 (hợp nhất sơ đồ, render "
                "sạch, rà ADR) rồi đặt 3.4 'Đã chốt' trước khi ghi 'Chờ duyệt'")


# ---------------------------------------------------------------- main
def run(directory: Path, gate: bool = False) -> tuple[Report, int]:
    rep = Report()
    required = [ARCH_FILE, ADR_FILE, STATE_FILE, OQ_FILE, CONTEXT_FILE, DOMAINS_FILE, s1.GLOSSARY_FILE]
    rep.missing = [n for n in required if not (directory / n).exists()]
    if rep.missing:
        return rep, 2
    texts = {n: s2.blank_comments((directory / n).read_text(encoding="utf-8")) for n in required}
    ctx = Ctx(directory, gate, rep)
    load_progress(ctx, texts[STATE_FILE])
    load_step2(ctx, texts[DOMAINS_FILE])
    load_step1(ctx, texts[CONTEXT_FILE])
    load_adr(ctx, texts[ADR_FILE])
    check_stop_31(ctx)
    check_c4(ctx, texts[ARCH_FILE])
    check_residency(ctx, texts[ARCH_FILE])
    check_boundary_rule(ctx, texts[ARCH_FILE])
    seeds = check_matrix(ctx, texts[ARCH_FILE], texts[OQ_FILE])
    check_aux(ctx)
    check_step2_still_ok(ctx, seeds, texts[OQ_FILE])
    check_common(ctx, {ARCH_FILE: texts[ARCH_FILE], ADR_FILE: texts[ADR_FILE]}, texts[STATE_FILE])
    s1.add_scale_findings(rep, 9, directory, gate)
    return rep, 1 if rep.count("FAIL") else 0


def print_report(directory: Path, rep: Report, mode: str) -> None:
    print(f"Kiểm tra Bước 3 — {directory}{mode}\n")
    for crit, title in CRITERIA.items():
        label = f"{crit}." if crit <= 8 else "–"
        print(f"[{rep.status(crit)}] {label} {title}")
        for issue in rep.issues[crit]:
            print(f"       {issue.level} {issue.where}  {issue.msg}")
        if crit in MANUAL:
            print(f"       Claude tự xét (script không kiểm, PASS ở trên không tính phần này): {MANUAL[crit]}")
    info = sum(1 for i in rep.issues[9] if i.level == "INFO" and "đề xuất của Claude" in i.msg)
    extra = f", {info} điểm chốt theo đề xuất của Claude" if info else ""
    print(f"\nKết quả: {rep.count('FAIL')} FAIL, {rep.count('WARN')} WARN{extra}")


def main(argv: list[str]) -> int:
    for stream in (sys.stdout, sys.stderr):
        try:
            stream.reconfigure(encoding="utf-8", errors="replace")
        except AttributeError:
            pass
    flags = [a for a in argv[1:] if a.startswith("-")]
    if "-h" in flags or "--help" in flags:
        print(__doc__)
        return 0
    unknown = [a for a in flags if a != "--gate"]
    if unknown:
        print(f"Tùy chọn lạ: {' '.join(unknown)}\n{__doc__}")
        return 2
    args = [a for a in argv[1:] if not a.startswith("-")]
    gate = "--gate" in flags
    directory = Path(args[0]) if args else Path("docs/design")
    rep, code = run(directory, gate)
    if code == 2:
        print(f"Thiếu file trong {directory}: {', '.join(rep.missing)}")
    else:
        print_report(directory, rep, " (--gate)" if gate else "")
    return code


if __name__ == "__main__":
    sys.exit(main(sys.argv))
