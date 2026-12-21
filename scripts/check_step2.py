#!/usr/bin/env python3
"""Kiểm phần đo được của checklist 10 tiêu chí Bước 2 (skill software-design).

Dùng:   python check_step2.py [thư mục tài liệu] [--map-gate | --gate]   (mặc định: docs/design)
        --map-gate: lúc xin duyệt bản đồ vùng (Mục 1).
        --gate:     lúc xin duyệt cuối Bước 2.
Đọc:    02-domains.md, domains/*.md, glossary.md, open-questions.md, README.md
In:     PASS / FAIL / WARN cho từng tiêu chí, kèm file:dòng; INFO không ảnh hưởng kết quả.
Mã thoát: 0 = không có FAIL, 1 = còn FAIL, 2 = thiếu file bắt buộc.

Độ chặt theo tiến độ (mục "Tiến độ Bước 2" trong README.md): vùng "Chưa làm" chỉ bị kiểm cú pháp
và vết; vùng "Đang làm" thiếu phần bắt buộc thì WARN; vùng "Đã khóa" (hoặc khi chạy --gate) thì FAIL.
Script chỉ kiểm phần cơ học; phần cần hiểu nghĩa được in dưới dạng "Claude tự xét".
"""
from __future__ import annotations

import re
import sys
from dataclasses import dataclass, field
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import check_step1 as s1  # noqa: E402

DOMAINS_FILE = "02-domains.md"
DOMAINS_DIR = "domains"
GLOSSARY_FILE = s1.GLOSSARY_FILE
OQ_FILE = s1.OQ_FILE
STATE_FILE = s1.STATE_FILE

ROLES = ("Core", "Supporting", "Generic")
TIER2_KINDS = {"Entity (Nhóm 1)", "Entity (Nhóm 2)", "Derived Formula", "Domain Policy", "Domain Concept"}
LOGIC_TYPES = {"id", "string", "text", "int", "decimal", "money", "boolean", "date", "datetime", "enum"}
TECH_COLUMNS = {"created_at", "updated_at", "deleted_at", "created_by", "updated_by", "deleted_by",
                "version", "row_version", "lock_version", "is_deleted", "etag"}
TECH_LANE_RE = re.compile(
    r"(?i)\b(front[\s-]?end|back[\s-]?end|database|db|queue|api|server|cache|worker|ui|giao diện|"
    r"cơ sở dữ liệu|máy chủ|hàng đợi|web app|mobile app|microservices?|service layer)\b")
TECH_TEXT_RE = re.compile(
    r"(?i)\b(postgre(?:s|sql)|mysql|mongodb|redis|kafka|rabbitmq|elasticsearch|kubernetes|docker|"
    r"microservices?|monolith|rest(?:ful)? api|grpc|graphql|select for update|distributed lock|"
    r"outbox|idempotency|message queue|cron job|polling|webhook)\b")
MAP_STATUS_RE = re.compile(r"^(Đang làm|Chờ duyệt|Đã duyệt \(\d{4}-\d{2}-\d{2}\)|Không áp dụng(?:\s*[—-].*)?)$")
DOMAIN_STATUS_RE = re.compile(r"^(Chưa làm|Đang làm — Nhịp [123]|Chờ xác nhận khóa|Đã khóa)$")
MAP_LINE_RE = re.compile(r"^\s*Bản đồ vùng \(Mục 1\):\s*(?P<value>.+?)\s*$", re.MULTILINE)
CYCLE_ACK_RE = re.compile(r"Vòng phụ thuộc đã xác nhận:\s*(?P<codes>[^—\n]+)")
NO_FLOW_RE = re.compile(r"Không có quy trình qua bộ lọc")
NO_STATE_RE = re.compile(r"Không vẽ vòng đời:\s*`?([A-Z][A-Z0-9_]*)`?")
NO_REL_RE = re.compile(r"Không có quan hệ:\s*`?([A-Z][A-Z0-9_]*)`?")
NOTE_LINE_RE = re.compile(r"^\s*(Đang chờ người dùng|Ghi chú cho bước con sau):")
WAITING_LINE_RE = re.compile(r"^\s*Đang chờ người dùng:", re.MULTILINE)
# Lựa chọn của người dùng ở cầu dao 3 vòng / gợn sóng lần hai (step-2 mục 10), ghi dưới bảng tiến độ.
DECISION_LINE_RE = re.compile(r"^\s*(Cầu dao|Gợn sóng)\s+`?([A-Z][A-Z0-9_]*)`?[^:\n]*:\s*(\S.*)$", re.MULTILINE)
TIME_LABEL_RE = re.compile(r"^\s*(Hết|Quá)\b")
DT_RE = re.compile(r"\bDT-([A-Z][A-Z0-9_]*)-(\d{2,})\b")
INV_RE = re.compile(r"^INV-(?P<code>[A-Z][A-Z0-9_]*)-\d{2,}$")
POINTER_RE = re.compile(r"→\s*Bước\s*2\s*:")
TERM_TOKEN_RE = re.compile(r"\b[A-Z][A-Z0-9]*(?:_[A-Z0-9]+)+\b|\b[A-Z]{4,}\b")
USE_CASE_RE = re.compile(r"(?i)\buse[\s-]?case\b")
HTML_COMMENT_RE = re.compile(r"<!--.*?-->", re.DOTALL)

CRITERIA = {
    1: "Mục 1: Sơ đồ 1A, Sơ đồ 1B, Hồ sơ Vùng đủ và khớp nhau",
    2: "Không Use Case; độ sâu phân tích khớp vai trò Core/Supporting/Generic",
    3: "erDiagram Chặng 2: kiểu logic, tiền tố Nhóm 1/Nhóm 2, không Nhóm 3 hay khóa vật lý",
    4: "Thực thể ngoài vùng mang _REF, đúng 1 thuộc tính định danh",
    5: "Lưu đồ: làn theo tác nhân/vùng, 7–15 nút, không bỏ lửng, không bung vùng bạn",
    6: "Vòng đời: 1 sơ đồ = 1 thực thể, khớp enum status, không trạng thái cụt",
    7: "Entity ⊂ Từ điển; thực thể Bước 1 bị thay có vết",
    8: "Vùng Core/Supporting có Bảng Bất biến",
    9: "Mọi vùng Zero-Delta; 1A/1B đồng bộ với tài liệu vùng",
    10: "Câu hỏi treo: bảng 5 cột, câu kỹ thuật lọc sang Bước 3–4",
    11: "Khác: giả định còn sót, chỗ trống mẫu, trạng thái, file vùng",
}
MANUAL = {
    1: "Ranh giới theo 5 nguyên tắc và đã qua 4 bẫy (CRUD vụn, siêu vùng, đồng sở hữu, hỏi–đáp vòng tròn).",
    2: "Vùng Generic không bị phân tích thừa; vùng Core được phân tích sâu.",
    3: "Thực thể Nhóm 2 thật sự lộ ra từ hành vi (giữ tạm, nhiều lượt, chờ duyệt, lịch sử).",
    5: "Mỗi lưu đồ qua bộ lọc; nhãn hành động là động từ + danh từ chuẩn.",
    6: "Đã hỏi hủy ngang, quá hạn, thất bại cho từng trạng thái chờ.",
    7: "Định nghĩa Tầng 2 gắn ngữ cảnh vùng, không chép lại Tầng 1.",
    8: "Mỗi bất biến kiểm được đúng/sai và không mâu thuẫn với lưu đồ, vòng đời.",
    9: "Đã hỏi người dùng trước khi thêm kênh mới vào 1B.",
    10: "Rà lại cuộc trao đổi: mọi câu hỏi kỹ thuật đã có dòng cho Bước 3–4.",
}


# ---------------------------------------------------------------- report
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


# ---------------------------------------------------------------- markdown helpers
def section(text: str, title: str) -> str:
    """Nội dung của mục `## <title>` tới mục `##` kế tiếp ("" nếu không có)."""
    m = re.search(rf"^##\s+{re.escape(title)}\s*$", text, re.MULTILINE)
    if not m:
        return ""
    rest = text[m.end():]
    n = re.search(r"^##\s", rest, re.MULTILINE)
    return rest[:n.start()] if n else rest


# Dòng thoát chuẩn cho đầu ra không áp dụng với dự án này (foundations.md mục 8).
NA_RE = re.compile(r"(?im)^\s*(?:[-*>]\s*)?Không áp dụng\s*:\s*\S")


def section_like(text: str, keyword: str) -> str:
    """Nội dung mục `##` đầu tiên có tiêu đề chứa `keyword` (không phân biệt hoa thường), "" nếu không có."""
    m = re.search(rf"(?im)^##\s+[^\n]*{re.escape(keyword)}[^\n]*$", text)
    if not m:
        return ""
    rest = text[m.end():]
    n = re.search(r"^##\s", rest, re.MULTILINE)
    return rest[:n.start()] if n else rest


def na_in(text: str) -> bool:
    """Có dòng `Không áp dụng: <lý do>` trong đoạn văn bản."""
    return NA_RE.search(text) is not None


def blank_section(text: str, title: str) -> str:
    """Xóa nội dung mục `## <title>` (tới mục `##` kế tiếp) nhưng giữ số dòng."""
    m = re.search(rf"^##\s+{re.escape(title)}\s*$", text, re.MULTILINE)
    if not m:
        return text
    n = re.search(r"^##\s", text[m.end():], re.MULTILINE)
    end = m.end() + n.start() if n else len(text)
    return text[:m.start()] + "\n" * text[m.start():end].count("\n") + text[end:]


def blank_comments(text: str) -> str:
    """Xóa nội dung comment HTML nhưng giữ số dòng."""
    return HTML_COMMENT_RE.sub(lambda m: "\n" * m.group(0).count("\n"), text)


@dataclass
class Located:
    block: s1.Block
    heading: str
    fence: int  # số dòng của ```mermaid


def blocks_with_heading(text: str) -> list[Located]:
    headings: list[tuple[int, str]] = []
    in_code = False
    for no, line in enumerate(text.splitlines(), 1):
        if line.strip().startswith("```"):
            in_code = not in_code
            continue
        if not in_code and re.match(r"^#{1,6}\s", line):
            headings.append((no, line.lstrip("#").strip()))
    result = []
    for block in s1.mermaid_blocks(text):
        if not block.lines:
            continue
        fence = block.lines[0][0] - 1
        title = ""
        for no, h in headings:
            if no < fence:
                title = h
        result.append(Located(block, title, fence))
    return result


@dataclass
class LTable:
    header: list[str]
    rows: list[tuple[int, list[str]]]
    line: int  # dòng tiêu đề


def tables(text: str) -> list[LTable]:
    lines = text.splitlines()
    out: list[LTable] = []
    i = 0
    while i < len(lines) - 1:
        if lines[i].strip().startswith("|") and re.match(r"^\s*\|?\s*:?-{3,}", lines[i + 1]):
            t = LTable([s1.clean_cell(c) for c in s1.split_row(lines[i])], [], i + 1)
            i += 2
            while i < len(lines) and lines[i].strip().startswith("|"):
                t.rows.append((i + 1, s1.split_row(lines[i])))
                i += 1
            out.append(t)
        else:
            i += 1
    return out


