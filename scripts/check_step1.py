#!/usr/bin/env python3
"""Kiểm phần đo được của checklist 8 tiêu chí Bước 1 (skill software-design).

Dùng:   python check_step1.py [thư mục tài liệu] [--gate]   (mặc định: docs/design)
        --gate: chạy lúc xin duyệt; thêm kiểm trạng thái Bước 1 phải là 'Chờ duyệt'.
Đọc:    01-context.md, glossary.md, open-questions.md, README.md
In:     PASS / FAIL / WARN cho từng tiêu chí, kèm file:dòng.
Mã thoát: 0 = không có FAIL, 1 = còn FAIL, 2 = thiếu file bắt buộc.

Script chỉ kiểm phần cơ học. Phần cần hiểu nghĩa (vai trò nghiệp vụ, động từ cụ thể,
định nghĩa có ý nghĩa, câu hỏi treo đã đủ) được in ra dưới dạng "Claude tự xét".
"""
from __future__ import annotations

import re
import sys
import unicodedata
from dataclasses import dataclass, field
from pathlib import Path

CONTEXT_FILE = "01-context.md"
GLOSSARY_FILE = "glossary.md"
OQ_FILE = "open-questions.md"
STATE_FILE = "README.md"
STATE_MARKER = "<!-- software-design:state -->"

# ---------------------------------------------------------------- C4 vocabulary
PERSON = {"Person", "Person_Ext"}
INTERNAL_SYSTEM = {"System", "SystemDb", "SystemQueue"}
EXTERNAL_SYSTEM = {"System_Ext", "SystemDb_Ext", "SystemQueue_Ext"}
# Một sơ đồ C4 (hàng 4 ô) xếp sạch được tối đa chừng này tác nhân và hệ thống ngoài; quá thì tách theo
# nhóm luồng (step-1-context.md mục 4). Hàng 4 hệ thống ngoài luôn có mũi tên xuyên hộp.
MAX_PERSONS_PER_DIAGRAM = 4
MAX_EXTS_PER_DIAGRAM = 3
BOUNDARY = {"Boundary", "Enterprise_Boundary", "System_Boundary", "Container_Boundary"}
REL = {"Rel", "BiRel", "Rel_U", "Rel_Up", "Rel_D", "Rel_Down", "Rel_L", "Rel_Left",
       "Rel_R", "Rel_Right", "Rel_Back", "Rel_Neighbor", "RelIndex"}
STYLE = {"UpdateElementStyle", "UpdateRelStyle", "UpdateLayoutConfig", "UpdateBoundaryStyle",
         "AddElementTag", "AddRelTag", "AddBoundaryTag"}

GENERIC_LABELS = {
    "sử dụng", "dùng", "kết nối", "tương tác", "gọi", "gọi api", "api", "dữ liệu",
    "gửi dữ liệu", "nhận dữ liệu", "trao đổi dữ liệu", "truy cập", "liên kết", "đồng bộ",
    "uses", "use", "connects", "connect", "interacts", "interact", "calls", "call", "data",
    "request", "requests", "api call", "sync", "access",
}
PROTOCOL_RE = re.compile(
    r"\b(GET|POST|PUT|PATCH|DELETE)\b|/api/|\b(?i:json|xml|rest|restful|grpc|https?|soap|"
    r"websocket|sql|tcp|amqp|mqtt)\b")
TECH_WORDS_RE = re.compile(
    r"(?i)\b(postgre(?:s|sql)|mysql|mariadb|mongodb|redis|kafka|rabbitmq|elasticsearch|"
    r"kubernetes|k8s|docker|react|angular|vue|next\.js|spring|django|laravel|node\.js|nestjs|"
    r"microservices?|frontend|backend|web app|mobile app|api gateway|lambda|sqs|sns|firebase|"
    r"graphql|nginx)\b")

# ---------------------------------------------------------------- ER vocabulary
ER_LEFT = r"(?:\|o|\|\||\}o|\}\|)"
ER_RIGHT = r"(?:o\||\|\||o\{|\|\{)"
ER_NAME = r"[^\W\d][\w\-]*"  # nhận cả chữ có dấu để báo lỗi rõ ràng
ER_REL_RE = re.compile(
    rf"^\s*(?P<a>{ER_NAME})\s*(?P<card>{ER_LEFT}(?:--|\.\.){ER_RIGHT})\s*(?P<b>{ER_NAME})"
    rf"\s*:\s*(?P<label>.*?)\s*$")
ER_BLOCK_START_RE = re.compile(rf"^\s*(?P<name>{ER_NAME})\s*\{{\s*$")
ER_DECL_RE = re.compile(rf"^\s*(?P<name>{ER_NAME})\s*$")
ER_ATTR_RE = re.compile(
    r'^\s*(?P<type>[A-Za-z_][A-Za-z0-9_\-\[\]\(\)]*)\s+(?P<name>\*?[^\W\d][\w\-]*)'
    r'(?P<rest>.*)$')
CONCEPT_TYPES = {"string", "text", "number", "money", "datetime", "date", "time", "boolean", "enum"}
TECH_COLUMNS = {"id", "uuid", "guid", "created_at", "updated_at", "deleted_at", "created_by",
                "updated_by", "deleted_by", "version", "row_version", "lock_version",
                "is_deleted", "etag"}
# FAIL chỉ cho tên chắc chắn là kỹ thuật/mã nguồn. Từ có thể là nghiệp vụ (JOB_POSTING,
# DRIVER_LOG, AUDIT_REPORT, DENTAL_SERVICE, MEDICAL_HISTORY…) chỉ WARN hoặc không báo.
TECH_FAIL_RE = re.compile(
    r"(^|_)(IDEMPOTENCY|IDEMPOTENT|OUTBOX|INBOX|DEAD_LETTER|DLQ|EVENT_STORE|SAGA|MIGRATION|CACHE|"
    r"WEBHOOK|RETRY|CONTROLLER|REPOSITORY|MIDDLEWARE)(_|$)"
    r"|^(AUDIT_LOG|AUDIT_TRAIL|EVENT_LOG|ERROR_LOG|ACCESS_LOG|JOB_QUEUE|MESSAGE_QUEUE|BACKGROUND_JOB|"
    r"CRON_JOB|DISTRIBUTED_LOCK)$")
