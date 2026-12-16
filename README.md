# Clustering-Guided-Denoising-and-Recognition-for-Text-CAPTCHAs

> **README tổng quan dự án** – Tài liệu giới thiệu mục tiêu, kiến trúc, thành viên, cách tổ chức thư mục và quy ước phối hợp giữa các nhóm.
>
> Yêu cầu triển khai chi tiết của từng nhóm được đặt trong file `GUIDE.md` tại thư mục phụ trách.

---

## 1. Tổng quan dự án

Dự án nghiên cứu phương pháp phân cụm ảnh Text CAPTCHA dựa trên đặc trưng thị giác, sau đó sử dụng các bộ convolution kernel chuyên biệt theo cụm để hỗ trợ phát hiện và nhận diện ký tự.

Dữ liệu dự kiến là tập hợp nhiều bộ Text CAPTCHA từ **Roboflow Universe**, bao gồm nhiều kiểu chữ, font, màu sắc, nền, nhiễu, biến dạng và cách sắp xếp ký tự khác nhau.

### Mục tiêu đầu ra

Với một ảnh CAPTCHA đầu vào, hệ thống cần:

1. Phát hiện bounding box của từng ký tự.
2. Dự đoán ký tự tương ứng với từng bounding box.
3. Ghép các ký tự theo đúng thứ tự để tạo thành chuỗi CAPTCHA hoàn chỉnh.
4. Hỗ trợ hiển thị ảnh CAPTCHA cùng bounding box và nhãn dự đoán của từng ký tự.

### Lưu ý về tên dự án

Tên làm việc hiện tại có từ `Denoising`, tuy nhiên phạm vi đã thống nhất ở thời điểm hiện tại là **phát hiện và nhận diện ký tự trực tiếp từ ảnh CAPTCHA**. Chưa có một module khử nhiễu ảnh độc lập trong pipeline. Không tự ý bổ sung module denoising hoặc báo cáo kết quả denoising nếu nhóm chưa triển khai và đánh giá phần đó. Nhóm có thể điều chỉnh tên đề tài sau khi chốt phạm vi nghiên cứu.

---

## 2. Hai phương pháp nghiên cứu

Dự án so sánh hai phương pháp. Hai phương pháp cần dùng cùng dữ liệu đánh giá, cùng quy ước annotation và cùng định dạng kết quả dự đoán.

### Phương pháp A – Traditional Model (All-for-One)

- Huấn luyện một mô hình CNN trên toàn bộ tập CAPTCHA hỗn hợp.
- Sử dụng backbone và các convolution kernel dùng chung cho mọi loại CAPTCHA.
- Dự đoán bounding box, nhãn ký tự và chuỗi CAPTCHA hoàn chỉnh.
- Đây là phương pháp cơ sở (baseline) để so sánh với phương pháp đề xuất.

### Phương pháp B – Clustering-Guided Model (Proposed)

- Sử dụng Vision Encoder để chuyển mỗi ảnh CAPTCHA thành vector embedding đặc trưng thị giác.
- Sử dụng PCA để giảm chiều embedding và K-means để phân cụm.
- Sử dụng **CNN backbone dùng chung**, kết hợp với **các convolution kernel chuyên biệt theo từng cluster** tại những layer được lựa chọn.
- Khi nhận ảnh mới, hệ thống tự chạy encoder → PCA → K-means để xác định cluster và kích hoạt kernel tương ứng.
- Không yêu cầu người dùng tự truyền `cluster_id` khi inference.

**Lưu ý quan trọng:** Các thư mục `cluster_00`, `cluster_01`, ... là cách tổ chức dữ liệu theo cụm; chúng **không đồng nghĩa với việc tạo một CNN độc lập cho từng cụm**. Phương pháp đề xuất là backbone dùng chung với kernel chuyên biệt theo cụm. Cách tổ chức training, cập nhật và chọn kernel phải được mô tả rõ trong `clustering_guided_model/GUIDE.md`.