def find(tabs: list[LTable], *must: str) -> LTable | None:
    """Bảng đầu tiên có đủ các cột; các bảng sau có đúng tiêu đề đó được gộp dòng vào.

    Một bảng được phép chia thành nhiều bảng cùng tiêu đề (theo nhóm vùng, theo hệ thống con, theo file
    ở hạng Mở rộng): script đọc chúng như một bảng.
    """
    first: LTable | None = None
    rows: list[tuple[int, list[str]]] = []
    for t in tabs:
        joined = " | ".join(t.header).lower()
        if first is None and all(m.lower() in joined for m in must):
            first = t
            rows = list(t.rows)
        elif first is not None and t.header == first.header:
            rows.extend(t.rows)
    return None if first is None else LTable(first.header, rows, first.line)


def col(t: LTable, *keys: str) -> int | None:
    for idx, head in enumerate(t.header):
        if any(k.lower() in head.lower() for k in keys):
            return idx
    return None


def cell(cells: list[str], idx: int | None) -> str:
    return s1.clean_cell(cells[idx]) if idx is not None and idx < len(cells) else ""


def backticked(text: str) -> list[str]:
    return re.findall(r"`([^`]+)`", text)


# ---------------------------------------------------------------- flowchart parser
SHAPES = [  # (tên, mẫu) — thứ tự quan trọng: mẫu dài trước
    ("stadium", r'\(\[\s*"(?P<l>[^"]*)"\s*\]\)'),
    ("cylinder", r'\[\(\s*"(?P<l>[^"]*)"\s*\)\]'),
    ("subroutine", r'\[\[\s*"(?P<l>[^"]*)"\s*\]\]'),
    ("hexagon", r'\{\{\s*"(?P<l>[^"]*)"\s*\}\}'),
    ("circle", r'\(\(\s*"(?P<l>[^"]*)"\s*\)\)'),
    ("rect", r'\[\s*"(?P<l>[^"]*)"\s*\]'),
    ("round", r'\(\s*"(?P<l>[^"]*)"\s*\)'),
    ("diamond", r'\{\s*"(?P<l>[^"]*)"\s*\}'),
    ("flag", r'>\s*"(?P<l>[^"]*)"\s*\]'),
]
SHAPE_RES = [(name, re.compile(pat)) for name, pat in SHAPES]
FC_ID_RE = re.compile(r"[A-Za-z_][\w]*")
FC_LINK_RE = re.compile(
    r'\s*(?:(?:--|-\.|==)\s*"(?P<t1>[^"]*)"\s*(?:-->|---|\.->|-\.-|==>|===)'
    r'|(?:<-->|<-\.->|<==>|-->|---|-\.->|-\.-|==>|===|--o|--x)(?:\s*\|\s*"?(?P<t2>[^|"]*)"?\s*\|)?)\s*')
FC_SUBGRAPH_RE = re.compile(r'^subgraph\s+(?P<id>[A-Za-z_][\w]*)\s*(?:\[\s*"(?P<label>[^"]*)"\s*\])?\s*$')
FC_SKIP_RE = re.compile(r"^(%%|(classDef|class|style|linkStyle|click|direction)\b)")


@dataclass
class FNode:
    id: str
    shape: str = ""
    label: str = ""
    lane: str | None = None
    line: int = 0


@dataclass
class FEdge:
    src: str
    dst: str
    label: str | None
    line: int


@dataclass
class Flow:
    nodes: dict[str, FNode] = field(default_factory=dict)
    edges: list[FEdge] = field(default_factory=list)
    lanes: dict[str, tuple[str, int, str | None]] = field(default_factory=dict)  # id → (nhãn, dòng, cha)
    lane_members: dict[str, set[str]] = field(default_factory=dict)  # nút được nhắc trong từng khung
    unparsed: list[tuple[int, str]] = field(default_factory=list)


def _node_at(s: str, pos: int) -> tuple[str, str, str, int] | None:
    m = FC_ID_RE.match(s, pos)
    if not m:
        return None
    end = m.end()
    for name, rx in SHAPE_RES:
        sm = rx.match(s, end)
        if sm:
            return m.group(0), name, sm.group("l"), sm.end()
    return m.group(0), "", "", end


def parse_flowchart(block: s1.Block) -> Flow:
    flow = Flow()
    stack: list[str] = []
    started = False
    for no, raw in block.lines:
        s = raw.strip().rstrip(";")
        if not s:
            continue
        if not started:
            if s.startswith("%%") or s == "---":
                continue
            started = True  # dòng tiêu đề flowchart TD
            continue
        if FC_SKIP_RE.match(s):
            continue
        m = FC_SUBGRAPH_RE.match(s)
        if m:
            sid = m.group("id")
            flow.lanes[sid] = (m.group("label") or sid, no, stack[-1] if stack else None)
            flow.lane_members.setdefault(sid, set())
            stack.append(sid)
            continue
        if s == "end":
            if stack:
                stack.pop()
            continue
        ids = _parse_statement(s, no, flow)
        if ids is None:
            flow.unparsed.append((no, s))
            continue
        for nid in ids:
            node = flow.nodes[nid]
            if stack:
                flow.lane_members[stack[-1]].add(nid)
                if node.lane is None:
                    node.lane = stack[-1]
    return flow


def _parse_statement(s: str, no: int, flow: Flow) -> list[str] | None:
    pos, ids, prev = 0, [], None
    while True:
        got = _node_at(s, pos)
        if not got:
            return None
        nid, shape, label, pos = got
        node = flow.nodes.setdefault(nid, FNode(nid, line=no))
        if shape:
            if node.shape and (node.shape, node.label) != (shape, label):
                pass  # khai báo lại: giữ khai báo đầu
            elif not node.shape:
                node.shape, node.label, node.line = shape, label, no
        ids.append(nid)
        if prev is not None:
            flow.edges.append(FEdge(prev[0], nid, prev[1], no))
        if pos >= len(s):
            return ids
        lm = FC_LINK_RE.match(s, pos)
        if not lm or lm.end() == pos:
            return None
        text = lm.group("t1") if lm.group("t1") is not None else lm.group("t2")
        prev = (nid, text.strip() if text is not None and text.strip() else None)
        pos = lm.end()


# ---------------------------------------------------------------- stateDiagram parser
ST_TRANS_RE = re.compile(
    r"^(?P<a>\[\*\]|[A-Za-z_][\w]*)\s*-->\s*(?P<b>\[\*\]|[A-Za-z_][\w]*)\s*(?::\s*(?P<label>.*))?$")
ST_SKIP_RE = re.compile(r"^(%%|direction\b|note\b|end note\b|classDef\b|class\b|state\s+\"[^\"]*\"\s+as\s+\w+$|"
                        r"[A-Za-z_][\w]*\s*:.*$)")


@dataclass
class StateDiagram:
    states: dict[str, int] = field(default_factory=dict)
    transitions: list[tuple[str, str, str, int]] = field(default_factory=list)
    unparsed: list[tuple[int, str]] = field(default_factory=list)


def parse_state(block: s1.Block) -> StateDiagram:
    sd = StateDiagram()
    started = False
    for no, raw in block.lines:
        s = raw.strip()
        if not s:
            continue
        if not started:
            if s.startswith("%%"):
                continue
            started = True
            continue
        m = ST_TRANS_RE.match(s)
        if m:
            a, b, label = m.group("a"), m.group("b"), (m.group("label") or "").strip()
            for name in (a, b):
                if name != "[*]":
                    sd.states.setdefault(name, no)
            sd.transitions.append((a, b, label, no))
            continue
        if ST_SKIP_RE.match(s):
            continue
        sd.unparsed.append((no, s))
    return sd


# ---------------------------------------------------------------- erDiagram parser
@dataclass
class Attr:
    type: str
    name: str
    comment: str
    line: int


@dataclass
class Entity:
    name: str
    line: int
    attrs: list[Attr] = field(default_factory=list)

    @property
    def is_ref(self) -> bool:
        return self.name.endswith("_REF")

    @property
    def base(self) -> str:
        return self.name[:-4] if self.is_ref else self.name

    def group(self) -> str | None:
        if not self.attrs:
            return None
        m = re.match(r"^\s*Nhóm\s*([12])\s*:", self.attrs[0].comment)
        return m.group(1) if m else None

    def enum_values(self, attr: str = "status") -> list[str] | None:
        for a in self.attrs:
            if a.name == attr and a.type == "enum":
                return [v.strip() for v in s1.strip_tags(a.comment).split(",") if v.strip()]
        return None


@dataclass
class ErModel:
    entities: dict[str, Entity] = field(default_factory=dict)
    rels: list[tuple[str, str, int]] = field(default_factory=list)


ATTR_RE = re.compile(r'^\s*(?P<type>[A-Za-z_][\w\-\[\]\(\)]*)\s+(?P<name>\*?[^\W\d][\w\-]*)'
                     r'(?P<keys>(?:\s+(?:PK|FK|UK)(?:\s*,\s*(?:PK|FK|UK))*)?)\s*(?:"(?P<comment>[^"]*)")?\s*$')


def parse_er(block: s1.Block, where: str, rep: Report) -> ErModel:
    model = ErModel()
    current: Entity | None = None
    start = s1.first_content_index(block) + 1
    for no, line in block.lines[start:]:
        s = line.strip()
        at = f"{where}:{no}"
        if not s or s.startswith("%%"):
            continue
        if current is not None:
            if s == "}":
                current = None
                continue
            m = ATTR_RE.match(s)
            if not m:
                rep.fail(3, at, f"{current.name}: thuộc tính sai cú pháp (cần: kiểu tên \"chú thích\"): {s[:60]}")
                continue
            if m.group("keys").strip():
                rep.fail(3, at, f"{current.name}.{m.group('name')}: có khóa {m.group('keys').strip()} — Chặng 2 không khai báo khóa vật lý")
            current.attrs.append(Attr(m.group("type"), m.group("name").lstrip("*"), m.group("comment") or "", no))
            continue
        m = s1.ER_REL_RE.match(s)
        if m:
            a, b = m.group("a"), m.group("b")
            for name in (a, b):
                model.entities.setdefault(name, Entity(name, no))
            model.rels.append((a, b, no))
            label = m.group("label")
            if not re.fullmatch(r'"[^"]*"', label):
                rep.fail(3, at, f"nhãn quan hệ phải đặt trong \"...\": {label or '(trống)'}")
            elif not label.strip('"').strip():
                rep.fail(3, at, "nhãn quan hệ rỗng — cần động từ nghiệp vụ")
            continue
        m = s1.ER_BLOCK_START_RE.match(s)
        if m:
            current = model.entities.setdefault(m.group("name"), Entity(m.group("name"), no))
            current.line = current.line or no
            continue
        m = s1.ER_DECL_RE.match(s)
        if m:
            model.entities.setdefault(m.group("name"), Entity(m.group("name"), no))
            continue
        rep.fail(3, at, f"dòng không hợp lệ trong erDiagram: {s[:70]}")
    if current is not None:
        rep.fail(3, where, f"khối thuộc tính của {current.name} thiếu dấu }}")
    return model


# ---------------------------------------------------------------- loaded documents
@dataclass
class Charter:
    code: str
    name: str
    role: str
    line: int
    group: str = ""  # mã nhóm vùng (cột Nhóm, hạng Mở rộng)


@dataclass
class Tier2Row:
    term: str
    display: str
    kind: str
    definition: str
    origin: str
    line: int


@dataclass
class DomainDoc:
    code: str
    rel: str  # đường dẫn tương đối để in
    text: str
    located: list[Located]
    tabs: list[LTable]
    er: ErModel | None = None
    tier2: dict[str, Tier2Row] = field(default_factory=dict)
    tier2_table: bool = False