TECH_WARN_RE = re.compile(
    r"(^|_)(LOG|LOGS|JOB|JOBS|QUEUE|LOCK|CHECKPOINT|AUDIT|SESSION|TOKEN|SERVER|MODULE|WORKER|HANDLER)(_|$)")
GROUP2_RE = re.compile(r"(^|_)(HOLD|SNAPSHOT|TRANSITION)(_|$)|(STATUS|STATE)_HISTORY")
UPPER_SNAKE_RE = re.compile(r"^[A-Z][A-Z0-9]*(_[A-Z0-9]+)*$")
PASCAL_RE = re.compile(r"^[A-Z][a-z0-9]+([A-Z][a-z0-9]*)*$")

GLOSSARY_KINDS = {"Actor", "External System", "Entity (Seed)", "Domain Concept"}
OQ_ID_RE = re.compile(r"^OQ-\d{2,}$")
PLACEHOLDER_RE = re.compile(r"\{\{[^}\n]*\}\}")
ASSUMPTION_RE = re.compile(r"\[Giả định\]", re.IGNORECASE)
CODE_SPAN_RE = re.compile(r"`[^`\n]*`")


def has_assumption(line: str) -> bool:
    """Dòng còn nhãn [Giả định] thật. Nhãn trong dấu nháy ngược là nhắc tới tên nhãn (vd. ô Việc còn dở
    "Xác nhận 4 `[Giả định]` của …", xac-nhan-5 C6), không phải giả định còn sót."""
    return bool(ASSUMPTION_RE.search(CODE_SPAN_RE.sub("", line)))


# Giả định người dùng đã chọn để lại ở cổng duyệt (foundations.md mục 3.6): không còn phải hỏi, chỉ liệt kê.
KEPT_ASSUMPTION_RE = re.compile(r"\[Giả định — người dùng để lại\]", re.IGNORECASE)
KEPT_MSG = "giả định người dùng đã để lại — nêu ở cổng duyệt; Bước 4 ghi vào mục Bàn giao lập trình"
PROPOSAL_RE = re.compile(r"\(Claude đề xuất\)", re.IGNORECASE)
TAG_RE = re.compile(r"\s*(\[Giả định(?: — người dùng để lại)?\]|\(Claude đề xuất\))\s*", re.IGNORECASE)
DOMAIN_CONCEPT_MAX = 8
STATUS_RE = re.compile(r"^(Chưa bắt đầu|Đang làm|Chờ duyệt|Đã duyệt \(\d{4}-\d{2}-\d{2}\)|Cần rà lại)$")
# Ghi chú trỏ tới do bước sau thêm vào ô Định nghĩa (luật nền mục 5): không tính vào số câu.
POINTER_RE = re.compile(r"\s*→\s*Bước\s*\d+\s*:.*$")

CRITERIA = {
    1: "C4Context: một hệ thống hộp đen trong System_Boundary, không Container/Component; có bảng Phạm vi",
    2: "Person là vai trò nghiệp vụ; Rel có nhãn động từ + thông tin trao đổi",
    3: "erDiagram Chặng 1: cú pháp, bội số, nhãn quan hệ, kiểu đặt tên",
    4: "erDiagram không rò rỉ thực thể kỹ thuật, khóa, kiểu cột vật lý",
    5: "Entity ⊂ Từ điển: mọi thực thể có trong Từ điển, khớp từng ký tự",
    6: "Person và System_Ext khớp cột Tên hiển thị của Từ điển",
    7: "Từ điển: định nghĩa 1–2 câu và phần phân biệt",
    8: "Câu hỏi treo: bảng hợp lệ",
    9: "Khác: giả định còn sót, chỗ trống mẫu, file trạng thái",
}
MANUAL = {
    1: "Mô tả hệ thống trung tâm không lộ kiến trúc bên trong.",
    2: "Mỗi Person là vai trò nghiệp vụ; mỗi nhãn Rel bắt đầu bằng động từ cụ thể.",
    3: "Mỗi thực thể là thực thể kinh doanh cơ bản (Nhóm 1); mỗi đầu \"đúng một\" (||) đã được người dùng xác nhận.",
    7: "Định nghĩa gắn ngữ cảnh hệ thống này; phần phân biệt có nghĩa; Thuật ngữ chuẩn là tiếng Anh.",
    8: "Rà lại cuộc trao đổi: mọi vấn đề vượt phạm vi Bước 1 đã có dòng.",
}


# ---------------------------------------------------------------- report
@dataclass
class Issue:
    level: str  # FAIL | WARN | INFO (INFO không ảnh hưởng kết quả)
    where: str
    msg: str


@dataclass
class Report:
    issues: dict[int, list[Issue]] = field(default_factory=lambda: {k: [] for k in CRITERIA})
    missing: list[str] = field(default_factory=list)

    def fail(self, crit: int, where: str, msg: str) -> None:
        self.issues[crit].append(Issue("FAIL", where, msg))

    def warn(self, crit: int, where: str, msg: str) -> None:
        self.issues[crit].append(Issue("WARN", where, msg))

    def info(self, crit: int, where: str, msg: str) -> None:
        self.issues[crit].append(Issue("INFO", where, msg))

    def status(self, crit: int) -> str:
        levels = {i.level for i in self.issues[crit]}
        return "FAIL" if "FAIL" in levels else "WARN" if "WARN" in levels else "PASS"

    def count(self, level: str) -> int:
        return sum(1 for items in self.issues.values() for i in items if i.level == level)


