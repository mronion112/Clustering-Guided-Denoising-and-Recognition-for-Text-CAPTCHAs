# Hướng dẫn Traditional Model (All-for-One)

## Người phụ trách

- **Chính:** Nguyễn Hoàng Minh (2410601) — thiết kế, huấn luyện, validation và inference baseline.
- **Điều phối contract/benchmark:** Nguyễn Hoàng Anh (2410064).

## Mục tiêu và phạm vi

Tạo baseline CNN duy nhất học trên toàn bộ CAPTCHA hỗn hợp, dùng chung backbone, convolution kernels và detection/recognition head. Không có router, cluster assignment hay kernel selection theo cluster. Kiến trúc cụ thể chưa được chốt; tài liệu này không đề xuất một model giả.

## Phụ thuộc

- Canonical data theo [data/GUIDE.md](../data/GUIDE.md).
- Dataset, preprocessing, bbox conversion và prediction contract từ [common/GUIDE.md](../common/GUIDE.md); config tại `configs/data.yaml` và `configs/baseline.yaml`.
- Bàn giao prediction/checkpoint metadata cho [benchmark/GUIDE.md](../benchmark/GUIDE.md).

## Input

- `data/canonical/` với train/valid/test, manifest, categories và annotation từng ký tự.
- Các ID/split đã cố định; baseline không dùng `data/clustering/`.
- `common/schemas/prediction.schema.json` cùng convention preprocessing/box.
- `configs/baseline.yaml`; trường architecture, optimizer/loss và hyperparameters còn TODO đến khi có quyết định.

## Output và contract

- Checkpoint/config/version của run, logs, thời gian train và resource metadata.
- Predictions theo schema chung cho image IDs yêu cầu, gồm boxes theo ảnh gốc, ký tự, confidence và reconstructed text.
- Baseline đặt `cluster_id: null`. Không tự tạo schema riêng hoặc đổi thứ tự labels.
- Predictions dùng để so sánh phải cover đúng test IDs và ground truth chung như Proposed.

Interface khái niệm (chưa có implementation hay CLI; chỉ là hợp đồng dự kiến):

```text
train_baseline(config) -> run_artifacts
load_baseline(checkpoint, config) -> model
predict_baseline(image_or_batch, model, config) -> prediction_records
```

Đầu vào là ảnh/record canonical và output là prediction record theo schema `common/`; baseline luôn đặt `cluster_id: null`. Đây không phải lệnh chạy được.

## Cấu trúc file dự kiến

```text
traditional_model/
├── GUIDE.md
├── models/
├── training/
├── inference/
├── evaluation/
└── tests/
```

Các thư mục là ranh giới sở hữu; hiện chưa có implementation model/training.

## Các bước thực hiện

1. Đọc `common/` và xác nhận annotation/vocabulary đủ cho detection/recognition.
2. Nguyễn Hoàng Minh đề xuất kiến trúc detection + character recognition và cập nhật `configs/baseline.yaml`; nêu giả định, tradeoff và bằng chứng validation.
3. Chốt preprocessing và image-to-output mapping cùng trưởng nhóm để tương thích Proposed.
4. Xây model CNN dùng chung trên toàn dữ liệu; không gọi encoder/PCA/K-means.
5. Huấn luyện trên train; theo dõi/chọn checkpoint bằng valid. Không tune trên test.
6. Inference và postprocess thành prediction schema chung, dùng duy nhất các helper bbox/order đã thống nhất.
7. Lưu config hiệu lực, checkpoint metadata, logs và prediction file để benchmark tái lập.

## Cách chạy

Chưa có entrypoint baseline. Không có lệnh train/predict nào được tuyên bố chạy được trong scaffold. Khi code sẵn sàng, ghi CLI/API thực tế trong GUIDE và config YAML tương ứng. Smoke test contract không cần model/dataset: `python -m unittest discover -s tests -v`.

## Tiêu chí nghiệm thu

- Model dùng một backbone/kernel/head chung cho mọi CAPTCHA và không nhận cluster ID.
- Đọc canonical contract, không dùng cluster folder.
- Validation không đọc test để chọn model; inference xuất schema chung hợp lệ.
- Bbox prediction quy đổi về tọa độ ảnh gốc bằng helper `common/`.
- Ghi được checkpoint/config/logs/resource metadata mà không commit artifact lớn.
- Test IDs và ground truth khớp với Proposed trước benchmark.

## Lỗi thường gặp

- Tạo vocabulary hoặc tọa độ box riêng với `common/`.
- Train trên cluster-specific layout hoặc dùng `cluster_id`.
- So sánh test IDs khác nhau, hay đưa test vào quyết định checkpoint.
- Ghi preprocessing resize méo ảnh hoặc trả bbox ở tọa độ input đã resize.
- Đưa checkpoint, logs hoặc dữ liệu ảnh lớn vào Git.

## Việc chưa chốt (TODO)

- Nguyễn Hoàng Minh: kiến trúc detection/recognition, preprocessing, loss/optimizer và tiêu chí chọn checkpoint; cần kiểm chứng trên canonical train/valid.
- Nguyễn Hoàng Anh + Nguyễn Hoàng Minh: prediction ordering và giao thức ghi predictions/metrics để benchmark cùng Proposed.
- Nhóm data: vocabulary và chính sách CAPTCHA nhiều dòng phải có trước khi khóa postprocessing.
