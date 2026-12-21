#!/usr/bin/env python3
"""Kiểm phần đo được của checklist 10 tiêu chí Bước 4 — Thiết kế chi tiết (skill software-design).

Dùng:   python check_step4.py [thư mục tài liệu] [--gate]   (mặc định: docs/design)
        --gate: lúc xin duyệt cuối Bước 4.  -h, --help: in trợ giúp này.
Đọc:    04-data.md, 04-contracts.md, 04-flows.md, 04-errors.md, adr.md, README.md, open-questions.md,
        03-architecture.md, 01-context.md, domains/*.md
In:     PASS / FAIL / WARN cho từng tiêu chí, kèm file:dòng; INFO không ảnh hưởng kết quả.
Mã thoát: 0 = không có FAIL, 1 = còn FAIL, 2 = thiếu file bắt buộc.

Độ chặt theo mục "Tiến độ Bước 4" trong README.md: phần của một bước con chưa làm thì không báo,
đang làm thì WARN, đã chốt (hoặc --gate) thì FAIL. Chỗ trống {{…}} của file mẫu theo cùng luật, tính
theo file và mục chứa nó (04-data.md: 4.1, riêng mục Chỉ mục: 4.3; 04-contracts.md: 4.2;
04-flows.md: 4.3; 04-errors.md: 4.4). Vài điểm là lời khuyên nên luôn chỉ WARN (tên bảng snake_case,
số cột sequenceDiagram, chỉ mục trên bảng chỉ ghi thêm). Script chạy lại script kiểm Bước 3 (và qua đó
Bước 2). Cú pháp Mermaid do render_check.py kiểm, script này chỉ kiểm cấu trúc.
"""
from __future__ import annotations

import json
import re
import sys
from dataclasses import dataclass, field
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import check_step1 as s1  # noqa: E402
import check_step2 as s2  # noqa: E402
import check_step3 as s3  # noqa: E402

DATA_FILE = "04-data.md"
CONTRACTS_FILE = "04-contracts.md"
FLOWS_FILE = "04-flows.md"
ERRORS_FILE = "04-errors.md"
ARCH_FILE = s3.ARCH_FILE
ADR_FILE = s3.ADR_FILE
STATE_FILE = s1.STATE_FILE
OQ_FILE = s1.OQ_FILE
CONTEXT_FILE = s1.CONTEXT_FILE

SUBSTEPS = ("4.1", "4.2", "4.3", "4.4")
SUB_STATUS_RE = re.compile(r"^(Chưa làm|Đang làm|Chờ người dùng chọn|Đã chốt)$")
SNAKE_RE = re.compile(r"^[a-z][a-z0-9]*(?:_[a-z0-9]+)*$")
TABLE_ATTR_RE = re.compile(
    r'^\s*(?P<type>[^\s"]+)\s+(?P<name>[A-Za-z_]\w*)'
    r'(?P<keys>(?:\s+(?:PK|FK|UK)(?:\s*,\s*(?:PK|FK|UK))*)?)\s*(?:"(?P<comment>[^"]*)")?\s*$')
GROUP_RE = re.compile(r"^\s*Nhóm\s*([123])\s*:\s*([A-Z][A-Z0-9_]*)?")
REF_RE = re.compile(r"Ref:\s*([a-z0-9_]+)\.([a-z0-9_]+)")
FLOAT_TYPES = {"float", "double", "real", "float4", "float8", "double_precision"}
MONEY_TOKENS = {"amount", "amounts", "balance", "balances", "price", "prices", "fee", "fees", "fare", "fares",
                "cost", "costs", "money", "deposit", "deposits", "refund", "refunds", "payout", "subtotal"}
TS_NUMBER_FIELD_RE = re.compile(r"(?:^\s*|[{;,(]\s*)(?P<f>[A-Za-z_]\w*)\??\s*:\s*(?P<t>number|float|double)\b")
TS_METHOD_RE = re.compile(r"^\s*(?P<m>[a-z]\w*)\s*\([^)]*\)\s*:\s*(?:Promise\s*<\s*)?(?P<t>[A-Za-z_]\w*)", re.MULTILINE)
NO_PARTNER_WRITE_RE = re.compile(r"//\s*Không ghi ở đối tác\s*:", re.IGNORECASE)
PATH_PARAM_RE = re.compile(r"\{[a-z][a-z0-9_]*\}")  # tham số đường dẫn, vd. {loan_id}
TX_LABEL_RE = re.compile(r"\bTX\s*\d*\s*\((?P<inner>[^)]*)\)")
ADR_CODE_RE = re.compile(r"\bADR-\d{2,}\b")
ERROR_CODE_RE = re.compile(r"\b(?:VAL|DOM|TECH|EXT)_[A-Z0-9]+(?:_[A-Z0-9]+)*\b")
INV_CODE_RE = re.compile(r"\bINV-[A-Z][A-Z0-9_]*-\d{2,}\b")
FLOW_HEADING_RE = re.compile(r"^Luồng\s+(\d+)\b")
FLOW_REF_RE = re.compile(r"Luồng\s+(\d+)")
CONTRACT_MARK_RE = re.compile(r"\[(C-\d{2,})\]")
CONTRACT_ID_RE = re.compile(r"^C-\d{2,}$")
BOUNDS = ("1A", "1B", "2", "3")
KINDS = ("Lệnh ghi", "Đọc", "Cổng đối tác", "Cổng module", "Sự kiện")
ROLE_SUFFIXES = ("Handler", "Controller", "UseCase", "AppService", "Facade", "Repo", "Port", "Poller",
                 "Sweeper", "RuleEngine")
LEAKY_TYPES_RE = re.compile(r"\b\w*(?:Entity|Repository|EntityManager|DbContext)\b|\bSession\b")
ENVELOPE_KEYS = ("event_id", "event_type", "schema_version", "occurred_at", "producer_module",
                 "partition_key", "deduplication_key", "payload")
ERROR_ENVELOPE_KEYS = ("error_code", "message", "retryable", "retry_after_ms", "trace_id", "field_errors")
RETRYABLE = ("NO", "YES_SAME_KEY", "YES_BACKOFF")
STANDARD_TECH = (("TECH_IDEMPOTENCY_IN_PROGRESS", "409", "YES_SAME_KEY"), ("TECH_IDEMPOTENCY_MISMATCH", "422", "NO"),
                 ("TECH_UNAUTHENTICATED", "401", "NO"), ("TECH_FORBIDDEN", "403", "NO"))
SEQ_PARTICIPANT_RE = re.compile(r"^\s*(?:participant|actor)\s+(?P<id>\S+)(?:\s+as\s+(?P<label>.+?))?\s*$")
SEQ_MSG_RE = re.compile(r"^\s*(?P<a>[^\s:>+-]+)\s*-{1,2}(?:>>|>|x|\))\s*[+-]?\s*(?P<b>[^\s:]+)\s*:\s*(?P<text>.*)$")
SEQ_OPEN_RE = re.compile(r"^\s*(rect|alt|opt|loop|par|critical|break|box)\b")
SEQ_NOTE_RE = re.compile(r"^\s*Note\s+(?:over|left of|right of)\s+[^:]+:\s*(?P<text>.*)$")
NOTE_LINE_RE = re.compile(r"^\s*Ghi chú cho bước con sau:", re.MULTILINE)
DATA_SECTION_SUB = (("chỉ mục", "4.3"),)
NO_ERROR_CODE_RE = re.compile(r"(?i)không mã lỗi")


def is_money(name: str) -> bool:
    """Tên trường là tiền? Tách theo _ và camelCase rồi so từng mảnh."""
    parts = re.split(r"_|(?<=[a-z0-9])(?=[A-Z])", name)
    return any(p.lower() in MONEY_TOKENS for p in parts if p)

CRITERIA = {
    1: "Mỗi schema một erDiagram Chặng 3; không _REF, không khóa ngoại xuyên schema",
    2: "Mọi mầm Nhóm 3 thành bảng 'Nhóm 3:' có hạn dọn",
    3: "Mọi INV-* được bảo vệ bằng DDL hay khóa + giao dịch",
    4: "Hợp đồng 3 biên: Zero-Float, Value DTO, UNKNOWN_TIMEOUT, vỏ sự kiện",
    5: "sequenceDiagram: 5 hậu tố, rect cho giao dịch ngắn, tách gọi mạng",
    6: "Bảng dùng khóa lạc quan có cột version",
    7: "Chỉ mục dẫn chiếu truy vấn thật, đúng hệ quản trị",
    8: "Tài liệu mã lỗi riêng, đủ vỏ lỗi, bảng 6A, 6B",
    9: "Mã lỗi khớp 3 chiều: bất biến, Error Hooks, nhánh alt/else",
    10: "Câu hỏi treo đóng sổ, bàn giao lập trình",
    11: "Khác: giả định, chỗ trống mẫu, trạng thái, sơ đồ cấm",
}
MANUAL = {
    1: "Kiểu và độ dài cột hợp với dữ liệu thật.",
    2: "Hạn dọn hợp nhu cầu tra soát và dung lượng.",
    3: "Cơ chế bảo vệ thật sự chặn được vi phạm.",
    4: "Hợp đồng đủ trường cho luồng thật; mã HTTP hợp ngữ nghĩa.",
    5: "Chọn đúng luồng trọng yếu; không bỏ sót luồng ghi nhạy cảm.",
    7: "Mỗi chỉ mục thật sự cần, không thừa.",
    8: "Thông điệp lỗi không lộ chi tiết nội bộ.",
    9: "Điều kiện chắn [Guard] trên vòng đời của Bước 2 cũng có mã DOM_*.",
}


@dataclass
class Report:
    issues: dict[int, list[s1.Issue]] = field(default_factory=lambda: {k: [] for k in CRITERIA})
    missing: list[str] = field(default_factory=list)
    # File Bước 4 chia theo thư mục (hạng Mở rộng): tên file gộp → [(dòng đầu trong văn bản gộp, file con, số dòng)]
    parts: dict[str, list[tuple[int, str, int]]] = field(default_factory=dict)

    def add(self, level: str | None, crit: int, where: str, msg: str) -> None:
        if level:
            self.issues[crit].append(s1.Issue(level, self.locate(where), msg))

    def locate(self, where: str) -> str:
        """Đổi 'tên-file-gộp:dòng' về 'thư-mục/file-con:dòng' khi file đó được chia theo thư mục."""
        name, _, line = where.partition(":")
        segments = self.parts.get(name)
        if not segments:
            return where
        if not line.isdigit():
            return name[:-3] + "/" + (":" + line if line else "")
        no = int(line)
        for start, rel, count in segments:
            if start <= no < start + count:
                return f"{rel}:{no - start + 1}"
        return f"{segments[-1][1]}:{no}"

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
class Column:
    type: str
    name: str
    keys: str
    comment: str
    line: int


@dataclass
class PTable:
    name: str
    line: int
    cols: list[Column] = field(default_factory=list)

    def pk(self) -> list[Column]:
        return [c for c in self.cols if "PK" in c.keys]

    def group(self) -> tuple[str | None, str | None]:
        for c in self.pk():
            m = GROUP_RE.match(c.comment)
            if m:
                return m.group(1), m.group(2)
        return None, None

    @property
    def append_only(self) -> bool:
        return any("chỉ ghi thêm" in c.comment.lower() for c in self.pk())

    def has(self, name: str) -> bool:
        return any(c.name == name for c in self.cols)