# ---------------------------------------------------------------- markdown helpers
def norm(text: str) -> str:
    """NFC + gộp khoảng trắng: so khớp tiếng Việt không phụ thuộc cách gõ dấu."""
    return re.sub(r"\s+", " ", unicodedata.normalize("NFC", text)).strip()


def clean_cell(cell: str) -> str:
    return norm(cell.replace("**", "").replace("__", "").replace("`", ""))


def strip_tags(text: str) -> str:
    """Bỏ nhãn [Giả định] / (Claude đề xuất) trước khi so tên."""
    return norm(TAG_RE.sub(" ", text))


@dataclass
class Block:
    kind: str
    lines: list[tuple[int, str]]  # (số dòng trong file, nội dung)


def mermaid_blocks(text: str) -> list[Block]:
    blocks: list[Block] = []
    current: list[tuple[int, str]] | None = None
    for no, line in enumerate(text.splitlines(), 1):
        stripped = line.strip()
        if current is None:
            if re.match(r"^```+\s*mermaid\s*$", stripped):
                current = []
        elif stripped.startswith("```"):
            blocks.append(Block(block_kind(current), current))
            current = None
        else:
            current.append((no, line))
    return blocks


def block_kind(lines: list[tuple[int, str]]) -> str:
    in_frontmatter = False
    for _, line in lines:
        s = line.strip()
        if s == "---":
            in_frontmatter = not in_frontmatter
            continue
        if in_frontmatter or not s or s.startswith("%%"):
            continue
        return s.split()[0]
    return ""


@dataclass
class Table:
    header: list[str]
    rows: list[tuple[int, list[str]]]


def split_row(line: str) -> list[str]:
    s = line.strip()
    if s.startswith("|"):
        s = s[1:]
    if s.endswith("|") and not s.endswith("\\|"):
        s = s[:-1]
    return [c.replace("\\|", "|").strip() for c in re.split(r"(?<!\\)\|", s)]


def md_tables(text: str) -> list[Table]:
    lines = text.splitlines()
    tables: list[Table] = []
    i = 0
    while i < len(lines) - 1:
        if lines[i].strip().startswith("|") and re.match(r"^\s*\|?\s*:?-{3,}", lines[i + 1]):
            table = Table([clean_cell(c) for c in split_row(lines[i])], [])
            i += 2
            while i < len(lines) and lines[i].strip().startswith("|"):
                table.rows.append((i + 1, split_row(lines[i])))
                i += 1
            tables.append(table)
        else:
            i += 1
    return tables


def find_table(tables: list[Table], *must_contain: str) -> Table | None:
    for t in tables:
        joined = " | ".join(t.header).lower()
        if all(m.lower() in joined for m in must_contain):
            return t
    return None


def column(table: Table, *keys: str) -> int | None:
    for idx, head in enumerate(table.header):
        if any(k.lower() in head.lower() for k in keys):
            return idx
    return None


# ---------------------------------------------------------------- C4Context
@dataclass
class C4Element:
    func: str
    args: list[str]
    line: int
    boundaries: tuple[str, ...]


def split_args(raw: str) -> list[str]:
    args, cur, quoted = [], [], False
    for ch in raw:
        if ch == '"':
            quoted = not quoted
            cur.append(ch)
        elif ch == "," and not quoted:
            args.append("".join(cur).strip())
            cur = []
        else:
            cur.append(ch)
    if cur or args:
        args.append("".join(cur).strip())
    return [a for a in args if not a.startswith("$")]  # bỏ tham số tên ($tags=…)


def unquote(arg: str) -> str:
    arg = arg.strip()
    return arg[1:-1] if len(arg) >= 2 and arg[0] == arg[-1] == '"' else arg


C4_CALL_RE = re.compile(r"^\s*([A-Za-z_][A-Za-z0-9_]*)\s*\((.*)\)\s*(\{)?\s*$")


def parse_c4(block: Block, rep: Report) -> list[C4Element]:
    elements: list[C4Element] = []
    stack: list[str] = []
    for no, line in block.lines[1:] if block.lines else []:
        s = line.strip()
        if not s or s.startswith("%%") or s.startswith("title ") or s == "C4Context":
            continue
        if s == "}":
            if stack:
                stack.pop()
            else:
                rep.fail(1, f"{CONTEXT_FILE}:{no}", "dấu } thừa")
            continue
        # Mermaid bỏ qua IM LẶNG dòng C4 sai cú pháp (phần tử biến mất khỏi sơ đồ), nên báo FAIL.
        m = C4_CALL_RE.match(s)
        if not m or s.count('"') % 2:
            rep.fail(1, f"{CONTEXT_FILE}:{no}",
                     f"dòng C4 sai cú pháp (thiếu ngoặc hoặc dấu \"?) — Mermaid sẽ bỏ qua im lặng: {s[:60]}")
            continue
        func, raw, brace = m.group(1), m.group(2), m.group(3)
        el = C4Element(func, split_args(raw), no, tuple(stack))
        elements.append(el)
        if brace:
            stack.append(func)
    if stack:
        rep.fail(1, CONTEXT_FILE, f"thiếu dấu }} đóng cho {', '.join(stack)}")
    return elements


def first_content_index(block: Block) -> int:
    for idx, (_, line) in enumerate(block.lines):
        if line.strip() and not line.strip().startswith("%%"):
            return idx
    return 0