@dataclass
class Ctx:
    directory: Path
    gate: bool
    map_gate: bool
    rep: Report
    charter: dict[str, Charter] = field(default_factory=dict)
    tier1: dict[str, dict] = field(default_factory=dict)
    owner_1a: dict[str, str] = field(default_factory=dict)  # thực thể → mã vùng trên 1A
    progress: dict[str, dict] = field(default_factory=dict)
    decisions: dict[tuple[str, str], str] = field(default_factory=dict)  # (Cầu dao|Gợn sóng, mã vùng) → lựa chọn
    map_status: str | None = None
    map_approved_before: bool = False  # nhật ký có dòng Duyệt bản đồ vùng hay Bước 2: đang mở lại, vùng đã có nội dung
    single: bool = False  # một vùng (mọi hạng): không có Sơ đồ 1A, 1B và điểm duyệt bản đồ vùng
    compact: bool = False  # hạng Gọn, một vùng: bỏ thêm các cảnh báo dành cho dự án lớn
    grouped: bool = False  # hạng Mở rộng, ≥ 9 vùng: bản đồ vùng chia theo nhóm (cột Nhóm, sơ đồ nhóm vùng)
    docs: dict[str, DomainDoc] = field(default_factory=dict)
    channels: set[frozenset[str]] = field(default_factory=set)  # cặp vùng có mũi tên trên 1B

    NEED_BEAT = {"er": 1, "behaviour": 2, "tier2": 3, "inv": 3}

    def level(self, code: str, need: str = "er") -> str | None:
        """Mức báo khi một phần bắt buộc của vùng còn thiếu, theo tiến độ và nhịp của vùng.

        Vùng đã khóa (hoặc --gate): FAIL. Đang làm: WARN khi đã tới nhịp cần phần đó
        (ER từ Nhịp 1, lưu đồ/vòng đời từ Nhịp 2, Từ điển Vùng/Bất biến ở Nhịp 3). Chưa làm: không báo.
        """
        if self.gate:
            return "FAIL"
        status = self.progress.get(code, {}).get("status", "")
        if status in ("Đã khóa", "Chờ xác nhận khóa"):
            return "FAIL"
        if status.startswith("Đang làm"):
            m = re.search(r"Nhịp\s*([123])", status)
            beat = int(m.group(1)) if m else 3
            return "WARN" if beat >= self.NEED_BEAT[need] else None
        return None

    def trail_level(self) -> str:
        return "FAIL" if self.gate or self.map_gate else "WARN"

    def name_of(self, code: str) -> str:
        return self.charter[code].name if code in self.charter else code


# ---------------------------------------------------------------- loaders
def load_tier1(ctx: Ctx, text: str) -> None:
    t = find(tables(text), "Thuật ngữ chuẩn", "Tên hiển thị")
    if t is None:
        ctx.rep.fail(7, GLOSSARY_FILE, "không tìm thấy bảng Từ điển Tầng 1")
        return
    ci = {k: col(t, k) for k in ("Thuật ngữ chuẩn", "Tên hiển thị", "Phân loại", "Định nghĩa")}
    for line, cells in t.rows:
        term = s1.strip_tags(cell(cells, ci["Thuật ngữ chuẩn"]))
        if not term:
            continue
        kinds = [k.strip() for k in cell(cells, ci["Phân loại"]).split("/") if k.strip()]
        ctx.tier1[term] = {"display": s1.strip_tags(cell(cells, ci["Tên hiển thị"])), "kinds": kinds,
                           "definition": cell(cells, ci["Định nghĩa"]), "line": line}


def load_charter(ctx: Ctx, text: str) -> None:
    rep = ctx.rep
    t = find(tables(text), "Mã vùng", "Vai trò")
    if t is None:
        rep.fail(1, DOMAINS_FILE, "thiếu bảng Hồ sơ Vùng (cột 'Mã vùng', 'Tên vùng', 'Vai trò', …)")
        return
    ci = {k: col(t, k) for k in ("Mã vùng", "Tên vùng", "Vai trò", "Trách nhiệm", "Phạm vi loại trừ")}
    gc = next((i for i, h in enumerate(t.header) if h.strip().lower() == "nhóm"), None)
    if gc is None and ctx.grouped:
        rep.fail(1, f"{DOMAINS_FILE}:{t.line}", "hạng Mở rộng (≥ 9 vùng): bảng Hồ sơ Vùng cần cột 'Nhóm' ghi mã nhóm vùng "
                 "(step-2-domains.md mục 4.7)")
    for key, idx in ci.items():
        if idx is None:
            rep.fail(1, f"{DOMAINS_FILE}:{t.line}", f"bảng Hồ sơ Vùng thiếu cột '{key}'")
    if None in (ci["Mã vùng"], ci["Tên vùng"], ci["Vai trò"]):
        return
    names: dict[str, int] = {}
    for line, cells in t.rows:
        at = f"{DOMAINS_FILE}:{line}"
        code, name, role = (s1.strip_tags(cell(cells, ci[k])) for k in ("Mã vùng", "Tên vùng", "Vai trò"))
        if not s1.UPPER_SNAKE_RE.match(code):
            rep.fail(1, at, f"mã vùng '{code}' phải là ASCII UPPER_SNAKE_CASE")
            continue
        if code in ctx.charter:
            rep.fail(1, at, f"mã vùng {code} bị trùng (dòng {ctx.charter[code].line})")
            continue
        if not name:
            rep.fail(1, at, f"{code}: thiếu Tên vùng")
        elif not name.startswith("Vùng "):
            rep.warn(1, at, f"{code}: Tên vùng nên bắt đầu bằng 'Vùng ' (đang là '{name}')")
        if name in names:
            rep.fail(1, at, f"Tên vùng '{name}' bị trùng (dòng {names[name]})")
        names.setdefault(name, line)
        if role not in ROLES:
            rep.fail(1, at, f"{code}: Vai trò '{role}' không hợp lệ (Core / Supporting / Generic)")
        for key in ("Trách nhiệm", "Phạm vi loại trừ"):
            if ci[key] is not None and not cell(cells, ci[key]):
                rep.fail(1, at, f"{code}: ô '{key}' trống")
        group = s1.strip_tags(cell(cells, gc)) if gc is not None else ""
        if gc is not None and not s1.UPPER_SNAKE_RE.match(group):
            rep.fail(1, at, f"{code}: cột Nhóm phải là mã nhóm ASCII UPPER_SNAKE_CASE (đang là '{group}')")
            group = ""
        ctx.charter[code] = Charter(code, name, role, line, group)
    if not ctx.charter:
        rep.fail(1, DOMAINS_FILE, "bảng Hồ sơ Vùng chưa có vùng nào")


def load_progress(ctx: Ctx, text: str) -> None:
    rep = ctx.rep
    log = section(text, "Nhật ký cổng duyệt") or ""
    ctx.map_approved_before = bool(re.search(r"(?m)^\|[^|\n]*\|\s*2\b[^|\n]*\|\s*Duyệt\s*\|", log))
    m = MAP_LINE_RE.search(text)
    if not m:
        rep.fail(9, STATE_FILE, "thiếu dòng 'Bản đồ vùng (Mục 1): …' của mục Tiến độ Bước 2")
    else:
        ctx.map_status = s1.clean_cell(m.group("value"))
        if not MAP_STATUS_RE.match(ctx.map_status):
            rep.warn(9, STATE_FILE, f"trạng thái bản đồ vùng '{ctx.map_status}' không hợp lệ "
                     "(Đang làm / Chờ duyệt / Đã duyệt (YYYY-MM-DD))")
    t = find(tables(text), "Mã vùng", "Trạng thái", "Vòng")
    if t is None:
        rep.fail(9, STATE_FILE, "thiếu bảng tiến độ Bước 2 (cột 'Mã vùng', 'Trạng thái', 'Vòng', 'Việc còn dở')")
        return
    ci = {k: col(t, k) for k in ("Thứ tự", "Mã vùng", "Vai trò", "Trạng thái", "Vòng", "Gợn sóng", "Việc còn dở")}
    for dm in DECISION_LINE_RE.finditer(section(text, "Tiến độ Bước 2") or ""):
        ctx.decisions[(dm.group(1), dm.group(2))] = dm.group(3).strip()
    if not WAITING_LINE_RE.search(section(text, "Tiến độ Bước 2") or text):
        rep.warn(9, STATE_FILE, "thiếu dòng 'Đang chờ người dùng: …' dưới bảng tiến độ — phiên sau dựa vào nó để hỏi tiếp")
    for line, cells in t.rows:
        code = s1.strip_tags(cell(cells, ci["Mã vùng"]))
        if not code:
            continue
        rounds_raw = cell(cells, ci["Vòng"])
        ctx.progress[code] = {
            "line": line, "order": cell(cells, ci["Thứ tự"]), "role": cell(cells, ci["Vai trò"]),
            "status": cell(cells, ci["Trạng thái"]), "rounds": rounds_raw,
            "delta": cell(cells, ci["Việc còn dở"]), "ripples": cell(cells, ci["Gợn sóng"]),
        }


# ---------------------------------------------------------------- criterion 1: 02-domains.md
GROUP_IN_HEADING_RE = re.compile(r"[Nn]hóm\s+`?([A-Z][A-Z0-9_]*)`?")
MAX_GROUP_SIZE = 8


def check_map(ctx: Ctx, text: str) -> None:
    rep = ctx.rep
    located = [loc for loc in blocks_with_heading(text) if loc.block.kind in ("flowchart", "graph")]
    one_as = [loc for loc in located if "1A" in loc.heading]
    one_bs = [loc for loc in located if "1B" in loc.heading]
    if not one_as and not (ctx.single and na_in(section_like(text, "1A"))):
        rep.fail(1, DOMAINS_FILE, "không tìm thấy Sơ đồ 1A (khối flowchart dưới tiêu đề có '1A')")
    lanes: dict[str, int] = {}
    for loc in one_as:
        for code in check_1a(ctx, loc):
            if code in lanes:
                rep.warn(1, f"{DOMAINS_FILE}:{loc.fence}", f"Sơ đồ 1A: vùng {code} đã có khung ở sơ đồ 1A trước (dòng {lanes[code]})")
            lanes.setdefault(code, loc.fence)
    if one_as:
        for code, ch in ctx.charter.items():
            if code not in lanes:
                rep.fail(1, f"{DOMAINS_FILE}:{ch.line}", f"vùng {code} có trong Hồ sơ Vùng nhưng không có khung trên 1A")
    if not one_bs and not (ctx.single and na_in(section_like(text, "1B"))):
        rep.fail(1, DOMAINS_FILE, "không tìm thấy Sơ đồ 1B (khối flowchart dưới tiêu đề có '1B')")
    nodes: set[str] = set()
    graph: dict[str, set[str]] = {}
    for loc in one_bs:
        n, edges = check_1b(ctx, loc)
        nodes |= n
        for a, b in edges:
            graph.setdefault(a, set()).add(b)
    if one_bs:
        for code, ch in ctx.charter.items():
            if code not in nodes:
                rep.fail(1, f"{DOMAINS_FILE}:{ch.line}", f"vùng {code} không có nút trên 1B")
        ctx.channels = {frozenset((a, b)) for a, dsts in graph.items() for b in dsts}
        check_cycles(ctx, graph, text, one_bs[0])
    if ctx.grouped or len(one_as) > 1 or len(one_bs) > 1:
        check_groups(ctx, located, one_as, one_bs, graph)
    if ctx.map_status and ctx.map_status.startswith("Không áp dụng") and not ctx.single:
        rep.fail(1, STATE_FILE, "bản đồ vùng chỉ được 'Không áp dụng' khi chỉ có một vùng (foundations.md mục 8.5) — "
                 "vẽ Sơ đồ 1A, 1B và qua điểm duyệt bản đồ vùng")
    for no, line in enumerate(text.splitlines(), 1):
        if USE_CASE_RE.search(line):
            rep.warn(2, f"{DOMAINS_FILE}:{no}", "nhắc tới Use Case — Bước 2 không làm Use Case")


