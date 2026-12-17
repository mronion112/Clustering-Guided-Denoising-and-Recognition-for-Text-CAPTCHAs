# Hướng dẫn module dữ liệu

## Người phụ trách

- **Chính:** Trần Đức Minh (23BI14280) — registry nguồn, kiểm tra annotation, chuẩn hóa và split canonical dataset.
- **Phối hợp:** Phạm Tuấn Tùng Lâm (2410566) — kiểm tra tính phù hợp của dữ liệu cho embedding/clustering; không thay quyền sở hữu canonical dataset.
- **Điều phối contract:** Nguyễn Hoàng Anh (2410064), cùng `common/`.

## Mục tiêu và phạm vi

Tiếp nhận các bộ Text CAPTCHA từ Roboflow Universe, kiểm tra quyền sử dụng và khả năng có annotation từng ký tự, rồi tạo một canonical dataset có manifest, vocabulary, COCO JSON mở rộng và split cố định. Module này không tự tạo nhãn/bounding box, không tải dataset trong scaffold và không denoise ảnh.

Một CAPTCHA chỉ có text toàn ảnh hoặc một bounding box bao quanh cả CAPTCHA chưa đủ cho detection từng ký tự. Mẫu thiếu annotation ký tự phải được đánh dấu/loại theo chính sách nhóm; không suy diễn box từ chuỗi nếu chưa có quy trình gán nhãn được duyệt.

## Phụ thuộc

- Hợp đồng manifest, category, annotation và split tại [common/GUIDE.md](../common/GUIDE.md) và `common/schemas/`.
- Các tỷ lệ/đường dẫn mẫu trong `configs/data.yaml`.
- Sau bàn giao, `traditional_model/` và `clustering_model/` đọc canonical dataset; `clustering_guided_model/` dùng clustered assignment sinh từ canonical data.

## Input

- Export dataset CAPTCHA từ Roboflow Universe, kèm thông tin tên, URL/ID, version, license, ngày tải, định dạng gốc và attribution.
- Annotation gốc cùng tài liệu của nguồn. Cần xác minh box là theo từng ký tự, không chỉ theo toàn CAPTCHA.
- Quyết định nhóm về vocabulary, phân biệt hoa/thường, quy tắc duplicate/group split và seed.

## Output và hợp đồng dữ liệu

Registry `data/raw/dataset_registry.csv` ghi nguồn, version, license, attribution, ngày tải, cách truy cập hợp lệ, phạm vi lưu/chia sẻ, điều kiện ghi công và URL điều khoản. Raw/canonical chỉ dùng nội bộ theo quyết định của nhóm, không chia sẻ; giữ attribution/license notices và tuân thủ điều khoản dịch vụ nguồn.

Canonical layout dự kiến:

```text
data/canonical/
├── images/{train,valid,test}/
├── annotations/
│   ├── instances_train.json
│   ├── instances_valid.json
│   └── instances_test.json
├── manifest.csv
├── categories.json
├── dataset_info.yaml
└── split_summary.csv
```

- Manifest: `image_id` ổn định dạng chuỗi, `file_name` tương đối, `captcha_text`, `split` (`train`, `valid`, `test`), `source_dataset`, `source_sample_id`, `cluster_id` (để trống trước clustering).
- Annotation: COCO JSON mở rộng. `images[].id` và `annotations[].image_id` là số nguyên COCO; `images[].image_id` giữ khóa ổn định dạng chuỗi trùng manifest. Annotation ký tự có `category_id`, `bbox: [x,y,width,height]` theo pixel ảnh gốc, `area`, `iscrowd: 0`, `char_index` bắt đầu từ 0.
- Category IDs ổn định toàn dự án. Vocabulary được suy ra và thống nhất từ nguồn thật; không mặc định 62 ký tự.
- Tỷ lệ mục tiêu 80/10/10, không phải số đo dữ liệu hiện có. Lưu seed, danh sách ID và summary.

Ví dụ một manifest row để minh họa field contract (dữ liệu giả lập, không phải sample dataset):

```csv
image_id,file_name,captcha_text,split,source_dataset,source_sample_id,cluster_id
sample_000001,images/train/example.png,aB7,train,source_placeholder,record_placeholder,
```

COCO `images[].id`/`annotations[].image_id` dùng numeric reference; phần mở rộng `images[].image_id` và prediction giữ `sample_000001` để nối manifest. Đây là ví dụ schema, không phải dữ liệu dự án.

Cluster output layout dự kiến:

```text
data/clustering/
├── artifacts/{encoder_config.yaml,pca.joblib,kmeans.joblib,cluster_config.yaml,artifact_metadata.json}
├── assignments.csv
├── cluster_summary.csv
└── cluster_<id>/{train,valid,test}/{images/,annotations.json,manifest.csv}
```

## Cấu trúc file phụ trách

- `data/raw/dataset_registry.csv`: metadata nguồn; export tải về không được commit.
- `data/canonical/`: ảnh, annotation, manifest và metadata chuẩn.
- `data/embeddings/`: CLS/mean-patch/combined arrays và embedding manifest do `clustering_model/encoder/` tạo; data owner bàn giao canonical input, không tự sửa/đánh lại embedding.
- `data/clustering/`: đầu ra của `clustering_model/`; không phải nơi data owner tự đặt cluster thủ công.
- `common/schemas/`: nguồn chuẩn schema; không sao chép schema riêng vào `data/`.