def check_c4(blocks: list[Block], glossary: dict, rep: Report) -> None:
    c4 = [b for b in blocks if b.kind == "C4Context"]
    if not c4:
        rep.fail(1, CONTEXT_FILE, "không có khối ```mermaid nào bắt đầu bằng C4Context")
        return
    used_display: set[str] = set()
    persons: set[str] = set()
    exts: set[str] = set()
    for block in c4:
        start = first_content_index(block)
        raw = "\n".join(line for _, line in block.lines)
        if re.search(r'\$c4ShapeInRow\s*=\s*"4"', raw) and not re.search(r"%%\{\s*init.*c4ShapeMargin", raw):
            rep.warn(1, f"{CONTEXT_FILE}:{block.lines[0][0]}", "4 khối một hàng mà thiếu dòng đầu "
                     "%%{init: {\"c4\": {\"diagramMarginX\": 20, \"c4ShapeMargin\": 40}}}%% — màn 1280 px sẽ xếp lại hình")
        elements = parse_c4(Block(block.kind, block.lines[start:]), rep)
        used_display |= check_c4_elements(elements, glossary, rep)
        persons |= {el.args[0] for el in elements if el.func in PERSON and el.args}
        exts |= {el.args[0] for el in elements if el.func in EXTERNAL_SYSTEM and el.args}
    # Biên ngoài đông thì tách là cách được khuyến nghị (đã hỏi ngay ở mục 4), không cần nhắc lại.
    if len(c4) > 1 and len(persons) <= MAX_PERSONS_PER_DIAGRAM and len(exts) <= MAX_EXTS_PER_DIAGRAM:
        rep.warn(1, CONTEXT_FILE, f"có {len(c4)} sơ đồ C4Context mà biên ngoài chỉ có {len(persons)} tác nhân, "
                 f"{len(exts)} hệ thống ngoài (một sơ đồ xếp sạch được tới {MAX_PERSONS_PER_DIAGRAM} và "
                 f"{MAX_EXTS_PER_DIAGRAM}) — chỉ tách khi người dùng đã đồng ý")
    # Bối cảnh tách nhiều sơ đồ (người dùng đã đồng ý): mỗi tác nhân, hệ thống ngoài có mặt trên ít nhất
    # một sơ đồ là đủ, nên đối chiếu Từ điển với hợp các sơ đồ, không với từng sơ đồ.
    for display, row in glossary.get("by_display", {}).items():
        if ({"Actor", "External System"} & set(row["kinds"])) and display not in used_display:
            rep.warn(6, f"{GLOSSARY_FILE}:{row['line']}",
                     f"\"{display}\" là Actor/External System nhưng không có trên C4Context")


def check_c4_elements(elements: list[C4Element], glossary: dict, rep: Report) -> set[str]:
    at = lambda el: f"{CONTEXT_FILE}:{el.line}"  # noqa: E731
    aliases: dict[str, C4Element] = {}
    for el in elements:
        if el.func in PERSON | INTERNAL_SYSTEM | EXTERNAL_SYSTEM | BOUNDARY and el.args:
            aliases[el.args[0]] = el

    # --- Tiêu chí 1
    internal = [el for el in elements if el.func in INTERNAL_SYSTEM]
    if len(internal) != 1:
        rep.fail(1, CONTEXT_FILE, f"cần đúng 1 hệ thống trung tâm (System), đang có {len(internal)}")
    for el in internal:
        if "System_Boundary" not in el.boundaries:
            rep.fail(1, at(el), f"{el.func}({el.args[0] if el.args else ''}) không nằm trong System_Boundary")
    for el in elements:
        if (el.func.startswith(("Container", "Component", "Deployment_Node"))
                or el.func in {"Node", "Node_L", "Node_R"}):
            rep.fail(1, at(el), f"{el.func} là chi tiết bên trong hộp đen (việc của bước sau)")
        if el.func in PERSON | EXTERNAL_SYSTEM and "System_Boundary" in el.boundaries:
            rep.fail(1, at(el), f"{el.func}({el.args[0]}) là phần tử bên ngoài nhưng nằm trong System_Boundary")
        if el.func not in PERSON | INTERNAL_SYSTEM | EXTERNAL_SYSTEM | BOUNDARY | REL | STYLE \
                and not el.func.startswith(("Container", "Component", "Deployment_Node", "Node")):
            rep.warn(1, at(el), f"phần tử C4 lạ: {el.func}")
        if el.func in PERSON | INTERNAL_SYSTEM | EXTERNAL_SYSTEM:
            text = " ".join(unquote(a) for a in el.args[1:])
            hit = TECH_WORDS_RE.search(text)
            if hit:
                rep.warn(1, at(el), f"có từ khóa công nghệ '{hit.group(0)}' — Bước 1 không chọn công nghệ")

    # --- Tiêu chí 2
    persons = [el for el in elements if el.func in PERSON]
    if not persons:
        rep.warn(2, CONTEXT_FILE, "không có Person nào — hệ thống không có người dùng trực tiếp?")
    related: set[str] = set()
    for el in elements:
        if el.func not in REL:
            continue
        args = el.args[1:] if el.func == "RelIndex" else el.args
        if len(args) < 3:
            rep.fail(2, at(el), f"{el.func} thiếu nhãn (cần from, to, \"nhãn\")")
            continue
        src, dst, label = args[0], args[1], strip_tags(unquote(args[2]))
        related.update({src, dst})
        for alias in (src, dst):
            if alias not in aliases:
                rep.fail(2, at(el), f"{el.func} trỏ tới alias chưa khai báo: {alias}")
        where = f"{at(el)} {el.func}({src} → {dst})"
        if not label:
            rep.fail(2, where, "nhãn rỗng")
            continue
        bare = re.sub(r"[^\w\s]", " ", label.casefold())
        bare = re.sub(r"\s+", " ", bare).strip()
        if bare in GENERIC_LABELS:
            rep.fail(2, where, f"nhãn chung chung \"{label}\" — cần động từ + thông tin trao đổi")
        elif len(label.split()) < 2:
            rep.fail(2, where, f"nhãn quá ngắn \"{label}\" — cần động từ + thông tin trao đổi")
        hit = PROTOCOL_RE.search(label)
        if hit:
            rep.fail(2, where, f"nhãn có chi tiết giao thức '{hit.group(0)}' — quá sớm cho Bước 1")
        if len(args) >= 4 and unquote(args[3]).strip():
            rep.fail(2, where, f"tham số công nghệ \"{unquote(args[3])}\" — Bước 1 không ghi giao thức")
    for el in elements:
        if el.func in PERSON | INTERNAL_SYSTEM | EXTERNAL_SYSTEM and el.args and el.args[0] not in related:
            rep.warn(2, at(el), f"{el.func}({el.args[0]}) không có Rel nào")

    # --- Tiêu chí 6
    by_display = glossary.get("by_display", {})
    used_display: set[str] = set()
    for el in elements:
        if el.func not in PERSON | EXTERNAL_SYSTEM or len(el.args) < 2:
            continue
        label = strip_tags(unquote(el.args[1]))
        used_display.add(label)
        row = by_display.get(label)
        if row is None:
            near = [d for d in by_display if d.casefold() == label.casefold()]
            hint = f" (gần khớp: \"{near[0]}\")" if near else ""
            rep.fail(6, at(el), f"{el.func} \"{label}\" không có trong cột Tên hiển thị của Từ điển{hint}")
            continue
        want = "Actor" if el.func in PERSON else "External System"
        if want not in row["kinds"]:
            rep.warn(6, at(el), f"\"{label}\" trong Từ điển có Phân loại {row['kind_raw']} — nên có {want}")
    return used_display