def check_1a(ctx: Ctx, loc: Located) -> list[str]:
    """Kiểm một Sơ đồ 1A; trả về các mã vùng có khung trên sơ đồ này."""
    rep = ctx.rep
    flow = parse_flowchart(loc.block)
    at = lambda no: f"{DOMAINS_FILE}:{no}"  # noqa: E731
    for no, s in flow.unparsed:
        rep.fail(1, at(no), f"Sơ đồ 1A: dòng không đọc được: {s[:60]}")
    for e in flow.edges:
        rep.fail(1, at(e.line), f"Sơ đồ 1A không có mũi tên ({e.src} → {e.dst}); quan hệ giữa vùng vẽ ở 1B")
    seen_in: dict[str, set[str]] = {}
    for lane, members in flow.lane_members.items():
        for nid in members:
            seen_in.setdefault(nid, set()).add(lane)
    for sid, (label, no, parent) in flow.lanes.items():
        if sid not in ctx.charter:
            rep.fail(1, at(no), f"Sơ đồ 1A: khung '{sid}' không phải mã vùng nào trong Hồ sơ Vùng")
            continue
        if parent is not None:
            rep.warn(1, at(no), f"Sơ đồ 1A: khung vùng {sid} nằm trong khung {parent} — không bọc khung ngoài")
        ch = ctx.charter[sid]
        want = f"{ch.name} ({ch.role})"
        if s1.strip_tags(label) != want:
            rep.warn(1, at(no), f"Sơ đồ 1A: nhãn khung {sid} nên là \"{want}\" (đang là \"{label}\")")
        if not flow.lane_members.get(sid):
            rep.warn(1, at(no), f"Sơ đồ 1A: vùng {sid} không giữ thực thể Nhóm 1 nào")
    for nid, node in flow.nodes.items():
        lanes = seen_in.get(nid, set())
        domain_lanes = [ln for ln in lanes if ln in ctx.charter]
        if not lanes:
            rep.fail(1, at(node.line), f"Sơ đồ 1A: thực thể {nid} nằm ngoài mọi khung vùng")
        if len(domain_lanes) > 1:
            rep.fail(1, at(node.line), f"Sơ đồ 1A: {nid} nằm trong {len(domain_lanes)} vùng "
                     f"({', '.join(sorted(domain_lanes))}) — đồng sở hữu, quy về một vùng chủ")
        if node.shape and node.shape != "cylinder":
            rep.warn(1, at(node.line), f"Sơ đồ 1A: {nid} nên vẽ hình trụ {nid}[(\"{nid}\")]")
        if node.label and node.label != nid:
            rep.warn(1, at(node.line), f"Sơ đồ 1A: id nút {nid} khác nhãn \"{node.label}\" — dùng tên thực thể cho cả hai")
        if not s1.UPPER_SNAKE_RE.match(nid):
            rep.fail(1, at(node.line), f"Sơ đồ 1A: tên thực thể '{nid}' phải là ASCII UPPER_SNAKE_CASE")
        if nid.endswith("_REF"):
            rep.fail(1, at(node.line), f"Sơ đồ 1A: {nid} là tham chiếu — 1A chỉ ghi thực thể vùng sở hữu")
        if nid in ctx.charter:
            rep.fail(1, at(node.line), f"Sơ đồ 1A: tên thực thể {nid} trùng mã vùng")
        prev = ctx.owner_1a.get(nid)
        if domain_lanes and prev and prev not in domain_lanes:
            rep.fail(1, at(node.line), f"Sơ đồ 1A: {nid} nằm ở vùng {prev} trên một sơ đồ 1A khác — đồng sở hữu, "
                     "quy về một vùng chủ")
        if domain_lanes:
            ctx.owner_1a.setdefault(nid, sorted(domain_lanes)[0])
    return [sid for sid in flow.lanes if sid in ctx.charter]


def check_1b(ctx: Ctx, loc: Located) -> tuple[set[str], set[tuple[str, str]]]:
    """Kiểm một Sơ đồ 1B; trả về (mã vùng có nút, các mũi tên giữa hai vùng)."""
    rep = ctx.rep
    flow = parse_flowchart(loc.block)
    at = lambda no: f"{DOMAINS_FILE}:{no}"  # noqa: E731
    for no, s in flow.unparsed:
        rep.fail(1, at(no), f"Sơ đồ 1B: dòng không đọc được: {s[:60]}")
    for sid, (_, no, _) in flow.lanes.items():
        rep.warn(1, at(no), f"Sơ đồ 1B: không dùng khung (subgraph {sid}) — mỗi vùng là một nút")
    for nid, node in flow.nodes.items():
        if nid not in ctx.charter:
            rep.fail(1, at(node.line), f"Sơ đồ 1B: nút '{nid}' không phải mã vùng nào trong Hồ sơ Vùng")
            continue
        if s1.strip_tags(node.label) != ctx.charter[nid].name:
            rep.fail(1, at(node.line), f"Sơ đồ 1B: nhãn nút {nid} phải trùng Tên vùng \"{ctx.charter[nid].name}\"")
    pairs: dict[tuple[str, str], int] = {}
    for e in flow.edges:
        if e.src == e.dst:
            rep.fail(1, at(e.line), f"Sơ đồ 1B: mũi tên vòng về chính vùng {e.src}")
            continue
        if not e.label:
            rep.fail(1, at(e.line), f"Sơ đồ 1B: mũi tên {e.src} → {e.dst} thiếu nhãn thông tin trao đổi")
        elif len(s1.strip_tags(e.label).split()) > 10:
            rep.warn(1, at(e.line), f"Sơ đồ 1B: nhãn {e.src} → {e.dst} dài hơn 10 từ — dễ chồng chữ")
        if (e.src, e.dst) in pairs:
            rep.warn(1, at(e.line), f"Sơ đồ 1B: hai mũi tên cùng chiều {e.src} → {e.dst} — gộp nhãn")
        pairs.setdefault((e.src, e.dst), e.line)
    return {n for n in flow.nodes if n in ctx.charter}, set(pairs)


def check_cycles(ctx: Ctx, graph: dict[str, set[str]], text: str, loc: Located) -> None:
    rep = ctx.rep
    at = lambda no: f"{DOMAINS_FILE}:{no}"  # noqa: E731
    # Mỗi dòng xác nhận che đúng một vòng: tập vùng của dòng phải bằng tập vùng của vòng.
    acked = {frozenset(re.findall(r"[A-Z][A-Z0-9_]*", m.group("codes"))) for m in CYCLE_ACK_RE.finditer(text)}
    for cycle in simple_cycles(graph):
        if frozenset(cycle) not in acked:
            rep.warn(1, at(loc.fence), "Sơ đồ 1B: vòng phụ thuộc " + " → ".join(cycle + cycle[:1]) +
                     " — dấu hiệu hỏi–đáp vòng tròn; hỏi người dùng, giữ thì ghi dòng 'Vòng phụ thuộc đã xác nhận: "
                     + " ↔ ".join(cycle) + " — <lý do>'")


def check_groups(ctx: Ctx, located: list[Located], one_as: list[Located], one_bs: list[Located],
                 graph: dict[str, set[str]]) -> None:
    """Bản đồ vùng chia theo nhóm (hạng Mở rộng, step-2-domains.md mục 4.7)."""
    rep = ctx.rep
    lv = ctx.trail_level()
    at = lambda no: f"{DOMAINS_FILE}:{no}"  # noqa: E731
    group_of = {code: ch.group for code, ch in ctx.charter.items() if ch.group}
    if not ctx.grouped:
        rep.warn(1, DOMAINS_FILE, "bản đồ vùng có nhiều Sơ đồ 1A/1B: chia theo nhóm dành cho hạng Mở rộng (≥ 9 vùng); "
                 "dưới ngưỡng đó vẽ một 1A và một 1B")
    for code, ch in ctx.charter.items():
        if not ch.group:
            rep.fail(1, at(ch.line), f"{code}: bản đồ vùng chia theo nhóm thì mỗi vùng ghi cột Nhóm")
    groups: dict[str, list[str]] = {}
    for code, g in group_of.items():
        groups.setdefault(g, []).append(code)
    for g, members in sorted(groups.items()):
        if len(members) > MAX_GROUP_SIZE:
            rep.warn(1, DOMAINS_FILE, f"nhóm {g} có {len(members)} vùng — tách nhóm, mỗi nhóm tối đa {MAX_GROUP_SIZE} vùng "
                     "để sơ đồ còn đọc được")
    if ctx.grouped and len(groups) < 2:
        rep.warn(1, DOMAINS_FILE, "hạng Mở rộng nhưng mới có một nhóm vùng — chia nhóm theo mục tiêu nghiệp vụ")
    for kind, locs in (("1A", one_as), ("1B", one_bs)):
        drawn: set[str] = set()
        for loc in locs:
            m = GROUP_IN_HEADING_RE.search(loc.heading)
            if not m:
                rep.fail(1, at(loc.fence), f"Sơ đồ {kind}: tiêu đề phải ghi nhóm (\"… — nhóm `MÃ_NHÓM`\")")
                continue
            g = m.group(1)
            if g not in groups:
                rep.fail(1, at(loc.fence), f"Sơ đồ {kind}: nhóm {g} không có trong cột Nhóm của Hồ sơ Vùng")
                continue
            drawn.add(g)
            flow = parse_flowchart(loc.block)
            if kind == "1A":
                for sid, (_, no, _) in flow.lanes.items():
                    if group_of.get(sid) not in (None, g):
                        rep.fail(1, at(no), f"Sơ đồ 1A nhóm {g}: vùng {sid} thuộc nhóm {group_of[sid]} — vẽ ở 1A của nhóm đó")
            else:
                for e in flow.edges:
                    if group_of.get(e.src) != g and group_of.get(e.dst) != g:
                        rep.warn(1, at(e.line), f"Sơ đồ 1B nhóm {g}: mũi tên {e.src} → {e.dst} không chạm vùng nào của nhóm")
        for g in sorted(set(groups) - drawn):
            rep.fail(1, DOMAINS_FILE, f"nhóm {g} chưa có Sơ đồ {kind} (tiêu đề \"{kind}. … — nhóm `{g}`\")")
    overview = next((loc for loc in located if "nhóm vùng" in loc.heading.lower()
                     and "1A" not in loc.heading and "1B" not in loc.heading), None)
    if overview is None:
        rep.fail(1, DOMAINS_FILE, "chưa có Sơ đồ nhóm vùng (khối flowchart dưới tiêu đề có 'Sơ đồ nhóm vùng'; "
                 "mỗi nhóm một nút, mũi tên gộp các trao đổi giữa hai nhóm)")
        return
    flow = parse_flowchart(overview.block)
    for nid, node in flow.nodes.items():
        if nid not in groups:
            rep.fail(1, at(node.line), f"Sơ đồ nhóm vùng: nút '{nid}' không phải mã nhóm nào trong cột Nhóm")
    for g in sorted(set(groups) - set(flow.nodes)):
        rep.fail(1, at(overview.fence), f"Sơ đồ nhóm vùng: thiếu nút nhóm {g}")
    drawn_pairs = {(e.src, e.dst) for e in flow.edges}
    needed: dict[tuple[str, str], list[str]] = {}
    for a, dsts in graph.items():
        for b in dsts:
            ga, gb = group_of.get(a), group_of.get(b)
            if ga and gb and ga != gb:
                needed.setdefault((ga, gb), []).append(f"{a} → {b}")
    for (ga, gb), chans in sorted(needed.items()):
        if (ga, gb) not in drawn_pairs:
            rep.add(lv, 1, at(overview.fence), f"Sơ đồ nhóm vùng: thiếu mũi tên {ga} → {gb} (gộp {', '.join(chans)})")
    for e in flow.edges:
        if e.src != e.dst and (e.src, e.dst) not in needed and e.src in groups and e.dst in groups:
            rep.warn(1, at(e.line), f"Sơ đồ nhóm vùng: mũi tên {e.src} → {e.dst} không ứng với trao đổi nào trên 1B")


