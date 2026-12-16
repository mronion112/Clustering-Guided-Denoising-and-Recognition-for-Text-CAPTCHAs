# Hướng dẫn thư mục Traditional Model — để sau Phase 1

## Người phụ trách

- **Theo phân công trước đây:** Nguyễn Hoàng Minh (2410601).
- **Điều phối scope:** Nguyễn Hoàng Anh (2410064).

## Mục tiêu và phạm vi

Thư mục này thuộc kế hoạch model cũ và **không nằm trong Phase 1**. Phase 1 hiện tập trung kiểm tra, chuẩn hóa và bàn giao dữ liệu cho nghiên cứu Text CAPTCHA Visual Pattern Clustering.

Không xây CNN nhận diện ký tự, detector hoặc recognizer trong phạm vi hiện tại. Raw Dataset và Random Grouping là baseline tổ chức dữ liệu cho đánh giá cluster; chúng không yêu cầu triển khai một Traditional Model.

Nếu Phase 2 sau này cần một model downstream, nhóm phải xác nhận mục tiêu, task, input/label, metric và vai trò của thư mục này trước khi coding. Không giữ các yêu cầu nhận diện trong GUIDE này như tiêu chí hiện hành.

## Phụ thuộc

- Phase 1 data handoff trong [data/GUIDE.md](../data/GUIDE.md).
- Khung phân cụm/đánh giá trong [clustering_model/GUIDE.md](../clustering_model/GUIDE.md) và [benchmark/GUIDE.md](../benchmark/GUIDE.md).
- Mọi model downstream tương lai chỉ dùng artifact/ID contract đã được nhóm xác nhận.

## Input

Hiện không có input/model contract đang hoạt động. Nếu module được mở lại, yêu cầu tối thiểu là mục tiêu Phase 2 đã chốt và canonical IDs/data version được phê duyệt. Không lấy `captcha_text` làm feature clustering.

## Output

Phase 1 không tạo checkpoint, prediction hoặc model metrics từ thư mục này. Raw/Random/Clustering comparison được mô tả tại `benchmark/GUIDE.md` và thuộc evaluation của tổ chức dữ liệu.

## Cấu trúc file

```text
traditional_model/
├── GUIDE.md
├── models/
├── training/
├── inference/
├── evaluation/
└── tests/
```

Các thư mục hiện là scaffold/placeholder theo kế hoạch cũ.

## Các bước thực hiện

1. Không bắt đầu model work trong Phase 1.
2. Khi có đề xuất Phase 2, ghi rõ nghiên cứu cần model downstream để trả lời câu hỏi nào.
3. Xác nhận với trưởng nhóm rằng task đó thuộc scope; thống nhất data/label/metric và quan hệ với mục tiêu visual clustering.
4. Chỉ sau khi được thống nhất mới cập nhật GUIDE, config, code và test cho module.

## Cách chạy

Không có training/inference entrypoint đang được xác nhận cho scope mới. Không chạy hoặc mô tả các command cũ như pipeline hiện hành.

## Tiêu chí nghiệm thu

- Phase 1 không phụ thuộc model trong thư mục này.
- Raw Dataset/Random Grouping baselines không bị nhầm với CNN baseline.
- Nếu mở lại ở Phase 2, task, data contract, metrics và cách đánh giá phải được chốt trước implementation.

## Lỗi thường gặp

- Cho rằng mục tiêu visual clustering cần OCR hoặc char-level boxes.
- Bắt đầu training trước khi canonical data và Phase 2 objective được duyệt.
- Dùng kết quả model downstream thay cho đánh giá năm nhóm tiêu chí clustering.
- Gọi Raw Dataset hoặc Random Grouping là output model.

## Việc chưa chốt (TODO)

- **Nguyễn Hoàng Minh + Nguyễn Hoàng Anh:** xác nhận có cần module downstream model trong Phase 2 hay không; cần research question và evaluation plan.
- Nếu không có mục tiêu downstream được xác nhận, giữ thư mục ở trạng thái placeholder và không tạo source code mới.
