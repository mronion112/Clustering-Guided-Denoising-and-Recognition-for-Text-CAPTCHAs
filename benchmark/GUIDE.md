# Hướng dẫn đánh giá phân cụm CAPTCHA theo đặc trưng thị giác

## Người phụ trách

- **Điều phối/chủ sở hữu:** Nguyễn Hoàng Anh (2410064) — protocol, metric definitions và báo cáo.
- **Phối hợp dữ liệu:** Trần Đức Minh (23BI14280) — canonical IDs, split, provenance và tập ảnh review.
- **Phối hợp clustering:** Phạm Tuấn Tùng Lâm (2410566) — feature, clustering runs, assignments và metadata.
- Người đánh giá nhãn thị giác phải độc lập với người tạo feature/cluster khi có thể.

## Mục tiêu và phạm vi

Đánh giá xem các cụm CAPTCHA có tương đồng về hình ảnh, ổn định, diễn giải được và giúp tổ chức dữ liệu tốt hơn hay không. Đây là khung đánh giá cho **Phase 2**; Phase 1 hiện chỉ kiểm tra và chuẩn hóa dữ liệu.

Không đánh giá OCR/character recognition, detection, text accuracy hay denoising. `captcha_text` và annotation nguồn không phải nhãn đánh giá cluster. Nếu cần đánh giá semantic consistency, phải tạo nhãn tham chiếu độc lập về đặc trưng thị giác.

Chưa có metric pipeline hoặc số liệu kết quả được xác nhận. Tài liệu này mô tả protocol cần tuân theo khi Phase 2 bắt đầu.

## Phụ thuộc

- Canonical data và ID/split từ [data/GUIDE.md](../data/GUIDE.md).
- Feature và cluster assignment từ [clustering_model/GUIDE.md](../clustering_model/GUIDE.md).
- Shared data conventions từ [common/GUIDE.md](../common/GUIDE.md).
- Chốt protocol trước khi xem kết quả cuối; không điều chỉnh tiêu chí sau khi biết test score.

## Input

- Một tập ảnh và `image_id` cố định, cùng feature representation, distance metric và cluster assignments.
- Candidate cluster configurations/runs với encoder/preprocessing/algorithm/K/seed/software versions được lưu.
- Nhãn tham chiếu thủ công độc lập trên tập mẫu, nếu tính Purity/NMI/ARI.
- Reviewer instructions và các lần đánh giá độc lập cho interpretability/agreement.
- Raw Dataset và các phân hoạch Random Grouping để so sánh tổ chức dữ liệu.

## Output và báo cáo

- Bảng CSV/JSON cho từng run, metric, split, feature space, K, seed và cỡ mẫu.
- Bảng stability giữa từng cặp run hoặc giữa run với reference partition; chỉ so trên IDs giao nhau và ghi số lượng IDs đó.
- Bảng mô tả cluster, số lượng/tỷ lệ, ảnh đại diện, nhãn thị giác thủ công và ghi chú reviewer.
- Bảng so sánh Raw Dataset, Random Grouping và Clustering trên cùng tập ảnh.
- Báo cáo phương pháp: protocol, lựa chọn mẫu, giới hạn, kết quả âm/dương và kết luận; không chỉ nêu metric cao nhất.

## Năm nhóm tiêu chí

### 1. Chất lượng phân cụm (Cluster Quality)

| Chỉ số | Ý nghĩa | Hướng tốt |
|---|---|---|
| Silhouette Score | Độ gần nhau trong cụm so với khoảng cách tới cụm khác | Càng cao càng tốt |
| Davies–Bouldin Index (DBI) | Mức chồng lấn/độ tương đồng nội cụm so với tách biệt giữa cụm | Càng thấp càng tốt |
| Calinski–Harabasz Index (CHI) | Mức phân tách giữa cụm so với độ phân tán trong cụm | Càng cao càng tốt |

Báo cáo cả ba chỉ số trên cùng feature space/distance và tập đánh giá. Ghi K, sampling strategy, cách xử lý cluster nhỏ/đơn phần tử và split. Không chọn K chỉ theo một chỉ số; các chỉ số hình học tự thân không chứng minh rằng cụm có ý nghĩa thị giác.

### 2. Nhất quán đặc trưng hình ảnh (Semantic Consistency)