def simple_cycles(graph: dict[str, set[str]]) -> list[list[str]]:
    """Mọi vòng đơn (không lặp vùng), mỗi vòng bắt đầu ở vùng có tên nhỏ nhất của nó."""
    nodes = sorted(set(graph) | {v for vs in graph.values() for v in vs})
    found: list[list[str]] = []

    def walk(start: str, path: list[str], allowed: set[str]) -> None:
        for w in sorted(graph.get(path[-1], ())):
            if w == start and len(path) > 1:
                found.append(list(path))
            elif w in allowed and w not in path:
                walk(start, path + [w], allowed)

    for i, start in enumerate(nodes):
        walk(start, [start], set(nodes[i + 1:]))
    return found


# ---------------------------------------------------------------- domain documents
def load_domains(ctx: Ctx) -> None:
    rep = ctx.rep
    folder = ctx.directory / DOMAINS_DIR
    files = {p.stem: p for p in sorted(folder.glob("*.md"))} if folder.is_dir() else {}
    for code, ch in ctx.charter.items():
        path = files.get(code)
        if path is None:
            rep.fail(11, f"{DOMAINS_DIR}/{code}.md", f"thiếu file của vùng {code} (tạo từ assets/templates/step-2/domain.md)")
            continue
        text = blank_comments(path.read_text(encoding="utf-8"))
        rel = f"{DOMAINS_DIR}/{path.name}"
        ctx.docs[code] = DomainDoc(code, rel, text, blocks_with_heading(text), tables(text))
        first = next((ln for ln in text.splitlines() if ln.startswith("# ")), "")
        if code not in first:
            rep.warn(11, f"{rel}:1", f"tiêu đề file nên có mã vùng `{code}`")
    for stem in files:
        if stem not in ctx.charter:
            rep.warn(11, f"{DOMAINS_DIR}/{stem}.md", f"file vùng {stem} không có trong Hồ sơ Vùng")


def load_tier2(ctx: Ctx, doc: DomainDoc) -> None:
    rep = ctx.rep
    t = find(doc.tabs, "Thuật ngữ chuẩn", "Nguồn gốc")
    if t is None:
        level = ctx.level(doc.code, "tier2") or "WARN"
        rep.add(level, 7, doc.rel, "thiếu bảng Từ điển Vùng — Tầng 2 (cột 'Thuật ngữ chuẩn', …, 'Nguồn gốc')")
        return
    doc.tier2_table = True
    ci = {k: col(t, k) for k in ("Thuật ngữ chuẩn", "Tên hiển thị", "Phân loại", "Định nghĩa", "Nguồn gốc")}
    for key, idx in ci.items():
        if idx is None:
            rep.fail(7, f"{doc.rel}:{t.line}", f"bảng Từ điển Vùng thiếu cột '{key}'")
    if None in ci.values():
        return
    for line, cells in t.rows:
        at = f"{doc.rel}:{line}"
        row = Tier2Row(*(s1.strip_tags(cell(cells, ci[k])) if k in ("Thuật ngữ chuẩn", "Tên hiển thị") else cell(cells, ci[k])
                         for k in ("Thuật ngữ chuẩn", "Tên hiển thị", "Phân loại", "Định nghĩa", "Nguồn gốc")), line)
        if not row.term:
            rep.fail(7, at, "thiếu Thuật ngữ chuẩn")
            continue
        if " " in row.term or not row.term.isascii():
            rep.fail(7, at, f"Thuật ngữ chuẩn '{row.term}' phải là ASCII, không dấu cách")
        for key, value in (("Tên hiển thị", row.display), ("Định nghĩa", row.definition), ("Nguồn gốc", row.origin)):
            if not value:
                rep.fail(7, at, f"{row.term}: thiếu {key}")
        kind = s1.strip_tags(row.kind)
        if kind not in TIER2_KINDS:
            rep.fail(7, at, f"{row.term}: Phân loại '{row.kind}' không hợp lệ ({', '.join(sorted(TIER2_KINDS))})")
        row.kind = kind
        if row.term in doc.tier2:
            rep.fail(7, at, f"{row.term} bị trùng trong Từ điển Vùng (dòng {doc.tier2[row.term].line})")
            continue
        if row.term in ctx.tier1:
            t1 = ctx.tier1[row.term]
            promoted = (kind.startswith("Entity") and not any(k.startswith("Entity") for k in t1["kinds"])
                        and re.search(r"Nâng từ", row.origin))
            if not promoted:
                rep.fail(7, at, f"{row.term} đã có ở Tầng 1 — Tầng 2 không định nghĩa lại; đổi nghĩa thì đặt tên mới "
                         "(khái niệm Tầng 1 thành thực thể thì Nguồn gốc ghi 'Nâng từ …')")
            elif not POINTER_RE.search(t1["definition"]):
                rep.add(ctx.trail_level(), 7, f"{GLOSSARY_FILE}:{t1['line']}", f"{row.term} được nâng thành thực thể ở "
                        f"vùng {doc.code} — thêm ghi chú '→ Bước 2: …' vào ô Định nghĩa của dòng Tầng 1")
        doc.tier2[row.term] = row


def check_domain_er(ctx: Ctx, doc: DomainDoc) -> None:
    rep = ctx.rep
    ers = [loc for loc in doc.located if loc.block.kind == "erDiagram"]
    for loc in doc.located:
        if loc.block.kind in ("classDiagram", "C4Container", "C4Component"):
            rep.fail(11, f"{doc.rel}:{loc.fence}", f"{loc.block.kind} không thuộc Bước 2")
    owned_1a = [e for e, c in ctx.owner_1a.items() if c == doc.code]
    if not ers:
        if owned_1a:
            rep.add(ctx.level(doc.code, "er"), 3, doc.rel, "chưa có erDiagram Chặng 2 của vùng")
        return
    if len(ers) > 1:
        rep.fail(3, f"{doc.rel}:{ers[1].fence}", f"có {len(ers)} erDiagram — mỗi vùng một sơ đồ")
    doc.er = parse_er(ers[0].block, doc.rel, rep)
    for name, ent in doc.er.entities.items():
        at = f"{doc.rel}:{ent.line}"
        if not name.isascii() or not s1.UPPER_SNAKE_RE.match(name):
            rep.fail(3, at, f"tên thực thể '{name}' phải là ASCII UPPER_SNAKE_CASE")
        if ent.is_ref:
            continue
        key = ent.name
        if s1.TECH_FAIL_RE.search(key):
            rep.fail(3, at, f"{name} là thực thể kỹ thuật (Nhóm 3) — để Bước 4, ghi vào Câu hỏi treo")
        elif s1.TECH_WARN_RE.search(key):
            rep.warn(3, at, f"{name} chứa từ hay dùng cho thành phần kỹ thuật — là khái niệm kinh doanh thì bỏ qua")
        if not ent.attrs:
            rep.fail(3, at, f"{name}: chưa có thuộc tính — thuộc tính đầu tiên là định danh kiểu id, chú thích 'Nhóm 1:'/'Nhóm 2:'")
        else:
            first = ent.attrs[0]
            if first.type != "id":
                rep.fail(3, f"{doc.rel}:{first.line}", f"{name}: thuộc tính đầu tiên phải là định danh kiểu id")
            if ent.group() is None:
                rep.fail(3, f"{doc.rel}:{first.line}", f"{name}: chú thích thuộc tính đầu tiên phải bắt đầu bằng 'Nhóm 1:' hoặc 'Nhóm 2:'")
        for a in ent.attrs:
            check_attr(rep, doc, ent, a)


def check_attr(rep: Report, doc: DomainDoc, ent: Entity, a: Attr) -> None:
    at = f"{doc.rel}:{a.line}"
    if a.type.lower() not in LOGIC_TYPES:
        rep.fail(3, at, f"{ent.name}.{a.name}: kiểu '{a.type}' không phải kiểu logic ({', '.join(sorted(LOGIC_TYPES))})")
    if a.name.lower() in TECH_COLUMNS:
        rep.fail(3, at, f"{ent.name}.{a.name}: cột kỹ thuật — không thuộc Chặng 2")
    if a.name.lower() == "id":
        rep.warn(3, at, f"{ent.name}.{a.name}: đặt tên định danh nghiệp vụ (vd. order_ref) thay cho 'id'")
    if a.type == "enum":
        values = [v.strip() for v in s1.strip_tags(a.comment).split(",") if v.strip()]
        if not values:
            rep.fail(3, at, f"{ent.name}.{a.name}: enum phải liệt kê giá trị trong chú thích, cách nhau bằng dấu phẩy")
        bad = [v for v in values if not s1.UPPER_SNAKE_RE.match(v)]
        if bad and values:
            rep.warn(3, at, f"{ent.name}.{a.name}: giá trị enum nên viết UPPER_SNAKE_CASE: {', '.join(bad[:4])}")


def check_unlinked(ctx: Ctx, doc: DomainDoc) -> None:
    """Thực thể không có quan hệ trong vùng; bỏ qua danh mục mà vùng khác tham chiếu qua _REF."""
    if doc.er is None or len(doc.er.entities) < 2:
        return
    linked = {n for a, b, _ in doc.er.rels for n in (a, b)}
    referenced = {e.base for d in ctx.docs.values() if d.er for e in d.er.entities.values() if e.is_ref}
    escaped = set(NO_REL_RE.findall(doc.text))
    for name, ent in doc.er.entities.items():
        if name not in linked and name not in referenced and name not in escaped:
            ctx.rep.warn(3, f"{doc.rel}:{ent.line}", f"{name} không có quan hệ nào — thiếu quan hệ, hoặc là danh mục áp "
                         f"theo giá trị thì ghi 'Không có quan hệ: `{name}` — <lý do>'")


