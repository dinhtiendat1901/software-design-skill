# software-design (mã nguồn skill)

Skill Claude Code để phân tích và thiết kế phần mềm trước khi viết code, đi từng bước có cổng
duyệt. Tài liệu đầu ra là Markdown chứa Mermaid. Hiện có phần nền và Bước 1 (Bối cảnh hệ thống &
Thực thể hạt nhân). Bước 2–4 chờ đặc tả.

## Cấu trúc

```
SKILL.md                         điểm vào: bảng bước, luật bất biến, cách thêm bước mới
references/foundations.md        luật nền mọi bước: thư mục tài liệu, file trạng thái, giao thức
                                 hỏi đáp, cổng duyệt, Từ điển 3 tầng, erDiagram 3 chặng
references/step-1-context.md     Bước 1: quy chuẩn đầu ra, rào chắn, checklist 8 tiêu chí
assets/templates/step-1/         khung 4 file tài liệu của Bước 1
assets/examples/banking/         bộ tài liệu Bước 1 hoàn chỉnh, qua hết script kiểm
scripts/check_step1.py           kiểm phần đo được của checklist 8 tiêu chí (--gate lúc xin duyệt)
scripts/render_check.py          render tài liệu của dự án bằng Mermaid 11, dò nhãn thiếu/chồng,
                                 mũi tên xuyên hộp (--serve PORT để mở qua HTTP)
tests/test_check_step1.py        test của script kiểm (ví dụ đạt + từng ca sai)
tests/render_mermaid.py          dựng trang HTML render mọi khối Mermaid trong chính skill
tools/package.py                 đóng gói dist/software-design.zip
```

## Kiểm tra

```
python -m unittest discover -s tests
python scripts/check_step1.py assets/examples/banking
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