### Encoder và số lượng cụm

- Vision Encoder bắt buộc ở giai đoạn đầu: **DINOv2 ViT-S/14 pretrained chính thức, frozen**, chạy bằng PyTorch.
- Ảnh RGB được giữ aspect ratio và padding về `448 × 224` (cả hai chiều chia hết cho patch size 14); không resize kéo méo.
- Tạo CLS và Mean Patch embedding (384 chiều mỗi loại), cùng Combined embedding (768 chiều) để so sánh; từng vector được L2 normalize. Không dùng `captcha_text` hay annotation làm input encoder/clustering.
- Hợp đồng, lệnh encode, resume, output trong `data/embeddings/` và quy trình so sánh nằm trong [`clustering_model/GUIDE.md`](clustering_model/GUIDE.md).
- Số lượng cluster **không cố định trước**. Không mặc định là 5 cụm. Nhóm clustering cần khảo sát các giá trị K phù hợp và giải thích lựa chọn bằng chỉ số phân cụm, phân bố dữ liệu và kết quả validation.
- PCA dùng để giảm chiều; K-means mới là thuật toán phân cụm. Không xem PCA là thuật toán clustering.

---

## 3. Thành viên và phân công

| Thành viên | Mã sinh viên | Vai trò chính | Thư mục phụ trách |
|---|---:|---|---|
| **Nguyễn Hoàng Anh** | 2410064 | Trưởng nhóm; thống nhất kiến trúc, quy ước giao tiếp giữa các module, điều phối tích hợp và benchmark | `README.md`, `configs/`, `common/`, `benchmark/` (điều phối và quy chuẩn) |
| **Vũ Minh Hoàng** | 2410325 | Thiết kế kiến trúc Proposed Model: backbone dùng chung và kernel chuyên biệt theo cluster | `clustering_guided_model/models/`, `clustering_guided_model/shared_backbone/`, `clustering_guided_model/cluster_kernels/` |
| **Nguyễn Quang Vũ Hoàng** | 2410313 | Quản lý workflow GitHub và CI/CD; không phụ trách phát triển model | `.github/`, `tests/` (khung kiểm tra tự động và workflow) |
| **Nguyễn Văn Đức** | 2411150 | Training, validation và tích hợp inference cho Proposed Model | `clustering_guided_model/training/`, `clustering_guided_model/inference/`, `clustering_guided_model/evaluation/`, `clustering_guided_model/tests/` |
| **Nguyễn Hoàng Minh** | 2410601 | Xây dựng Traditional Model (All-for-One baseline) | `traditional_model/` |
| **Trần Đức Minh** | 23BI14280 | Thu thập dataset Roboflow, kiểm tra annotation và chuẩn hóa dữ liệu gốc | `data/raw/`, `data/canonical/` |
| **Phạm Tuấn Tùng Lâm** | 2410566 | Vision Encoder, embedding, PCA, K-means, lựa chọn K và xuất dữ liệu đã phân cụm | `clustering_model/`, `data/embeddings/`, `data/clustering/` |

### Phối hợp giữa các thành viên

- **Trần Đức Minh** là người phụ trách chính dữ liệu nguồn và canonical dataset; **Phạm Tuấn Tùng Lâm** phối hợp kiểm tra dữ liệu cần thiết cho embedding và clustering.
- **Phạm Tuấn Tùng Lâm** phụ trách chính module encoder và clustering; đầu vào của module là canonical dataset đã được Trần Đức Minh chuẩn hóa.
- **Vũ Minh Hoàng** phụ trách thiết kế kiến trúc kernel chuyên biệt; **Nguyễn Văn Đức** phụ trách pipeline huấn luyện, validation và inference của Proposed Model.
- **Nguyễn Hoàng Minh** phát triển baseline độc lập nhưng phải tuân thủ chung schema dữ liệu và schema prediction trong `common/`.
- **Nguyễn Quang Vũ Hoàng** phụ trách CI/CD và kiểm tra tự động trên GitHub; không chịu trách nhiệm thiết kế hoặc tích hợp logic model.
- **Nguyễn Hoàng Anh** điều phối các hợp đồng Input/Output, cấu hình chung và quy trình benchmark để hai phương pháp có thể so sánh công bằng.