@dataclass
class Flow:
    number: int
    heading: str
    line: int
    participants: dict[str, str] = field(default_factory=dict)  # id → nhãn
    text: str = ""


@dataclass
class Ctx:
    directory: Path
    gate: bool
    rep: Report
    sub: dict[str, str] = field(default_factory=dict)
    steps: dict[str, tuple[str, int]] = field(default_factory=dict)
    domain_schema: dict[str, str] = field(default_factory=dict)  # mã vùng → schema
    entities: dict[str, dict] = field(default_factory=dict)  # mã vùng → {tên thực thể: Entity}
    owner: dict[str, str] = field(default_factory=dict)  # thực thể → mã vùng
    refs: dict[str, list[str]] = field(default_factory=dict)  # mã vùng → thực thể được tham chiếu
    invariants: dict[str, str] = field(default_factory=dict)  # INV → file
    seeds: list[tuple[str, str]] = field(default_factory=list)  # (MẦM, schema)
    in_process: list[tuple[str, str]] = field(default_factory=list)
    shared_tx: list[tuple[str, str]] = field(default_factory=list)  # kênh In-Process ghi chung giao dịch
    contract_ids: set[str] = field(default_factory=set)
    externals: list[str] = field(default_factory=list)
    adr_codes: dict[str, str] = field(default_factory=dict)  # mã → ô Quyết định
    schemas: dict[str, dict[str, PTable]] = field(default_factory=dict)
    flows: dict[int, Flow] = field(default_factory=dict)
    error_codes: dict[str, str] = field(default_factory=dict)  # mã → bảng (6A/6B)
    dbms: str = ""
    adr_text: dict[str, str] = field(default_factory=dict)  # mã → cả dòng ADR
    inv_exempt: set[str] = field(default_factory=set)  # INV ghi "không mã lỗi"
    inv_val: set[str] = field(default_factory=set)  # INV được dòng 6A (VAL_*) chặn hết, ghi ở ô Quy tắc
    terms: set[str] = field(default_factory=set)  # thuật ngữ chuẩn Tầng 1–2
    sensitive: bool = True  # công tắc Giao dịch nhạy cảm của Hồ sơ quy mô (mặc định: có)
    tier: str = "Chuẩn"

    def mentioned_in_adr(self, word: str) -> bool:
        pat = re.compile(rf"(?i)(?<![\w.]){re.escape(word)}(?![\w])")
        return any(pat.search(t) for t in self.adr_text.values())

    def level(self, sub: str) -> str | None:
        if self.gate:
            return "FAIL"
        status = self.sub.get(sub, "Chưa làm")
        if status == "Đã chốt":
            return "FAIL"
        if status in ("Đang làm", "Chờ người dùng chọn"):
            return "WARN"
        return None

    def table(self, ref: str) -> PTable | None:
        schema, _, name = ref.partition(".")
        return self.schemas.get(schema, {}).get(name)


# ---------------------------------------------------------------- generic helpers
def code_blocks(text: str) -> list[tuple[str, int, list[tuple[int, str]]]]:
    """Khối mã ```lang không phải mermaid: (lang, dòng mở, [(dòng, nội dung)])."""
    out, current, lang, start = [], None, "", 0
    for no, line in enumerate(text.splitlines(), 1):
        s = line.strip()
        if current is None:
            m = re.match(r"^```+\s*([\w+-]*)\s*$", s)
            if m and s != "```":
                lang, start, current = m.group(1).lower(), no, []
            continue
        if s.startswith("```"):
            if lang != "mermaid":
                out.append((lang, start, current))
            current = None
            continue
        current.append((no, line))
    return out


def json_blocks(text: str) -> list[tuple[int, object]]:
    out = []
    for lang, start, lines in code_blocks(text):
        if lang != "json":
            continue
        raw = "\n".join(line for _, line in lines)
        try:
            out.append((start, json.loads(raw)))
        except ValueError:
            out.append((start, None))
    return out


def heading_sections(text: str, level: str = "##") -> list[tuple[str, int, str]]:
    """(tiêu đề, dòng, nội dung) của mọi mục `##` (bỏ qua dòng trong khối mã)."""
    lines = text.splitlines()
    marks, in_code = [], False
    for no, line in enumerate(lines, 1):
        if line.strip().startswith("```"):
            in_code = not in_code
            continue
        if not in_code and re.match(rf"^{level}\s", line):
            marks.append((no, line[len(level):].strip()))
    out = []
    for i, (no, title) in enumerate(marks):
        end = marks[i + 1][0] - 1 if i + 1 < len(marks) else len(lines)
        out.append((title, no, "\n".join(lines[no:end])))
    return out


# ---------------------------------------------------------------- loaders: earlier steps
def load_progress(ctx: Ctx, text: str) -> None:
    rep = ctx.rep
    sec = s2.section(text, "Tiến độ Bước 4")
    t = s2.find(s2.tables(sec or text), "Bước con", "Trạng thái")
    if not sec or t is None:
        rep.fail(11, STATE_FILE, "thiếu mục 'Tiến độ Bước 4' (bảng cột 'Bước con', 'Trạng thái', 'ADR')")
    else:
        sc, vc = s2.col(t, "Bước con"), s2.col(t, "Trạng thái")
        for line, cells in t.rows:
            sub, status = s2.cell(cells, sc), s2.cell(cells, vc)
            if sub not in SUBSTEPS:
                continue
            if not SUB_STATUS_RE.match(status):
                rep.warn(11, f"{STATE_FILE}:{line}", f"{sub}: trạng thái '{status}' không hợp lệ (Chưa làm / Đang làm / Đã chốt)")
            ctx.sub[sub] = status
        for sub in SUBSTEPS:
            if sub not in ctx.sub:
                rep.fail(11, STATE_FILE, f"bảng tiến độ Bước 4 thiếu dòng {sub}")
        if not s3.WAITING_LINE_RE.search(sec):
            rep.warn(11, STATE_FILE, "thiếu dòng 'Đang chờ người dùng: …' dưới bảng tiến độ Bước 4")
        if not NOTE_LINE_RE.search(sec):
            rep.warn(11, STATE_FILE, "thiếu dòng 'Ghi chú cho bước con sau: …' dưới bảng tiến độ Bước 4")
    st = s2.find(s2.tables(text), "Bước", "Trạng thái")
    if st is not None:
        bc, vc = s2.col(st, "Bước"), s2.col(st, "Trạng thái")
        for line, cells in st.rows:
            ctx.steps[s2.cell(cells, bc)] = (s2.cell(cells, vc), line)
    order = [ctx.sub.get(s, "Chưa làm") for s in SUBSTEPS]
    for i in range(1, len(SUBSTEPS)):
        if order[i] != "Chưa làm" and order[i - 1] != "Đã chốt":
            rep.fail(11, STATE_FILE, f"{SUBSTEPS[i]} đã bắt đầu khi {SUBSTEPS[i - 1]} chưa chốt")


def load_architecture(ctx: Ctx, text: str) -> None:
    t = s2.find(s2.tables(text), "Mã vùng", "Container")
    if t is not None:
        cc, sc = s2.col(t, "Mã vùng"), s2.col(t, "Lưu trữ")
        for _, cells in t.rows:
            code = s1.strip_tags(s2.cell(cells, cc))
            keys = s3.STORE_KEY_RE.findall(cells[sc] if sc is not None and sc < len(cells) else "")
            if code and keys and "{{" not in code:
                ctx.domain_schema[code] = keys[0].lower()
    m = s2.find(s2.tables(text), "Kênh", "Cấp ranh giới")
    if m is not None:
        kc, lc, mc = s2.col(m, "Kênh"), s2.col(m, "Cấp ranh giới"), s2.col(m, "Mầm")
        for _, cells in m.rows:
            raw_kenh = cells[kc] if kc is not None and kc < len(cells) else ""
            lvl = s2.cell(cells, lc)
            if lvl.startswith("In-Process"):
                for a, b in s3.CHANNEL_RE.findall(raw_kenh):
                    ctx.in_process.append((a.strip(), b.strip()))
                if s3.SHARED_TX_RE.search(" ".join(cells)):
                    for a, b in s3.CHANNEL_RE.findall(raw_kenh):
                        ctx.shared_tx.append((a.strip(), b.strip()))
            raw_seed = cells[mc] if mc is not None and mc < len(cells) else ""
            # Ô mầm có thể ghép nhiều cụm "MẦM tại schema x; MẦM2 tại schema y": ghép mầm với schema
            # trong cùng cụm; cụm không nêu schema thì dùng mọi schema của cả ô.
            whole = seed_schemas(ctx, raw_seed)
            for part in re.split(r";|\n", raw_seed):
                names = [n for n in s3.SEED_RE.findall(part) if n not in ctx.domain_schema]
                schemas = seed_schemas(ctx, part) or whole
                for name in names:
                    for schema in schemas:
                        if (name, schema) not in ctx.seeds:
                            ctx.seeds.append((name, schema))


def seed_schemas(ctx: Ctx, text: str) -> list[str]:
    schemas = [x.lower() for x in re.findall(r"(?i)\b(?:schema|database)\s+`?([A-Za-z0-9_]+)`?", text)]
    schemas += [x.lower() for x in re.findall(r"`([a-z][a-z0-9_]*)`", text) if x.lower() in ctx.domain_schema.values()]
    return list(dict.fromkeys(schemas))


def load_domains(ctx: Ctx) -> None:
    folder = ctx.directory / s2.DOMAINS_DIR
    for path in sorted(folder.glob("*.md")) if folder.is_dir() else []:
        code = path.stem
        text = s2.blank_comments(path.read_text(encoding="utf-8"))
        ents: dict = {}
        for block in s1.mermaid_blocks(text):
            if block.kind == "erDiagram":
                model = s2.parse_er(block, f"{s2.DOMAINS_DIR}/{path.name}", s2.Report())
                ents.update(model.entities)
                break
        ctx.entities[code] = {n: e for n, e in ents.items() if not e.is_ref}
        ctx.refs[code] = [e.base for e in ents.values() if e.is_ref]
        for name in ctx.entities[code]:
            ctx.owner.setdefault(name, code)
        inv = s2.find(s2.tables(text), "Mã luật")
        if inv is not None:
            for _, cells in inv.rows:
                c = s2.cell(cells, 0)
                if INV_CODE_RE.fullmatch(c):
                    ctx.invariants[c] = f"{s2.DOMAINS_DIR}/{path.name}"


def load_context(ctx: Ctx, text: str) -> None:
    for block in s1.mermaid_blocks(text):
        if block.kind != "C4Context":
            continue
        for el in s3.c4_elements(block, CONTEXT_FILE, s3.Report(), 2):
            if el.func in s1.EXTERNAL_SYSTEM and el.label not in ctx.externals:
                ctx.externals.append(el.label)


def load_adr(ctx: Ctx, text: str) -> None:
    t = s2.find(s2.tables(text), "Mã ADR", "Phương án đã loại")
    if t is None:
        return
    qc = s2.col(t, "Quyết định")
    for _, cells in t.rows:
        code = s2.cell(cells, 0)
        if s3.ADR_ID_RE.match(code):
            ctx.adr_codes[code] = s2.cell(cells, qc)
            ctx.adr_text[code] = " ".join(cells)