# ---------------------------------------------------------------- erDiagram
def to_upper_snake(name: str) -> str:
    if UPPER_SNAKE_RE.match(name):
        return name
    return re.sub(r"(?<!^)(?=[A-Z])", "_", name).upper()


COMPACT = False  # hạng Gọn (Hồ sơ quy mô): run() đặt lại mỗi lần chạy
EXPANDED = False  # hạng Mở rộng: Chặng 1 của hệ thống lớn thường 10–20 thực thể


def check_er(blocks: list[Block], glossary: dict, rep: Report) -> None:
    for b in blocks:
        if b.kind == "classDiagram":
            rep.fail(3, f"{CONTEXT_FILE}:{b.lines[0][0]}", "dùng classDiagram — mô hình thực thể chỉ dùng erDiagram")
    er = [b for b in blocks if b.kind == "erDiagram"]
    if not er:
        rep.fail(3, CONTEXT_FILE, "không có khối ```mermaid nào bắt đầu bằng erDiagram")
        return
    if len(er) > 1:
        rep.warn(3, CONTEXT_FILE, f"có {len(er)} sơ đồ erDiagram — Chặng 1 thường chỉ một")

    entities: dict[str, int] = {}
    linked: set[str] = set()
    for block in er:
        start = first_content_index(block) + 1
        current: str | None = None
        attr_count = 0
        for no, line in block.lines[start:]:
            s = line.strip()
            where = f"{CONTEXT_FILE}:{no}"
            if not s or s.startswith("%%"):
                continue
            if current is not None:
                if s == "}":
                    if attr_count > 3:
                        rep.fail(4, where, f"{current} có {attr_count} thuộc tính — Chặng 1 tối đa 3")
                    current = None
                    continue
                attr_count += 1
                check_attribute(current, s, where, rep)
                continue
            m = ER_REL_RE.match(s)
            if m:
                for name in (m.group("a"), m.group("b")):
                    entities.setdefault(name, no)
                linked.update({m.group("a"), m.group("b")})
                label = m.group("label")
                if not re.fullmatch(r'"[^"]*"', label):
                    rep.fail(3, where, f"nhãn quan hệ phải đặt trong \"...\": {label or '(trống)'}")
                elif not label.strip('"').strip():
                    rep.fail(3, where, "nhãn quan hệ rỗng — cần động từ nghiệp vụ")
                continue
            m = ER_BLOCK_START_RE.match(s)
            if m:
                current, attr_count = m.group("name"), 0
                entities.setdefault(current, no)
                continue
            m = ER_DECL_RE.match(s)
            if m:
                entities.setdefault(m.group("name"), no)
                continue
            if "--" in s or ".." in s:
                rep.fail(3, where, f"quan hệ sai cú pháp hoặc thiếu bội số/nhãn: {s[:70]}")
            else:
                rep.fail(3, where, f"dòng không hợp lệ trong erDiagram: {s[:70]}")
        if current is not None:
            rep.fail(3, CONTEXT_FILE, f"khối thuộc tính của {current} thiếu dấu }}")

    if not entities:
        rep.fail(3, CONTEXT_FILE, "erDiagram không có thực thể nào")
        return
    names = list(entities)
    for name, no in entities.items():
        if not name.isascii():
            rep.fail(3, f"{CONTEXT_FILE}:{no}",
                     f"tên thực thể '{name}' có ký tự ngoài ASCII — Thuật ngữ chuẩn viết bằng tiếng Anh, "
                     "UPPER_SNAKE_CASE; tên tiếng Việt để ở cột Tên hiển thị")
    ascii_names = [n for n in names if n.isascii()]  # tên có dấu đã báo ở trên
    snake = all(UPPER_SNAKE_RE.match(n) for n in ascii_names)
    pascal = all(PASCAL_RE.match(n) for n in ascii_names)
    if not (snake or pascal):
        bad = [n for n in ascii_names if not UPPER_SNAKE_RE.match(n)]
        rep.fail(3, CONTEXT_FILE, "tên thực thể phải thống nhất UPPER_SNAKE_CASE (hoặc PascalCase): "
                 + ", ".join(bad[:6]))
    upper = 20 if EXPANDED else 10
    if len(names) > upper:
        usual = "10–20 ở hạng Mở rộng" if EXPANDED else "5–10"
        rep.warn(3, CONTEXT_FILE, f"{len(names)} thực thể — Chặng 1 thường {usual}, xem có thực thể nào chưa phải hạt nhân")
    elif len(names) < 3 and not COMPACT:
        rep.warn(3, CONTEXT_FILE, f"chỉ {len(names)} thực thể — Chặng 1 thường 5–10 (dự án hạng Gọn thì bình thường)")
    for name, no in entities.items():
        where = f"{CONTEXT_FILE}:{no}"
        if name not in linked and len(names) > 1:
            rep.warn(3, where, f"{name} không có quan hệ nào")
        key = to_upper_snake(name)
        if TECH_FAIL_RE.search(key):
            rep.fail(4, where, f"{name} là thực thể kỹ thuật/mã nguồn (Nhóm 3) — không thuộc Chặng 1")
        elif TECH_WARN_RE.search(key):
            rep.warn(4, where, f"{name} chứa từ hay dùng cho thành phần kỹ thuật — nếu là khái niệm kinh "
                     "doanh (vd. JOB_POSTING, DRIVER_LOG) thì bỏ qua cảnh báo này")
        elif GROUP2_RE.search(key):
            rep.warn(4, where, f"{name} có thể là thực thể trạng thái trung gian (Nhóm 2) — nếu là khái "
                     "niệm kinh doanh cơ bản thì bỏ qua cảnh báo này")

    # --- Tiêu chí 5
    terms = glossary.get("by_term", {})
    for name, no in entities.items():
        row = terms.get(name)
        where = f"{CONTEXT_FILE}:{no}"
        if row is None:
            near = [t for t in terms if t.casefold() == name.casefold()]
            hint = f" (gần khớp: {near[0]})" if near else ""
            rep.fail(5, where, f"{name} không có trong cột Thuật ngữ chuẩn của Từ điển{hint}")
        elif not any(k.startswith("Entity") for k in row["kinds"]):
            rep.warn(5, where, f"{name} có trong Từ điển nhưng Phân loại là {row['kind_raw']} — nên có Entity (Seed)")
    for term, row in terms.items():
        if any(k.startswith("Entity") for k in row["kinds"]) and term not in entities:
            rep.warn(5, f"{GLOSSARY_FILE}:{row['line']}",
                     f"{term} được phân loại Entity nhưng không có trên erDiagram")


