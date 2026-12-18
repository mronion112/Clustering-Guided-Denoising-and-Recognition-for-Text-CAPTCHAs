# Text CAPTCHA Visual Pattern Clustering

> **Phạm vi nghiên cứu hiện tại:** Text CAPTCHA Visual Pattern Clustering — phân nhóm ảnh CAPTCHA theo đặc trưng hình ảnh tổng thể. Repository vẫn giữ tên cũ để tránh đổi cấu trúc; giai đoạn hiện tại không làm nhận diện nội dung chữ, khử nhiễu hay huấn luyện model.

README này mô tả mục tiêu và tiến độ chung. Quy trình chi tiết của từng nhóm nằm trong `GUIDE.md` tại thư mục tương ứng.

## 1. Mục tiêu

Tổ chức các ảnh Text CAPTCHA thành những nhóm có phong cách thị giác tương đồng, dựa trên các yếu tố như font và hình dạng ký tự, độ nghiêng/biến dạng, màu sắc, background, noise, đường gạch và cách bố trí ký tự.

Nội dung chữ CAPTCHA (`captcha_text`) và annotation nguồn có thể được giữ làm metadata để kiểm tra nguồn dữ liệu. Chúng **không** được đưa vào feature, encoder hoặc thuật toán phân cụm. Phase 1 không yêu cầu phát hiện bounding box, phân loại ký tự hay ghép chuỗi.

## 2. Các giai đoạn

### Phase 1 — Kiểm tra và chuẩn hóa dữ liệu (hiện tại)

Trần Đức Minh kiểm kê nguồn, điều kiện sử dụng, định dạng ảnh và annotation hiện có; phát hiện ảnh lỗi/trùng; chuẩn hóa metadata và tạo canonical manifest. Mọi preprocessing phải giữ lại đặc trưng thị giác quan trọng. Ảnh nguồn được giữ nguyên; mọi ảnh canonical đã chuyển đổi phải truy vết được về ảnh nguồn và bước chuyển đổi.

Đầu ra Phase 1 là một tập ảnh có ID ổn định, provenance, split được ghi nhận và báo cáo chất lượng dữ liệu. Chưa chạy encoder, PCA/K-means hoặc benchmark clustering trong giai đoạn này.

### Phase 2 — Trích xuất đặc trưng, phân cụm và đánh giá (để sau)

Sau khi canonical dataset đạt tiêu chí nghiệm thu, nhóm dùng DINOv2 ViT-S/14 để trích xuất embedding ảnh làm feature đầu vào cho các thử nghiệm phân cụm. Đây là phương pháp đang triển khai; pooling và thuật toán phân cụm vẫn cần được so sánh, đánh giá. Không xem embedding là kết quả clustering hoặc kết luận cuối cùng.

Đánh giá Phase 2 theo năm nhóm tiêu chí ở mục 3. Cần so sánh Raw Dataset, Random Grouping và Clustering trên cùng tập ảnh, đồng thời chuẩn bị nhãn tham chiếu thị giác độc lập cho đánh giá có giám sát.

## 3. Khung đánh giá phân cụm

| Nhóm tiêu chí | Cách đánh giá | Diễn giải |
|---|---|---|
| **1. Chất lượng phân cụm** | Silhouette (cao tốt), Davies–Bouldin (thấp tốt), Calinski–Harabasz (cao tốt) | Đánh giá độ gắn kết trong cụm và mức tách biệt giữa các cụm. Báo cáo cùng feature space, khoảng cách, K và cách lấy mẫu. |
| **2. Nhất quán đặc trưng thị giác** | Gán nhãn thủ công độc lập cho biến dạng, noise nền, khoảng cách/chồng lấn, font, tương phản/màu và độ phức tạp nền; tính Purity, NMI, ARI | Nhãn tham chiếu không được dùng để tạo feature hoặc cluster. Không dùng `captcha_text` làm nhãn thị giác. |
| **3. Độ ổn định** | Chạy nhiều random seed, subsample/bootstrap; so sánh các phân hoạch trên ảnh chung bằng ARI hoặc NMI | Báo cáo độ phân tán giữa các lần chạy cùng với cấu hình và tỷ lệ dữ liệu lấy mẫu. |
| **4. Khả năng diễn giải** | Xem ảnh đại diện từ từng cụm, ghi mô tả đặc trưng; người đánh giá độc lập kiểm tra | Nếu có hai người đánh giá, có thể báo cáo Cohen’s Kappa cùng quy tắc gán nhãn. |
| **5. Hiệu quả tổ chức dữ liệu** | So sánh Raw Dataset, Random Grouping và Clustering trên cùng ảnh | Xem độ đồng nhất trong nhóm, khác biệt giữa nhóm, khả năng mô tả và độ ổn định. Random Grouping phải là baseline với số nhóm/quy mô nhóm tương đương. |

Chi tiết metric, giao thức lấy mẫu và báo cáo nằm trong [`benchmark/GUIDE.md`](benchmark/GUIDE.md). Chưa có kết quả nào được đo; không ghi số liệu dự kiến thành kết quả.

## 4. Quy ước dữ liệu Phase 1

