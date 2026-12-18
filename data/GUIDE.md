# Hướng dẫn kiểm tra và chuẩn hóa dữ liệu

## Người phụ trách

- **Chính:** Trần Đức Minh (23BI14280) — registry nguồn, kiểm tra ảnh, chuẩn hóa metadata và canonical dataset.
- **Phối hợp:** Phạm Tuấn Tùng Lâm (2410566) — xác định metadata cần giữ để Phase 2 phân cụm theo đặc trưng hình ảnh.
- **Điều phối contract:** Nguyễn Hoàng Anh (2410064), cùng `common/`.

## Mục tiêu và phạm vi

Đây là module trọng tâm của **Phase 1**. Nhiệm vụ hiện tại là kiểm tra quyền sử dụng và chất lượng dữ liệu, giữ provenance, phát hiện ảnh lỗi/trùng, lập canonical manifest và tạo split có thể tái lập.

Mục tiêu nghiên cứu là phân cụm theo hình thức thị giác toàn ảnh. Phase 1 không yêu cầu nhận diện ký tự, bounding box từng ký tự hoặc annotation COCO mới. `captcha_text`/annotation đã có được giữ riêng nếu cần truy vết; không dùng làm đầu vào cho feature hoặc clustering. Không chạy encoder hay model trong phase này.

## Phụ thuộc

- Registry tại `data/raw/dataset_registry.csv` và các điều khoản của từng nguồn.
- Shared data contract ở [common/GUIDE.md](../common/GUIDE.md).
- Tiêu chí nghiệm thu Phase 1 trong [README.md](../README.md).
- Kết quả bàn giao sẽ là đầu vào của Phase 2 theo [clustering_model/GUIDE.md](../clustering_model/GUIDE.md).

## Input

- Các bộ Text CAPTCHA trong phạm vi nhóm cho phép sử dụng; với nguồn Roboflow Universe, ghi chính xác tên, URL/ID và version.
- Metadata/license/attribution và định dạng gốc.
- Ảnh nguồn cùng annotation hoặc text label vốn có (nếu có). Không giả định mọi nguồn có cùng annotation.
- Thông tin liên kết biến thể/nguồn gốc nếu có để phát hiện leakage khi chia split.

## Output và hợp đồng dữ liệu

### Registry nguồn

`data/raw/dataset_registry.csv` ghi tối thiểu `source_dataset`, `url_or_id`, `version`, `license`, `download_date`, `source_format`, `attribution`, `storage_location` và `notes`. Registry hiện ghi thêm license URL, cách truy cập, chính sách lưu/chia sẻ và checksum archive nếu có. Nhóm dự định công khai ảnh canonical cùng thông tin ghi công trong `data/canonical/README.md`. Chỉ chia sẻ ảnh canonical và thông tin license/provenance tối thiểu; không đưa raw export hoặc annotation chứa đáp án lên Git.

### Canonical dataset dự kiến

```text
data/canonical/
├── images/{train,valid,test}/
├── manifest.csv
├── dataset_info.yaml
├── data_quality_report.csv
├── source_metadata_audit.csv
├── annotation_audit.csv
├── near_duplicate_candidates.csv
├── near_duplicate_decisions.csv
├── rejected.csv
├── not_selected.csv
└── split_summary.csv
```

Annotation nguồn có thể được lưu riêng nếu cần giữ provenance, nhưng không phải điều kiện để một ảnh đủ tiêu chuẩn cho visual clustering.

### Manifest Phase 1

Các trường bắt buộc:

- `image_id`: ID ổn định, duy nhất, không mã hóa nội dung CAPTCHA.
- `file_name`: đường dẫn tương đối tới canonical image.
- `split`: `train`, `valid` hoặc `test` sau khi split được chốt.
- `source_dataset`, `source_sample_id`: provenance nguồn.
- `width`, `height`, `file_format`, `sha256`: metadata kiểm tra và truy vết.
- `cluster_id`: để trống trước Phase 2; không tự gán thủ công.

`captcha_text` và annotation nguồn là tùy chọn theo dữ liệu/license. Nếu lưu trong manifest hoặc tệp phụ, chúng phải được tách khỏi mọi danh sách cột dùng làm input thị giác. Không tạo category/vocabulary ký tự mới cho Phase 1.

Trong export hiện có, COCO annotations được giữ để kiểm tra provenance/label parity. `categories.json` và COCO outputs chỉ là sidecar tương thích với nguồn, không tham gia tạo feature hoặc cluster.

### Quy tắc giữ nguyên ảnh

- Giữ file nguồn bất biến; canonical derivative phải có liên kết về source hash và ghi rõ phép biến đổi.
- Không denoise, threshold/binarize, crop, đổi màu, tăng tương phản hoặc xóa đường gạch/nhiễu. Những thành phần này chính là dấu hiệu cần nghiên cứu.
- Không resize ép méo. Trong Phase 1 ưu tiên giữ nguyên độ phân giải; nếu cần chuẩn hóa orientation, color mode hoặc format để đọc/lưu, giữ nguồn và ghi thao tác, phiên bản/công cụ cùng chính sách alpha/transparency.
- Mọi ảnh không đọc được, rỗng hoặc không thỏa chính sách đều có trạng thái và lý do rõ ràng; không xóa âm thầm.

## Cấu trúc file phụ trách