Gán nhãn thủ công một tập mẫu theo từng thuộc tính, không gộp thành một nhãn mơ hồ nếu các yếu tố độc lập:

- Mức biến dạng chữ: thấp/trung bình/cao.
- Mức noise nền: thấp/trung bình/cao.
- Khoảng cách/chồng lấn ký tự.
- Kiểu font và cách hiển thị.
- Tương phản, màu sắc và độ phức tạp nền.

Reviewer chỉ xem ảnh và hướng dẫn gán nhãn; không dùng `captcha_text`, cluster ID hoặc feature label để tạo nhãn tham chiếu. Nếu có thể, lấy mẫu ngẫu nhiên/phân tầng trước khi mở cluster results để giảm selection bias.

| Chỉ số | Ý nghĩa |
|---|---|
| Purity | Tỷ lệ mẫu mang nhãn tham chiếu phổ biến nhất trong mỗi cụm; báo cáo cách tổng hợp theo kích thước cụm. |
| NMI | Mức tương đồng chuẩn hóa giữa phân hoạch cluster và nhãn tham chiếu. |
| ARI | Mức tương đồng giữa hai cách phân nhóm sau khi hiệu chỉnh theo đồng thuận ngẫu nhiên. |

Các chỉ số này chỉ có ý nghĩa khi nhãn tham chiếu độc lập và mapping mẫu được giữ bằng `image_id`. Có thể báo cáo theo từng thuộc tính thị giác, không chỉ một điểm tổng hợp.

### 3. Độ ổn định (Clustering Stability)

- Chạy với nhiều random seed trong khi giữ nguyên dữ liệu và pipeline còn lại.
- Thử các subsample/bootstrap có tỷ lệ được ghi rõ.
- So sánh cluster assignments giữa các lần bằng ARI hoặc NMI trên IDs xuất hiện trong cả hai lần.
- Báo cáo số lần chạy, tỷ lệ lấy mẫu, mức phân tán metric và cluster có thành viên bất ổn.

Stability đo độ nhạy với điều kiện chạy; kết quả ổn định không tự chứng minh cụm có ý nghĩa thị giác.

### 4. Khả năng diễn giải cụm (Cluster Interpretability)

Với mỗi cụm, cung cấp ảnh đại diện theo quy tắc đã định trước (ví dụ random samples và medoid/điểm gần tâm nếu method hỗ trợ). Reviewer mô tả đặc trưng quan sát được như biến dạng, noise, font, màu và bố cục. Ghi cả cụm khó diễn giải hoặc có nhiều kiểu CAPTCHA pha trộn.

Review nên độc lập với người chọn feature/K. Nếu có hai reviewer, báo cáo Cohen’s Kappa cùng quy tắc mã hóa và xử lý bất đồng. Không chọn ảnh minh họa chỉ vì chúng làm kết quả trông tốt.

### 5. Hiệu quả tổ chức dữ liệu (Data Organization)

So sánh ba cách tổ chức trên cùng `image_id` set:

| Phương pháp | Cách tổ chức |
|---|---|
| Raw Dataset | Toàn bộ ảnh ở một tập, không phân nhóm |
| Random Grouping | Chia ngẫu nhiên thành nhóm; giữ số nhóm và quy mô nhóm tương đương với clustering |
| Clustering | Gán nhóm bằng feature thị giác và thuật toán đã chọn |

Đánh giá độ đồng nhất đặc trưng trong nhóm, khác biệt giữa nhóm, khả năng mô tả nhóm và độ ổn định khi thay đổi mẫu/run. Raw Dataset không có phân hoạch nhiều nhóm nên báo cáo như trạng thái không phân nhóm; không gán cho nó metric cluster giả. Random Grouping là baseline bắt buộc để tách lợi ích của clustering khỏi lợi ích đơn thuần của việc chia tập thành nhiều nhóm.

## Quy tắc protocol và chống rò rỉ