Khi bàn giao canonical dataset, từng ảnh phải có `captcha_text` và annotation ký tự hợp lệ. Encoder owner cần các metadata đó trong canonical contract nhưng không được đưa text/annotation vào DINOv2, PCA hay K-means; chi tiết luồng nằm trong [clustering_model/GUIDE.md](../clustering_model/GUIDE.md).

## Các bước thực hiện

1. Ghi registry và xác minh license/attribution trước khi tải hoặc phân phối.
2. Kiểm kê định dạng, vocabulary, ảnh lỗi/trùng, annotation rỗng và loại annotation của từng nguồn.
3. Chuẩn hóa category mapping và ảnh/box mà không thay đổi nội dung hình ảnh; giữ nguồn gốc từng sample.
4. Chỉ nhận mẫu có ground-truth text và annotation từng ký tự đã kiểm tra. Ghi rõ mọi chuyển đổi và trạng thái review.
5. Phát hiện duplicate chính xác bằng SHA-256 file và RGB pixel; loại các biến thể cùng normalized source sample ID. Chạy `python data/canonical/audit_near_duplicates.py` để tạo review queue bằng 256-bit dHash; dHash chỉ đề xuất cặp, không tự loại hoặc đổi split. Ghi quyết định/reviewer vào `near_duplicate_decisions.csv`; group theo `captcha_text` để cùng chuỗi không qua nhiều split.
6. Chia train/valid/test theo config; lưu seed, ID từng split và summary. Mọi ảnh, bản gần trùng hoặc augmentation cùng nguồn phải nằm cùng split.
7. Validate manifest, categories và annotation bằng contract tại `common/`; kiểm tra box trong biên ảnh và số ký tự/`char_index` với ground truth.
8. Bàn giao canonical root cùng `dataset_info.yaml`, license/attribution và các ghi chú về mẫu không đủ điều kiện.

## Cách chạy

Pipeline intake/canonical hiện được triển khai. Từ repository root, cài dependency bằng `pip install -e ".[dev]"`, chạy `python data/canonical/prepare_data.py`, rồi tạo review queue bằng `python data/canonical/audit_near_duplicates.py`. Xem manifest, audit, registry và split summary trong `data/canonical/`; raw export nằm trong `data/raw/` và chỉ dùng nội bộ. Chạy contract tests bằng `python -m unittest discover -s tests -v`.

## Tiêu chí nghiệm thu

- Registry có đủ nguồn, version, license và attribution; dữ liệu thô không bị sửa ngoài ý muốn.
- Canonical manifest, categories và COCO JSON tuân thủ schema chung; đường dẫn tương đối.
- Mỗi mẫu dùng cho bài toán có ground-truth CAPTCHA và box từng ký tự đã kiểm tra; không có box bịa.
- Split cố định, có seed/ID/summary và không trộn duplicate hoặc augmentation cùng nguồn giữa các split.
- Output không làm thay đổi ID, vocabulary, thứ tự ký tự hoặc tọa độ ngoài quy tắc đã thống nhất.

## Lỗi thường gặp

- Nhầm label text toàn ảnh hoặc box toàn CAPTCHA với annotation từng ký tự.
- Category mapping khác nhau giữa dataset nguồn.
- Box tính theo ảnh resize thay vì ảnh gốc, hoặc chuyển nhầm `[x,y,w,h]` thành `[x1,y1,x2,y2]`.
- Duplicate gần giống rơi vào các split khác nhau.
- Dataset license không cho phép lưu/chia sẻ raw export; cần theo điều khoản nguồn và ghi chú vị trí được phép.

## Việc chưa chốt (TODO)

- Trần Đức Minh: intake/canonical đã chạy cho `bib_captcha4` v4 và `yolo_captcha_test` v7; registry ghi license/attribution, checksum, và chính sách chỉ dùng nội bộ.
- Đã chốt phân biệt hoa/thường. Yolo dùng nguyên nhãn ký tự nguồn. Bib có category lowercase nhưng tên file giữ ground truth casing; pipeline khôi phục casing từ tên file sau khi chuỗi annotation khớp không phân biệt hoa/thường. Bib categories không tự mã hóa phân biệt casing.
- Raw và canonical dataset chỉ dùng nội bộ, không chia sẻ. Giữ ghi công/license notices và tuân thủ điều khoản tài khoản/workspace Roboflow.
- Near-duplicate audit dùng 256-bit dHash. Các cặp ứng viên cross-split đã được xem cạnh nhau và ghi quyết định; ứng viên cùng split có thể còn pending.
- Canonical ID, seed 42 và group key `captcha_text` đã được ghi trong metadata/config.
- Phạm Tuấn Tùng Lâm: yêu cầu metadata/input tối thiểu cho encoder; cần thử pipeline trên canonical sample.
- Nhóm: xử lý CAPTCHA nhiều dòng và annotation thiếu/mơ hồ; cần quy tắc review được duyệt trước khi nhận các mẫu đó.