def check_refs(ctx: Ctx, doc: DomainDoc) -> None:
    rep = ctx.rep
    check_unlinked(ctx, doc)
    if doc.er is None:
        return
    for name, ent in doc.er.entities.items():
        at = f"{doc.rel}:{ent.line}"
        if not ent.is_ref:
            owner = ctx.owner_1a.get(name) or next(
                (c for c, d in ctx.docs.items() if c != doc.code and d.er and name in d.er.entities
                 and not d.er.entities[name].is_ref), None)
            if owner and owner != doc.code:
                rep.fail(4, at, f"{name} thuộc vùng {owner} — ở đây phải là {name}_REF")
            continue
        if len(ent.attrs) != 1:
            rep.fail(4, at, f"{name}: tham chiếu chỉ có đúng 1 thuộc tính định danh (đang có {len(ent.attrs)})")
        if not ent.attrs:
            continue
        a = ent.attrs[0]
        if a.type != "id":
            rep.warn(4, f"{doc.rel}:{a.line}", f"{name}.{a.name}: thuộc tính tham chiếu nên có kiểu id")
        codes = [c for c in re.findall(r"\b[A-Z][A-Z0-9_]*\b", a.comment) if c in ctx.charter]
        if not codes:
            rep.fail(4, f"{doc.rel}:{a.line}", f"{name}: chú thích phải ghi vùng chủ, dạng \"Tham chiếu chỉ đọc từ vùng <MÃ>\"")
            continue
        owner = codes[0]
        if owner == doc.code:
            rep.fail(4, at, f"{name}: tham chiếu tới chính vùng {owner} — thực thể trong vùng không mang _REF")
            continue
        base = ent.base
        owner_doc = ctx.docs.get(owner)
        in_owner_er = bool(owner_doc and owner_doc.er and base in owner_doc.er.entities
                           and not owner_doc.er.entities[base].is_ref)
        if ctx.owner_1a.get(base) not in (None, owner):
            rep.fail(4, at, f"{name}: 1A ghi {base} thuộc vùng {ctx.owner_1a[base]}, không phải {owner}")
        elif owner_doc and owner_doc.er:
            if not in_owner_er:
                rep.fail(4, at, f"{name}: vùng {owner} không có thực thể {base} trên erDiagram")
            else:
                owner_first = owner_doc.er.entities[base].attrs[:1]
                if owner_first and owner_first[0].name != a.name:
                    rep.warn(4, f"{doc.rel}:{a.line}", f"{name}.{a.name}: nên trùng tên định danh của {base} "
                             f"ở vùng {owner} ({owner_first[0].name})")
        elif base not in ctx.owner_1a:
            rep.warn(4, at, f"{name}: chưa thấy {base} ở vùng {owner} (vùng đó chưa có erDiagram)")


def known_terms(ctx: Ctx) -> set[str]:
    terms = set(ctx.tier1) | set(ctx.charter)
    for d in ctx.docs.values():
        terms |= set(d.tier2)
        if d.er:
            for ent in d.er.entities.values():
                terms.add(ent.name)
                terms.add(ent.base)
                for a in ent.attrs:
                    if a.type == "enum":
                        terms |= {v.strip() for v in s1.strip_tags(a.comment).split(",") if v.strip()}
    return terms


def lane_names(ctx: Ctx) -> dict[str, str]:
    """nhãn làn hợp lệ → loại ('actor', 'external', mã vùng)."""
    names: dict[str, str] = {}
    for term, row in ctx.tier1.items():
        if "Actor" in row["kinds"]:
            names[row["display"]] = "actor"
        elif "External System" in row["kinds"]:
            names[row["display"]] = "external"
    for code, ch in ctx.charter.items():
        names[ch.name] = code
    return names


def check_flows(ctx: Ctx, doc: DomainDoc, terms: set[str]) -> None:
    rep = ctx.rep
    flows = [loc for loc in doc.located if loc.block.kind in ("flowchart", "graph")]
    if not flows and not NO_FLOW_RE.search(doc.text):
        rep.add(ctx.level(doc.code, "behaviour"), 5, doc.rel,
                "chưa có lưu đồ nào và chưa ghi 'Không có quy trình qua bộ lọc: <lý do>'")
    lanes_ok = lane_names(ctx)
    dt_headings = {m.group(0) for m in DT_RE.finditer("\n".join(
        ln for ln in doc.text.splitlines() if ln.lstrip().startswith("#")))}
    for loc in flows:
        where = f"{doc.rel}:{loc.fence}"
        if not loc.heading.startswith("Quy trình"):
            rep.warn(5, where, "lưu đồ nên nằm dưới mục '### Quy trình: <tên>'")
        flow = parse_flowchart(loc.block)
        for no, s in flow.unparsed:
            rep.warn(5, f"{doc.rel}:{no}", f"script không đọc được dòng này (dùng cú pháp đơn giản, một khai báo một dòng): {s[:60]}")
        lane_kind: dict[str, str | None] = {}
        for sid, (label, no, _) in flow.lanes.items():
            lab = s1.strip_tags(label)
            if TECH_LANE_RE.search(lab):
                rep.fail(5, f"{doc.rel}:{no}", f"làn \"{lab}\" chia theo tầng kỹ thuật — làn là tác nhân, hệ thống ngoài hoặc vùng")
            kind = lanes_ok.get(lab) or lanes_ok.get(re.sub(r"\s*\([^)]*\)\s*$", "", lab))
            if kind is None:
                rep.warn(5, f"{doc.rel}:{no}", f"làn \"{lab}\" không khớp Tên hiển thị của tác nhân/hệ thống ngoài "
                         "(Tầng 1) hay tên vùng nào")
            lane_kind[sid] = kind
        if len(flow.lanes) > 5:
            rep.warn(5, where, f"{len(flow.lanes)} làn — tối đa 5, nhiều làn khó đọc")
        for sid, kind in lane_kind.items():
            if kind in ctx.charter and kind != doc.code and frozenset((doc.code, kind)) not in ctx.channels:
                rep.add(ctx.level(doc.code, "behaviour") or "WARN", 9, f"{doc.rel}:{flow.lanes[sid][1]}",
                        f"lưu đồ có làn của vùng {kind} nhưng 1B chưa có mũi tên giữa {doc.code} và {kind} — "
                        "kênh mới phải hỏi người dùng rồi thêm vào 1B")
        n = len(flow.nodes)
        if n > 15 or n < 7:
            rep.warn(5, where, f"{n} nút — lưu đồ nên khoảng 7–15 nút ({'tách quy trình' if n > 15 else 'quy trình có thật sự qua bộ lọc?'})")
        outgoing: dict[str, list[FEdge]] = {}
        incoming: set[str] = set()
        for e in flow.edges:
            outgoing.setdefault(e.src, []).append(e)
            incoming.add(e.dst)
        for nid, node in flow.nodes.items():
            at = f"{doc.rel}:{node.line}"
            if not node.shape:
                rep.warn(5, at, f"nút {nid} chưa khai báo hình khối và nhãn")
            elif node.shape not in ("stadium", "rect", "diamond"):
                rep.warn(5, at, f"nút {nid}: hình '{node.shape}' ngoài quy ước (sân vận động / chữ nhật / thoi)")
            if node.lane is None and flow.lanes:
                rep.warn(5, at, f"nút {nid} nằm ngoài mọi làn")
            outs = outgoing.get(nid, [])
            if not outs and node.shape != "stadium":
                rep.fail(5, at, f"nút {nid} bỏ lửng: không có mũi tên đi ra và không phải kết cục (['…'])")
            if nid not in incoming and node.shape not in ("stadium", ""):
                rep.warn(5, at, f"nút {nid} không có mũi tên đi vào — điểm kích hoạt nên là hình sân vận động")
            if node.shape == "diamond":
                if len(outs) < 2:
                    rep.warn(5, at, f"hình thoi {nid} chỉ có {len(outs)} nhánh ra")
                for e in outs:
                    if not e.label:
                        rep.fail(5, f"{doc.rel}:{e.line}", f"nhánh {nid} → {e.dst} ra từ hình thoi thiếu nhãn")
            for m in DT_RE.finditer(node.label):
                if m.group(0) not in dt_headings:
                    rep.fail(11, at, f"{m.group(0)} được nhắc trên hình thoi nhưng chưa có mục Bảng Quyết định")
            for tok in TERM_TOKEN_RE.findall(node.label):
                if tok not in terms:
                    rep.warn(5, at, f"nút {nid}: '{tok}' không có trong Từ điển hay erDiagram — sai chính tả?")
        for sid, kind in lane_kind.items():
            if kind in ctx.charter and kind != doc.code:
                members = [flow.nodes[n] for n in flow.nodes if flow.nodes[n].lane == sid]
                diamonds = [m.id for m in members if m.shape == "diamond"]
                rects = [m.id for m in members if m.shape == "rect"]
                if diamonds or len(rects) > 2:
                    rep.warn(5, f"{doc.rel}:{flow.lanes[sid][1]}", f"làn của vùng {kind} có "
                             f"{len(diamonds)} hình thoi, {len(rects)} hành động — vùng khác chỉ vẽ hộp ủy thác")


def check_states(ctx: Ctx, doc: DomainDoc, terms: set[str]) -> None:
    rep = ctx.rep
    sds = [loc for loc in doc.located if loc.block.kind in ("stateDiagram-v2", "stateDiagram")]
    escaped = set(NO_STATE_RE.findall(doc.text))
    drawn: dict[str, int] = {}
    for loc in sds:
        where = f"{doc.rel}:{loc.fence}"
        m = re.search(r"Vòng đời\s*`([A-Z][A-Z0-9_]*)`", loc.heading)
        sd = parse_state(loc.block)
        for no, s in sd.unparsed:
            rep.warn(6, f"{doc.rel}:{no}", f"script không đọc được dòng này (trạng thái lồng nhau?): {s[:60]}")
        if not m:
            rep.fail(6, where, "vòng đời phải nằm dưới mục '### Vòng đời `<THỰC_THỂ>`' để biết sơ đồ của thực thể nào")
            entity = None
        else:
            entity = m.group(1)
            if entity in drawn:
                rep.fail(6, where, f"{entity} có hai sơ đồ vòng đời (dòng {drawn[entity]}) — một thực thể một sơ đồ")
            drawn.setdefault(entity, loc.fence)
        if len(sd.states) < 3:
            rep.warn(6, where, f"chỉ {len(sd.states)} trạng thái — vòng đời chỉ vẽ khi có từ 3 trạng thái")
        outs: dict[str, int] = {}
        for a, b, label, no in sd.transitions:
            outs[a] = outs.get(a, 0) + 1
            if b != "[*]" and not label:
                rep.fail(6, f"{doc.rel}:{no}", f"mũi tên {a} → {b} thiếu nhãn sự kiện")
            if label and len(label.split()) > 10:
                rep.warn(6, f"{doc.rel}:{no}", f"nhãn {a} → {b} dài hơn 10 từ — dễ chồng chữ")
            tokens = TERM_TOKEN_RE.findall(label or "")
            for tok in tokens:
                if tok not in terms:
                    rep.warn(6, f"{doc.rel}:{no}", f"nhãn {a} → {b}: '{tok}' không có trong Từ điển hay erDiagram — sai chính tả?")
            if label and TIME_LABEL_RE.match(label) and not tokens:
                rep.warn(6, f"{doc.rel}:{no}", f"nhãn {a} → {b} là chuyển theo thời gian — gọi tên chính sách "
                         "(Hết <CHÍNH_SÁCH>), giá trị ghi ở dòng Domain Policy hoặc dòng Tầng 1")
        if ctx.gate or ctx.progress.get(doc.code, {}).get("status") == "Chờ xác nhận khóa":
            waiting = [s for s in sd.states if not any(a == s and b == "[*]" for a, b, _, _ in sd.transitions)]
            if waiting:
                rep.info(6, where, "trạng thái chưa phải cuối — rà 3 câu ép biên (hủy ngang, quá hạn, thất bại) cho: "
                         + ", ".join(waiting))
        for state, no in sd.states.items():
            if not s1.UPPER_SNAKE_RE.match(state):
                rep.fail(6, f"{doc.rel}:{no}", f"trạng thái '{state}' phải là UPPER_SNAKE_CASE")
            if outs.get(state, 0) == 0:
                rep.fail(6, f"{doc.rel}:{no}", f"trạng thái {state} cụt: không đi tiếp và không về [*]")
        if entity is None:
            continue
        ent = doc.er.entities.get(entity) if doc.er else None
        if ent is None or ent.is_ref:
            rep.fail(6, where, f"{entity} không phải thực thể trên erDiagram của vùng {doc.code}")
            continue
        values = ent.enum_values()
        if values is None:
            rep.fail(6, where, f"{entity} chưa có thuộc tính 'enum status' trên erDiagram")
            continue
        missing = [v for v in values if v not in sd.states]
        extra = [s for s in sd.states if s not in values]
        if missing:
            rep.fail(6, where, f"{entity}: giá trị enum status chưa có trên vòng đời: {', '.join(missing)}")
        if extra:
            rep.fail(6, where, f"{entity}: trạng thái chưa có trong enum status: {', '.join(extra)}")
    if doc.er:
        for name, ent in doc.er.entities.items():
            if ent.is_ref or name in drawn or name in escaped:
                continue
            values = ent.enum_values()
            if values and len(values) >= 3 and ctx.level(doc.code, "behaviour"):
                rep.warn(6, f"{doc.rel}:{ent.line}", f"{name} có enum status {len(values)} giá trị nhưng chưa có vòng đời — "
                         f"vẽ, hoặc ghi 'Không vẽ vòng đời: `{name}` — <lý do>'")