def load_terms(ctx: Ctx) -> None:
    """Thuật ngữ chuẩn của Từ điển Tầng 1 (glossary.md) và Tầng 2 (domains/*.md)."""
    paths = [ctx.directory / s1.GLOSSARY_FILE]
    folder = ctx.directory / s2.DOMAINS_DIR
    paths += sorted(folder.glob("*.md")) if folder.is_dir() else []
    for path in paths:
        if not path.exists():
            continue
        text = s2.blank_comments(path.read_text(encoding="utf-8"))
        for t in s2.tables(text):
            col = s2.col(t, "Thuật ngữ chuẩn")
            if col is None:
                continue
            for _, cells in t.rows:
                term = s1.strip_tags(s2.cell(cells, col)).strip("` ")
                if term:
                    ctx.terms.add(term)


# ---------------------------------------------------------------- criterion 1–3: 04-data.md
def parse_physical(block: s1.Block, where: str, ctx: Ctx, level: str | None) -> tuple[dict[str, PTable], list]:
    rep = ctx.rep
    tables_: dict[str, PTable] = {}
    rels = []
    current: PTable | None = None
    start = s1.first_content_index(block) + 1
    for no, line in block.lines[start:]:
        s = line.strip()
        at = f"{where}:{no}"
        if not s or s.startswith("%%") or re.fullmatch(r"direction\s+(TB|BT|LR|RL)", s):
            continue
        if current is not None:
            if s == "}":
                current = None
                continue
            nxt = s1.ER_BLOCK_START_RE.match(s)
            if nxt:
                rep.add(level, 1, f"{where}:{current.line}", f"{current.name}: khối bảng thiếu dấu '}}' đóng (trước bảng {nxt.group('name')})")
                current = tables_.setdefault(nxt.group("name"), PTable(nxt.group("name"), no))
                continue
            m = TABLE_ATTR_RE.match(s)
            if not m:
                rep.add(level, 1, at, f"{current.name}: cột sai cú pháp (cần: kiểu tên [PK|FK|UK] \"chú thích\"): {s[:60]}")
                continue
            current.cols.append(Column(m.group("type"), m.group("name"), m.group("keys") or "", m.group("comment") or "", no))
            continue
        m = s1.ER_REL_RE.match(s)
        if m:
            for name in (m.group("a"), m.group("b")):
                tables_.setdefault(name, PTable(name, no))
            rels.append((m.group("a"), m.group("b"), m.group("label"), no))
            continue
        m = s1.ER_BLOCK_START_RE.match(s)
        if m:
            current = tables_.setdefault(m.group("name"), PTable(m.group("name"), no))
            continue
        m = s1.ER_DECL_RE.match(s)
        if m:
            tables_.setdefault(m.group("name"), PTable(m.group("name"), no))
            continue
        rep.add(level, 1, at, f"dòng không hợp lệ trong erDiagram Chặng 3: {s[:70]}")
    if current is not None:
        rep.add(level, 1, f"{where}:{current.line}", f"{current.name}: khối bảng thiếu dấu '}}' đóng — Mermaid gãy")
    return tables_, rels


def check_data(ctx: Ctx, text: str) -> None:
    rep = ctx.rep
    lv = ctx.level("4.1")
    found: dict[str, int] = {}
    for title, line, body in heading_sections(text):
        m = re.match(r"^Schema\s+`?([A-Za-z0-9_{}]+)`?", title)
        if not m:
            continue
        schema = m.group(1).lower()
        blocks = [b for b in s1.mermaid_blocks(body) if b.kind == "erDiagram"]
        if "{{" in schema:
            continue
        if not blocks:
            rep.add(lv, 1, f"{DATA_FILE}:{line}", f"mục Schema `{schema}` chưa có erDiagram Chặng 3")
            continue
        offset = line  # dòng của tiêu đề; dòng trong khối tính lại theo file
        # Schema đông bảng được tách bảng Nhóm 3 sang khối thứ hai (mục "Schema `x` — bảng Nhóm 3",
        # hay khối thứ hai dưới cùng tiêu đề): gộp mọi khối của schema.
        for b in blocks:
            block = s1.Block(b.kind, [(no + offset, l) for no, l in b.lines])
            tabs, rels = parse_physical(block, DATA_FILE, ctx, lv)
            ctx.schemas.setdefault(schema, {}).update(tabs)
            check_schema(ctx, schema, tabs, rels)
        found.setdefault(schema, line)
    for schema, tabs in ctx.schemas.items():
        check_mapping(ctx, schema, tabs)
    if found and not ctx.domain_schema:
        rep.warn(1, ARCH_FILE, "không suy ra được schema của từng vùng từ bảng Cư trú (cần chữ 'Schema `x`' hay 'Database `x`' "
                 "ở cột Lưu trữ) — script bỏ qua đối chiếu thực thể Chặng 2 với bảng")
    for code, schema in ctx.domain_schema.items():
        if schema not in found:
            rep.add(lv, 1, DATA_FILE, f"schema `{schema}` (vùng {code}) chưa có mục 'Schema `{schema}`' với erDiagram Chặng 3")
    for schema in found:
        if ctx.domain_schema and schema not in ctx.domain_schema.values():
            rep.warn(1, f"{DATA_FILE}:{found[schema]}", f"schema `{schema}` không có trong bảng Cư trú của Bước 3")


def check_schema(ctx: Ctx, schema: str, tabs: dict[str, PTable], rels: list) -> None:
    rep, lv = ctx.rep, ctx.level("4.1")
    at = lambda no: f"{DATA_FILE}:{no}"  # noqa: E731
    for t in tabs.values():
        if t.name.lower().endswith("_ref"):
            rep.fail(1, at(t.line), f"{schema}.{t.name}: Chặng 3 không giữ hộp _REF — thay bằng cột ID 'Ref: <schema>.<bảng> (No FK)'")
        if not SNAKE_RE.match(t.name):
            rep.warn(1, at(t.line), f"{schema}.{t.name}: tên bảng nên viết snake_case")
        if not t.cols:
            rep.add(lv, 1, at(t.line), f"{schema}.{t.name}: bảng chưa có cột nào")
            continue
        if not t.pk():
            rep.add(lv, 1, at(t.line), f"{schema}.{t.name}: không có cột PK")
        elif t.group()[0] is None:
            rep.add(lv, 1, at(t.pk()[0].line), f"{schema}.{t.name}: chú thích cột PK phải mở đầu 'Nhóm 1: ENTITY', 'Nhóm 2: ENTITY' hay 'Nhóm 3: MẦM'")
        for c in t.cols:
            ctype = c.type.lower()
            if "(" in c.type or "," in c.type:
                rep.fail(1, at(c.line), f"{schema}.{t.name}.{c.name}: kiểu '{c.type}' có ngoặc hay dấu phẩy — Mermaid gãy; viết như numeric_19_4")
            if ctype in FLOAT_TYPES:
                if is_money(c.name):
                    rep.fail(1, at(c.line), f"{schema}.{t.name}.{c.name}: tiền không dùng kiểu số thực ({c.type}) — dùng numeric hay bigint")
                else:
                    rep.warn(1, at(c.line), f"{schema}.{t.name}.{c.name}: kiểu số thực ({c.type}) — chỉ dùng cho số đo, không cho tiền")
            ref = REF_RE.search(c.comment)
            if ref and "FK" in c.keys:
                rep.fail(1, at(c.line), f"{schema}.{t.name}.{c.name}: tham chiếu sang {ref.group(1)} mà khai báo FK — không khóa ngoại xuyên schema")
            if ref and ref.group(1) == schema:
                rep.warn(1, at(c.line), f"{schema}.{t.name}.{c.name}: tham chiếu trong cùng schema nên là FK, không phải 'Ref:'")
            if ref and "No FK" not in c.comment:
                rep.warn(1, at(c.line), f"{schema}.{t.name}.{c.name}: ghi rõ '(No FK)' sau tham chiếu xuyên schema")
            if c.name == "status" and ctype.startswith("enum"):
                rep.add(lv, 1, at(c.line), f"{schema}.{t.name}.status: dùng varchar + 'CHECK IN (…)', không kiểu ENUM (đổi vòng đời phải sửa kiểu)")
            elif c.name == "status" and "CHECK" not in c.comment.upper():
                rep.add(lv, 1, at(c.line), f"{schema}.{t.name}.status: thiếu 'CHECK IN (…)' khớp vòng đời của Bước 2")
        if t.append_only:
            for bad in ("updated_at", "version"):
                if t.has(bad):
                    rep.fail(1, at(t.line), f"{schema}.{t.name}: bảng chỉ ghi thêm không có cột {bad}")
    for a, b, label, no in rels:
        if "(FK)" not in label:
            rep.warn(1, at(no), f"quan hệ {a} – {b}: nhãn nên là tên cột khóa ngoại kèm '(FK)'")


def check_mapping(ctx: Ctx, schema: str, tabs: dict[str, PTable]) -> None:
    """Mỗi thực thể Chặng 2 của vùng khớp một bảng; mỗi _REF thành cột 'Ref: … (No FK)'."""
    rep, lv = ctx.rep, ctx.level("4.1")
    at = lambda no: f"{DATA_FILE}:{no}"  # noqa: E731
    codes = [code for code, sch in ctx.domain_schema.items() if sch == schema]
    by_entity = {t.group()[1]: t for t in tabs.values() if t.group()[1]}
    for code in codes:
        for name, ent in ctx.entities.get(code, {}).items():
            table = by_entity.get(name)
            if table is None:
                rep.add(lv, 1, DATA_FILE, f"thực thể {name} (vùng {code}) chưa có bảng nào ghi 'Nhóm …: {name}' trong schema `{schema}`")
                continue
            values = ent.enum_values()
            status = next((c for c in table.cols if c.name == "status"), None)
            if values and status is not None and "CHECK" in status.comment.upper():
                m = re.search(r"\(([^)]*)\)", s1.strip_tags(status.comment))
                got = {v.strip() for v in m.group(1).split(",")} if m else set()
                if got and got != set(values):
                    rep.add(lv, 1, at(status.line), f"{schema}.{table.name}.status: CHECK ({', '.join(sorted(got))}) khác vòng đời Bước 2 ({', '.join(values)})")
        for target in ctx.refs.get(code, []):
            owner = ctx.owner.get(target)
            owner_schema = ctx.domain_schema.get(owner or "")
            if not owner_schema:
                continue
            owner_table = next((t.name for t in ctx.schemas.get(owner_schema, {}).values() if t.group()[1] == target), None)
            want = f"Ref: {owner_schema}." + (owner_table or "")
            if not any(want in c.comment for t in tabs.values() for c in t.cols):
                rep.add(lv, 1, DATA_FILE, f"{target}_REF của vùng {code} chưa thành cột '{want}… (No FK)' trong schema `{schema}`")


