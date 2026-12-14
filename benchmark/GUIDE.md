# Hướng dẫn benchmark

## Người phụ trách

- **Điều phối/chủ sở hữu benchmark:** Nguyễn Hoàng Anh (2410064).
- Baseline và Proposed owners bàn giao predictions/checkpoint metadata; các tác giả model không tự đổi test contract.

## Mục tiêu và phạm vi

So sánh Traditional và Proposed trong điều kiện có thể kiểm soát, cùng test image IDs, ground truth, preprocessing convention và prediction schema. Runner chính thức phải dừng với lỗi rõ ràng nếu IDs hoặc ground truth khác nhau. Chưa có metric implementation, kết quả hoặc benchmark runner trong scaffold.

## Phụ thuộc

- Canonical test manifest/annotations và schema ở [common/GUIDE.md](../common/GUIDE.md).
- Prediction outputs từ `traditional_model/` và `clustering_guided_model/`.
- Config tại `configs/benchmark.yaml`; Proposed router artifacts từ `clustering_model/`.

## Input

- Test IDs và ground truth cố định; predictions mỗi model cho đúng từng ID.
- Checkpoint, effective config, encoder/PCA/K-means version/hash, training duration và prediction generation metadata.
- Runtime inventory: GPU/model/count actually used, VRAM, CPU, system RAM, CUDA/framework versions, precision, batch size, input resolution, warm-up/repetitions, GPU sync method.

Ví dụ input/output nhỏ (chỉ minh họa): input là hai prediction sets có cùng keys `{sample_000001, sample_000002}` và một ground-truth map cho cùng IDs; output bảng có các cột metric + run metadata, chưa có giá trị đo. Nếu một model thiếu ID hoặc ground truth map khác, runner phải dừng trước tính metric.

## Output và metrics

- CSV/JSON metrics và per-image predictions/latencies; plot và short report; run metadata để tái lập.
- Recognition: Exact Match Accuracy, Character Accuracy, Character Error Rate (CER).
- Detection: mAP@50; mAP@50:95 nếu formulation/evaluator phù hợp, mô tả rõ cách tính.
- Performance/resources: end-to-end latency/image, throughput, total/trainable parameters, Proposed active parameters nếu đo được, checkpoint bytes, peak GPU VRAM, peak system RAM, total training time.
- Proposed: tổng thể và từng cluster. Lưu cluster assignment đã dự đoán từ router.

## Cấu trúc file dự kiến

```text
benchmark/
├── GUIDE.md
├── evaluation/      # runner, test ID/ground truth parity checks
├── metrics/         # metric implementations
├── profiling/       # latency/memory/parameter capture
├── visualization/   # biểu đồ
└── results/         # kết quả có thể chia sẻ; loại log/artifact lớn khỏi Git
```

Các thư mục chưa chứa benchmark code. Dữ liệu cá nhân/lớn và checkpoints không được ghi vào Git thông thường.

## Quy tắc đánh giá

1. Freeze test manifest/ground truth trước khi chạy hai model. Đối chiếu tập `image_id`, duplicates, số phần tử và ground truth; mismatch phải fail trước khi tính metrics.
2. Dùng chính một test set/preprocessing convention/schema. Không loại ảnh im lặng; mọi lỗi inference/missing prediction phải được báo.
3. PCA và K-means benchmark chính thức chỉ fit trên embedding train. Valid/test được transform/predict từ artifacts fit đó. Không chọn K/tune model trên test.
4. End-to-end Proposed latency gồm preprocessing, encoder, PCA/K-means route, selected model path, postprocess và text reconstruction. CNN-only latency chỉ báo riêng; không so trực tiếp với end-to-end baseline.
5. Ghi nhận thiết bị thực sự được cấp trong mỗi run. Kaggle 2 × NVIDIA T4 chỉ là môi trường dự kiến; không giả định 2 GPU sẵn sàng cho một process.
6. Nêu định nghĩa, averaging, threshold, IoU/box handling, confidence policy, warmup, repetitions, synchronization và batch size.
7. Không kết luận model nào tốt hơn nếu test IDs, ground truth, metrics hoặc điều kiện đo không tương đương.

## Các bước thực hiện

1. Khóa test IDs và tính/hash manifest + ground truth.
2. Xác minh prediction file từng model bằng common schema; dùng `validate_prediction_coverage` và `validate_ground_truth_parity` từ `common/` để kiểm tra exact ID set và ground-truth parity.
3. Chạy metrics theo từng model rồi so sánh cùng các ảnh. Ghi cả missing/invalid output nếu có; không làm mất mẫu để cải thiện điểm.
4. Tách recognition, detection và resource/performance; Proposed thêm group theo cluster.
5. Ghi đầy đủ hardware/software/run settings, model/config/artifact hashes.
6. Xuất CSV/JSON, hình và báo cáo ngắn với giới hạn đo; giữ raw result để truy vết.

## Cách chạy

Benchmark runner và metric implementations chưa tồn tại, do đó không có benchmark command hoặc kết quả nào được khẳng định. Sau implementation, entrypoint phải nhận `configs/benchmark.yaml`, paths tương đối và dừng nếu contract parity fail. Kiểm tra scaffold nhẹ hiện chạy `python -m unittest discover -s tests -v`; nó không benchmark model.

## Tiêu chí nghiệm thu

- Runner so sánh cùng test IDs và ground truth, fail-fast khi lệch.
- Fit policy train-only cho PCA/K-means được thể hiện trong metadata; không fit/tune trên test.
- Recognition/detection/resource metrics được mô tả và lưu CSV/JSON cùng report/plots.
- Proposed báo cáo tổng thể/per-cluster; latency end-to-end bao gồm router.
- Device inventory, versions, precision, dimensions, warmups, repetitions và synchronization được lưu thực tế.
- Không có claim so sánh khi điều kiện đo không tương đương; không tạo số liệu mẫu giả.

## Lỗi thường gặp

- Hai prediction files có cùng số dòng nhưng khác IDs hoặc ground truth.
- Bỏ qua prediction lỗi/missing mà không báo, gây metric lệch.
- Fit PCA/K-means trên toàn bộ data hoặc dùng test chọn K.
- So CNN-only latency Proposed với end-to-end baseline.
- Giả định môi trường có hai T4 hoặc bỏ qua GPU synchronization/warmup.
- Dùng metric detection không phù hợp formulation mà không giải thích.

## Việc chưa chốt (TODO)

- Nguyễn Hoàng Anh + model owners: evaluator/threshold/averaging và định nghĩa Character Accuracy/CER khi độ dài khác; cần decision note + test metric.
- Nguyễn Hoàng Anh: mAP@50:95 có phù hợp formulation cuối cùng không; cần xác nhận detection output/benchmark tooling.
- Model owners: nguồn và schema của timing/training/resource metadata; cần run artifact contract.
- Nhóm: phần cứng được cấp, số GPU/process và framework version theo từng lần chạy; giá trị chỉ điền sau khi đo.
