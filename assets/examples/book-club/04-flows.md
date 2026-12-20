# Bước 4 — Luồng tuần tự kỹ thuật (Mục 4)

> Dữ liệu: [04-data.md](04-data.md) · Hợp đồng: [04-contracts.md](04-contracts.md) · Mã lỗi: [04-errors.md](04-errors.md) · Trạng thái: [README](README.md)

## Kiểm soát đồng thời

Không áp dụng: một thủ thư thao tác trên một máy, không ghi đồng thời; mượn trùng đã chặn bằng chỉ mục
duy nhất một phần (`INV-LENDING-01`).

## Tham số kỹ thuật chung

Không có.

## Luồng kỹ thuật

Không áp dụng: mọi lệnh ghi là một câu lệnh trên một bảng; bất biến giữ bằng DDL và cập nhật có điều kiện.
