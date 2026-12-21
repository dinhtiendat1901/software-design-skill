"""Hồ sơ quy mô của dự án (skill software-design, foundations.md mục 8).

Đọc hạng và công tắc đã ghi ở mục "Hồ sơ quy mô" của README.md, đo quy mô từ chính tài liệu thiết kế,
đề xuất hạng theo ngưỡng, và so hai thứ đó. Các script kiểm và check_all.py dùng chung module này.
Không chạy riêng.
"""
from __future__ import annotations

import re
from dataclasses import dataclass, field
from pathlib import Path

import check_step1 as s1

TIERS = ("Gọn", "Chuẩn", "Mở rộng")
DEFAULT_TIER = "Chuẩn"
PROFILE_TITLE = "Hồ sơ quy mô"
DOMAINS_FILE = "02-domains.md"
ARCH_FILE = "03-architecture.md"
APP_CONTAINER = {"Container"}

# Ngưỡng (foundations.md mục 8.2). Gọn: mọi điều kiện đúng; Mở rộng: một điều kiện đúng là đủ.
COMPACT_MAX = {"actors": 2, "externals": 1, "entities": 4, "domains": 1, "containers": 2}
EXPANDED_MIN = {"domains": 9, "containers": 8}
LABELS = {"actors": "tác nhân", "externals": "hệ thống ngoài", "entities": "thực thể hạt nhân",
          "domains": "vùng nghiệp vụ", "containers": "container ứng dụng"}


@dataclass
class Profile:
    tier: str | None = None          # hạng đã ghi, None nếu chưa có mục Hồ sơ quy mô
    kept_by_user: bool = False       # "Gọn (giữ theo người dùng: …)": không đòi nâng hạng
    sensitive: bool | None = None    # công tắc Giao dịch nhạy cảm, None nếu chưa ghi
    line: int = 0
    raw: dict[str, str] = field(default_factory=dict)

    @property
    def effective_tier(self) -> str:
        return self.tier or DEFAULT_TIER

    @property
    def effective_sensitive(self) -> bool:
        return True if self.sensitive is None else self.sensitive


@dataclass
class Measures:
    actors: int | None = None
    externals: int | None = None
    entities: int | None = None
    domains: int | None = None
    containers: int | None = None

    def items(self) -> list[tuple[str, int]]:
        return [(k, v) for k, v in vars(self).items() if v is not None]


def _section(text: str, title: str) -> tuple[str, int]:
    m = re.search(rf"^##\s+{re.escape(title)}\s*$", text, re.MULTILINE)
    if not m:
        return "", 0
    rest = text[m.end():]
    n = re.search(r"^##\s", rest, re.MULTILINE)
    return (rest[:n.start()] if n else rest), text[:m.start()].count("\n") + 1


def _rows(section: str) -> list[list[str]]:
    rows = []
    for line in section.splitlines():
        s = line.strip()
        if not s.startswith("|") or re.match(r"^\|\s*:?-{3,}", s):
            continue
        rows.append([c.strip().strip("`").strip() for c in s.strip("|").split("|")])
    return rows


def read_profile(directory: Path) -> Profile:
    state = directory / s1.STATE_FILE
    if not state.exists():
        return Profile()
    text = re.sub(r"<!--.*?-->", "", state.read_text(encoding="utf-8"), flags=re.DOTALL)
    sec, line = _section(text, PROFILE_TITLE)
    if not sec:
        return Profile()
    prof = Profile(line=line)
    for cells in _rows(sec):
        if len(cells) < 2:
            continue
        key, value = cells[0], cells[1]
        prof.raw[key] = " | ".join(cells[1:])  # giá trị và ghi chú
        if key.lower() == "hạng":
            tier = next((t for t in TIERS if value.startswith(t)), None)
            prof.tier = tier
            prof.kept_by_user = "giữ theo người dùng" in value.lower()
        elif key.lower().startswith("giao dịch nhạy cảm"):
            prof.sensitive = value.lower().startswith("có") if value[:2].lower() in ("có", "kh") else None
    return prof


