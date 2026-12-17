# Phạm vi test hiện tại

Chạy từ repository root:

```bash
python -m unittest discover -s tests -v
```

Test không cần ảnh dataset, GPU hoặc model weights. Hiện có các kiểm tra cho:

- Cấu trúc repository, GUIDE, JSON schema và YAML config.
- Manifest/annotation/prediction contract, ground-truth parity và bbox conversion.
- Vision input helper: chỉ nhận `image_id,file_name,split`, đọc pixel RGB và từ chối ground-truth columns hoặc path thoát canonical root.
- Hàm 256-bit dHash dùng tạo review queue; không tự loại ảnh hoặc đổi split.

Các test helper không chạy end-to-end trên raw exports và không tự xác nhận toàn bộ nội dung `data/canonical/`. Dataset hiện được kiểm tra bằng các audit artifacts sinh trong workspace; các artifacts đó không được commit theo chính sách internal-only.

## Chưa được tự động kiểm tra

- Chạy lại toàn bộ intake pipeline trên fixture nhỏ để kiểm tra registry, source metadata, ảnh lỗi, checksum và lý do loại.
- Kiểm tra canonical path coverage, duplicate/variant grouping, leakage giữa split và fidelity của annotation.
- Regression check cho metadata manifest Phase 1 và ghi nhận các phép preprocessing từ nguồn.
- Các metric, stability, visual-label review và Raw/Random/Clustering comparison thuộc Phase 2.
