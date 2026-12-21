# software-design (mã nguồn skill)

Skill Claude Code để phân tích và thiết kế phần mềm trước khi viết code, đi từng bước có cổng
duyệt. Tài liệu đầu ra là Markdown chứa Mermaid. Hiện có phần nền, Bước 1 (Bối cảnh hệ thống &
Thực thể hạt nhân), Bước 2 (Phân tích nghiệp vụ & hành vi), Bước 3 (Kiến trúc tổng thể — HLD) và
Bước 4 (Thiết kế chi tiết — LLD), bước cuối: duyệt xong là bàn giao sang viết code ở phiên mới.

## Cấu trúc

```
SKILL.md                         điểm vào: bảng bước, luật bất biến, cách thêm bước mới
references/foundations.md        luật nền mọi bước: thư mục tài liệu, file trạng thái, giao thức
                                 hỏi đáp, cổng duyệt, Từ điển 3 tầng, erDiagram 3 chặng,
                                 trạng thái câu hỏi treo (Mở / Đã giải quyết / Hoãn)
references/step-1-context.md     Bước 1: quy chuẩn đầu ra, rào chắn, checklist 8 tiêu chí
references/step-2-domains.md     Bước 2: phân rã vùng, vòng lặp 3 nhịp, Delta Queue, checklist 10 tiêu chí
references/step-3-architecture.md Bước 3: 3.1–3.4, C4Container, Cư trú, ma trận Giao tiếp, ADR, checklist 8 tiêu chí
references/step-4-detailed-design.md Bước 4: 4.1–4.4, erDiagram Chặng 3, hợp đồng 3 biên, sequenceDiagram,
                                 tài liệu mã lỗi, đóng sổ, bàn giao lập trình, checklist 10 tiêu chí
assets/templates/step-1/         khung 4 file tài liệu của Bước 1
assets/templates/step-2/         khung 02-domains.md, file vùng, mục tiến độ trong README
assets/templates/step-3/         khung 03-architecture.md, adr.md, mục tiến độ Bước 3
assets/templates/step-4/         khung 04-data.md, 04-contracts.md, 04-flows.md, 04-errors.md, mục tiến độ
                                 Bước 4, mục Bàn giao lập trình, hai khối luật cho CLAUDE.md của
                                 dự án (CLAUDE-glossary-rule.md, CLAUDE-design-sync-rule.md)
assets/examples/banking/         bộ tài liệu đã qua cả 4 bước (4 vùng, 10 ADR), qua hết script kiểm
assets/examples/book-club/       ví dụ hạng Gọn: sổ mượn sách, 1 vùng, 2 bảng, SQLite, Bước 3+4 chung cổng
scripts/check_step1.py           kiểm checklist 8 tiêu chí Bước 1 (--gate lúc xin duyệt)
scripts/check_step2.py           kiểm checklist 10 tiêu chí Bước 2 (--map-gate, --gate)
scripts/check_step3.py           kiểm checklist 8 tiêu chí Bước 3 (--gate); chạy lại kiểm Bước 2
scripts/check_step4.py           kiểm checklist 10 tiêu chí Bước 4 (--gate); chạy lại kiểm Bước 3
scripts/check_all.py             kiểm cả hồ sơ một lượt theo trạng thái từng bước (bước đã duyệt hay
                                 cần rà lại chạy --gate); in hồ sơ quy mô; dùng khi mở lại, rà lại, đổi hạng
scripts/scale.py                 hồ sơ quy mô: đọc hạng và công tắc trong README, đo quy mô từ tài liệu,
                                 đề xuất hạng, nhận diện lúc cần nâng hạng (các script kiểm dùng chung)
scripts/render_check.py          render tài liệu của dự án bằng Mermaid 11, dò nhãn thiếu/chồng,
                                 mũi tên xuyên hộp cho C4Context, C4Container, flowchart,
                                 stateDiagram, erDiagram; chữ chồng trên sequenceDiagram; chữ
                                 tràn ra ngoài sơ đồ (bị cắt)
                                 (--serve PORT để mở qua HTTP; 0 = tự chọn cổng trống;
                                 sơ đồ C4 vẽ ở bề ngang 1280 và 3840 px); báo sơ đồ quá rộng
                                 (small: đọc ở khung 1000 px chữ còn dưới nửa cỡ); --headless: không cần
                                 trình duyệt, tự mở Chromium không giao diện bằng Playwright (hay Python ở
                                 SOFTWARE_DESIGN_RENDER_PYTHON) rồi in sơ đồ lỗi; thêm --shots để chụp
                                 mỗi sơ đồ ra PNG mà xem tận mắt
tests/test_check_step1.py        test script kiểm Bước 1 (ví dụ đạt + từng ca sai)
tests/test_check_step2.py        test script kiểm Bước 2 và bộ đọc flowchart/stateDiagram
tests/test_check_step3.py        test script kiểm Bước 3
tests/test_check_step4.py        test script kiểm Bước 4
tests/test_check_all.py          test script kiểm cả hồ sơ
tests/test_scale.py              test hồ sơ quy mô và nhận diện đổi hạng
tests/test_evals_runner.py       test runner của bộ kiểm thử (chạy với claude giả, không tốn hạn mức)
tests/test_post_trial_fixes.py   test các sửa đổi sau đợt kiểm thử nhiều lượt đêm 2026-12-20
tests/test_verification_fixes.py test các sửa đổi sau đợt xác nhận xac-nhan-1, -2, -4 và -5 (bối cảnh tách,
                                 ngưỡng biên ngoài đông, chụp ảnh sơ đồ, nhãn bị cắt, nhãn giả định trích dẫn)
evals/                           bộ kiểm thử lớp C: kịch bản nhiều lượt với người dùng mô phỏng, chạy
                                 skill thật bằng claude -p (xem evals/README.md); không đóng gói
tests/render_mermaid.py          dựng trang HTML render mọi khối Mermaid trong chính skill
tools/package.py                 đóng gói dist/software-design.zip
notes/                           ghi chú phát triển (không đóng gói)
```

## Kiểm tra

```
python -m unittest discover -s tests
python scripts/check_step1.py assets/examples/banking
python scripts/check_step2.py assets/examples/banking --gate
python scripts/check_step3.py assets/examples/banking --gate
python scripts/check_step4.py assets/examples/banking --gate
python scripts/render_check.py assets/examples/banking --serve 0
python scripts/render_check.py assets/examples/banking --headless   # cần Playwright
python tests/render_mermaid.py
```

Lệnh cuối ghi `scratch/render.html`. Trang này tải Mermaid từ CDN, nên phải mở qua HTTP (cấu hình
`render-check` trong `.claude/launch.json` phục vụ thư mục `scratch/` ở cổng 8765). Mở từ `file://`
thì trình duyệt tích hợp chặn mạng. Kết quả nằm ở `window.__renderResults`. Lưu ý: trình phân tích
`C4Context` của Mermaid không báo lỗi khi dòng sai cú pháp, nên cần đối chiếu sơ đồ có đủ phần tử.

## Đóng gói và cài đặt

```
python tools/package.py
```

Tải `dist/software-design.zip` lên claude.ai (Skills) để skill đồng bộ về mọi máy.