> Mỗi thư mục module cần có `GUIDE.md` ghi rõ người phụ trách, nhiệm vụ, Input, Output, cấu trúc file, tiêu chí nghiệm thu và cách chạy thử.

---

## 4. Cấu trúc thư mục dự kiến

Tên thư mục và file dùng tiếng Anh để thuận tiện khi lập trình; nội dung README và GUIDE viết bằng tiếng Việt.

```text
project-root/
│
├── README.md
├── CODEX_PROMPT.md
├── .gitignore
├── pyproject.toml
│
├── configs/                         # Nguyễn Hoàng Anh điều phối cấu hình chung
│   ├── data.yaml
│   ├── encoder.yaml
│   ├── clustering.yaml
│   ├── baseline.yaml
│   ├── proposed.yaml
│   └── benchmark.yaml
│
├── data/                             # Trần Đức Minh (chính), Lâm (phối hợp)
│   ├── GUIDE.md
│   ├── raw/                          # Dataset tải từ Roboflow Universe
│   ├── canonical/                    # Dataset đã chuẩn hóa, nguồn dữ liệu chuẩn
│   ├── embeddings/                   # CLS/Mean Patch/Combined NPY + manifest/report
│   └── clustering/                   # Dataset được gán cluster và chia theo cụm
│
├── clustering_model/                 # Phạm Tuấn Tùng Lâm
│   ├── GUIDE.md
│   ├── encoder/
│   ├── dimensionality_reduction/
│   ├── algorithms/
│   ├── scripts/
│   └── tests/
│
├── traditional_model/                # Nguyễn Hoàng Minh
│   ├── GUIDE.md
│   ├── models/
│   ├── training/
│   ├── inference/
│   ├── evaluation/
│   └── tests/
│
├── clustering_guided_model/          # Vũ Minh Hoàng + Nguyễn Văn Đức
│   ├── GUIDE.md
│   ├── models/
│   ├── shared_backbone/
│   ├── cluster_kernels/
│   ├── router/
│   ├── training/
│   ├── inference/
│   ├── evaluation/
│   └── tests/
│
├── benchmark/                        # Nguyễn Hoàng Anh điều phối
│   ├── GUIDE.md
│   ├── evaluation/
│   ├── metrics/
│   ├── profiling/
│   ├── visualization/
│   └── results/
│
├── common/                           # Quy chuẩn dùng chung toàn dự án
│   ├── GUIDE.md
│   ├── schemas/
│   ├── data/
│   ├── prediction/
│   └── utils/
│
├── scripts/                          # Script chạy pipeline tổng thể
│   └── README.md
│
├── tests/                            # Kiểm tra cấu trúc và hợp đồng chung
│   └── README.md
│
└── .github/                          # Nguyễn Quang Vũ Hoàng
    ├── GUIDE.md
    └── workflows/
        ├── ci.yml
        └── tests.yml
```

Codex có thể tạo thêm file nhỏ cần thiết, nhưng phải giữ nguyên ranh giới trách nhiệm giữa các module và không tạo cấu trúc dư thừa.

---

## 5. Luồng dữ liệu tổng quát