- Mỗi ảnh có `image_id` ổn định, `file_name` tương đối, `source_dataset`, `source_sample_id` và `split`.
- Ghi lại kích thước ảnh, định dạng, checksum/hash và trạng thái kiểm tra để phát hiện lỗi/trùng và truy vết chuyển đổi.
- Giữ `captcha_text` hoặc annotation nguồn nếu có và được phép lưu; các trường này chỉ là metadata, không phải feature phân cụm.
- Không yêu cầu bounding box từng ký tự cho mục tiêu visual clustering.
- Không áp dụng denoise, nhị phân hóa, tăng tương phản, đổi màu hoặc crop làm mất dấu hiệu thị giác. Nếu cần đổi orientation/mode/format để lưu canonical, phải giữ bản nguồn và ghi lại phép biến đổi.
- Split mục tiêu 80/10/10 là đề xuất ban đầu; nhóm data cần chọn seed và tách theo nhóm duplicate/nguồn để tránh rò rỉ biến thể giữa các split.

Chi tiết schema và bước kiểm tra nằm trong [`data/GUIDE.md`](data/GUIDE.md). Các quyết định Phase 2 không được làm thay đổi ID hoặc âm thầm sửa canonical data.

## 5. Thành viên và phân công

| Thành viên | Mã sinh viên | Vai trò theo kế hoạch | Trạng thái hiện tại |
|---|---:|---|---|
| **Nguyễn Hoàng Anh** | 2410064 | Điều phối scope, common contracts và đánh giá | Điều phối Phase 1/2 |
| **Vũ Minh Hoàng** | 2410325 | Nghiên cứu kiến trúc model có thể dùng kết quả cluster | Để Phase 2; chưa triển khai |
| **Nguyễn Quang Vũ Hoàng** | 2410313 | GitHub workflow và CI/CD | Duy trì kiểm tra nhẹ |
| **Nguyễn Văn Đức** | 2411150 | Training/validation/inference cho model tương lai | Để Phase 2; chưa triển khai |
| **Nguyễn Hoàng Minh** | 2410601 | Baseline model trong kế hoạch cũ | Để Phase 2; chưa thuộc Phase 1 |
| **Trần Đức Minh** | 23BI14280 | Nguồn dữ liệu, kiểm tra và chuẩn hóa canonical dataset | Chủ trì Phase 1 |
| **Phạm Tuấn Tùng Lâm** | 2410566 | Encoder/embedding/clustering trong kế hoạch | Để Phase 2; hiện phối hợp xác định yêu cầu dữ liệu |

## 6. Cấu trúc repository

```text
project-root/
├── README.md
├── CODEX_PROMPT.md
├── configs/                    # Khung cấu hình; nội dung Phase 2 chưa chốt
├── data/
│   ├── GUIDE.md
│   ├── raw/                    # Registry và dữ liệu nguồn theo license
│   ├── canonical/              # Ảnh/manifest sau kiểm tra Phase 1
│   └── clustering/             # Output dự kiến của Phase 2
├── common/                     # Contract dùng chung; một phần hiện còn theo schema cũ
├── clustering_model/           # Đặc trưng và phân cụm Phase 2
├── benchmark/                  # Khung đánh giá 5 nhóm tiêu chí
├── traditional_model/          # Thư mục kế hoạch cũ, chưa dùng trong Phase 1
├── clustering_guided_model/    # Thư mục kế hoạch cũ, chưa dùng trong Phase 1
├── scripts/README.md           # Luồng chạy dự kiến, không khẳng định có CLI
├── tests/README.md
└── .github/GUIDE.md
```

Các thư mục module và file cấu hình là scaffold. Trạng thái “dự kiến” không đồng nghĩa với pipeline đã chạy được.

## 7. Bàn giao và tiêu chí Phase 1

Phase 1 hoàn tất khi:

1. Có registry nguồn, license/attribution và giới hạn lưu/chia sẻ.
2. Có audit ảnh, checksum, thống kê kích thước/định dạng, lỗi đọc và duplicate.
3. Canonical manifest có ID ổn định, provenance, đường dẫn tương đối và split; ảnh bị loại có lý do ghi nhận.
4. Quy tắc preprocessing giữ nguyên đặc trưng hình ảnh, mọi biến đổi đều truy vết được.
5. Duplicate hoặc biến thể cùng nguồn không bị chia qua nhiều split theo quy trình đã chọn.
6. `captcha_text`/annotation được tách khỏi input thị giác và không dùng làm feature.

## 8. Bắt đầu

- **Trần Đức Minh:** đọc [`data/GUIDE.md`](data/GUIDE.md), rà soát registry và kiểm kê raw dataset trước khi tạo canonical set.
- **Phạm Tuấn Tùng Lâm:** phối hợp xác định metadata cần giữ để Phase 2 có thể trích xuất đặc trưng mà không dùng nhãn nội dung.
- **Nguyễn Hoàng Anh:** chốt contract dữ liệu và giao thức đánh giá độc lập trong [`common/GUIDE.md`](common/GUIDE.md) và [`benchmark/GUIDE.md`](benchmark/GUIDE.md).
- **Các thành viên model:** chưa bắt đầu huấn luyện hoặc chọn kiến trúc trong Phase 1.