def check_attribute(entity: str, line: str, where: str, rep: Report) -> None:
    body = re.sub(r'"[^"]*"', "", line)
    if re.search(r"\b(PK|FK|UK)\b", body):
        rep.fail(4, where, f"{entity}: có khóa PK/FK/UK — Chặng 1 không khai báo khóa")
    m = ER_ATTR_RE.match(line)
    if not m:
        rep.fail(3, where, f"{entity}: thuộc tính sai cú pháp (cần: kiểu tên \"chú thích\"): {line[:60]}")
        return
    typ, name = m.group("type"), m.group("name").lstrip("*")
    if typ.lower() not in CONCEPT_TYPES:
        rep.fail(4, where, f"{entity}.{name}: kiểu '{typ}' không phải kiểu khái niệm "
                 f"({', '.join(sorted(CONCEPT_TYPES))})")
    if name.lower() in TECH_COLUMNS:
        rep.fail(4, where, f"{entity}.{name}: cột kỹ thuật — không thuộc Chặng 1")
    elif name.lower().endswith("_id"):
        rep.warn(4, where, f"{entity}.{name}: trông như khóa ngoại kỹ thuật — Chặng 1 dùng mã nghiệp vụ")


# ---------------------------------------------------------------- glossary
def load_glossary(text: str, rep: Report) -> dict:
    table = find_table(md_tables(text), "Thuật ngữ chuẩn", "Tên hiển thị")
    if table is None:
        rep.fail(7, GLOSSARY_FILE, "không tìm thấy bảng có cột 'Thuật ngữ chuẩn' và 'Tên hiển thị'")
        return {}
    cols = {
        "term": column(table, "Thuật ngữ chuẩn"),
        "display": column(table, "Tên hiển thị"),
        "kind": column(table, "Phân loại"),
        "definition": column(table, "Định nghĩa"),
        "disambiguation": column(table, "Phân biệt"),
    }
    missing = [k for k, v in cols.items() if v is None]
    if missing:
        rep.fail(7, GLOSSARY_FILE, "bảng Từ điển thiếu cột: " + ", ".join(missing))
        return {}
    by_term: dict[str, dict] = {}
    by_display: dict[str, dict] = {}
    for line, cells in table.rows:
        where = f"{GLOSSARY_FILE}:{line}"
        get = lambda key: clean_cell(cells[cols[key]]) if cols[key] < len(cells) else ""  # noqa: E731
        term, display = strip_tags(get("term")), strip_tags(get("display"))
        kind_raw, definition, disamb = get("kind"), get("definition"), get("disambiguation")
        if not term:
            rep.fail(7, where, "thiếu Thuật ngữ chuẩn")
            continue
        if " " in term:
            rep.fail(7, where, f"Thuật ngữ chuẩn '{term}' có dấu cách")
        if not term.isascii():
            rep.fail(7, where, f"Thuật ngữ chuẩn '{term}' có ký tự ngoài ASCII — viết bằng tiếng Anh")
        if not display:
            rep.fail(7, where, f"{term}: thiếu Tên hiển thị")
        if not definition:
            rep.fail(7, where, f"{term}: thiếu Định nghĩa nghiệp vụ")
        elif len([s for s in re.split(r"(?<=[.!?])\s+", POINTER_RE.sub("", definition)) if s.strip()]) > 2:
            rep.warn(7, where, f"{term}: định nghĩa dài hơn 2 câu")
        if not disamb:
            rep.fail(7, where, f"{term}: thiếu phần Phân biệt & từ cấm dùng lẫn")
        kinds = [k.strip() for k in kind_raw.split("/") if k.strip()]
        for k in kinds:
            if k not in GLOSSARY_KINDS:
                rep.warn(7, where, f"{term}: Phân loại lạ '{k}' (dùng: {', '.join(sorted(GLOSSARY_KINDS))})")
        if not kinds:
            rep.fail(7, where, f"{term}: thiếu Phân loại")
        row = {"line": line, "kinds": kinds, "kind_raw": kind_raw or "(trống)"}
        if term in by_term:
            rep.fail(7, where, f"Thuật ngữ chuẩn {term} bị trùng (dòng {by_term[term]['line']})")
        by_term.setdefault(term, row)
        if display:
            if display in by_display:
                rep.fail(7, where, f"Tên hiển thị \"{display}\" bị trùng (dòng {by_display[display]['line']})")
            by_display.setdefault(display, row)
    # Dòng của tác nhân, hệ thống ngoài, thực thể là bắt buộc nên không giới hạn; chỉ giới hạn
    # khái niệm nghiệp vụ toàn cục để Tầng 1 không phình thành nơi chứa mọi chi tiết.
    concepts = [t for t, r in by_term.items() if r["kinds"] == ["Domain Concept"]]
    if len(concepts) > DOMAIN_CONCEPT_MAX:
        rep.warn(7, GLOSSARY_FILE, f"{len(concepts)} dòng Domain Concept — Tầng 1 nên tối đa "
                 f"{DOMAIN_CONCEPT_MAX}; chi tiết riêng một vùng/luồng để tầng sau")
    return {"by_term": by_term, "by_display": by_display}


