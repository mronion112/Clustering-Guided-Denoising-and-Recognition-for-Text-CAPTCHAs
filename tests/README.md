# Kiểm tra nhẹ

Các test ở `tests/` chỉ kiểm tra cấu trúc repository, schema/contract và tiện ích bbox thuần Python. Chúng không tải dataset/model weights, không cần GPU, mạng hoặc framework ML.

## Chạy cục bộ

Từ repository root:

```bash
python -m compileall -q common tests clustering_model traditional_model clustering_guided_model benchmark scripts
python -m unittest discover -s tests -v
```

Test YAML đọc các file `configs/*.yaml`; test JSON Schema kiểm tra schema và ví dụ hợp lệ. Nếu môi trường chưa có dependency dev nhẹ, cài bằng `python -m pip install -e '.[dev]'`. CI cài PyYAML và jsonschema trước khi chạy. Không có format/lint tool nào được bật trong scaffold.

## Phạm vi test

- Các module/thư mục và bảy GUIDE bắt buộc có mặt.
- JSON schema parse được; YAML configs parse thành mapping và không chứa đường dẫn tuyệt đối máy cá nhân.
- Manifest, annotation, prediction validator và COCO/prediction bbox conversion, gồm các trường hợp biên.

Khi bổ sung model tests, giữ chúng độc lập với dataset/weights/GPU nếu có thể; integration tests nặng phải nằm ngoài CI PR thông thường.