def check_seeds(ctx: Ctx, text: str) -> None:
    rep, lv = ctx.rep, ctx.level("4.1")
    for seed, schema in ctx.seeds:
        tabs = ctx.schemas.get(schema)
        if tabs is None:
            continue
        if not any(t.group() == ("3", seed) for t in tabs.values()):
            rep.add(lv, 2, DATA_FILE, f"mầm Nhóm 3 {seed} (ma trận Bước 3) chưa thành bảng 'Nhóm 3: {seed}' trong schema `{schema}`")
    t = s2.find(s2.tables(text), "Bảng Nhóm 3", "Hạn dọn")
    group3 = [(sch, tb) for sch, tabs in ctx.schemas.items() for tb in tabs.values() if tb.group()[0] == "3"]
    if t is None:
        if group3:
            rep.add(lv, 2, DATA_FILE, "thiếu bảng 'Bảng Nhóm 3: định nghĩa & vòng đời' (cột Bảng Nhóm 3, Định nghĩa, Hạn dọn, Cách dọn)")
        return
    bc, dc, rc = s2.col(t, "Bảng Nhóm 3"), s2.col(t, "Định nghĩa"), s2.col(t, "Hạn dọn")
    listed: dict[str, int] = {}
    for line, cells in t.rows:
        name = s2.cell(cells, bc)
        if "{{" in name:
            continue
        listed[name] = line
        if ctx.table(name) is None:
            rep.fail(2, f"{DATA_FILE}:{line}", f"'{name}' không phải bảng nào trên erDiagram Chặng 3")
        elif ctx.table(name).group()[0] != "3":
            rep.warn(2, f"{DATA_FILE}:{line}", f"'{name}' không mang chú thích 'Nhóm 3:' trên erDiagram")
        for idx, what in ((dc, "Định nghĩa"), (rc, "Hạn dọn")):
            value = s2.cell(cells, idx)
            if not value or s3.EMPTY_ANCHOR_RE.match(value):
                rep.add(lv, 2, f"{DATA_FILE}:{line}", f"{name}: ô '{what}' trống — bảng Nhóm 3 phải có định nghĩa và hạn dọn")
    for sch, tb in group3:
        if f"{sch}.{tb.name}" not in listed:
            rep.add(lv, 2, f"{DATA_FILE}:{tb.line}", f"bảng Nhóm 3 {sch}.{tb.name} chưa có dòng định nghĩa và hạn dọn")
    seeded = {(name, schema) for name, schema in ctx.seeds}
    for sch, tb in group3:
        seed = tb.group()[1] or ""
        if (seed, sch) in seeded:
            continue
        if not any(ctx.mentioned_in_adr(w) for w in (tb.name, f"{sch}.{tb.name}", seed) if w):
            rep.add(lv, 2, f"{DATA_FILE}:{tb.line}", f"bảng Nhóm 3 {sch}.{tb.name} không có mầm ở ma trận Bước 3 — ghi ADR 4.x nêu lý do "
                    f"(nhắc tên bảng hay {seed or 'tên mầm'} trong dòng ADR)")


def check_invariants(ctx: Ctx, text: str, flows_text: str) -> None:
    rep = ctx.rep
    t = s2.find(s2.tables(text), "Mã luật", "Cách bảo vệ")
    if t is None:
        if ctx.invariants:
            rep.add(ctx.level("4.1"), 3, DATA_FILE, "thiếu bảng 'Bảo vệ bất biến' (cột Mã luật, Cách bảo vệ, Ở đâu)")
        return
    cc, hc, wc = s2.col(t, "Mã luật"), s2.col(t, "Cách bảo vệ"), s2.col(t, "Ở đâu")
    seen: set[str] = set()
    for line, cells in t.rows:
        code = s2.cell(cells, cc)
        if "{{" in code:
            continue
        at = f"{DATA_FILE}:{line}"
        if code not in ctx.invariants:
            rep.fail(3, at, f"'{code}' không phải mã bất biến nào của Bước 2")
            continue
        seen.add(code)
        if not s2.cell(cells, hc):
            rep.add(ctx.level("4.1"), 3, at, f"{code}: ô 'Cách bảo vệ' trống")
        if NO_ERROR_CODE_RE.search(s2.cell(cells, hc)):
            ctx.inv_exempt.add(code)
        where = s2.cell(cells, wc)
        for n in FLOW_REF_RE.findall(where):
            flow = ctx.flows.get(int(n))
            if flow is None:
                rep.add(ctx.level("4.3"), 3, at, f"{code}: trỏ tới Luồng {n} nhưng 04-flows.md chưa có luồng đó")
            elif code not in flow.text:
                rep.add(ctx.level("4.3"), 3, at, f"{code}: Luồng {n} không nhắc tới mã này — ghi nó ở dòng mục đích hay trên sơ đồ")
        for ref in re.findall(r"\b([a-z][a-z0-9_]*\.[a-z][a-z0-9_]*)\b", where):
            if ref.split(".")[0] in ctx.schemas and ctx.table(ref) is None:
                rep.fail(3, at, f"{code}: '{ref}' không phải bảng nào trên erDiagram Chặng 3")
        for cid in re.findall(r"\bC-\d{2,}\b", where):
            if ctx.contract_ids and cid not in ctx.contract_ids:
                rep.add(ctx.level("4.2"), 3, at, f"{code}: trỏ tới {cid} nhưng 04-contracts.md không có hợp đồng đó")
        if "04-flows" in where and not re.search(r"Luồng\s+\d+", where):
            rep.add(ctx.level("4.3"), 3, at, f"{code}: 4.3 đã vẽ luồng thì đổi tên luồng tạm ở ô 'Ở đâu' thành số (Luồng N)")
        if not FLOW_REF_RE.search(where) and not re.search(r"[a-z]+\.[a-z_]+", where):
            rep.add(ctx.level("4.1"), 3, at, f"{code}: ô 'Ở đâu' phải trỏ tới bảng (04-data.md: schema.bảng) hay luồng (04-flows.md: Luồng N)")
    for code, src in ctx.invariants.items():
        if code not in seen:
            rep.add(ctx.level("4.1"), 3, src, f"{code} chưa có dòng trong bảng Bảo vệ bất biến của 04-data.md")


def check_indexes(ctx: Ctx, text: str) -> None:
    rep, lv = ctx.rep, ctx.level("4.3")
    t = s2.find(s2.tables(text), "Chỉ mục", "Truy vấn nguồn")
    if t is None and s2.na_in(s2.section_like(text, "Chỉ mục")):
        return
    if t is None:
        rep.add(lv, 7, DATA_FILE, "thiếu bảng 'Chỉ mục vật lý' (cột Bảng, Chỉ mục & cột / điều kiện, Loại, Truy vấn nguồn)")
        return
    bc, kc, sc = s2.col(t, "Bảng"), s2.col(t, "Loại"), s2.col(t, "Truy vấn nguồn")
    m_dbms = re.search(r"(?i)mysql|mariadb", ctx.dbms)
    no_partial = m_dbms is not None
    for line, cells in t.rows:
        name, kind, src = s2.cell(cells, bc), s2.cell(cells, kc), s2.cell(cells, sc)
        if "{{" in name + kind + src:
            continue
        at = f"{DATA_FILE}:{line}"
        table = ctx.table(name)
        refs = FLOW_REF_RE.findall(src)
        crefs = [c for c in re.findall(r"\bC-\d{2,}\b", src) if not ctx.contract_ids or c in ctx.contract_ids]
        if table is None:
            rep.fail(7, at, f"'{name}' không phải bảng nào trên erDiagram Chặng 3 (ghi dạng schema.bảng)")
        elif table.append_only and not refs and not crefs:
            rep.warn(7, at, f"chỉ mục trên bảng chỉ ghi thêm {name} — chỉ giữ khi một luồng hay hợp đồng đọc thật sự cần (ghi nó ở Truy vấn nguồn)")
        if no_partial and "một phần" in kind.lower():
            rep.fail(7, at, f"{m_dbms.group(0)} không có chỉ mục một phần — dùng chỉ mục tổ hợp đặt cột trạng thái lên đầu")
        if not refs and not crefs and "dọn" not in src.lower():
            rep.add(lv, 7, at, f"chỉ mục trên {name}: cột Truy vấn nguồn phải trỏ tới 'Luồng N' của 04-flows.md, hợp đồng đọc C-xx, "
                    "hay việc dọn bảng Nhóm 3")
        for c in re.findall(r"\bC-\d{2,}\b", src):
            if ctx.contract_ids and c not in ctx.contract_ids:
                rep.add(lv, 7, at, f"chỉ mục trên {name} trỏ tới {c} nhưng 04-contracts.md không có hợp đồng đó")
        for n in refs:
            if int(n) not in ctx.flows:
                rep.add(lv, 7, at, f"chỉ mục trên {name} trỏ tới Luồng {n} nhưng 04-flows.md chưa có luồng đó")


# ---------------------------------------------------------------- criterion 4: 04-contracts.md
def contract_segments(text: str) -> dict[str, str]:
    """Mã hợp đồng → đoạn chữ ký của nó (khối typescript tách theo // [C-xx]; khối json theo _comment)."""
    segs: dict[str, str] = {}
    for lang, _, lines in code_blocks(text):
        if lang in ("typescript", "ts"):
            current = None
            for _, line in lines:
                m = CONTRACT_MARK_RE.search(line) if line.strip().startswith("//") else None
                if m:
                    current = m.group(1)
                    segs.setdefault(current, "")
                if current:
                    segs[current] += line + "\n"
        elif lang == "json":
            raw = "\n".join(line for _, line in lines)
            m = CONTRACT_MARK_RE.search(raw)
            if m:
                segs[m.group(1)] = raw
    return segs


def ts_type_defs(text: str) -> dict[str, str]:
    """Tên kiểu → định nghĩa (`type X = …` hay `interface X {…}`) trong các khối typescript."""
    defs: dict[str, str] = {}
    for lang, _, lines in code_blocks(text):
        if lang not in ("typescript", "ts"):
            continue
        current = None
        for _, line in lines:
            m = re.match(r"^\s*(?:export\s+)?(?:type|interface)\s+([A-Za-z_]\w*)", line)
            if m:
                current = m.group(1)
                defs[current] = line + "\n"
                continue
            if current and (not line.strip() or line.strip().startswith("//")):
                current = None
                continue
            if current:
                defs[current] += line + "\n"
    return defs


def walk_numbers(node, path="") -> list[str]:
    out = []
    if isinstance(node, dict):
        for k, v in node.items():
            if isinstance(v, (int, float)) and not isinstance(v, bool) and is_money(k):
                out.append(f"{path}{k}")
            out += walk_numbers(v, f"{path}{k}.")
    elif isinstance(node, list):
        for v in node:
            out += walk_numbers(v, path)
    return out


