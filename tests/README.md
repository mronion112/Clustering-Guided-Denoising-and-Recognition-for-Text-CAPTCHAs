# Kiểm tra nhẹ

Các test ở `tests/` kiểm tra cấu trúc repository, schema/contract, bbox và aspect-ratio/patch-grid geometry thuần Python. Chúng không import PyTorch hoặc chạy encoder, không tải dataset/model weights và không cần GPU/mạng.

## Chạy cục bộ

Từ repository root:

```bash
python -m compileall -q common tests clustering_model traditional_model clustering_guided_model benchmark scripts
python -m unittest discover -s tests -v
```

Test YAML đọc các file `configs/*.yaml`; test JSON Schema kiểm tra schema và ví dụ hợp lệ; NumPy kiểm tra vector hữu hạn/L2 trong report helper. Nếu môi trường chưa có dependency dev nhẹ, cài bằng `python -m pip install -e '.[dev]'`. CI cài NumPy, PyYAML và jsonschema trước khi chạy. Không có format/lint tool nào được bật trong scaffold.

## Phạm vi test

- Các module/thư mục và bảy GUIDE bắt buộc có mặt.
- JSON schema parse được; YAML configs parse thành mapping và không chứa đường dẫn tuyệt đối máy cá nhân.
- Manifest, annotation, prediction validator và COCO/prediction bbox conversion, gồm các trường hợp biên.
- Letterbox geometry và tính tương thích kích thước input với patch size.
- Vision input loader chỉ nhận `image_id,file_name,split`, chuyển pixel sang RGB, từ chối ground-truth columns và đường dẫn thoát canonical root.
- Difference-hash helper xác định hash ổn định để tạo review queue near-duplicate; không tự sửa hoặc gán split.

Khi bổ sung model tests, giữ chúng độc lập với dataset/weights/GPU nếu có thể; integration tests nặng phải nằm ngoài CI PR thông thường.