def measure(directory: Path) -> Measures:
    m = Measures()
    ctx_file = directory / s1.CONTEXT_FILE
    if ctx_file.exists():
        text = ctx_file.read_text(encoding="utf-8")
        actors, exts, ents = set(), set(), set()
        for block in s1.mermaid_blocks(text):
            if block.kind == "C4Context":
                for _, line in block.lines:
                    c = s1.C4_CALL_RE.match(line)
                    if not c:
                        continue
                    args = s1.split_args(c.group(2))
                    if c.group(1) in s1.PERSON and args:
                        actors.add(args[0])
                    elif c.group(1) in s1.EXTERNAL_SYSTEM and args:
                        exts.add(args[0])
            elif block.kind == "erDiagram" and not ents:
                for _, line in block.lines[s1.first_content_index(block) + 1:]:
                    for rx in (s1.ER_BLOCK_START_RE, s1.ER_DECL_RE):
                        e = rx.match(line)
                        if e:
                            ents.add(e.group("name"))
                    r = s1.ER_REL_RE.match(line.strip())
                    if r:
                        ents.update((r.group("a"), r.group("b")))
        m.actors, m.externals, m.entities = len(actors), len(exts), len(ents) or None
    dom_file = directory / DOMAINS_FILE
    if dom_file.exists():
        rows = []
        for table in re.split(r"\n\s*\n", dom_file.read_text(encoding="utf-8")):
            cells = _rows(table)
            if cells and any(c.startswith("Mã vùng") for c in cells[0]):
                col = next(i for i, c in enumerate(cells[0]) if c.startswith("Mã vùng"))
                rows = [r for r in cells[1:] if len(r) > col and r[col] and "{{" not in r[col]]
                break
        m.domains = len(rows) or None
    arch_file = directory / ARCH_FILE
    if arch_file.exists():
        apps = set()
        for block in s1.mermaid_blocks(arch_file.read_text(encoding="utf-8")):
            if block.kind == "C4Container":
                for _, line in block.lines:
                    c = s1.C4_CALL_RE.match(line)
                    if c and c.group(1) in APP_CONTAINER:
                        args = s1.split_args(c.group(2))
                        if args and "{{" not in args[0]:
                            apps.add(args[0])
        m.containers = len(apps) or None
    return m


def recommend(m: Measures) -> tuple[str, list[str]]:
    """Hạng theo số đo và lý do (các số đo quyết định hạng đó)."""
    big = [f"{v} {LABELS[k]} (từ {EXPANDED_MIN[k]} trở lên là Mở rộng)"
           for k, v in m.items() if k in EXPANDED_MIN and v >= EXPANDED_MIN[k]]
    if big:
        return "Mở rộng", big
    over = [f"{v} {LABELS[k]} (Gọn tối đa {COMPACT_MAX[k]})"
            for k, v in m.items() if k in COMPACT_MAX and v > COMPACT_MAX[k]]
    if over:
        return "Chuẩn", over
    return "Gọn", [f"{v} {LABELS[k]}" for k, v in m.items()]


def near_boundary(m: Measures, rec: str) -> list[str]:
    """Số đo đang chạm đúng mức tối đa của hạng đề xuất: thêm một là đổi hạng (để báo người dùng)."""
    if rec == "Gọn":
        return [f"{v} {LABELS[k]} = mức tối đa của Gọn — thêm một là lên Chuẩn"
                for k, v in m.items() if k in COMPACT_MAX and v == COMPACT_MAX[k] and COMPACT_MAX[k] > 1]
    if rec == "Chuẩn":
        return [f"{v} {LABELS[k]} — thêm một là lên Mở rộng"
                for k, v in m.items() if k in EXPANDED_MIN and v == EXPANDED_MIN[k] - 1]
    return []


