# Hướng dẫn contract dữ liệu dùng chung

## Người phụ trách

- **Điều phối/chủ sở hữu:** Nguyễn Hoàng Anh (2410064).
- Trần Đức Minh (23BI14280) xác nhận metadata và data lineage từ nguồn.
- Phạm Tuấn Tùng Lâm (2410566) xác nhận thông tin cần cho feature/clustering Phase 2.

## Mục tiêu và phạm vi

`common/` là nơi thống nhất quy ước ID, đường dẫn, provenance, split và tham chiếu giữa canonical images với kết quả Phase 2. Phase 1 cần đảm bảo mỗi ảnh truy vết được mà không đưa nội dung CAPTCHA vào feature.

Repository hiện còn schemas và validators từ phạm vi cũ về character detection/recognition. Chúng được giữ nguyên để tránh thay đổi source ngoài yêu cầu tài liệu này, nhưng không định nghĩa mục tiêu Phase 1 và không được hiểu là yêu cầu phải có character boxes cho visual clustering. Nếu contract machine-readable cần chuyển đổi, phải có task riêng và đồng bộ với data owner.

## Phụ thuộc

- README và [data/GUIDE.md](../data/GUIDE.md) là nguồn mô tả Phase 1.
- `data/` sở hữu nguồn và canonical manifest.
- `clustering_model/` dùng IDs/images để tạo feature/cluster ở Phase 2.
- `benchmark/` dùng cùng IDs để ghép metric, nhãn tham chiếu và assignments.

## Input

- Metadata nguồn và canonical image path.
- Quyết định split, grouping duplicate/near-duplicate và ID policy.
- Tùy chọn: `captcha_text` hoặc annotation gốc để truy vết/kiểm tra chất lượng; không dùng làm feature hoặc nhãn cluster.
- Nhãn tham chiếu thị giác thủ công, nếu có, được lưu thành artifact riêng và không nhập ngược vào feature pipeline.

## Output và hợp đồng Phase 1

### Canonical manifest tối thiểu

| Trường | Quy ước |
|---|---|
| `image_id` | Chuỗi ổn định, duy nhất, không đổi khi đổi split hoặc vị trí lưu. |
| `file_name` | Đường dẫn tương đối từ canonical root tới ảnh. |
| `split` | `train`, `valid` hoặc `test`, gán cố định theo group-aware policy đã lưu. |
| `source_dataset` | ID/tên nguồn khớp với registry. |
| `source_sample_id` | ID của mẫu tại nguồn nếu có; ghi rõ nếu không có. |
| `width`, `height`, `file_format`, `sha256` | Metadata kiểm tra, duplicate và truy vết. |
| `cluster_id` | Rỗng ở Phase 1; chỉ được điền bởi output Phase 2 đã ghi method/version. |

`captcha_text` và annotation có thể được lưu riêng nếu cần và license cho phép. Chúng không phải trường đầu vào bắt buộc của clustering. Mọi canonical derivative phải tham chiếu source ID/hash và metadata biến đổi.

### Nhãn tham chiếu thị giác

Nếu cần Purity/NMI/ARI, dùng một bảng độc lập khóa bằng `image_id`, có taxonomy, reviewer, thời điểm và trạng thái bất đồng. Thuộc tính có thể gồm distortion, background noise, character spacing/overlap, font/style, contrast/color và background complexity. Không tạo nhãn tham chiếu từ kết quả cluster; không dùng đáp án text làm thay thế.

### Artifact phân cụm Phase 2

Kết quả dự kiến gồm `assignments.csv` (image ID, split, cluster ID), metadata method/config/version, cluster counts/summary và liên kết ảnh đại diện. Các output phải giữ nguyên canonical ID; không tạo ID khác chỉ vì ảnh được đưa vào một cụm.

### Contract cũ trong repository

`common/schemas/annotation.schema.json`, `categories.schema.json`, `prediction.schema.json`, `manifest.schema.json` và helpers hiện còn theo thiết kế recognition cũ. Annotation COCO ký tự, bbox và prediction text không được yêu cầu để hoàn thành Phase 1 visual data audit. Hãy xem chúng là legacy cho đến khi contract mới được thống nhất và triển khai riêng.

## Cấu trúc file

```text
common/
├── GUIDE.md
├── schemas/              # hiện có schema legacy; cần review riêng nếu chuyển đổi
├── data/validation.py    # validators của contract cũ
├── prediction/bbox.py   # tiện ích bbox của scope recognition cũ
└── utils/
```

## Các bước thực hiện

1. Chốt field manifest Phase 1 cùng data owner; định nghĩa field bắt buộc và tùy chọn.
2. Đảm bảo `image_id`, relative paths, provenance, checksum và split nhất quán giữa các file.
3. Thiết kế visual reference labels độc lập nếu benchmark có supervised reference metrics.
4. Khi được giao triển khai schema mới, cập nhật JSON Schema, validators, fixtures, tests và GUIDE cùng một thay đổi.
5. Không xóa/sửa schema hoặc Python helper legacy chỉ để tài liệu mới phù hợp; cần quyết định phạm vi code riêng.

## Cách chạy

Các validator hiện có phục vụ manifest/annotation/prediction theo schema recognition cũ; chúng chưa xác nhận toàn bộ preprocessing contract mới. Khi chạy test hiện hành, dùng `python -m unittest discover -s tests -v` từ repository root. Không coi việc test schema cũ pass là bằng chứng canonical dataset đã đạt chuẩn Phase 1.

## Tiêu chí nghiệm thu

- Manifest Phase 1 có các ID, path, split và provenance đủ để truy vết mọi canonical image.
- Checksum/metadata giúp xác định ảnh trùng, ảnh hỏng và derivative.
- Ground-truth text và visual reference labels được tách khỏi feature inputs.
- Cluster assignments và metric rows ghép chính xác bằng `image_id`.
- Legacy recognition schema được nhận diện rõ, không bị nhầm thành yêu cầu của visual clustering.
- Nếu triển khai contract mới, schema, validator, test và GUIDE đồng bộ.

## Lỗi thường gặp

- Đổi `image_id` hoặc chỉ dựa vào file order để nối nhiều artifact.
- Đưa `captcha_text` vào feature table vì nó có sẵn trong manifest.
- Dùng cùng một bảng nhãn vừa làm feature input vừa làm reference evaluation.
- Ép buộc annotation ký tự/bbox cho mục tiêu phân cụm toàn ảnh.
- Coi passing legacy bbox/prediction tests là xác nhận data preprocessing hoàn chỉnh.

## Việc chưa chốt (TODO)

- **Nguyễn Hoàng Anh + Trần Đức Minh:** chốt minimal manifest schema và cách ghi checksum/derivative.
- **Nguyễn Hoàng Anh + Phạm Tuấn Tùng Lâm:** chốt schema của `assignments.csv` và run metadata trước Phase 2.
- **Nhóm reviewer:** taxonomy và schema cho visual reference labels nếu thực sự dùng Purity/NMI/ARI.
- **Nguyễn Hoàng Anh:** quyết định khi nào cần thay các contract legacy; cần task riêng với migration plan và tests tương ứng.
