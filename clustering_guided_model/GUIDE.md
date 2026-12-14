# Hướng dẫn Clustering-Guided Model (Proposed)

## Người phụ trách

- **Thiết kế kiến trúc:** Vũ Minh Hoàng (2410325) — shared backbone, layer áp dụng kernel theo cluster, forward/gating và mô tả tham số.
- **Training, validation, inference, evaluation:** Nguyễn Văn Đức (2411150) — triển khai theo kiến trúc đã được thống nhất.
- **Điều phối contract/integration:** Nguyễn Hoàng Anh (2410064).

Hai người có phần việc khác nhau trong cùng module: Nguyễn Văn Đức không tự thay thiết kế kernel chưa được bàn giao; Vũ Minh Hoàng không sở hữu workflow GitHub/CI.

## Mục tiêu và phạm vi

Nghiên cứu một CNN backbone dùng chung với convolution kernels/nhánh convolution chuyên biệt theo cluster tại các layer được nhóm chọn. Detection/recognition head dùng chung, trừ khi thay đổi có lý do và được trưởng nhóm phê duyệt. Đây **không** phải một CNN độc lập cho từng cluster. Cơ chế kiến trúc và training chưa được chốt; GUIDE này ghi rõ các quyết định cần bàn giao, không giả định implementation.

Module không sở hữu encoder/PCA/K-means fitting (thuộc `clustering_model/`) và không tự gán cluster từ caller. Inference phải gọi router từ ảnh mới.

## Phụ thuộc

- Cluster assignments từ `data/clustering/`, được sinh từ canonical dataset.
- Encoder preprocessing và PCA/K-means artifacts/version từ `clustering_model/`; config `configs/encoder.yaml`, `configs/clustering.yaml`, `configs/proposed.yaml`.
- Schema, image preprocessing và prediction utilities tại [common/GUIDE.md](../common/GUIDE.md).
- Benchmark/test IDs và môi trường so sánh tại [benchmark/GUIDE.md](../benchmark/GUIDE.md).

## Input

- Canonical train/valid/test và cluster assignment/artifact tương ứng; IDs, categories, annotations phải giữ nguyên.
- Kiến trúc kernel được Vũ Minh Hoàng bàn giao: layer, tensor shapes, routing/gating, forward và gradient/update rule.
- Config YAML cùng phiên bản artifacts; không dùng test để fit router hoặc chọn K.

## Output và contract

- Checkpoint backbone dùng chung; checkpoint/weights kernel theo cluster; head dùng chung (nếu không có phê duyệt khác).
- Tham chiếu artifact/version/hash của encoder/PCA/K-means; tránh copy artifacts mơ hồ sang nhiều nơi.
- Config hiệu lực, logs, train/valid metrics, prediction theo [prediction schema chung](../common/schemas/prediction.schema.json), resource profile.
- Proposed prediction ghi `cluster_id`, do router tự dự đoán. Caller truyền ảnh, không truyền cluster ID.
- Kết quả cần có tổng thể và theo cluster; test IDs và ground truth giống baseline.

## Cấu trúc file dự kiến

```text
clustering_guided_model/
├── GUIDE.md
├── models/            # kiến trúc/entrypoint model; thiết kế do Vũ Minh Hoàng bàn giao
├── shared_backbone/   # phần dùng chung
├── cluster_kernels/   # kernel/nhánh theo cluster
├── router/            # inference gọi encoder → PCA → K-means
├── training/          # pipeline do Nguyễn Văn Đức
├── inference/         # inference end-to-end do Nguyễn Văn Đức
├── evaluation/        # validation/per-cluster evaluation
└── tests/             # contract và test không cần weights/dataset khi có thể
```

## Luồng inference bắt buộc

```text
ảnh mới
  → preprocessing giữ aspect ratio
  → Vision Encoder
  → PCA.transform đã fit
  → KMeans.predict đã fit
  → chọn kernel/nhánh ứng với cluster
  → shared CNN backbone + shared detection/recognition head
  → box postprocess về ảnh gốc
  → sắp thứ tự ký tự và ghép text
  → prediction schema chung
```

Tất cả bước encoder/routing thuộc end-to-end inference latency. Nếu router/artifact thiếu hoặc không khớp version, inference phải báo lỗi rõ ràng; không fallback âm thầm sang cluster do caller nhập.

Ví dụ I/O chỉ minh họa contract: caller gửi một ảnh có `image_id`; router tự suy ra một `cluster_id`, model trả record có ID đó, `detections` và `recognized_text` theo `common/schemas/prediction.schema.json`. Caller không gửi cluster ID. Không có score hoặc kết quả model thật trong ví dụ này.

