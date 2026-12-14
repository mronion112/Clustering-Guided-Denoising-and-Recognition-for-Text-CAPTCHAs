# Hướng dẫn module common và hợp đồng dùng chung

## Người phụ trách

- **Điều phối/chủ sở hữu contract:** Nguyễn Hoàng Anh (2410064).
- Tất cả module dùng `common/` phải đề xuất thay đổi qua chủ sở hữu này; cập nhật schema một lần tại đây rồi sửa các GUIDE/config bị ảnh hưởng.

## Mục tiêu và phạm vi

`common/` là nguồn chuẩn duy nhất cho manifest, vocabulary/category IDs, annotation mở rộng COCO, split, prediction, quy ước bbox và kiểm tra test IDs/ground truth. Module chỉ chứa contract và tiện ích nhẹ không phụ thuộc ML framework. Không đặt định nghĩa schema bản sao trong model hoặc benchmark.

## Phụ thuộc

- README và quyết định thống nhất của nhóm.
- `data/` tạo records tuân thủ contract; clustering/baseline/Proposed import validation/bbox helpers; benchmark xác minh cùng IDs và ground truth.
- Python standard library cho validators; JSON Schema Draft 2020-12 cho tài liệu schema. Không cần model weights/GPU.

## Input

- Manifest CSV row, categories JSON, COCO JSON mở rộng.
- Model prediction record theo cùng `image_id` ổn định và schema JSON.
- Bbox COCO `[x,y,width,height]` hoặc prediction `[x_min,y_min,x_max,y_max]`, tính trên ảnh gốc.

## Output và hợp đồng

### Manifest

Các cột bắt buộc: `image_id` (khóa ổn định dạng chuỗi), `file_name` (đường dẫn tương đối), `captcha_text`, `split` (`train|valid|test`), `source_dataset`, `source_sample_id`, `cluster_id` (rỗng trước clustering; sau đó ID không âm). `image_id` không được tái sử dụng cho ảnh khác.

### Annotation

- `images[].id`: ID số nguyên theo COCO; `images[].image_id`: phần mở rộng chuỗi giữ khóa manifest; thêm `file_name`, `width`, `height`.
- `annotations[]`: `id`, `image_id` (tham chiếu `images[].id`), `category_id`, `bbox` theo COCO, `area`, `iscrowd: 0`, `char_index` bắt đầu từ 0.
- `categories[]`: mapping ID số nguyên ổn định ↔ tên ký tự; mapping duy nhất cho mọi nguồn/split.
- Box đo bằng pixel trên ảnh gốc, x/y không âm, width/height dương và box nằm trong ảnh.

### Prediction

Ví dụ minh họa schema, không phải output đo được:

```json
{
  "image_id": "sample_000001",
  "cluster_id": null,
  "recognized_text": "aB72x",
  "detections": [
    {"bbox_xyxy": [10, 15, 30, 55], "character": "a", "category_id": 1,
     "confidence": 0.98, "char_index": 0}
  ],
  "inference_time_ms": null
}
```

- `image_id` trùng khóa manifest. Baseline dùng `cluster_id: null`; Proposed điền ID K-means do router dự đoán.
- `bbox_xyxy` là `[x_min,y_min,x_max,y_max]` trong ảnh gốc. Conversion duy nhất: `common.prediction.bbox`.
- `detections` sắp theo `char_index` liên tiếp từ 0; `recognized_text` là phép nối `character` theo thứ tự đó. Mỗi character hiện được biểu diễn bằng một Unicode code point; vocabulary thực tế vẫn cần xác nhận.
- `confidence` là số hữu hạn trong [0,1]. `inference_time_ms` là số không âm hoặc null khi chưa đo.
- Detection rỗng được biểu diễn `detections: []`, `recognized_text: ""`. Quy tắc unknown character, duplicate/overlapping boxes, confidence threshold/NMS phải được chốt trước triển khai model.
- CAPTCHA nhiều dòng chưa có thứ tự hình học được chốt; không tự áp dụng quy tắc đọc dòng.