```text
Roboflow Universe CAPTCHA datasets
                 |
                 v
      data/raw/ - dữ liệu nguồn
                 |
                 v
      data/canonical/ - chuẩn hóa
      - ảnh CAPTCHA
      - annotation từng ký tự
      - ground truth toàn chuỗi
      - train / valid / test
                 |
          +------+------------------------------+
          |                                     |
          v                                     v
 traditional_model/                    clustering_model/encoder/
 All-for-One CNN                      Frozen DINOv2 ViT-S/14
          |                            CLS / Mean Patch / Combined
          |                                     |
          |                                     v
          |                            data/embeddings/
          |                            NPY + embedding_manifest.csv
          |                                     |
          |                                     v
          |                            Train-fit PCA → K-means
          |                                     |
          |                                     v
          |                            data/clustering/
          |                            cluster_00, cluster_01, ...
          |                                     |
          |                                     v
          |                         clustering_guided_model/
          |                         Shared CNN Backbone
          |                         + Cluster-specific Kernels
          |                         + Shared Detection/Recognition Head
          |                                     |
          +------------------+------------------+
                             |
                             v
                    common prediction schema
                             |
                             v
                       benchmark/
           Recognition - Performance - Resources
```

---

## 6. Quy ước Dataset và Annotation dùng chung

Tất cả module phải đọc cùng một chuẩn dữ liệu. Chi tiết triển khai nằm trong `data/GUIDE.md` và schema chính thức nằm trong `common/GUIDE.md`.

### 6.1. Dataset đầu vào

- Nguồn: các bộ Text CAPTCHA từ Roboflow Universe.
- Phải ghi lại tên dataset, đường dẫn/ID nguồn, version, giấy phép sử dụng, ngày tải, định dạng gốc và thông tin ghi công.
- Không mặc định mọi dataset đều có bounding box cho từng ký tự.
- Dataset chỉ có nhãn text hoặc bounding box bao quanh toàn CAPTCHA chưa đủ cho bài toán detection từng ký tự.
- Không tự tạo bounding box giả. Nếu cần chuyển đổi hoặc chỉnh sửa annotation, phải ghi lại cách thực hiện và trạng thái kiểm tra.

### 6.2. Chuẩn dữ liệu

- Ảnh: PNG hoặc JPG.
- Annotation: COCO JSON, mở rộng thêm `char_index` và thông tin cần thiết.
- Ground truth toàn chuỗi: trường `captcha_text` trong manifest.
- Nhãn ký tự: dùng một `categories.json` chung cho toàn dự án.
- Bounding box trong annotation gốc: `[x, y, width, height]`, tính theo pixel của ảnh gốc.
- `char_index`: thứ tự ký tự, bắt đầu từ 0.
- Không mặc định bảng ký tự có đúng 62 class; phải xác định vocabulary từ các dataset thực tế và thống nhất chính sách phân biệt chữ hoa/chữ thường.

### 6.3. Chia tập dữ liệu

Tỷ lệ mục tiêu: **80% train / 10% valid / 10% test**.

Việc chia tập phải tránh để ảnh trùng, ảnh gần trùng hoặc các biến thể augmentation từ cùng một mẫu gốc xuất hiện ở nhiều split khác nhau. Cần lưu random seed và danh sách ID của từng split.

Đối với khám phá dữ liệu, nhóm có thể thử embedding và trực quan hóa clustering trên toàn bộ dataset. Tuy nhiên, **benchmark chính thức** phải fit PCA và K-means trên embedding của train; sau đó dùng chính artifacts đã fit để transform và gán cluster cho valid/test. Không dùng test để chọn K hoặc điều chỉnh model.

### 6.4. Cấu trúc dữ liệu đã phân cụm

```text
data/clustering/
├── artifacts/
│   ├── encoder_config.yaml
│   ├── pca.joblib
│   ├── kmeans.joblib
│   ├── cluster_config.yaml
│   └── artifact_metadata.json
├── assignments.csv
├── cluster_summary.csv
├── cluster_00/
│   ├── train/
│   │   ├── images/
│   │   ├── annotations.json
│   │   └── manifest.csv
│   ├── valid/
│   │   ├── images/
│   │   ├── annotations.json
│   │   └── manifest.csv
│   └── test/
│       ├── images/
│       ├── annotations.json
│       └── manifest.csv
├── cluster_01/
│   └── ...
└── ...
```