def check_glossary_links(ctx: Ctx, doc: DomainDoc) -> None:
    rep = ctx.rep
    if doc.er is None:
        return
    for name, ent in doc.er.entities.items():
        if ent.is_ref:
            continue
        at = f"{doc.rel}:{ent.line}"
        row2 = doc.tier2.get(name)
        row1 = ctx.tier1.get(name)
        other = next((c for c, d in ctx.docs.items() if c != doc.code and name in d.tier2), None)
        if row2 is None and row1 is None:
            hint = f" (đang định nghĩa ở vùng {other})" if other else ""
            rep.fail(7, at, f"{name} không có trong Từ điển Vùng hay Tầng 1{hint}")
            continue
        group = ent.group()
        if row2 is not None:
            if not row2.kind.startswith("Entity"):
                rep.fail(7, at, f"{name}: Từ điển Vùng phân loại '{row2.kind}' — thực thể phải là Entity (Nhóm 1/2)")
            elif group and f"Nhóm {group}" not in row2.kind:
                rep.fail(7, at, f"{name}: erDiagram ghi 'Nhóm {group}:' nhưng Từ điển Vùng ghi '{row2.kind}'")
        elif row1 is not None:
            if not any(k.startswith("Entity") for k in row1["kinds"]):
                rep.fail(7, at, f"{name}: Tầng 1 phân loại {'/'.join(row1['kinds'])} — thực thể mới cần dòng Entity ở Từ điển Vùng")
            elif group == "2":
                rep.warn(7, at, f"{name}: thực thể Tầng 1 giữ nguyên thường là Nhóm 1")
    for term, row in doc.tier2.items():
        if row.kind.startswith("Entity") and term not in doc.er.entities and ctx.level(doc.code, "er"):
            rep.warn(7, f"{doc.rel}:{row.line}", f"{term} phân loại Entity nhưng không có trên erDiagram của vùng")


def check_context_coverage(ctx: Ctx, map_text: str) -> None:
    """Mỗi tác nhân và hệ thống ngoài của Bước 1 phải có vùng nhận việc với nó."""
    corpus = map_text + "\n".join(d.text for d in ctx.docs.values())
    level = "FAIL" if ctx.gate else "WARN"
    for term, row in ctx.tier1.items():
        if not ({"Actor", "External System"} & set(row["kinds"])) or not row["display"]:
            continue
        if row["display"] not in corpus:
            ctx.rep.add(level, 1, f"{GLOSSARY_FILE}:{row['line']}", f"\"{row['display']}\" (Bước 1) chưa được vùng nào "
                        "nhận: nêu trong Hồ sơ Vùng (cột Trách nhiệm) hoặc làm làn trên lưu đồ của vùng xử lý nó")


def check_seed_trail(ctx: Ctx) -> None:
    rep = ctx.rep
    placed = set(ctx.owner_1a)
    for d in ctx.docs.values():
        if d.er:
            placed |= {n for n, e in d.er.entities.items() if not e.is_ref}
    origins = "\n".join(r.origin for d in ctx.docs.values() for r in d.tier2.values())
    level = ctx.trail_level()
    for term, row in ctx.tier1.items():
        if "Entity (Seed)" not in row["kinds"] or term in placed:
            continue
        at = f"{GLOSSARY_FILE}:{row['line']}"
        if not POINTER_RE.search(row["definition"]):
            rep.add(level, 7, at, f"{term} (Bước 1) không còn trên 1A hay erDiagram vùng nào — thêm ghi chú "
                    "'→ Bước 2: <thay bằng gì, ở đâu>' vào ô Định nghĩa")
        if not re.search(rf"\b{re.escape(term)}\b", origins):
            rep.add(level, 7, at, f"{term} (Bước 1) chưa có vết ở cột Nguồn gốc của Từ điển Vùng nào")
    for entity, code in ctx.owner_1a.items():
        doc = ctx.docs.get(code)
        if entity in ctx.tier1 or (doc and entity in doc.tier2):
            continue
        rep.fail(7, DOMAINS_FILE, f"{entity} trên 1A chưa có định nghĩa ở Tầng 1 hay Từ điển Vùng {code}")


def check_tier2_unique(ctx: Ctx) -> None:
    seen: dict[str, str] = {}
    for code, d in ctx.docs.items():
        for term, row in d.tier2.items():
            if term in seen:
                ctx.rep.fail(7, f"{d.rel}:{row.line}", f"{term} đã định nghĩa ở vùng {seen[term]} — một tên một nghĩa")
            seen.setdefault(term, code)


def check_invariants(ctx: Ctx, doc: DomainDoc, all_codes: dict[str, str], terms: set[str]) -> None:
    rep = ctx.rep
    role = ctx.charter[doc.code].role
    t = find(doc.tabs, "Mã luật")
    if t is None or not t.rows:
        if role != "Generic":
            rep.add(ctx.level(doc.code, "inv"), 8, doc.rel, f"vùng {role} chưa có Bảng Bất biến (cột 'Mã luật', …) — bắt buộc với Core và Supporting")
        return
    ci = {k: col(t, k) for k in ("Mã luật", "Phát biểu", "Thực thể", "Hệ quả")}
    for key, idx in ci.items():
        if idx is None:
            rep.fail(8, f"{doc.rel}:{t.line}", f"Bảng Bất biến thiếu cột '{key}'")
    if None in ci.values():
        return
    for line, cells in t.rows:
        at = f"{doc.rel}:{line}"
        code = cell(cells, ci["Mã luật"])
        m = INV_RE.match(code)
        if not m:
            rep.fail(8, at, f"mã '{code}' không đúng dạng INV-{doc.code}-01")
        elif m.group("code") != doc.code:
            rep.fail(8, at, f"mã {code} mang mã vùng {m.group('code')}, nhưng nằm ở vùng {doc.code}")
        if code in all_codes:
            rep.fail(8, at, f"mã {code} bị trùng ({all_codes[code]})")
        all_codes.setdefault(code, at)
        for key in ("Phát biểu", "Thực thể", "Hệ quả"):
            if not cell(cells, ci[key]):
                rep.fail(8, at, f"{code}: ô '{key}' trống")
        for tok in TERM_TOKEN_RE.findall(cell(cells, ci["Phát biểu"])):
            if tok not in terms:
                rep.warn(8, at, f"{code}: '{tok}' trong phát biểu không có trong Từ điển, erDiagram hay enum — sai chính tả?")
        for name in backticked(cells[ci["Thực thể"]] if ci["Thực thể"] < len(cells) else ""):
            if name not in terms:
                rep.warn(8, at, f"{code}: '{name}' không phải thực thể hay thuật ngữ đã biết")


def check_role_depth(ctx: Ctx, doc: DomainDoc) -> None:
    role = ctx.charter[doc.code].role
    kinds = [loc.block.kind for loc in doc.located]
    if role == "Core" and not ctx.compact and ctx.level(doc.code, "behaviour") and not any(k in ("flowchart", "graph", "stateDiagram-v2", "stateDiagram") for k in kinds):
        ctx.rep.warn(2, doc.rel, "vùng Core chưa có lưu đồ hay vòng đời nào — vùng lõi cần phân tích sâu")
    for no, line in enumerate(doc.text.splitlines(), 1):
        if USE_CASE_RE.search(line):
            ctx.rep.warn(2, f"{doc.rel}:{no}", "nhắc tới Use Case — Bước 2 không làm Use Case")
        if TECH_TEXT_RE.search(line):
            ctx.rep.warn(10, f"{doc.rel}:{no}", f"có từ khóa công nghệ '{TECH_TEXT_RE.search(line).group(0)}' — "
                         "câu hỏi kỹ thuật thì ghi vào Câu hỏi treo cho Bước 3–4")


# ---------------------------------------------------------------- criterion 9: progress & back-patch
def check_progress(ctx: Ctx) -> None:
    rep = ctx.rep
    if not ctx.progress:
        return
    order_role = []
    for code, p in ctx.progress.items():
        at = f"{STATE_FILE}:{p['line']}"
        if code not in ctx.charter:
            rep.fail(9, at, f"vùng {code} trong bảng tiến độ không có trong Hồ sơ Vùng")
            continue
        if p["role"] and p["role"] != ctx.charter[code].role:
            rep.warn(9, at, f"{code}: vai trò '{p['role']}' khác Hồ sơ Vùng ({ctx.charter[code].role})")
        status = p["status"]
        if not DOMAIN_STATUS_RE.match(status):
            rep.warn(9, at, f"{code}: trạng thái '{status}' không hợp lệ (Chưa làm / Đang làm — Nhịp 1|2|3 / "
                     "Chờ xác nhận khóa / Đã khóa)")
        try:
            rounds = int(p["rounds"])
        except ValueError:
            rounds = None
            rep.warn(9, at, f"{code}: cột Vòng phải là số (đang là '{p['rounds']}')")
        if p["ripples"].isdigit() and int(p["ripples"]) >= 2:
            chosen = ctx.decisions.get(("Gợn sóng", code))
            if chosen:
                rep.info(9, at, f"{code}: gợn sóng {p['ripples']} lần — người dùng đã chọn: {chosen[:60]}")
            elif status != "Đã khóa" or ctx.gate:
                rep.add("FAIL" if ctx.gate else "WARN", 9, at,
                        f"{code}: bị gợn sóng mở lại {p['ripples']} lần — hỏi người dùng có nên gộp vùng này với vùng gây "
                        f"gợn sóng không, rồi ghi dòng 'Gợn sóng `{code}`: <lựa chọn>' dưới bảng tiến độ")
        if rounds is not None and rounds > 3:
            chosen = ctx.decisions.get(("Cầu dao", code))
            if chosen:
                rep.info(9, at, f"{code}: {rounds} vòng — người dùng đã chọn ở cầu dao: {chosen[:60]}")
            else:
                rep.add("FAIL" if ctx.gate else "WARN", 9, at,
                        f"{code}: đã {rounds} vòng — quá cầu dao 3 vòng, phải hỏi người dùng tách vùng hay thu phạm vi, "
                        f"rồi ghi dòng 'Cầu dao `{code}`: <lựa chọn>' dưới bảng tiến độ")
        delta_empty = p["delta"] in ("", "—", "-")
        if status == "Đã khóa" and not delta_empty:
            rep.fail(9, at, f"{code}: đã khóa nhưng còn việc dở: {p['delta'][:60]}")
        if ctx.gate and status != "Đã khóa":
            rep.fail(9, at, f"{code}: trạng thái '{status}' — mọi vùng phải 'Đã khóa' trước cổng duyệt cuối Bước 2")
        if ctx.gate and not delta_empty:
            rep.fail(9, at, f"{code}: Delta Queue chưa rỗng")
        if (status != "Chưa làm" and not (ctx.map_status or "").startswith(("Đã duyệt", "Không áp dụng"))
                and not ctx.map_approved_before):
            rep.warn(9, at, f"{code}: đã làm vùng trong khi bản đồ vùng chưa được duyệt")
        order_role.append((p["order"], ROLES.index(ctx.charter[code].role) if ctx.charter[code].role in ROLES else 0, code))
    for code, ch in ctx.charter.items():
        if code not in ctx.progress:
            rep.fail(9, STATE_FILE, f"vùng {code} chưa có dòng trong bảng tiến độ Bước 2")
    ranked = sorted(order_role, key=lambda x: int(x[0]) if x[0].isdigit() else 99)
    for (o1, r1, c1), (o2, r2, c2) in zip(ranked, ranked[1:]):
        if r2 < r1:
            rep.warn(9, STATE_FILE, f"thứ tự làm: {c2} ({ROLES[r2]}) nên làm trước {c1} ({ROLES[r1]})")