# ---------------------------------------------------------------- open questions
def check_open_questions(text: str, rep: Report) -> None:
    table = find_table(md_tables(text), "Mã")
    if table is None:
        rep.fail(8, OQ_FILE, "không tìm thấy bảng Câu hỏi treo (cột 'Mã')")
        return
    if len(table.header) < 4:
        rep.fail(8, OQ_FILE, "bảng Câu hỏi treo cần các cột: Mã, Vấn đề, Phát sinh từ đâu, Chặng giải quyết dự kiến, Trạng thái")
        return
    seen: dict[str, int] = {}
    for line, cells in table.rows:
        where = f"{OQ_FILE}:{line}"
        cells = [clean_cell(c) for c in cells] + [""] * (len(table.header) - len(cells))
        qid = cells[0]
        if not OQ_ID_RE.match(qid):
            rep.fail(8, where, f"mã '{qid}' không đúng dạng OQ-01, OQ-02…")
        elif qid in seen:
            rep.fail(8, where, f"mã {qid} bị trùng (dòng {seen[qid]})")
        seen.setdefault(qid, line)
        for head, cell in zip(table.header, cells):
            if not cell:
                rep.fail(8, where, f"{qid or '(không mã)'}: ô '{head}' trống")
        status_idx = column(table, "Trạng thái")
        if status_idx is not None and status_idx < len(cells):
            status = cells[status_idx]
            if status and status != "Mở" and not status.startswith(("Đã giải quyết", "Hoãn")):
                rep.fail(8, where, f"{qid}: Trạng thái '{status}' không hợp lệ (Mở / Đã giải quyết — <ở đâu> / Hoãn — <lý do>)")


# ---------------------------------------------------------------- other checks
def check_common(texts: dict[str, str], rep: Report) -> None:
    for name, text in texts.items():
        for no, line in enumerate(text.splitlines(), 1):
            for m in PLACEHOLDER_RE.finditer(line):
                rep.fail(9, f"{name}:{no}", f"chỗ trống của file mẫu chưa điền: {m.group(0)}")
            if has_assumption(line):
                rep.warn(9, f"{name}:{no}", "còn [Giả định] — hỏi người dùng hoặc được họ chấp nhận để lại")
            if KEPT_ASSUMPTION_RE.search(line):
                rep.info(9, f"{name}:{no}", KEPT_MSG)
            if PROPOSAL_RE.search(line):
                rep.info(9, f"{name}:{no}", "điểm chốt theo đề xuất của Claude — liệt kê ở cổng duyệt")


def check_scope(text: str, rep: Report) -> None:
    """Bảng Phạm vi dưới C4Context: trả lời câu hỏi hộp đen số 1."""
    table = find_table(md_tables(text), "Trong phạm vi", "Ngoài phạm vi")
    if table is None:
        rep.fail(1, CONTEXT_FILE, "thiếu bảng Phạm vi (cột 'Trong phạm vi' và 'Ngoài phạm vi')")
        return
    inside, outside = column(table, "Trong phạm vi"), column(table, "Ngoài phạm vi")
    cell = lambda cells, i: clean_cell(cells[i]) if i is not None and i < len(cells) else ""  # noqa: E731
    ins = [(line, cell(cells, inside)) for line, cells in table.rows if cell(cells, inside)]
    outs = [(line, cell(cells, outside)) for line, cells in table.rows if cell(cells, outside)]
    if not ins:
        rep.fail(1, CONTEXT_FILE, "bảng Phạm vi chưa có dòng nào ở cột Trong phạm vi")
    if not outs:
        rep.fail(1, CONTEXT_FILE, "bảng Phạm vi chưa có dòng nào ở cột Ngoài phạm vi")
    for line, value in outs:
        if value.startswith("(Không có"):  # người dùng xác nhận không có gì ngoài phạm vi
            continue
        if "—" not in value and " - " not in value:
            rep.warn(1, f"{CONTEXT_FILE}:{line}",
                     f"Ngoài phạm vi '{value[:40]}': ghi '— <ai / hệ thống nào làm thay>' hoặc '— chưa xác định'")


