# Orchestration dự kiến

Thư mục này sẽ điều phối các entrypoint thuộc module sở hữu tương ứng. Hiện chưa có script orchestration; ví dụ tên/lệnh bên dưới là **đề xuất chưa chạy được**, không phải implementation.

## Pipeline dự kiến

| Giai đoạn | Entry point dự kiến | Config/Input | Output | Trạng thái |
|---|---|---|---|---|
| Kiểm tra/chuẩn hóa data | `scripts/prepare_data.py` | `configs/data.yaml`, raw registry/export | canonical manifest, annotation, categories, splits | Chưa triển khai; Trần Đức Minh sở hữu data converter |
| Tạo embedding và cluster | `clustering_model/scripts/build_clusters.py` | data config + encoder/clustering configs | artifacts, assignments, clustered layout | Chưa triển khai; Phạm Tuấn Tùng Lâm sở hữu |
| Train baseline | API/CLI do `traditional_model/` công bố | `configs/baseline.yaml` | checkpoint/logs/predictions | Chưa triển khai; Nguyễn Hoàng Minh sở hữu |
| Train Proposed | API/CLI do `clustering_guided_model/training/` công bố | `configs/proposed.yaml` + router artifacts | checkpoint/logs/predictions | Chưa triển khai; Nguyễn Văn Đức sau khi Vũ Minh Hoàng chốt architecture |
| Benchmark | API/CLI do `benchmark/` công bố | `configs/benchmark.yaml` + hai prediction sets | CSV/JSON/report | Chưa triển khai; Nguyễn Hoàng Anh điều phối |

Các tên `prepare_data.py` và `build_clusters.py` chỉ là gợi ý, cần owner chốt trước khi tạo. Không tạo wrapper gọi các module chưa có.

CLI orchestration dự kiến để nhóm thống nhất sau (mọi dòng dưới đây **chưa chạy được**, vì các entrypoint chưa tồn tại):

```bash
# TODO data owner: chỉ dùng sau khi prepare_data.py được triển khai.
python scripts/prepare_data.py --config configs/data.yaml

# TODO clustering owner: PCA/K-means official fit phải chỉ nhận train để fit.
python clustering_model/scripts/build_clusters.py --data-config configs/data.yaml --config configs/clustering.yaml

# TODO: baseline-train CLI/API chưa được Nguyễn Hoàng Minh chốt.
# TODO: proposed-train CLI/API chưa được Nguyễn Văn Đức chốt sau architecture note.
# TODO: benchmark CLI/API chưa được Nguyễn Hoàng Anh chốt.
```

Không chạy các template trên cho đến khi entrypoint tương ứng được tạo, được owner mô tả và có contract tests.

## Quy tắc orchestration

- Chạy từng giai đoạn theo config YAML có đường dẫn tương đối; mọi run output phải ghi effective config và version/hash đầu vào.
- Dừng khi schema, IDs, split hoặc ground truth không hợp lệ; không tự sửa âm thầm.
- Chính thức fit PCA/K-means chỉ từ train embedding; valid/test transform/predict bằng artifacts đã fit.
- Training và benchmark không nằm trong CI thông thường.
- Dữ liệu/weights lớn lưu ở storage phù hợp (ví dụ Kaggle Dataset hoặc kho nhóm được phép), không commit Git thông thường.