def check_backpatch(ctx: Ctx) -> None:
    rep = ctx.rep
    for code, doc in ctx.docs.items():
        if doc.er is None:
            continue
        level = ctx.level(code) or "WARN"
        if ctx.single:
            continue  # một vùng: không có Sơ đồ 1A để đồng bộ
        internal_g1 = {n for n, e in doc.er.entities.items() if not e.is_ref and e.group() == "1"}
        on_1a = {e for e, c in ctx.owner_1a.items() if c == code}
        for name in sorted(internal_g1 - on_1a):
            where = ctx.owner_1a.get(name)
            msg = f"{name} (Nhóm 1 của vùng {code}) " + (f"đang ghi ở vùng {where} trên 1A" if where else "chưa có trên 1A")
            rep.add(level, 9, f"{doc.rel}:{doc.er.entities[name].line}", msg + " — đồng bộ ngược lên 1A")
        for name in sorted(on_1a - set(doc.er.entities)):
            rep.add(level, 9, DOMAINS_FILE, f"{name} ở khung {code} trên 1A nhưng không có trên erDiagram của vùng — đồng bộ 1A")


# ---------------------------------------------------------------- criterion 10/11
def check_open_questions(ctx: Ctx, text: str) -> None:
    rep = ctx.rep
    t = find(tables(text), "Mã")
    if t is None:
        rep.fail(10, OQ_FILE, "không tìm thấy bảng Câu hỏi treo")
        return
    status_col, stage_col = col(t, "Trạng thái"), col(t, "Chặng")
    if status_col is None:
        rep.fail(10, f"{OQ_FILE}:{t.line}", "bảng Câu hỏi treo thiếu cột 'Trạng thái' — thêm khi vào Bước 2, dòng cũ ghi 'Mở'")
    seen: dict[str, int] = {}
    for line, cells in t.rows:
        at = f"{OQ_FILE}:{line}"
        values = [s1.clean_cell(c) for c in cells] + [""] * (len(t.header) - len(cells))
        qid = values[0]
        if not s1.OQ_ID_RE.match(qid):
            rep.fail(10, at, f"mã '{qid}' không đúng dạng OQ-01")
        elif qid in seen:
            rep.fail(10, at, f"mã {qid} bị trùng (dòng {seen[qid]})")
        seen.setdefault(qid, line)
        for head, value in zip(t.header, values):
            if not value:
                rep.fail(10, at, f"{qid}: ô '{head}' trống")
        if status_col is None:
            continue
        status = values[status_col]
        if status != "Mở" and not status.startswith(("Đã giải quyết", "Hoãn")):
            rep.fail(10, at, f"{qid}: Trạng thái '{status}' không hợp lệ (Mở / Đã giải quyết — <ở đâu> / Hoãn — <lý do>)")
        elif status.startswith("Đã giải quyết") and "—" not in status and " - " not in status:
            rep.warn(10, at, f"{qid}: ghi nơi giải quyết, dạng 'Đã giải quyết — <file: phần tử>'")
        stage = values[stage_col] if stage_col is not None else ""
        if ctx.gate and status == "Mở" and re.search(r"Bước\s*2\b", stage):
            rep.fail(10, at, f"{qid}: dự kiến giải quyết ở Bước 2 nhưng còn 'Mở' — giải quyết, hoặc dời bước kèm lý do")


def check_common(ctx: Ctx, texts: dict[str, str]) -> None:
    rep = ctx.rep
    for name, text in texts.items():
        for no, line in enumerate(text.splitlines(), 1):
            for m in s1.PLACEHOLDER_RE.finditer(line):
                rep.fail(11, f"{name}:{no}", f"chỗ trống của file mẫu chưa điền: {m.group(0)}")
            if NOTE_LINE_RE.match(line):
                continue  # dòng ghi chú tiến độ nhắc lại câu đang hỏi, không phải nội dung
            if s1.ASSUMPTION_RE.search(line):
                rep.warn(11, f"{name}:{no}", "còn [Giả định] — hỏi người dùng hoặc được họ chấp nhận để lại")
            if s1.KEPT_ASSUMPTION_RE.search(line):
                rep.info(11, f"{name}:{no}", s1.KEPT_MSG)
            if s1.PROPOSAL_RE.search(line):
                rep.info(11, f"{name}:{no}", "điểm chốt theo đề xuất của Claude — liệt kê ở điểm duyệt")


def check_state_file(ctx: Ctx, text: str) -> None:
    rep = ctx.rep
    t = find(tables(text), "Bước", "Trạng thái")
    steps: dict[str, tuple[str, int]] = {}
    if t is not None:
        sc, vc = col(t, "Bước"), col(t, "Trạng thái")
        for line, cells in t.rows:
            steps[cell(cells, sc)] = (cell(cells, vc), line)
    s1_status, line1 = steps.get("1", ("", 0))
    s2_status, line2 = steps.get("2", ("", 0))
    if not s1_status.startswith("Đã duyệt") and s2_status == "Cần rà lại":
        rep.info(11, f"{STATE_FILE}:{line1}", f"Bước 1 đang '{s1_status}' — rà lại Bước 2 sau khi Bước 1 duyệt lại")
    elif not s1_status.startswith("Đã duyệt"):
        rep.fail(11, f"{STATE_FILE}:{line1}", f"Bước 1 đang '{s1_status or '(không rõ)'}' — chỉ làm Bước 2 khi Bước 1 đã duyệt")
    if ctx.gate and not (s2_status in ("Chờ duyệt", "Cần rà lại") or s2_status.startswith("Đã duyệt")):
        rep.warn(11, f"{STATE_FILE}:{line2}", f"đang xin duyệt nhưng Bước 2 là '{s2_status}' — đặt 'Chờ duyệt' trước khi trình")
    if ctx.map_gate and not (ctx.map_status == "Chờ duyệt" or (ctx.map_status or "").startswith("Đã duyệt")):
        rep.warn(11, STATE_FILE, f"đang xin duyệt bản đồ vùng nhưng trạng thái là '{ctx.map_status}' — đặt 'Chờ duyệt' trước khi trình")


# ---------------------------------------------------------------- main
def run(directory: Path, gate: bool = False, map_gate: bool = False) -> tuple[Report, int]:
    rep = Report()
    required = [DOMAINS_FILE, GLOSSARY_FILE, OQ_FILE, STATE_FILE]
    rep.missing = [n for n in required if not (directory / n).exists()]
    if rep.missing:
        return rep, 2
    ctx = Ctx(directory, gate, map_gate, rep)
    raw = {n: (directory / n).read_text(encoding="utf-8") for n in required}
    texts = {n: blank_comments(t) for n, t in raw.items()}
    import scale
    ctx.single = scale.single_domain(directory)
    ctx.compact = scale.compact_single_domain(directory)
    ctx.grouped = scale.expanded_splits(directory)[0]
    load_tier1(ctx, texts[GLOSSARY_FILE])
    load_charter(ctx, texts[DOMAINS_FILE])
    load_progress(ctx, texts[STATE_FILE])
    check_map(ctx, texts[DOMAINS_FILE])
    load_domains(ctx)
    for doc in ctx.docs.values():
        load_tier2(ctx, doc)
        check_domain_er(ctx, doc)
    check_tier2_unique(ctx)
    terms = known_terms(ctx)
    inv_codes: dict[str, str] = {}
    for doc in ctx.docs.values():
        check_refs(ctx, doc)
        check_flows(ctx, doc, terms)
        check_states(ctx, doc, terms)
        check_glossary_links(ctx, doc)
        check_invariants(ctx, doc, inv_codes, terms)
        check_role_depth(ctx, doc)
    check_seed_trail(ctx)
    check_context_coverage(ctx, texts[DOMAINS_FILE])
    check_progress(ctx)
    check_backpatch(ctx)
    check_open_questions(ctx, texts[OQ_FILE])
    # Nhật ký cổng duyệt chép lại các điểm (Claude đề xuất) đã duyệt: không đếm lại.
    common = {DOMAINS_FILE: texts[DOMAINS_FILE], STATE_FILE: blank_section(texts[STATE_FILE], "Nhật ký cổng duyệt"),
              OQ_FILE: texts[OQ_FILE]}
    common.update({d.rel: d.text for d in ctx.docs.values()})
    check_common(ctx, common)
    check_state_file(ctx, texts[STATE_FILE])
    s1.add_scale_findings(rep, 11, directory, gate or map_gate)
    return rep, 1 if rep.count("FAIL") else 0


MAP_GATE_CRITERIA = {1, 7, 11}  # phần có ở lúc duyệt bản đồ vùng


def print_report(directory: Path, rep: Report, mode: str) -> None:
    print(f"Kiểm tra Bước 2 — {directory}{mode}\n")
    for crit, title in CRITERIA.items():
        label = f"{crit}." if crit <= 10 else "–"
        status = rep.status(crit)
        if mode == " (--map-gate)" and crit not in MAP_GATE_CRITERIA and not rep.issues[crit]:
            print(f"[ — ] {label} {title} (chưa áp dụng ở điểm duyệt bản đồ vùng)")
            continue
        print(f"[{status}] {label} {title}")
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
    args = [a for a in argv[1:] if not a.startswith("--")]
    gate, map_gate = "--gate" in argv[1:], "--map-gate" in argv[1:]
    directory = Path(args[0]) if args else Path("docs/design")
    rep, code = run(directory, gate, map_gate)
    if code == 2:
        print(f"Thiếu file trong {directory}: {', '.join(rep.missing)}")
    else:
        mode = " (--gate)" if gate else " (--map-gate)" if map_gate else ""
        print_report(directory, rep, mode)
    return code


if __name__ == "__main__":
    sys.exit(main(sys.argv))
