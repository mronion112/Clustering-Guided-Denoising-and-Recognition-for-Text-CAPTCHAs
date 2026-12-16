# Orchestration dự kiến

Thư mục này mô tả thứ tự gọi các entrypoint thuộc module sở hữu tương ứng. Chưa có một pipeline orchestration tổng thể; các command đã có implementation được đánh dấu riêng, các bước còn lại chỉ là dự kiến.

## Pipeline dự kiến

| Giai đoạn | Entry point dự kiến | Config/Input | Output | Trạng thái |
|---|---|---|---|---|
| Kiểm tra/chuẩn hóa data | `scripts/prepare_data.py` | `configs/data.yaml`, raw registry/export | canonical manifest, annotation, categories, splits | Chưa triển khai; Trần Đức Minh sở hữu data converter |
| Trích xuất embedding | `python -m clustering_model.encoder.extract_embeddings` | `configs/encoder.yaml`, canonical manifest/images | CLS/mean-patch/combined NPY, manifest, config, report | Đã triển khai; runtime cần Kaggle CUDA, canonical data và official weights |
| PCA plot và so sánh method/K | `python -m clustering_model.scripts.diagnose_embeddings` | NPY/embedding manifest + `configs/clustering.yaml` | PCA 2D PNG, comparison CSV/JSON | Đã triển khai; yêu cầu cấu hình candidate K/PCA settings trước chạy |
| Xuất final cluster artifacts/data | Entrypoint clustering sẽ được chốt | embeddings + `configs/clustering.yaml` | PCA/K-means artifacts, assignments, clustered layout | Chưa triển khai; Phạm Tuấn Tùng Lâm sở hữu |
| Train baseline | API/CLI do `traditional_model/` công bố | `configs/baseline.yaml` | checkpoint/logs/predictions | Chưa triển khai; Nguyễn Hoàng Minh sở hữu |
| Train Proposed | API/CLI do `clustering_guided_model/training/` công bố | `configs/proposed.yaml` + router artifacts | checkpoint/logs/predictions | Chưa triển khai; Nguyễn Văn Đức sau khi Vũ Minh Hoàng chốt architecture |
| Benchmark | API/CLI do `benchmark/` công bố | `configs/benchmark.yaml` + hai prediction sets | CSV/JSON/report | Chưa triển khai; Nguyễn Hoàng Anh điều phối |

Tên `prepare_data.py` chỉ là gợi ý, cần data owner chốt trước khi tạo. Không tạo wrapper gọi các module chưa có.

Các dòng có nhãn TODO chưa chạy được vì entrypoint chưa tồn tại. Hai lệnh encode/diagnostics đã có source, nhưng cần dependencies và artifacts/dataset thực tế:

```bash
# TODO data owner: chỉ dùng sau khi prepare_data.py được triển khai.
python scripts/prepare_data.py --config configs/data.yaml

# Encoder đã có implementation; chạy trong Kaggle CUDA sau khi canonical data và official weights sẵn sàng.
python -m clustering_model.encoder.extract_embeddings --config configs/encoder.yaml

# So sánh embedding methods/K; PCA/K-means fit trên train, validation chỉ transform/predict.
python -m clustering_model.scripts.diagnose_embeddings --config configs/clustering.yaml

# TODO clustering owner: final assignment/materialization entrypoint chưa triển khai.

# TODO: baseline-train CLI/API chưa được Nguyễn Hoàng Minh chốt.
# TODO: proposed-train CLI/API chưa được Nguyễn Văn Đức chốt sau architecture note.
# TODO: benchmark CLI/API chưa được Nguyễn Hoàng Anh chốt.
```

Chỉ chạy các dòng có implementation sau khi dependencies/dữ liệu/artifacts nêu trên sẵn sàng. Các dòng TODO phải chờ entrypoint được owner triển khai và mô tả kèm contract tests.

## Quy tắc orchestration

- Chạy từng giai đoạn theo config YAML có đường dẫn tương đối; mọi run output phải ghi effective config và version/hash đầu vào.
- Dừng khi schema, IDs, split hoặc ground truth không hợp lệ; không tự sửa âm thầm.
- Chính thức fit PCA/K-means chỉ từ train embedding; valid/test transform/predict bằng artifacts đã fit.
- Training và benchmark không nằm trong CI thông thường.
- Dữ liệu/weights lớn lưu ở storage phù hợp (ví dụ Kaggle Dataset hoặc kho nhóm được phép), không commit Git thông thường.