- `data/raw/dataset_registry.csv`: thông tin nguồn và quyền sử dụng.
- `data/raw/`: dữ liệu nguồn; giữ nguyên nếu được phép lưu.
- `data/canonical/images/`: ảnh được xác minh, đường dẫn theo split.
- `data/canonical/manifest.csv`: ánh xạ ID, file, split và provenance.
- `data/canonical/data_quality_report.csv`: kết quả kiểm tra ảnh, hash, duplicate và lý do loại.
- `data/canonical/split_summary.csv`: số lượng theo nguồn và split.
- `data/canonical/dataset_info.yaml`: chính sách xử lý, seed và phiên bản dữ liệu.
- `data/canonical/source_audit.csv`: inventory mỗi ảnh nguồn, mode/alpha, kích thước, format, checksum, trạng thái và lý do.
- `data/canonical/vision_inputs.csv`: danh sách thị giác tối thiểu `image_id,file_name,split`, không chứa text/annotation.

## Các bước thực hiện

1. Ghi registry và xác minh license, attribution cùng quyền lưu/chia sẻ trước khi tải hoặc phân phối.
2. Lập inventory: số ảnh, định dạng, kích thước, mode màu/alpha, ảnh đọc lỗi và metadata thiếu theo từng nguồn.
3. Tạo checksum cho file nguồn; phát hiện duplicate chính xác. Rà soát near-duplicate/biến thể bằng phương pháp có thể giải thích và ghi các nhóm liên quan.
4. Kiểm tra tên file trùng, path lỗi, ảnh rỗng, ảnh hỏng và xung đột `source_sample_id`; không tự sửa nhãn nguồn.
5. Chốt chính sách ID ổn định và tạo canonical manifest. Giữ nguyên đường dẫn tương đối/provenance và map rõ mọi canonical derivative về file nguồn.
6. Chỉ áp dụng thao tác cần cho khả năng đọc/lưu; không thay đổi đặc trưng hình ảnh. Ghi mỗi phép biến đổi và số ảnh bị ảnh hưởng.
7. Chia split theo nhóm duplicate/biến thể để các ảnh liên quan không rơi vào nhiều split. Tỷ lệ 80/10/10 là mục tiêu ban đầu, seed và group key phải được ghi.
8. Kiểm tra coverage: mọi manifest row trỏ tới đúng một ảnh tồn tại, không có ID/path trùng ngoài chính sách, mọi ảnh có trạng thái hợp lệ.
9. Bàn giao manifest, ảnh canonical, registry, report chất lượng và danh sách quyết định/chưa quyết định cho Phase 2.

## Cách chạy

Pipeline hiện hỗ trợ COCO export có annotation ký tự. Từ repository root, cài dependency bằng `pip install -e ".[dev]"`, chạy `python data/canonical/prepare_data.py`, rồi tạo review queue bằng `python data/canonical/audit_near_duplicates.py`. Lệnh chỉ tạo canonical artifacts trong workspace; `.gitignore` loại các manifest, annotation và report dataset khỏi Git. Các ảnh hiện có là JPEG và được copy nguyên bytes; preprocessing đã thực hiện bởi nguồn được ghi trong registry.

## Tiêu chí nghiệm thu

- Registry có nguồn, version, license, attribution và vị trí lưu được phép.
- Từng ảnh canonical truy được về nguồn; checksum, kích thước, định dạng và trạng thái kiểm tra được ghi nhận.
- Ảnh lỗi/trùng/near-duplicate có kết quả xử lý và lý do; không loại hoặc sửa âm thầm.
- Manifest có ID ổn định, đường dẫn tương đối, split và provenance hợp lệ.
- Split lưu seed, group key và summary; biến thể cùng mẫu không rò giữa các split theo quy trình đã chọn.
- Preprocessing không xóa dấu hiệu thị giác; mọi derivative có thể tái lập và truy vết.
- Ground-truth text/annotation không bị dùng làm input thị giác; không yêu cầu char-level box cho clustering.

## Lỗi thường gặp

- Denoise, nhị phân hóa, crop, tăng tương phản hoặc đổi màu làm mất noise/background cần đánh giá.
- Resize kéo méo hoặc compositing alpha không ghi lại, làm thay đổi hình ảnh.
- Đưa `captcha_text`/tên file chứa đáp án vào feature hoặc dùng làm cluster label.
- Duplicate hoặc biến thể cùng mẫu rơi vào train và test khác nhau.
- Dùng số thứ tự đọc thư mục làm `image_id`, khiến ID đổi giữa các lần chạy.
- Nhầm annotation text toàn CAPTCHA với nhãn đặc trưng thị giác độc lập.

## Việc chưa chốt (TODO)

- **Trần Đức Minh:** đã nhập `bib_captcha4` v4 và `yolo_captcha_test` v7; registry, provenance/checksum, canonical manifest, split summary và quality audits đã được tạo. Canonical images được đưa vào repo công khai cùng attribution; raw export và annotations vẫn giữ ngoài Git.
- **Trần Đức Minh + Nguyễn Hoàng Anh:** ID policy, seed 42, group key và case-sensitive annotation policy đã được ghi trong config/metadata; các ứng viên near-duplicate cross-split đã được review.
- **Trần Đức Minh:** hai export hiện là JPEG không có alpha; pipeline giữ nguyên bytes và ghi source-side preprocessing. Pipeline hiện tại nhận annotated COCO exports, chưa nhận source chỉ gồm ảnh/text label.
- **Phạm Tuấn Tùng Lâm:** xác nhận metadata tối thiểu cho Phase 2 mà không đưa ground-truth text vào feature.
- **Nhóm:** quyết định có cần gán nhãn thủ công thuộc tính thị giác cho đánh giá Phase 2 hay không; cần taxonomy và hướng dẫn reviewer độc lập.