Số lượng folder cluster được tạo tự động theo K, không hardcode 5 cụm. Các bản ghi trong cluster phải giữ nguyên ID và nhãn từ canonical dataset. Cách lưu ảnh (copy, hardlink hoặc tham chiếu) phải được ghi rõ trong cấu hình và GUIDE.

---

## 7. Quy ước Input/Output giữa các module

| Module | Input | Output bàn giao | Nhóm nhận tiếp |
|---|---|---|---|
| `data/` | Dataset CAPTCHA từ Roboflow Universe | Canonical dataset, COCO annotations, manifest, categories, split 8:1:1 | `clustering_model/`, `traditional_model/` |
| `clustering_model/` | Canonical dataset | Embedding/clustering artifacts, `assignments.csv`, `cluster_summary.csv`, dữ liệu theo `cluster_id` | `clustering_guided_model/` |
| `traditional_model/` | Canonical dataset + schema chung | Checkpoint, config, logs, predictions theo schema chung | `benchmark/` |
| `clustering_guided_model/` | Clustered dataset + encoder/PCA/K-means artifacts + schema chung | Checkpoint backbone/kernel, router, config, predictions theo schema chung | `benchmark/` |
| `common/` | Các yêu cầu schema thống nhất của dự án | Dataset schema, annotation schema, prediction schema, tiện ích chuyển đổi | Tất cả module |
| `benchmark/` | Predictions của hai model + ground truth + thông tin môi trường | Bảng metrics, profiling, biểu đồ và báo cáo so sánh | Nhóm dự án |
| `.github/` | Source code, config, test nhẹ | Kết quả CI/CD và kiểm tra tự động | Toàn bộ repository |

### Quy định bàn giao

Mỗi module phải có:

1. Source code và cấu hình cần thiết.
2. `GUIDE.md` mô tả cách cài đặt/chạy module.
3. Mô tả Input và Output chính xác.
4. Một ví dụ Input/Output nhỏ để module sau kiểm thử.
5. Test kiểm tra định dạng và hợp đồng dữ liệu.

Không tự ý đổi schema, tên cột, quy ước tọa độ hoặc cấu trúc prediction. Mọi thay đổi phải cập nhật `common/` và các GUIDE liên quan.

---

## 8. Định hướng đánh giá và benchmark

Hai phương pháp phải đánh giá trên **cùng các `image_id` của tập test**, cùng ground truth và cùng quy tắc tính metrics.

### Chỉ số Recognition

- Exact Match Accuracy: toàn bộ chuỗi CAPTCHA phải chính xác.
- Character Accuracy: mức chính xác ở cấp ký tự.
- Character Error Rate (CER): tỷ lệ lỗi ký tự.

### Chỉ số Detection

- mAP@50.
- mAP@50:95, nếu phù hợp với kiến trúc và công cụ đánh giá được chọn.

### Chỉ số Performance và Resources

- End-to-end inference time trên mỗi ảnh và throughput.
- Tổng số parameters và số parameters được kích hoạt trong một lần inference.
- Dung lượng checkpoint/model.
- Peak GPU VRAM và peak RAM.
- Tổng thời gian training.

Với Proposed Model, cần báo cáo cả kết quả tổng thể và kết quả theo từng cluster. Thời gian end-to-end phải tính preprocessing, encoder, PCA/K-means routing, model path, postprocessing và ghép chuỗi. Nếu có báo cáo CNN-only latency thì phải tách riêng, không đem so trực tiếp với end-to-end latency của baseline.

---

## 9. Môi trường phát triển và quản lý mã nguồn