def check_contracts(ctx: Ctx, text: str) -> dict[str, list[str]]:
    rep, lv = ctx.rep, ctx.level("4.2")
    hooks: dict[str, list[str]] = {}
    t = s2.find(s2.tables(text), "Mã", "Biên", "Hợp đồng")
    if t is None:
        rep.add(lv, 4, CONTRACTS_FILE, "thiếu bảng chỉ mục hợp đồng (cột Mã, Biên, Hợp đồng, Loại, Nơi cài, Kênh Bước 3, Error Hooks)")
        return hooks
    ic, bc, nc, kc, chc, hc = (s2.col(t, "Mã"), s2.col(t, "Biên"), s2.col(t, "Hợp đồng"), s2.col(t, "Loại"),
                               s2.col(t, "Kênh"), s2.col(t, "Error Hooks"))
    segs = contract_segments(text)
    type_defs = ts_type_defs(text)
    rows = []
    for line, cells in t.rows:
        cid = s2.cell(cells, ic)
        if "{{" in "".join(cells):
            continue
        at = f"{CONTRACTS_FILE}:{line}"
        bound, kind = s2.cell(cells, bc), s2.cell(cells, kc)
        if not CONTRACT_ID_RE.match(cid):
            rep.fail(4, at, f"mã hợp đồng '{cid}' không đúng dạng C-01")
            continue
        if cid in hooks:
            rep.fail(4, at, f"mã hợp đồng {cid} bị trùng")
        if bound not in BOUNDS:
            rep.fail(4, at, f"{cid}: Biên '{bound}' phải là 1A, 1B, 2 hay 3")
        if kind not in KINDS:
            rep.warn(4, at, f"{cid}: Loại '{kind}' nên là {', '.join(KINDS)}")
        hooks[cid] = ERROR_CODE_RE.findall(cells[hc] if hc is not None and hc < len(cells) else "")
        rows.append((cid, bound, kind, cells[chc] if chc is not None and chc < len(cells) else "", line))
        seg = segs.get(cid, "")
        name = s2.cell(cells, nc) if nc is not None else ""
        if bound == "1A" and PATH_PARAM_RE.search(name) and not any(h.endswith("_NOT_FOUND") for h in hooks[cid]):
            rep.warn(4, at, f"{cid}: đường dẫn có tham số {PATH_PARAM_RE.search(name).group(0)} nhưng Error Hooks không có mã "
                     "*_NOT_FOUND — khi không tìm thấy thì trả mã gì?")
        if kind == "Đọc" and bound == "1A" and not seg:
            rep.warn(4, at, f"{cid}: hợp đồng đọc chưa có DTO phản hồi (dòng '// [{cid}] …' trong khối typescript) — "
                     "người viết code phải đoán tên và kiểu trường")
        if kind != "Đọc" and not seg:
            rep.add(lv, 4, at, f"{cid}: chưa có khối chữ ký (dòng '// [{cid}] …' trong khối typescript, hay '_comment' trong khối json)")
            continue
        if bound == "1B" and seg and "UNKNOWN_TIMEOUT" not in seg:
            rep.fail(4, at, f"{cid}: cổng đối tác phải trả kiểu kết quả có nhánh UNKNOWN_TIMEOUT")
        if bound == "1B" and seg:
            for m in TS_METHOD_RE.finditer(seg):
                rtype = m.group("t")
                if rtype == "boolean":
                    rep.fail(4, at, f"{cid}: {m.group('m')}() của cổng đối tác trả boolean — trả kiểu kết quả ACK_* / NACK_* / UNKNOWN_TIMEOUT")
                elif rtype in type_defs and "UNKNOWN_TIMEOUT" not in type_defs[rtype]:
                    start = seg.rfind("\n", 0, m.start())
                    prev = seg.rfind("\n", 0, max(start, 0))
                    around = seg[max(prev, 0):seg.find("\n", m.end()) if "\n" in seg[m.end():] else len(seg)]
                    if NO_PARTNER_WRITE_RE.search(around):
                        rep.info(4, at, f"{cid}: {m.group('m')}() không có nhánh UNKNOWN_TIMEOUT — đã ghi chú không ghi ở đối tác")
                    else:
                        rep.warn(4, at, f"{cid}: {m.group('m')}() trả {rtype} không có nhánh UNKNOWN_TIMEOUT — chỉ được khi lời gọi "
                                 "không ghi gì ở đối tác; khi đó ghi chú '// Không ghi ở đối tác: <lý do>' ngay trên dòng đó")
        if kind == "Lệnh ghi" and seg and "Idempotency-Key" not in seg and ctx.sensitive:
            rep.add(lv, 4, at, f"{cid}: lệnh ghi thiếu header Idempotency-Key — thêm vào chữ ký, hay ghi '// Không Idempotency-Key: <lý do>'")
        if bound == "2" and seg:
            leak = LEAKY_TYPES_RE.search(seg)
            if leak:
                rep.fail(4, at, f"{cid}: cổng module lộ kiểu '{leak.group(0)}' — chỉ truyền Value DTO, không ORM entity hay phiên DB")
        if bound == "3" and seg:
            try:
                data = json.loads(seg)
            except ValueError:
                rep.fail(4, at, f"{cid}: khối json của sự kiện không đọc được")
                continue
            missing = [k for k in ENVELOPE_KEYS if k not in data]
            if missing:
                rep.fail(4, at, f"{cid}: vỏ sự kiện thiếu {', '.join(missing)}")
            if not re.fullmatch(r"[a-z][a-z0-9_]*\.[a-z][a-z0-9_]*\.[a-z][a-z0-9_]*", str(data.get("event_type", ""))):
                rep.add(lv, 4, at, f"{cid}: event_type nên có dạng <module>.<thực thể>.<động từ quá khứ>")
    # tiền không là number / float / double, ở mọi biên
    for lang, start, lines in code_blocks(text):
        if lang in ("typescript", "ts"):
            for no, line in lines:
                if line.strip().startswith("//"):
                    continue
                for m in TS_NUMBER_FIELD_RE.finditer(line):
                    if is_money(m.group("f")):
                        rep.fail(4, f"{CONTRACTS_FILE}:{no}", f"trường tiền '{m.group('f')}' là {m.group('t')} — dùng chuỗi thập phân (JSON), Decimal hay int64 (Biên 2)")
    for start, data in json_blocks(text):
        for p in walk_numbers(data):
            rep.fail(4, f"{CONTRACTS_FILE}:{start}", f"trường tiền '{p}' là số JSON — dùng chuỗi thập phân")
    # phủ kênh In-Process và hệ thống ngoài
    for a, b in dict.fromkeys(ctx.in_process):
        if not any(bound == "2" and f"{a} → {b}" in kenh.replace("->", "→") for _, bound, _, kenh, _ in rows):
            rep.add(lv, 4, CONTRACTS_FILE, f"kênh In-Process `{a} → {b}` của Bước 3 chưa có hợp đồng Biên 2 (cổng module)")
    for a, b in dict.fromkeys(ctx.shared_tx):
        text_b2 = "".join(segs.get(cid, "") for cid, bound, _, kenh, _ in rows
                          if bound == "2" and f"{a} → {b}" in kenh.replace("->", "→"))
        codes = re.findall(r"giao dịch của bên gọi\s*\(\s*(ADR-\d+)", text_b2)
        if not codes:
            rep.add(lv, 4, CONTRACTS_FILE, f"kênh `{a} → {b}` ghi chung một giao dịch ở Bước 3: phương thức cổng module của nó "
                    "phải ghi 'chạy trong giao dịch của bên gọi (ADR-xx)'")
        for code in codes:
            if code not in ctx.adr_codes:
                rep.add(lv, 4, CONTRACTS_FILE, f"kênh `{a} → {b}`: {code} không có trong adr.md — ghi ADR 4.2 'Bổ sung ADR-xx:'")
    for label in ctx.externals:
        if not any(bound == "1B" and label in kenh for _, bound, _, kenh, _ in rows):
            rep.add(lv, 4, CONTRACTS_FILE, f"hệ thống ngoài \"{label}\" chưa có hợp đồng Biên 1B (cổng đối tác)")
    if re.search(r"(?im)^#{1,6}\s.*(6A|6B|mã lỗi)", text) or s2.find(s2.tables(text), "Retryable"):
        rep.fail(8, CONTRACTS_FILE, "tài liệu hợp đồng chứa bảng hay mục mã lỗi — tài liệu mã lỗi phải là 04-errors.md riêng")
    return hooks


# ---------------------------------------------------------------- criterion 5–6: 04-flows.md
def load_flows(ctx: Ctx, text: str) -> None:
    for title, line, body in heading_sections(text):
        m = FLOW_HEADING_RE.match(title)
        if m:
            ctx.flows[int(m.group(1))] = Flow(int(m.group(1)), title, line, text=body)


def check_flows(ctx: Ctx, text: str) -> None:
    rep, lv = ctx.rep, ctx.level("4.3")
    if not ctx.flows and s2.na_in(text) and ctx.sensitive:
        rep.add(lv, 5, FLOWS_FILE, "dự án có giao dịch nhạy cảm (Hồ sơ quy mô) nên phải vẽ luồng bảo vệ nó — "
                "'Không áp dụng' chỉ dùng khi không có giao dịch nhạy cảm")
    elif not ctx.flows and not s2.na_in(text):
        rep.add(lv, 5, FLOWS_FILE, "chưa có mục '## Luồng N — …' nào với sequenceDiagram — không có luồng nào qua bộ lọc "
                "thì ghi 'Không áp dụng: <lý do>'")
    for flow in ctx.flows.values():
        blocks = [b for b in s1.mermaid_blocks(flow.text) if b.kind == "sequenceDiagram"]
        at0 = f"{FLOWS_FILE}:{flow.line}"
        if "{{" in flow.heading:
            continue
        if not blocks:
            rep.add(lv, 5, at0, f"Luồng {flow.number}: chưa có sequenceDiagram")
            continue
        check_sequence(ctx, flow, blocks[0], flow.line)
        if s2.find(s2.tables(flow.text), "Thuật ngữ", "Loại") is None:
            rep.add(lv, 5, at0, f"Luồng {flow.number}: thiếu bảng Từ điển Tầng 3 (Thuật ngữ, Loại, Định nghĩa / giá trị, Trỏ về tầng trên) dưới sơ đồ")
    # Tầng 3 (dưới luồng và bảng Tham số kỹ thuật chung) không định nghĩa lại thuật ngữ Tầng 1–2
    for t in s2.tables(text):
        tc = s2.col(t, "Thuật ngữ")
        if tc is None or s2.col(t, "Loại") is None:
            continue
        for line, cells in t.rows:
            term = s1.strip_tags(s2.cell(cells, tc)).strip("` ")
            if term in ctx.terms:
                rep.add(lv, 5, f"{FLOWS_FILE}:{line}", f"'{term}' đã có ở Từ điển Tầng 1–2 — Tầng 3 không định nghĩa lại; trỏ về nó ở cột 'Trỏ về tầng trên'")


