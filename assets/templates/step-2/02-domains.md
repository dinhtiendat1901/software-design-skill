# Bước 2 — Mục 1: Bản đồ vùng nghiệp vụ

> Vùng: thư mục [domains/](domains/) · Thuật ngữ: [Từ điển](glossary.md) · Câu hỏi treo: [open-questions.md](open-questions.md) · Trạng thái: [README](README.md)

## 1A. Ranh giới vùng & chủ quyền thực thể

Mỗi khung là một vùng nghiệp vụ, bên trong là các thực thể Nhóm 1 mà vùng đó giữ quyền ghi gốc.
Mỗi thực thể nằm trong đúng một khung. Sơ đồ này không có mũi tên.

```mermaid
flowchart TB
    %% Thay DOMAIN_A, ENTITY_A… bằng mã vùng và tên thực thể thật. id subgraph = mã vùng; nhãn = "Tên vùng (Vai trò)"; id nút = nhãn = tên thực thể
    subgraph DOMAIN_A["{{Vùng …}} ({{Core / Supporting / Generic}})"]
        ENTITY_A[("ENTITY_A")]
    end
    subgraph DOMAIN_B["{{Vùng …}} ({{Core / Supporting / Generic}})"]
        ENTITY_B[("ENTITY_B")]
    end
```

## 1B. Trao đổi thông tin giữa các vùng

Mỗi nút là một vùng. Chiều mũi tên là vùng chủ động gửi yêu cầu hoặc thông báo; phản hồi đi kèm
không vẽ thêm mũi tên ngược.

```mermaid
flowchart LR
    DOMAIN_A["{{Vùng …}}"]
    DOMAIN_B["{{Vùng …}}"]
    DOMAIN_A -- "{{Thông tin trao đổi, 2–8 từ}}" --> DOMAIN_B
```

<!-- Giữ một vòng phụ thuộc sau khi người dùng xác nhận thì ghi một dòng dạng:
Vòng phụ thuộc đã xác nhận: A ↔ B — lý do (vòng dài hơn: A ↔ B ↔ C) -->

## Hồ sơ Vùng

| Mã vùng | Tên vùng | Vai trò | Trách nhiệm cốt lõi & bất biến bảo vệ | Phạm vi loại trừ (không thuộc vùng này) |
| :--- | :--- | :--- | :--- | :--- |
| `DOMAIN_A` | {{Vùng …}} | {{Core / Supporting / Generic}} | {{1–2 câu}} | {{Việc dễ bị hiểu nhầm là của vùng này}} |
