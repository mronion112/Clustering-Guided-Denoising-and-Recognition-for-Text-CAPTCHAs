# Kiểm tra scaffold hiện có

Test trong `tests/` hiện kiểm tra cấu trúc repository, JSON/YAML và một số contract cũ về manifest, annotation COCO, prediction và bbox. Chúng không audit ảnh, kiểm tra license, phát hiện duplicate, tạo canonical dataset hay đánh giá clustering.

Các contract annotation/prediction trong test thuộc kế hoạch nhận diện cũ. Việc test đó pass **không** chứng minh dữ liệu đã đạt tiêu chí Phase 1 cho Text CAPTCHA Visual Pattern Clustering.

## Chạy cục bộ

Từ repository root:

```bash
python -m compileall -q common tests clustering_model traditional_model clustering_guided_model benchmark scripts
python -m unittest discover -s tests -v
```

Một số test có thể cần dependency dev nhẹ được ghi trong `pyproject.toml`. Không cần dataset CAPTCHA, GPU hoặc model weights cho test scaffold hiện tại. Không có test chạy preprocessing/clustering model.

## Phạm vi đang được kiểm tra

- Cấu trúc thư mục và sự tồn tại của các GUIDE.
- JSON Schema cũ parse/validate được và YAML config parse được.
- Manifest/annotation/prediction validators, prediction coverage và ground-truth parity theo contract hiện tại.
- COCO/prediction bbox conversion và một số trường hợp biên.

## Khoảng trống so với Phase 1

Khi data preparation implementation được yêu cầu, cần bổ sung kiểm tra cho registry/provenance, unreadable/corrupt images, hash và duplicate handling, canonical path coverage, split leakage theo duplicate group, và mọi image transformations được ghi nhận. Đây là kế hoạch cần triển khai sau; chưa có test nào trong các mục này hiện chạy.

Cluster metrics, independent visual labels, stability, interpretability và Raw/Random/Clustering comparison thuộc Phase 2; không chạy chúng trong CI scaffold thông thường.