def check_sequence(ctx: Ctx, flow: Flow, block: s1.Block, offset: int) -> None:
    rep, lv = ctx.rep, ctx.level("4.3")
    at = lambda no: f"{FLOWS_FILE}:{no + offset}"  # noqa: E731
    stack: list[list] = []  # [loại khối, dòng, đã có Note TX, schema của TX hay None]
    ports: set[str] = set()
    repo_schema: dict[str, str] = {}  # participant id → schema
    for no, line in block.lines[s1.first_content_index(block) + 1:]:
        s = line.strip()
        if not s or s.startswith("%%") or s == "autonumber":
            continue
        m = SEQ_PARTICIPANT_RE.match(s)
        if m:
            label = (m.group("label") or m.group("id")).strip()
            name = label.split()[0].split("(")[0]
            flow.participants[m.group("id")] = label
            if "{{" in label:
                continue
            if not name.endswith(ROLE_SUFFIXES):
                rep.fail(5, at(no), f"Luồng {flow.number}: participant '{name}' phải mang một trong các hậu tố {', '.join(ROLE_SUFFIXES)}")
            if name.endswith("Repo"):
                sch = re.search(r"\(([^)]+)\)", label)
                if not sch:
                    rep.add(lv, 5, at(no), f"Luồng {flow.number}: nhãn '{label}' phải ghi schema trong ngoặc, ví dụ '{name} (<schema>)'")
                else:
                    store = sch.group(1).strip()
                    repo_schema[m.group("id")] = store
                    if ctx.schemas and store not in ctx.schemas and not ctx.mentioned_in_adr(store):
                        rep.add(lv, 5, at(no), f"Luồng {flow.number}: '{store}' của '{name}' không phải schema trên 04-data.md, "
                                "cũng không phải kho phụ trợ có ADR")
            if name.endswith("Port"):
                ports.add(m.group("id"))
            continue
        if SEQ_OPEN_RE.match(s):
            stack.append([s.split()[0], no, False, None])
            continue
        if s == "end":
            if stack:
                kind, start, has_tx, _ = stack.pop()
                if kind == "rect" and not has_tx:
                    rep.warn(5, at(start), f"Luồng {flow.number}: khung rect nên mở đầu bằng 'Note over …: TX n (<schema>) — …'")
            continue
        m = SEQ_NOTE_RE.match(s)
        if m:
            if stack and stack[-1][0] == "rect" and re.search(r"\bTX\b", m.group("text")):
                stack[-1][2] = True
                stack[-1][3] = tx_schemas(ctx, flow, m.group("text"), at(no), lv)
            continue
        if re.search(r"_<br\s*/?>|<br\s*/?>_", s):
            rep.add(lv, 5, at(no), f"Luồng {flow.number}: mã bị ngắt giữa chừng bởi <br/> — mỗi mã lỗi nằm trọn một dòng")
        if ";" in s and (SEQ_MSG_RE.match(s) or SEQ_NOTE_RE.match(s)):
            rep.fail(5, at(no), f"Luồng {flow.number}: dấu ';' trong nhãn — Mermaid coi là xuống dòng, sơ đồ lỗi cú pháp; dùng dấu phẩy")
        m = SEQ_MSG_RE.match(s)
        if m and any(e[0] == "rect" for e in stack):
            if m.group("a") in ports or m.group("b") in ports:
                rep.fail(5, at(no), f"Luồng {flow.number}: lời gọi tới cổng đối tác nằm trong khung giao dịch (rect) — đóng giao dịch trước khi gọi mạng")
        if m:
            rect = next((e for e in reversed(stack) if e[0] == "rect"), None)
            allowed = rect[3] if rect else None
            if TX_LABEL_RE.search(m.group("text")):  # giao dịch một câu lệnh ghi trên nhãn mũi tên
                allowed = tx_schemas(ctx, flow, m.group("text"), at(no), lv)
            target = repo_schema.get(m.group("b"))
            if allowed and target in ctx.schemas and target not in allowed:
                rep.add(lv, 5, at(no), f"Luồng {flow.number}: {flow.participants.get(m.group('b'), m.group('b'))} thuộc schema '{target}' "
                        f"nhưng giao dịch ghi ({' + '.join(sorted(allowed))}) — sửa nhãn TX hay tách giao dịch")
    count = len([p for p in flow.participants.values() if "{{" not in p])
    if count > 7:
        rep.warn(5, f"{FLOWS_FILE}:{flow.line}", f"Luồng {flow.number}: {count} participant — giữ 4–7 cột cho dễ đọc")


def tx_schemas(ctx: Ctx, flow: Flow, text: str, where: str, lv: str | None) -> set[str] | None:
    """Schema ghi trên nhãn 'TX n (a + b, ADR-xx)'; nhiều schema thì phải có ADR có thật."""
    m = TX_LABEL_RE.search(text)
    if not m or "{{" in m.group("inner"):
        return None
    inner = m.group("inner")
    head = ADR_CODE_RE.sub("", inner).replace(",", " ")
    schemas = {x.strip().lower() for x in head.split("+") if x.strip()}
    schemas = {x.split()[0] for x in schemas}
    if len(schemas) > 1:
        codes = ADR_CODE_RE.findall(inner)
        if not codes:
            rep_ = ctx.rep
            rep_.add(lv, 5, where, f"Luồng {flow.number}: giao dịch xuyên schema ({' + '.join(sorted(schemas))}) phải ghi mã ADR đã chốt nó, "
                     "dạng 'TX n (a + b, ADR-xx)'")
        for code in codes:
            if ctx.adr_codes and code not in ctx.adr_codes:
                ctx.rep.add(lv, 5, where, f"Luồng {flow.number}: {code} trên nhãn giao dịch không có trong adr.md")
            elif code in ctx.adr_text:
                missing = [x for x in sorted(schemas) if not re.search(rf"(?i)\b{re.escape(x)}\b", ctx.adr_text[code])]
                if missing:
                    ctx.rep.add(lv, 5, where, f"Luồng {flow.number}: {code} không nhắc schema {', '.join(missing)} — "
                                "nhãn giao dịch xuyên schema phải trỏ ADR chốt đúng giao dịch đó")
    if ctx.schemas and not schemas & set(ctx.schemas):
        return None
    return schemas


def check_concurrency(ctx: Ctx, text: str) -> None:
    rep, lv = ctx.rep, ctx.level("4.3")
    if re.search(r"(?i)sqlite", ctx.dbms):
        for no, line in enumerate(text.splitlines(), 1):
            m = re.search(r"(?i)FOR UPDATE|SKIP LOCKED", line)
            if m and "{{" not in line:
                rep.add(lv, 6, f"{FLOWS_FILE}:{no}", f"SQLite không có '{m.group(0)}' — khóa cả CSDL bằng 'BEGIN IMMEDIATE', "
                        "một tiến trình ghi (step-4 mục 6)")
    t = s2.find(s2.tables(text), "Bài toán", "Cơ chế")
    if t is None and s2.na_in(s2.section_like(text, "Kiểm soát đồng thời")):
        if ctx.sensitive:
            rep.add(lv, 6, FLOWS_FILE, "dự án có giao dịch nhạy cảm (Hồ sơ quy mô) nên phải có bảng 'Kiểm soát đồng thời' — "
                    "'Không áp dụng' chỉ dùng khi không có giao dịch nhạy cảm")
        return
    if t is None:
        rep.add(lv, 6, FLOWS_FILE, "thiếu bảng 'Kiểm soát đồng thời' (cột Bài toán, Cơ chế, Luồng, Bảng & cột)")
        return
    mc, fc, tc = s2.col(t, "Cơ chế"), s2.col(t, "Luồng"), s2.col(t, "Bảng")
    for line, cells in t.rows:
        mech, flows, target = s2.cell(cells, mc), s2.cell(cells, fc), s2.cell(cells, tc)
        if "{{" in mech + target:
            continue
        at = f"{FLOWS_FILE}:{line}"
        for n in FLOW_REF_RE.findall(flows):
            if int(n) not in ctx.flows:
                rep.add(lv, 6, at, f"trỏ tới Luồng {n} nhưng 04-flows.md chưa có luồng đó")
        if re.search(r"(?i)lạc quan|optimistic|\bversion\b", mech + " " + target):
            refs = re.findall(r"\b([a-z][a-z0-9_]*)\.([a-z][a-z0-9_]*)(?:\.version)?\b", target)
            if not refs:
                rep.add(lv, 6, at, "dòng khóa lạc quan phải ghi bảng dạng schema.bảng.version ở cột Bảng & cột")
            for schema, name in refs:
                table = ctx.table(f"{schema}.{name}")
                if table is None:
                    if schema in ctx.schemas:
                        rep.fail(6, at, f"'{schema}.{name}' không phải bảng nào trên erDiagram Chặng 3")
                elif not table.has("version"):
                    rep.add(lv, 6, at, f"{schema}.{name} dùng khóa lạc quan nhưng chưa có cột version trên erDiagram Chặng 3 — bổ sung ngược về 4.1")


# ---------------------------------------------------------------- criterion 8–9: 04-errors.md
def check_errors(ctx: Ctx, text: str) -> None:
    rep, lv = ctx.rep, ctx.level("4.4")
    envelope = next((d for _, d in json_blocks(text) if isinstance(d, dict) and "error_code" in d), None)
    if envelope is None:
        rep.add(lv, 8, ERRORS_FILE, "thiếu khối json Vỏ lỗi thống nhất (error_code, message, retryable, retry_after_ms, trace_id, field_errors)")
    else:
        missing = [k for k in ERROR_ENVELOPE_KEYS if k not in envelope]
        if missing:
            rep.add(lv, 8, ERRORS_FILE, f"vỏ lỗi thiếu {', '.join(missing)}")
    tabs = s2.tables(text)
    t6a, t6b = s2.find(tabs, "Trường", "Quy tắc"), s2.find(tabs, "Mã lỗi", "Retryable")
    if t6a is None and s2.na_in(s2.section_like(text, "6A")):
        pass
    elif t6a is None:
        rep.add(lv, 8, ERRORS_FILE, "thiếu Bảng 6A — kiểm thực đầu vào (Hợp đồng nguồn, Trường / header, Quy tắc, Mã lỗi)")
    else:
        mc = s2.col(t6a, "Mã lỗi")
        for line, cells in t6a.rows:
            code = s2.cell(cells, mc)
            if "{{" in code:
                continue
            # Bất biến một trường mà tầng 1 chặn hết (amount > 0…): ô Quy tắc ghi mã INV-* là đủ vết.
            ctx.inv_val.update(INV_CODE_RE.findall(" ".join(cells)))
            at = f"{ERRORS_FILE}:{line}"
            if not code.startswith("VAL_"):
                rep.fail(8, at, f"Bảng 6A chỉ chứa mã VAL_* (đang là '{code}')")
            if code in ctx.error_codes:
                rep.fail(8, at, f"mã {code} xuất hiện hai lần trong tài liệu mã lỗi")
            ctx.error_codes[code] = "6A"
    if t6b is None and s2.na_in(s2.section_like(text, "6B")):
        return
    if t6b is None:
        rep.add(lv, 8, ERRORS_FILE, "thiếu Bảng 6B — mã lỗi nghiệp vụ & kỹ thuật (Mã lỗi, Tầng & vết nguồn, Mã biên, Retryable, Trạng thái để lại dưới DB)")
        return
    cc, tc, rc, sc = s2.col(t6b, "Mã lỗi"), s2.col(t6b, "Tầng"), s2.col(t6b, "Retryable"), s2.col(t6b, "Trạng thái")
    bc = s2.col(t6b, "Mã biên")
    traced: set[str] = set()
    for line, cells in t6b.rows:
        code = s2.cell(cells, cc)
        if "{{" in code:
            continue
        at = f"{ERRORS_FILE}:{line}"
        if code.startswith("VAL_"):
            rep.fail(8, at, f"{code}: mã VAL_* thuộc Bảng 6A, không nằm ở 6B")
        elif not re.fullmatch(r"(DOM|TECH|EXT)_[A-Z0-9]+(?:_[A-Z0-9]+)*", code):
            rep.fail(8, at, f"mã '{code}' phải là UPPER_SNAKE_CASE mở đầu DOM_, TECH_ hay EXT_")
        if code in ctx.error_codes:
            rep.fail(8, at, f"mã {code} xuất hiện hai lần trong tài liệu mã lỗi")
        ctx.error_codes[code] = "6B"
        retry = s2.cell(cells, rc)
        if retry not in RETRYABLE:
            rep.fail(8, at, f"{code}: Retryable '{retry}' phải là {', '.join(RETRYABLE)}")
        if not s2.cell(cells, sc):
            rep.add(lv, 8, at, f"{code}: ô 'Trạng thái để lại dưới DB' trống")
        boundary = s2.cell(cells, bc)
        if code.startswith("EXT_") and "TIMEOUT" in code and re.search(r"\b500\b", boundary):
            rep.fail(8, at, f"{code}: đối tác hết thời gian chờ không bao giờ trả 500 — 202 kèm trạng thái chờ tra soát (hay 503 khi lời gọi không để lại gì ở đối tác)")
        for std, want_code, want_retry in STANDARD_TECH:
            if code == std and (want_code not in boundary or retry != want_retry):
                rep.fail(8, at, f"{code}: mã chuẩn của mục 7 — mã biên {want_code}, Retryable {want_retry}")
        source = cells[tc] if tc is not None and tc < len(cells) else ""
        if code.startswith("DOM_"):
            traced.update(INV_CODE_RE.findall(source))
    for inv, src in ctx.invariants.items():
        if inv not in traced and inv not in ctx.inv_exempt and inv not in ctx.inv_val:
            rep.add(lv, 9, src, f"{inv} chưa có mã DOM_* nào ở Bảng 6B trỏ về nó (cột Tầng & vết nguồn), hay dòng 6A "
                    "nào ghi nó ở ô Quy tắc (bất biến một trường tầng 1 chặn hết)")