- Môi trường thử nghiệm dự kiến: **Kaggle với 2 GPU NVIDIA T4**, tùy khả năng cấp phát thực tế của phiên chạy.
- Quản lý mã nguồn: GitHub.
- Tự động hóa: GitHub Actions cho kiểm tra cấu trúc, cú pháp, schema và unit test nhẹ.
- Cấu hình: dùng YAML trong `configs/`; không hardcode đường dẫn tuyệt đối hoặc thông số máy cá nhân.
- Khi báo cáo thực nghiệm, ghi lại GPU thực tế, số GPU được dùng, VRAM, CPU, RAM, CUDA, phiên bản framework, batch size, precision và input resolution.

Không mặc định một tiến trình có thể sử dụng đồng thời cả hai GPU T4; phải ghi lại cấu hình thiết bị thực tế của từng lần chạy.

---

## 10. Nguyên tắc làm việc chung

1. Đọc README tổng quan và `GUIDE.md` của thư mục mình phụ trách trước khi code.
2. Tuân thủ Input/Output Contract trong `common/` và `data/`.
3. Dùng config YAML; không tự đặt đường dẫn hoặc thông số riêng gây khó tích hợp.
4. Không commit dataset lớn, checkpoint, log hoặc file nhị phân nặng lên Git thông thường.
5. Không commit API key, token, mật khẩu hoặc file `.env` cá nhân.
6. Không thay đổi schema dùng chung nếu chưa thông báo và cập nhật tài liệu liên quan.
7. Không ghi kết quả thực nghiệm giả định thành kết quả thật.
8. Ghi rõ phần nào kế thừa từ paper/repository, phần nào do nhóm triển khai.
9. Mọi báo cáo benchmark phải nêu điều kiện thử nghiệm để bảo đảm so sánh công bằng.

---

## 11. Thứ tự triển khai đề xuất

1. **Chuẩn hóa dữ liệu:** Trần Đức Minh chuẩn hóa một tập dữ liệu mẫu có annotation từng ký tự; thống nhất schema trước khi tải và gộp dữ liệu quy mô lớn.
2. **Encoder và clustering:** Phạm Tuấn Tùng Lâm chạy encoder, embedding, PCA/K-means, đánh giá số cụm và bàn giao artifacts cùng clustered dataset.
3. **Phát triển song song hai model:** Nguyễn Hoàng Minh xây baseline; Vũ Minh Hoàng và Nguyễn Văn Đức xây Proposed Model trên cùng chuẩn dữ liệu.
4. **Tích hợp và kiểm thử:** Nguyễn Hoàng Anh điều phối kiểm tra Input/Output; Nguyễn Quang Vũ Hoàng duy trì CI/CD và kiểm tra tự động.
5. **Benchmark:** Chạy hai phương pháp trên cùng test IDs, tổng hợp Recognition, Performance và Resources.

Nên chạy thử toàn bộ luồng bằng một dataset nhỏ trước. Chỉ mở rộng dữ liệu và training sau khi baseline và proposed đều đọc được dữ liệu theo contract chung và xuất được prediction theo cùng schema.

---

## 12. Bắt đầu từ đâu?

- **Trưởng nhóm:** đọc toàn bộ README, kiểm tra `configs/`, `common/` và `benchmark/`.
- **Trần Đức Minh:** vào `data/GUIDE.md`.
- **Phạm Tuấn Tùng Lâm:** vào `clustering_model/GUIDE.md` và `data/GUIDE.md`.
- **Nguyễn Hoàng Minh:** vào `traditional_model/GUIDE.md`.
- **Vũ Minh Hoàng:** vào `clustering_guided_model/GUIDE.md`, tập trung phần kiến trúc.
- **Nguyễn Văn Đức:** vào `clustering_guided_model/GUIDE.md`, tập trung training/inference.
- **Nguyễn Quang Vũ Hoàng:** vào `.github/GUIDE.md`.

**README này chỉ cung cấp bức tranh tổng thể. Các yêu cầu kỹ thuật, lệnh chạy, cấu trúc file chi tiết và tiêu chí nghiệm thu chính thức nằm trong `GUIDE.md` của từng module.**