Schema machine-readable ở `common/schemas/manifest.schema.json`, `annotation.schema.json`, `categories.schema.json`, `prediction.schema.json`. Hàm validators Python ở `common/data/validation.py`; bbox conversion ở `common/prediction/bbox.py`.

Ví dụ contract test: manifest record với `image_id="sample_000001"` phải còn đúng ID trong prediction; COCO `[10,15,20,40]` đổi thành prediction `[10,15,30,55]`. Đây chỉ là conversion minh họa, không phải bbox đã đo trên dữ liệu dự án.

## Cấu trúc file

```text
common/
├── GUIDE.md
├── schemas/
├── data/validation.py
├── prediction/bbox.py
└── utils/              # chỉ tiện ích nhỏ thực sự dùng chung
```

`common/` không kéo theo PyTorch, OpenCV, scikit-learn hoặc model package. Thay đổi schema là thay đổi contract liên module.

## Các bước thực hiện

1. Viết/update JSON Schema và mô tả tiếng Việt trong GUIDE này.
2. Cập nhật validators/helper thuần Python để cùng các invariant được áp dụng lúc runtime.
3. Thêm unit test cho trường hợp hợp lệ, biên, ID/reference, bbox conversion và lỗi rõ ràng.
4. Cập nhật config/model/data/benchmark GUIDE liên quan; kiểm tra tương thích hai prediction producer.
5. Chạy `python -m unittest discover -s tests -v`; không cần dữ liệu thật.

## Cách chạy

Import nhẹ: `from common.data.validation import validate_manifest_record, validate_annotation_document, validate_prediction_record, validate_prediction_coverage, validate_ground_truth_parity` và `from common.prediction.bbox import coco_xywh_to_xyxy, xyxy_to_coco_xywh`. Hàm validation trả về khi hợp lệ, ném `ValueError` kèm đường dẫn/ID khi không hợp lệ. Từ repository root chạy `python -m unittest discover -s tests -v`.

## Tiêu chí nghiệm thu

- Mỗi contract được định nghĩa một lần trong `common/schemas/` và được module khác tham chiếu.
- JSON schema hợp lệ, có ví dụ/field requirement rõ ràng và nhất quán với Python validators.
- Manifest, annotation, prediction validators phát hiện missing fields, type/ID/reference lỗi, box sai biên và chuỗi không khớp detections.
- Bbox conversion duy nhất, có kiểm thử zero/negative/non-finite/degenerate inputs.
- Baseline/Proposed xuất cùng schema và benchmark so được theo image ID.

## Lỗi thường gặp

- COCO `[x,y,w,h]` bị dùng như `xyxy`, hoặc boxes vẫn ở tọa độ ảnh resize.
- `image_id` manifest khác giữa prediction và ground truth, hoặc annotation numeric IDs không tham chiếu được image.
- Category IDs bị tạo lại theo từng cluster/dataset.
- `recognized_text` không nối từ detections đã sắp, hoặc các module tự xử lý box/ordering khác nhau.
- Schema JSON cập nhật nhưng runtime validator hoặc GUIDE khác chưa cập nhật.

## Việc chưa chốt (TODO)

- Nguyễn Hoàng Anh + Trần Đức Minh: case policy, vocabulary và ký tự Unicode nhiều code point; cần kiểm kê nhãn nguồn.
- Nguyễn Hoàng Anh + hai model owners: unknown/invalid character, duplicate boxes, confidence threshold/NMS và detection-text mismatch policy; cần decision note và test cases.
- Nguyễn Hoàng Anh + Trần Đức Minh: quy tắc ký tự theo hàng/cột khi gặp CAPTCHA nhiều dòng; cần tập mẫu cùng ground truth đã duyệt.
- Model owners: image preprocessing conventions cuối cùng; cần thí nghiệm tương đương trên canonical data.