def check_sync(ctx: Ctx, hooks: dict[str, list[str]], flows_text: str) -> None:
    rep, lv = ctx.rep, ctx.level("4.4")
    if not ctx.error_codes:
        return
    used: set[str] = set()
    for cid, codes in hooks.items():
        for code in codes:
            used.add(code)
            if code not in ctx.error_codes:
                rep.add(lv, 9, CONTRACTS_FILE, f"{cid}: Error Hooks có {code} nhưng 04-errors.md chưa định nghĩa mã này")
    for no, line in enumerate(flows_text.splitlines(), 1):
        for code in ERROR_CODE_RE.findall(line):
            used.add(code)
            if code not in ctx.error_codes:
                rep.add(lv, 9, f"{FLOWS_FILE}:{no}", f"{code} trên luồng nhưng 04-errors.md chưa định nghĩa mã này")
    for code, where in ctx.error_codes.items():
        if code not in used:
            rep.add(lv, 9, ERRORS_FILE, f"{code} ({where}) không xuất hiện ở Error Hooks hay luồng nào — mã mồ côi: dùng nó hay xóa")


# ---------------------------------------------------------------- criterion 10: câu hỏi treo, bàn giao
def check_closure(ctx: Ctx, oq_text: str, state_text: str) -> None:
    rep = ctx.rep
    t = s2.find(s2.tables(oq_text), "Mã")
    if t is not None:
        stc, chc = s2.col(t, "Trạng thái"), s2.col(t, "Chặng")
        closed_44 = ctx.sub.get("4.4") == "Đã chốt"
        fixed_wording = False
        for line, cells in t.rows:
            qid, status, stage = s1.clean_cell(cells[0]), s2.cell(cells, stc), s2.cell(cells, chc)
            at = f"{OQ_FILE}:{line}"
            if status.startswith("Hoãn") and not re.search(r"Hoãn\s*(?:\(Claude đề xuất\)\s*)?[—-]\s*\S", status):
                rep.fail(10, at, f"{qid}: 'Hoãn' phải kèm lý do, dạng 'Hoãn — <lý do>'")
            if status == "Mở" and (ctx.gate or closed_44):
                rep.fail(10, at, f"{qid}: còn 'Mở' — đóng sổ là việc cuối của 4.4: giải quyết, hay người dùng chọn mở lại bước đó, "
                         "sửa chữ, hoặc Hoãn")
            elif status == "Mở" and re.search(r"Bước\s*4\b", stage):
                subs = re.findall(r"\b4\.[1-4]\b", stage)
                done = [sub for sub in subs if ctx.sub.get(sub) == "Đã chốt"]
                if done:
                    rep.warn(10, at, f"{qid}: chặng {done[0]} đã chốt mà câu còn 'Mở' — đóng nó khi chốt bước con giải nó")
                elif not subs and ctx.sub.get("4.3") == "Đã chốt":
                    rep.warn(10, at, f"{qid}: câu chặng Bước 4 còn 'Mở' mà không ghi bước con — ghi 'Bước 4 (4.x)' ở cột Chặng "
                             "và đóng nó khi bước con đó chốt")
            elif status == "Mở" and re.search(r"Bước\s*[123]\b", stage) and ctx.sub.get("4.1", "Chưa làm") != "Chưa làm":
                rep.warn(10, at, f"{qid}: câu chặng {re.search(r'Bước\s*[123]', stage).group(0)} còn 'Mở' — hỏi người dùng ở cuối 4.4: "
                         "mở lại bước đó, sửa chữ, hay Hoãn")
            if (status.startswith("Đã giải quyết") and re.search(r"Bước\s*4\b", stage)
                    and not re.search(r"0?4-[a-z]+\.md|adr\.md|OQ-\d+", status)):
                rep.warn(10, at, f"{qid}: câu chặng Bước 4 đã đóng nên trỏ tới chỗ giải quyết (04-*.md hay adr.md)")
            if status.startswith("Đã giải quyết"):
                for bad in dead_pointers(ctx, status):
                    rep.add(ctx.level("4.4"), 10, at, f"{qid}: trỏ tới {bad} nhưng chỗ đó không có")
            if "sửa chữ" in status.lower():
                fixed_wording = True
        ids = sorted(int(x) for x in re.findall(r"^\|\s*`?OQ-(\d+)`?\s*\|", oq_text, re.MULTILINE))
        gaps = [n for n in range(1, ids[-1] + 1) if n not in ids] if ids else []
        if gaps:
            rep.warn(10, OQ_FILE, f"dãy mã câu hỏi treo thiếu {', '.join(f'OQ-{n:02d}' for n in gaps)} — không xóa dòng, không bỏ số")
        if fixed_wording and not re.search(r"(?i)sửa chữ", s2.section(state_text, "Nhật ký cổng duyệt")):
            rep.add(ctx.level("4.4"), 10, STATE_FILE, "có câu treo đóng bằng 'sửa chữ' nhưng Nhật ký cổng duyệt chưa có dòng 'Sửa chữ Bước N'")
    approved = ctx.steps.get("4", ("", 0))[0].startswith("Đã duyệt")
    handoff = s2.section(state_text, "Bàn giao lập trình")
    if approved and not handoff:
        rep.fail(10, STATE_FILE, "Bước 4 đã duyệt nhưng README.md chưa có mục '## Bàn giao lập trình' (mẫu README-handoff.md)")
    if approved:
        check_glossary_rule(ctx, handoff)
    if handoff:
        for name in (DATA_FILE, CONTRACTS_FILE, FLOWS_FILE, ERRORS_FILE, ADR_FILE):
            if name not in handoff and not (name in rep.parts and name[:-3] + "/" in handoff):
                rep.warn(10, STATE_FILE, f"mục Bàn giao lập trình chưa liệt kê {name} trong thứ tự đọc")
        for code, decision in ctx.adr_codes.items():
            if "Thay bởi" in decision:
                continue
            if code not in handoff:
                rep.warn(10, STATE_FILE, f"mục Bàn giao lập trình chưa liệt kê ràng buộc của {code}")


RULE_START, RULE_END = "software-design:luat-tu-dien:bat-dau", "software-design:luat-tu-dien:ket-thuc"
SYNC_START, SYNC_END = "software-design:dong-bo:bat-dau", "software-design:dong-bo:ket-thuc"


def check_glossary_rule(ctx: Ctx, handoff: str) -> None:
    """Sau khi duyệt: mục bàn giao trỏ tới luật dùng từ điển; CLAUDE.md ở gốc dự án có khối luật."""
    rep = ctx.rep
    if handoff and not re.search(r"(?i)luật dùng từ điển", handoff):
        rep.fail(10, STATE_FILE, "mục Bàn giao lập trình chưa có dòng 'Luật dùng từ điển khi triển khai' trỏ tới CLAUDE.md")
    if handoff and not re.search(r"(?i)luật giữ thiết kế đồng bộ", handoff):
        rep.fail(10, STATE_FILE, "mục Bàn giao lập trình chưa có dòng 'Luật giữ thiết kế đồng bộ khi triển khai' trỏ tới CLAUDE.md")
    here = ctx.directory.resolve()
    if not (here.name == "design" and here.parent.name == "docs"):
        return  # không đoán được gốc dự án: Claude tự xét CLAUDE.md
    path = here.parent.parent / "CLAUDE.md"
    text = path.read_text(encoding="utf-8") if path.exists() else ""
    for (a, b), what, tpl in (((RULE_START, RULE_END), "luật dùng từ điển", "CLAUDE-glossary-rule.md"),
                              ((SYNC_START, SYNC_END), "luật giữ thiết kế đồng bộ", "CLAUDE-design-sync-rule.md")):
        start, end = text.find(a), text.find(b)
        if start < 0 or end < start:
            rep.fail(10, str(path), f"Bước 4 đã duyệt nhưng CLAUDE.md ở gốc dự án chưa có khối {what} (mẫu {tpl})")
        elif "{{" in text[start:end]:
            rep.fail(10, str(path), f"khối {what} trong CLAUDE.md còn chỗ trống {{{{…}}}} — thay bằng đường dẫn thư mục tài liệu")


PART_RE = r"(?:\.md|/[\w.-]+\.md)"  # 04-data.md hay, khi chia theo thư mục, 04-data/<file>.md


def dead_pointers(ctx: Ctx, status: str) -> list[str]:
    """Con trỏ 04-flows.md: Luồng N, 04-contracts.md: C-xx, 04-data.md: schema.bảng không có thật."""
    bad = []
    for m in re.finditer(rf"04-flows{PART_RE}\s*:\s*Luồng\s+(\d+)", status):
        if ctx.flows and int(m.group(1)) not in ctx.flows:
            bad.append(f"Luồng {m.group(1)}")
    for m in re.finditer(rf"04-contracts{PART_RE}\s*:\s*`?(C-\d{{2,}})", status):
        if ctx.contract_ids and m.group(1) not in ctx.contract_ids:
            bad.append(m.group(1))
    for m in re.finditer(rf"04-data{PART_RE}\s*:\s*`?([a-z][a-z0-9_]*)\.([a-z][a-z0-9_]*)", status):
        if m.group(1) in ctx.schemas and ctx.table(f"{m.group(1)}.{m.group(2)}") is None:
            bad.append(f"{m.group(1)}.{m.group(2)}")
    return bad


# ---------------------------------------------------------------- criterion 11: khác
STEP4_ADR_RE = re.compile(r"^\|\s*`?ADR-\d+`?\s*\|\s*4\.")


