# Hướng dẫn module encoder và clustering

## Người phụ trách

- **Chính:** Phạm Tuấn Tùng Lâm (2410566) — Vision Encoder, embedding, PCA, K-means, khảo sát K và clustered dataset.
- **Phối hợp dữ liệu:** Trần Đức Minh (23BI14280) — canonical dataset và annotation.
- **Điều phối contract/config:** Nguyễn Hoàng Anh (2410064).

## Mục tiêu và phạm vi

Tạo embedding thị giác cho mỗi ảnh CAPTCHA, fit PCA rồi K-means, lưu artifacts có thể tái sử dụng để gán cluster cho ảnh mới và materialize assignment theo split. Encoder chỉ phục vụ đặc trưng/clustering; không phải recognizer hay detector. Module không tạo CNN theo cluster và không huấn luyện model nhận diện.

## Phụ thuộc

- `data/canonical/` đã chuẩn hóa; đọc contract từ [data/GUIDE.md](../data/GUIDE.md) và [common/GUIDE.md](../common/GUIDE.md).
- `configs/encoder.yaml` và `configs/clustering.yaml`.
- Output được `clustering_guided_model/router/` và training Proposed dùng; baseline không dùng cluster.

## Input

- Canonical manifest, ảnh và annotation; `image_id` phải giữ nguyên qua pipeline.
- Encoder candidate/config, normalization, resize/padding, pooling và seed từ YAML.
- Train/valid/test được cố định trước khi fit PCA/K-means.

## Output và contract

- Config và revision chính xác của encoder; metadata môi trường và tiền xử lý.
- Embedding hoặc metadata/hash đủ để truy vết; không bắt buộc giữ embedding lớn nếu có chính sách lưu trữ khác.
- PCA và K-means artifacts fit trên train, cấu hình/metadata đi kèm.
- `assignments.csv` với `image_id`, `split`, `cluster_id`; `cluster_summary.csv` với quy mô/tỷ lệ split và chỉ số chẩn đoán.
- Dữ liệu `cluster_<id>/{train,valid,test}` giữ canonical IDs, labels và annotations; cách reference/copy/hardlink phải được khai báo.
- Callable/CLI inference tương lai gán cluster mới bằng chính preprocessing + encoder + PCA transform + K-means predict đã version hóa.

Ví dụ bàn giao minh họa (không phải cluster result thật): đầu vào là manifest row `image_id=sample_000001`, `split=train`; output assignment tương ứng có `image_id=sample_000001`, `split=train`, `cluster_id=<nhãn do K-means đã fit dự đoán>`. Giá trị K/cluster thật phụ thuộc thí nghiệm và không được suy ra từ ví dụ.

## Cấu trúc file dự kiến

```text
clustering_model/
├── GUIDE.md
├── encoder/
├── dimensionality_reduction/
├── algorithms/
├── scripts/
└── tests/
data/clustering/
├── artifacts/
├── assignments.csv
├── cluster_summary.csv
└── cluster_<id>/{train,valid,test}/
```

Không có implementation thuật toán trong scaffold hiện tại. Artifacts nhị phân được loại khỏi Git.

## Các bước thực hiện

1. Kiểm tra canonical image dimensions, channels, labels, split và các sample lỗi; báo data owner nếu cần sửa nguồn.
2. Thử encoder ứng viên (DINOv2 ViT-S/14 frozen là điểm bắt đầu), ghi model ID/revision, preprocessing và pooling. CLS token là một pooling candidate; embedding dimension 384 chỉ là kỳ vọng ban đầu, phải xác minh trên revision và extraction thực tế. Giữ tỷ lệ khung hình; padding/letterbox theo config, không kéo méo ảnh vuông.
3. So sánh embedding/pooling trên ảnh CAPTCHA và lưu cách tái tạo. Chốt lựa chọn bằng bằng chứng; encoder không thay thế CNN nhận diện.
4. Tách split trước khi fit. Fit PCA và K-means trên embedding train. Dùng PCA `transform` và K-means `predict` của artifacts này cho valid/test.
5. Khảo sát candidate K cấu hình được, không hardcode K=5. Báo Silhouette, Davies–Bouldin, Calinski–Harabasz, kích thước cluster, ảnh đại diện và validation downstream nếu phù hợp. Không chọn K theo test.
6. Version/hash các artifacts và metadata; xuất assignments/summary, rồi materialize data theo cùng ID/annotation.
7. Kiểm tra tái nạp artifact, gán cluster cho ảnh chưa thấy và tái tạo clustered data từ config.

## Cách chạy

Encoder/clustering CLI chưa được triển khai. Không chạy lệnh mẫu như thể đang tồn tại. Khi implementation xong, entrypoint phải nhận `configs/encoder.yaml`, `configs/clustering.yaml` và đường dẫn canonical tương đối; không tải weights/dataset trong CI. Kiểm tra scaffold nhẹ hiện có: `python -m unittest discover -s tests -v`.

## Tiêu chí nghiệm thu

- Preprocessing giữ aspect ratio và được lưu cùng encoder ID/revision, pooling, normalization.
- PCA và K-means chỉ fit trên train trong benchmark chính thức; valid/test chỉ transform/predict.
- Candidate K và phương pháp chọn được ghi bằng diagnostics; không có K mặc định ngầm.
- Router inference tái lập cluster assignment khi load artifacts/version.
- Clustered layout giữ nguyên canonical `image_id`, category, annotation và split.
- Có thể dựng output từ config; log seed, versions, hash và môi trường.

## Lỗi thường gặp

- Fit PCA hoặc K-means lại trên valid/test hay dùng test chọn K.
- Biến dạng CAPTCHA khi resize về hình vuông.
- Thay vocabulary/annotation khi materialize từng cluster.
- Dùng encoder như detector/recognizer hoặc tạo một CNN riêng cho mỗi cluster.
- Thiếu revision/hash khiến router của Proposed không khớp artifacts đã dùng khi train.

## Việc chưa chốt (TODO)

- Phạm Tuấn Tùng Lâm: xác nhận encoder/model ID/revision, pooling, resolution, normalization và padding sau kiểm chứng trên CAPTCHA.
- Phạm Tuấn Tùng Lâm: candidate K, PCA dimensions, K-means settings, seed và quy tắc chọn K; cần diagnostics và validation trên train/valid.
- Trần Đức Minh + Phạm Tuấn Tùng Lâm: group split/sample quality và cách materialize (reference/copy/hardlink); cần kiểm tra ID/annotation và dung lượng.
- Nhóm: nơi lưu embedding nếu không commit Git; cần policy lưu artifact và version/hash.