1. Khóa danh sách `image_id`, split và chính sách duplicate trước khi chạy; không bỏ mẫu im lặng.
2. Giữ nguyên cùng tập ảnh cho Raw/Random/Clustering. Lưu seed riêng cho clustering và random baseline.
3. Không đưa nội dung text, source filename chứa đáp án hoặc nhãn reference vào feature construction hay clustering.
4. Fit preprocessing/feature transform/clustering theo protocol train-only cho đánh giá chính thức; valid dùng để xem xét lựa chọn, test dùng cho báo cáo cuối. Exploratory runs phải được đánh dấu riêng.
5. Nếu tính supervised reference metrics, tạo/khóa nhãn tham chiếu độc lập trước khi phân tích kết quả cluster.
6. Ghi feature space, distance, metric implementation, sample size, K, seed, split, phiên bản phần mềm và hardware thực tế.
7. Báo cáo đầy đủ metric và cluster sizes; nêu giới hạn, không tuyên bố phương pháp tốt chỉ từ một score.

## Cấu trúc file dự kiến

```text
benchmark/
├── GUIDE.md
├── evaluation/       # protocol/report assembly
├── metrics/          # cluster quality, reference, stability metrics
├── profiling/        # resource capture nếu cần ở Phase 2
├── visualization/    # PCA/cluster views và representative samples
└── results/          # bảng và report; không commit artifact/dataset lớn
```

## Các bước thực hiện

1. Xác nhận canonical IDs, split và feature/cluster run metadata.
2. Khóa metric definitions, sample protocol, candidate K và Raw/Random/Clustering setup.
3. Tính Silhouette, DBI, CHI; kiểm tra cluster counts và trường hợp metric không xác định.
4. Thu nhãn thị giác tham chiếu độc lập và tính Purity/NMI/ARI theo thuộc tính.
5. Lặp lại runs theo seeds/subsamples và tính ARI/NMI trên IDs chung.
6. Chọn ảnh đại diện theo quy tắc định trước; review mô tả cụm và agreement.
7. So sánh ba phương pháp tổ chức với cùng ảnh và quy mô nhóm tương đương.
8. Xuất raw tables, plots, config và report; kiểm tra không dùng test để chọn cấu hình.

## Cách chạy

Chưa có benchmark runner hoặc metric implementation cho protocol mới. Không có command hay kết quả nào được khẳng định chạy được. Khi implementation được yêu cầu ở Phase 2, thêm lệnh thực tế, dependencies và ví dụ output tại đây.

## Tiêu chí nghiệm thu

- Có kết quả/ghi chú cho đủ năm nhóm tiêu chí, kể cả khi một metric chưa tính được.
- Cluster quality có cả Silhouette, DBI và CHI, cùng feature/distance/K/sample details.
- Purity/NMI/ARI dùng reference labels độc lập; stability dùng nhiều seed và subsample/bootstrap.
- Interpretability có ảnh đại diện và mô tả; có Cohen’s Kappa khi hai reviewer cùng gán nhãn.
- Raw Dataset, Random Grouping và Clustering dùng cùng ảnh; random baseline có seed và quy mô nhóm tương đương.
- Test không bị dùng để chọn K/feature; không có metric hoặc kết quả giả định.
- Artifact/report có IDs, configs và versions đủ để tái lập.

## Lỗi thường gặp

- Dùng `captcha_text` làm semantic reference hoặc làm feature.
- Chỉ báo một metric/K, bỏ qua cluster sizes hoặc metric không xác định.
- Tính ARI/NMI giữa runs có ID sets khác nhau mà không lấy phần giao.
- Chọn reference images sau khi đã thấy clusters rồi chỉ giữ ví dụ thuận lợi.
- Random grouping có K/quy mô nhóm khác quá nhiều nên so sánh không công bằng.
- Diễn giải stability cao thành bằng chứng duy nhất cho semantic quality.

## Việc chưa chốt (TODO)

- **Nguyễn Hoàng Anh + Phạm Tuấn Tùng Lâm:** chốt feature space, distance, candidate K và train/valid/test protocol sau Phase 1.
- **Trần Đức Minh + nhóm reviewer:** taxonomy nhãn, hướng dẫn, sampling và cách giải quyết bất đồng; cần pilot annotation độc lập.
- **Nguyễn Hoàng Anh:** cách tổng hợp Purity theo cụm/thuộc tính và ngưỡng diễn giải; cần chốt trước khi xem kết quả cuối.
- **Phạm Tuấn Tùng Lâm:** số lượng seed/subsample và cách tạo random grouping tương đương; cần ghi protocol tái lập.
- **Nhóm:** chọn quy tắc lấy representative images và reviewer count; cần thống nhất trước report.