def describe(m: Measures) -> str:
    return ", ".join(f"{v} {LABELS[k]}" for k, v in m.items()) or "chưa đo được"


def compare(directory: Path) -> tuple[Profile, Measures, str, list[str], str]:
    """(hồ sơ, số đo, hạng đề xuất, lý do, kết luận): kết luận là 'khớp', 'nâng', 'hạ' hay 'chưa ghi'."""
    prof, m = read_profile(directory), measure(directory)
    rec, why = recommend(m)
    if prof.tier is None:
        return prof, m, rec, why, "chưa ghi"
    cur, want = TIERS.index(prof.tier), TIERS.index(rec)
    if want > cur and not prof.kept_by_user:
        return prof, m, rec, why, "nâng"
    if want < cur:
        return prof, m, rec, why, "hạ"
    return prof, m, rec, why, "khớp"


def upgrade_message(prof: Profile, rec: str, why: list[str]) -> str:
    return (f"dự án đã vượt hạng {prof.tier}: {'; '.join(why)} — đổi sang hạng {rec} theo foundations.md mục 8.4 "
            "(ghi Hồ sơ quy mô, bổ sung đầu ra còn thiếu, báo người dùng)")


def findings(directory: Path, gate: bool) -> list[tuple[str, str, str]]:
    """(mức, chỗ, thông báo) về hồ sơ quy mô cho script kiểm. Mọi thông báo mở đầu 'Hồ sơ quy mô:'."""
    prof, m, rec, why, verdict = compare(directory)
    where = s1.STATE_FILE + (f":{prof.line}" if prof.line else "")
    if verdict == "nâng":
        return [("FAIL" if gate else "WARN", where, "Hồ sơ quy mô: " + upgrade_message(prof, rec, why))]
    if verdict == "hạ":
        return [("INFO", where, f"Hồ sơ quy mô: số đo ({describe(m)}) hợp hạng {rec}; hạng {prof.tier} vẫn dùng được, "
                 "chỉ hạ hạng khi người dùng muốn")]
    if verdict == "chưa ghi":
        return [("INFO", where, f"Hồ sơ quy mô: chưa ghi — coi như hạng Chuẩn, có giao dịch nhạy cảm; số đo "
                 f"({describe(m)}) hợp hạng {rec}")]
    near = near_boundary(m, rec)
    if near and verdict == "khớp":
        return [("INFO", where, f"Hồ sơ quy mô: sát ngưỡng hạng {rec} ({'; '.join(near)}) — nêu với người dùng "
                 "khi báo hạng (foundations.md mục 8.1)")]
    return []


def expanded_splits(directory: Path) -> tuple[bool, bool]:
    """Hạng Mở rộng: (chia bản đồ vùng theo nhóm, chia sơ đồ khối theo hệ thống con).

    Mỗi việc chia chỉ bắt buộc khi chính số đo của nó vượt ngưỡng Mở rộng: dự án lên Mở rộng vì nhiều
    container mà ít vùng thì không phải nhóm vùng, và ngược lại.
    """
    prof = read_profile(directory)
    if prof.effective_tier != "Mở rộng":
        return False, False
    m = measure(directory)
    return (m.domains or 0) >= EXPANDED_MIN["domains"], (m.containers or 0) >= EXPANDED_MIN["containers"]


def single_domain(directory: Path) -> bool:
    """Tài liệu có tối đa một vùng (ở mọi hạng): được bỏ Sơ đồ 1A, 1B và điểm duyệt bản đồ vùng."""
    return (measure(directory).domains or 0) <= 1


def compact_single_domain(directory: Path) -> bool:
    """Hạng Gọn và tối đa một vùng: thêm vào đó bỏ các cảnh báo dành cho dự án lớn (vùng Core chưa có lưu đồ…)."""
    return read_profile(directory).effective_tier == "Gọn" and single_domain(directory)