def check_state(directory: Path, rep: Report, gate: bool = False) -> None:
    path = directory / STATE_FILE
    if not path.exists():
        rep.warn(9, STATE_FILE, "chưa có file trạng thái")
        return
    text = path.read_text(encoding="utf-8")
    if STATE_MARKER not in text:
        rep.warn(9, STATE_FILE, f"thiếu dòng đánh dấu {STATE_MARKER}")
    table = find_table(md_tables(text), "Bước", "Trạng thái")
    if table is None:
        rep.warn(9, STATE_FILE, "không tìm thấy bảng trạng thái các bước")
        return
    col = column(table, "Trạng thái")
    step_col = column(table, "Bước")
    for line, cells in table.rows:
        value = clean_cell(cells[col]) if col is not None and col < len(cells) else ""
        if not STATUS_RE.match(value):
            rep.warn(9, f"{STATE_FILE}:{line}", f"trạng thái '{value}' không hợp lệ "
                     "(Chưa bắt đầu / Đang làm / Chờ duyệt / Đã duyệt (YYYY-MM-DD) / Cần rà lại)")
        step = clean_cell(cells[step_col]) if step_col is not None and step_col < len(cells) else ""
        if gate and step == "1" and not (value in ("Chờ duyệt", "Cần rà lại") or value.startswith("Đã duyệt")):
            rep.warn(9, f"{STATE_FILE}:{line}",
                     f"đang xin duyệt nhưng trạng thái Bước 1 là '{value}' — đặt 'Chờ duyệt' trước khi trình")


# ---------------------------------------------------------------- main
def run(directory: Path, gate: bool = False) -> tuple[Report, int]:
    rep = Report()
    paths = {name: directory / name for name in (CONTEXT_FILE, GLOSSARY_FILE, OQ_FILE)}
    rep.missing = [n for n, p in paths.items() if not p.exists()]
    if rep.missing:
        return rep, 2
    texts = {n: p.read_text(encoding="utf-8") for n, p in paths.items()}
    global COMPACT, EXPANDED
    import scale
    COMPACT = scale.read_profile(directory).effective_tier == "Gọn"
    EXPANDED = scale.read_profile(directory).effective_tier == "Mở rộng"
    glossary = load_glossary(texts[GLOSSARY_FILE], rep)
    blocks = mermaid_blocks(texts[CONTEXT_FILE])
    check_c4(blocks, glossary, rep)
    check_scope(texts[CONTEXT_FILE], rep)
    check_er(blocks, glossary, rep)
    check_open_questions(texts[OQ_FILE], rep)
    check_common(texts, rep)
    check_state(directory, rep, gate)
    check_profile(directory, rep, gate)
    return rep, 1 if rep.count("FAIL") else 0


def check_profile(directory: Path, rep: Report, gate: bool) -> None:
    """Cổng Bước 1 chốt hạng quy mô và công tắc Giao dịch nhạy cảm (foundations.md mục 8)."""
    import scale
    prof = scale.read_profile(directory)
    if gate and prof.tier is None:
        rep.fail(9, STATE_FILE, "chưa có mục 'Hồ sơ quy mô' với dòng Hạng (Gọn / Chuẩn / Mở rộng) — chốt ở cổng Bước 1 "
                 "(foundations.md mục 8)")
    if gate and prof.tier is not None and prof.sensitive is None:
        rep.fail(9, STATE_FILE, "mục 'Hồ sơ quy mô' thiếu dòng 'Giao dịch nhạy cảm' (Có / Không — lý do)")
    add_scale_findings(rep, 9, directory, gate)
    if any("chờ chốt" in v.lower() for v in prof.raw.values()) and step1_approved(directory):
        rep.warn(9, STATE_FILE, "Bước 1 đã duyệt nhưng Hồ sơ quy mô còn ghi 'chờ chốt' — ghi câu trả lời của người dùng "
                 "ở cổng Bước 1 và đổi Ghi chú thành 'Chốt ở cổng Bước 1' (foundations.md mục 8.3)")

def step1_approved(directory: Path) -> bool:
    path = directory / STATE_FILE
    text = path.read_text(encoding="utf-8") if path.exists() else ""
    return bool(re.search(r"(?m)^\|\s*1\s*\|[^\n]*\|\s*Đã duyệt", text))


def add_scale_findings(rep, crit: int, directory: Path, gate: bool) -> None:
    """Hồ sơ quy mô (foundations.md mục 8): đòi nâng hạng khi số đo vượt ngưỡng hạng đã ghi."""
    import scale
    for level, where, msg in scale.findings(directory, gate):
        {"FAIL": rep.fail, "WARN": rep.warn, "INFO": rep.info}[level](crit, where, msg)



def print_report(directory: Path, rep: Report) -> None:
    print(f"Kiểm tra Bước 1 — {directory}\n")
    for crit, title in CRITERIA.items():
        label = f"{crit}." if crit <= 8 else "–"
        print(f"[{rep.status(crit)}] {label} {title}")
        for issue in rep.issues[crit]:
            print(f"       {issue.level} {issue.where}  {issue.msg}")
        if crit in MANUAL:
            print(f"       Claude tự xét: {MANUAL[crit]}")
    info = sum(1 for items in rep.issues.values() for i in items if i.level == "INFO" and "đề xuất của Claude" in i.msg)
    extra = f", {info} điểm chốt theo đề xuất của Claude" if info else ""
    print(f"\nKết quả: {rep.count('FAIL')} FAIL, {rep.count('WARN')} WARN{extra}")


def main(argv: list[str]) -> int:
    for stream in (sys.stdout, sys.stderr):
        try:
            stream.reconfigure(encoding="utf-8", errors="replace")
        except AttributeError:
            pass
    args = [a for a in argv[1:] if not a.startswith("--")]
    gate = "--gate" in argv[1:]
    directory = Path(args[0]) if args else Path("docs/design")
    rep, code = run(directory, gate)
    if code == 2:
        print(f"Thiếu file trong {directory}: {', '.join(rep.missing)}")
    else:
        print_report(directory, rep)
    return code


if __name__ == "__main__":
    sys.exit(main(sys.argv))