## Thiết kế kernel và training cần được quyết định trước implementation

Vũ Minh Hoàng cần viết/bàn giao tối thiểu các mục sau (có thể là decision note trong `models/`):

1. Layer nào dùng kernel chuyên biệt; tensor input/output, stride/padding và shape phải tương thích giữa nhánh.
2. Cách chọn nhánh: hard routing theo K-means ID hay cơ chế khác được nhóm duyệt; xác định xử lý cluster vắng mặt.
3. Forward cho một ảnh/batch có nhiều cluster: group theo route, thực hiện nhánh phù hợp, khôi phục thứ tự batch.
4. Tham số nào shared, tham số nào per-cluster; tổng và số tham số được kích hoạt trong một inference.
5. Gradient/update: mẫu của cluster nào cập nhật kernel nào; shared backbone nhận gradient từ những mẫu nào; xử lý batch có nhiều cluster, kernel không được kích hoạt, optimizer state và distributed training.
6. Head vẫn shared mặc định. Nếu đề xuất head riêng, ghi giả thuyết/lý do và xin trưởng nhóm phê duyệt trước khi thay contract.

Không tự chọn hard/soft routing, expert mixture, gradient masking, weight initialization hay train schedule khi chưa có decision note. Các nội dung này hiện là TODO, không phải implementation đã có.

## Các bước thực hiện

1. Vũ Minh Hoàng chốt architecture note, layer/kernel contract, forward/gradient rules và cách đo tham số.
2. Nguyễn Hoàng Anh xác nhận thay đổi nào chạm schema, benchmark hay phạm vi head.
3. Nguyễn Văn Đức kiểm tra clustered data và router artifact/version khớp split/config.
4. Implement model theo decision note; kiểm tra shape, routing theo batch nhiều cluster và shared/cluster parameter grouping bằng unit tests nhỏ.
5. Train chỉ trên train, chọn checkpoint bằng valid; log cluster distribution, loss/metrics và resource của run.
6. Inference end-to-end không nhận cluster ID; dùng helper bbox/prediction chung và lưu mọi ID được đánh giá.
7. Chạy kiểm tra cùng test IDs/ground truth trước benchmark; thống kê tổng thể và mỗi cluster.

## Cách chạy

Model, router và training entrypoints chưa được triển khai; không có lệnh train/inference nào đang chạy được. Khi implementation có, ghi chính xác CLI/API và config trong đây. Contract test nhẹ hiện chạy bằng `python -m unittest discover -s tests -v`; không yêu cầu weights, dataset, GPU hay mạng.

## Tiêu chí nghiệm thu

- Đúng một backbone dùng chung; cluster-specific kernels chỉ nằm ở layer đã bàn giao.
- Decision note giải thích kernel selection, forward, gradients/updates và shared/per-cluster parameters.
- Head dùng chung hoặc có phê duyệt rõ cho thay đổi.
- Router tự chạy Encoder → PCA → K-means trong inference và ghi cluster dự đoán.
- Cluster directories không dẫn tới việc train nhiều CNN độc lập.
- Prediction schema, test IDs, box convention và preprocessing khớp baseline/common.
- End-to-end timing bao gồm preprocessing và routing; results có breakdown tổng thể/per-cluster.

## Lỗi thường gặp

- Train model riêng theo từng folder cluster.
- `cluster_id` bắt buộc do caller cung cấp hoặc router dùng artifact khác version lúc train.
- Không xác định gradient/update cho kernel không được route hoặc batch nhiều cluster.
- Tự đổi detection/recognition head, bbox schema hay preprocessing convention.
- Đo CNN-only latency rồi báo như end-to-end.

## Việc chưa chốt (TODO)

- **Vũ Minh Hoàng:** kiến trúc shared backbone, layer kernel, routing/forward, gradient/update, initialization và parameter accounting; cần architecture note, shape tests và thí nghiệm kiểm chứng.
- **Nguyễn Văn Đức:** training recipe, optimizer/loss, batch/precision, checkpointing, validation và router integration; chờ architecture note và dữ liệu đủ chuẩn.
- **Nguyễn Hoàng Anh:** quyết định nếu đề xuất thay shared detection/recognition head hoặc thay common contract; cần lý do và phê duyệt.
- **Phạm Tuấn Tùng Lâm:** encoder/PCA/K-means artifact version và router API; cần artifact đã fit trên train.
- **Nhóm data:** vocabulary, multi-line CAPTCHA policy và split/grouping.