def check_common(ctx: Ctx, texts: dict[str, str], oq_text: str = "", adr_text: str = "") -> None:
    rep = ctx.rep
    s4 = ctx.steps.get("4", ("", 0))
    s3_status = ctx.steps.get("3", ("", 0))
    approved = s4[0].startswith("Đã duyệt")
    file_sub = {CONTRACTS_FILE: "4.2", FLOWS_FILE: "4.3", ERRORS_FILE: "4.4"}
    pending: dict[tuple[str, str], list[int]] = {}
    for name, text in texts.items():
        heading = ""
        for no, line in enumerate(text.splitlines(), 1):
            if line.startswith("#"):
                heading = line.lower()
            for m in s1.PLACEHOLDER_RE.finditer(line):
                sub = file_sub.get(name, "4.1")
                if name == DATA_FILE and any(k in heading for k, _ in DATA_SECTION_SUB):
                    sub = "4.3"
                level = ctx.level(sub)
                if level == "WARN":
                    pending.setdefault((name, sub), []).append(no)
                else:
                    rep.add(level, 11, f"{name}:{no}", f"chỗ trống của file mẫu chưa điền ({sub}): {m.group(0)}")
            if s1.ASSUMPTION_RE.search(line):
                rep.warn(11, f"{name}:{no}", "còn [Giả định] — hỏi người dùng hoặc được họ chấp nhận để lại")
            if s1.KEPT_ASSUMPTION_RE.search(line):
                rep.info(11, f"{name}:{no}", s1.KEPT_MSG)
            if s1.PROPOSAL_RE.search(line):
                if approved:
                    rep.warn(11, f"{name}:{no}", "Bước 4 đã duyệt nhưng còn nhãn (Claude đề xuất) — bỏ nhãn, ghi vào Ghi chú của dòng Duyệt")
                else:
                    rep.info(11, f"{name}:{no}", "điểm chốt theo đề xuất của Claude — liệt kê ở cổng duyệt")
        for block in s1.mermaid_blocks(text):
            if block.kind in ("classDiagram", "C4Component") or block.kind.startswith("C4Component"):
                rep.fail(11, f"{name}:{block.lines[0][0]}", f"{block.kind} không dùng ở Bước 4 (lát cắt theo lớp để Claude tự đọc từ code)")
        for lang, start, lines in code_blocks(text):
            if lang in ("yaml", "yml") and any(re.match(r"^\s*openapi\s*:", l) for _, l in lines):
                rep.warn(11, f"{name}:{start}", "OpenAPI YAML dài không thuộc Bước 4 — dùng bảng chỉ mục hợp đồng và khối chữ ký")
    for name, text in texts.items():
        for no, line in enumerate(text.splitlines(), 1):
            for code in ADR_CODE_RE.findall(line):
                if ctx.adr_codes and code not in ctx.adr_codes:
                    rep.fail(11, f"{name}:{no}", f"{code} không có trong adr.md")
    for no, line in enumerate(adr_text.splitlines(), 1):
        if STEP4_ADR_RE.match(line) and s1.PROPOSAL_RE.search(line):
            if approved:
                rep.warn(11, f"{ADR_FILE}:{no}", "Bước 4 đã duyệt nhưng còn nhãn (Claude đề xuất) — bỏ nhãn, ghi vào Ghi chú của dòng Duyệt")
            else:
                rep.info(11, f"{ADR_FILE}:{no}", "điểm chốt theo đề xuất của Claude — liệt kê ở cổng duyệt")
    for no, line in enumerate(oq_text.splitlines(), 1):
        if s1.PROPOSAL_RE.search(line):
            if approved:
                rep.warn(11, f"{OQ_FILE}:{no}", "Bước 4 đã duyệt nhưng còn nhãn (Claude đề xuất) — bỏ nhãn, ghi vào Ghi chú của dòng Duyệt")
            else:
                rep.info(11, f"{OQ_FILE}:{no}", "điểm chốt theo đề xuất của Claude — liệt kê ở cổng duyệt")
    for (name, sub), lines in pending.items():
        rep.warn(11, f"{name}:{lines[0]}", f"bước con {sub} đang làm: còn {len(lines)} chỗ trống của file mẫu "
                 f"(dòng {', '.join(map(str, sorted(set(lines))[:8]))}{'…' if len(set(lines)) > 8 else ''}) — điền hay xóa trước khi chốt {sub}")
    if ctx.tier == "Gọn" and s3_status[0] == "Chờ duyệt":
        pass  # hạng Gọn: Bước 3 chờ duyệt chung một cổng với Bước 4 (foundations.md mục 8)
    elif not s3_status[0].startswith("Đã duyệt") and s4[0] == "Cần rà lại":
        rep.info(11, f"{STATE_FILE}:{s3_status[1]}", f"Bước 3 đang '{s3_status[0]}' — rà lại Bước 4 sau khi Bước 3 duyệt lại")
    elif not s3_status[0].startswith("Đã duyệt"):
        rep.fail(11, f"{STATE_FILE}:{s3_status[1]}", f"Bước 3 đang '{s3_status[0] or '(không rõ)'}' — chỉ làm Bước 4 khi Bước 3 đã duyệt")
    if ctx.gate and not (s4[0] in ("Chờ duyệt", "Cần rà lại") or approved):
        rep.warn(11, f"{STATE_FILE}:{s4[1]}", f"đang xin duyệt nhưng Bước 4 là '{s4[0]}' — đặt 'Chờ duyệt' trước khi trình")
    if ctx.sub.get("4.1", "Chưa làm") != "Chưa làm" and re.search(r"Ràng buộc xuống Bước 4\s*\|", adr_text):
        rep.add(ctx.level("4.1"), 11, ADR_FILE, "tiêu đề cột cuối của adr.md còn 'Ràng buộc xuống Bước 4' — đổi thành "
                "'Ràng buộc xuống Bước 4 & code' khi vào Bước 4")
    if (ctx.gate or s4[0] == "Chờ duyệt" or approved) and ctx.sub.get("4.4", "Chưa làm") != "Đã chốt":
        rep.add("FAIL" if ctx.gate or approved else "WARN", 11, STATE_FILE,
                f"xin duyệt khi 4.4 đang '{ctx.sub.get('4.4', 'Chưa làm')}' — đóng sổ câu hỏi treo, đặt 4.4 'Đã chốt' trước khi ghi 'Chờ duyệt'")
    rep3, code = s3.run(ctx.directory)
    if code == 2:
        rep.fail(11, ARCH_FILE, "thiếu tài liệu Bước 3")
    elif rep3.count("FAIL"):
        rep.fail(11, ARCH_FILE, f"tài liệu Bước 3 không còn đạt script kiểm Bước 3 ({rep3.count('FAIL')} FAIL) — chạy check_step3.py để xem")
    elif rep3.count("WARN"):
        rep.info(11, ARCH_FILE, f"tài liệu Bước 3 còn {rep3.count('WARN')} WARN — chạy check_step3.py để xem")
    if code != 2:
        for issue in (i for items in rep3.issues.values() for i in items):
            if issue.level == "INFO" and "Bước 2" in issue.msg and "WARN" in issue.msg:
                rep.info(11, issue.where, issue.msg)


# ---------------------------------------------------------------- main
SPLITTABLE = (DATA_FILE, CONTRACTS_FILE, FLOWS_FILE, ERRORS_FILE)


def split_parts(directory: Path, name: str) -> list[Path]:
    """File con của một tài liệu Bước 4 chia theo thư mục (04-data/*.md…), theo thứ tự tên; rỗng nếu không chia."""
    folder = directory / name[:-3]
    if (directory / name).exists() or not folder.is_dir():
        return []
    return sorted(folder.glob("*.md"))


def read_doc(directory: Path, name: str, rep: Report) -> str:
    """Đọc một tài liệu Bước 4; chia theo thư mục thì ghép các file con, ghi mốc dòng để báo đúng file con."""
    parts = split_parts(directory, name)
    if not parts:
        return (directory / name).read_text(encoding="utf-8")
    chunks, segments, start = [], [], 1
    for path in parts:
        text = path.read_text(encoding="utf-8")
        if not text.endswith("\n"):
            text += "\n"
        count = text.count("\n")
        segments.append((start, path.relative_to(directory).as_posix(), count))
        chunks.append(text)
        start += count
    rep.parts[name] = segments
    return "".join(chunks)


REQUIRED = [DATA_FILE, CONTRACTS_FILE, FLOWS_FILE, ERRORS_FILE, ADR_FILE, STATE_FILE, OQ_FILE, ARCH_FILE,
            CONTEXT_FILE]


def run(directory: Path, gate: bool = False) -> tuple[Report, int]:
    rep = Report()
    rep.missing = [n for n in REQUIRED if not (directory / n).exists() and not split_parts(directory, n)]
    if rep.missing:
        return rep, 2
    texts = {n: s2.blank_comments(read_doc(directory, n, rep)) for n in REQUIRED}
    ctx = Ctx(directory, gate, rep)
    load_progress(ctx, texts[STATE_FILE])
    load_architecture(ctx, texts[ARCH_FILE])
    load_domains(ctx)
    load_context(ctx, texts[CONTEXT_FILE])
    load_adr(ctx, texts[ADR_FILE])
    load_terms(ctx)
    import scale
    profile = scale.read_profile(directory)
    ctx.sensitive, ctx.tier = profile.effective_sensitive, profile.effective_tier
    conv = s2.find(s2.tables(texts[DATA_FILE]), "Quy ước", "Giá trị")
    if conv is not None:
        for _, cells in conv.rows:
            if "hệ quản trị" in s2.cell(cells, 0).lower():
                ctx.dbms = s2.cell(cells, 1)
    load_flows(ctx, texts[FLOWS_FILE])
    ctx.contract_ids = set(re.findall(r"^\|\s*`?(C-\d{2,})`?\s*\|", texts[CONTRACTS_FILE], re.MULTILINE))
    check_data(ctx, texts[DATA_FILE])
    check_seeds(ctx, texts[DATA_FILE])
    check_invariants(ctx, texts[DATA_FILE], texts[FLOWS_FILE])
    hooks = check_contracts(ctx, texts[CONTRACTS_FILE])
    check_flows(ctx, texts[FLOWS_FILE])
    check_concurrency(ctx, texts[FLOWS_FILE])
    check_indexes(ctx, texts[DATA_FILE])
    check_errors(ctx, texts[ERRORS_FILE])
    check_sync(ctx, hooks, texts[FLOWS_FILE])
    check_closure(ctx, texts[OQ_FILE], texts[STATE_FILE])
    check_common(ctx, {n: texts[n] for n in (DATA_FILE, CONTRACTS_FILE, FLOWS_FILE, ERRORS_FILE)}, texts[OQ_FILE],
                 texts[ADR_FILE])
    s1.add_scale_findings(rep, 11, directory, gate)
    return rep, 1 if rep.count("FAIL") else 0


def print_report(directory: Path, rep: Report, mode: str) -> None:
    print(f"Kiểm tra Bước 4 — {directory}{mode}\n")
    for crit, title in CRITERIA.items():
        label = f"{crit}." if crit <= 10 else "–"
        print(f"[{rep.status(crit)}] {label} {title}")
        for issue in rep.issues[crit]:
            print(f"       {issue.level} {issue.where}  {issue.msg}")
        if crit in MANUAL:
            print(f"       Claude tự xét (script không kiểm, PASS ở trên không tính phần này): {MANUAL[crit]}")
    info = sum(1 for i in rep.issues[11] if i.level == "INFO" and "đề xuất của Claude" in i.msg)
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
