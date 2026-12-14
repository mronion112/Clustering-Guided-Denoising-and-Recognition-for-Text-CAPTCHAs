# Hướng dẫn GitHub workflow và CI/CD

## Người phụ trách

- **Chính:** Nguyễn Quang Vũ Hoàng (2410313) — GitHub workflow, CI/CD và kiểm tra tự động nhẹ.
- Chủ sở hữu này không nhận phát triển model, router, metric hay tích hợp thuật toán.

## Mục tiêu và phạm vi

Tự động kiểm tra cú pháp Python, import nhẹ, contract tests và YAML/JSON config/schema. CI không cần dataset, GPU, model weights, API hoặc secret cho PR thông thường. Không chạy training, profiling hoặc benchmark model.

## Phụ thuộc

- `pyproject.toml` (Python và dependency dev tối thiểu).
- `tests/README.md`, test độc lập tại `tests/` và schema tại `common/schemas/`.
- Workflow khai báo ở `.github/workflows/`.

## Input

- Code/config/schema được commit; test fixtures nhỏ do repo quản lý.

## Output

- Check status/log của GitHub Actions. Không tải hay xuất dataset/checkpoint.

Ví dụ: pull request chỉ thay docs/config vẫn chạy syntax và contract/config checks; output là trạng thái pass/fail cùng log. CI không train hoặc tạo kết quả benchmark.

## Cấu trúc file

```text
.github/
├── GUIDE.md
└── workflows/
    ├── ci.yml       # trigger PR/push, syntax job và gọi reusable tests workflow
    └── tests.yml    # reusable job chạy unit/contract/config tests
```

## Các bước thực hiện

1. Giữ workflow tối thiểu, pin phiên bản action theo convention/review của nhóm trước khi mở rộng.
2. Chạy `compileall` trên source nhẹ; chạy tests không cần data/model/network/GPU.
3. Parse YAML/JSON configs/schema bằng công cụ nhẹ; workflow hiện cài PyYAML và jsonschema từ PyPI.
4. Không thêm formatter/linter đến khi thống nhất tool và documented command. Không thêm secret cho PR thường.
5. Không dùng cache/step tải weights hoặc dataset; không gọi training/GPU benchmark.

## Cách chạy

- Trên GitHub: PR hoặc push lên nhánh chính chạy `ci.yml`, workflow này gọi `tests.yml`.
- Cục bộ: từ repository root chạy `python -m compileall -q common tests clustering_model traditional_model clustering_guided_model benchmark scripts` và `python -m unittest discover -s tests -v` (cài PyYAML theo `pip install -e '.[dev]'` nếu môi trường chưa có).
- Chưa có linter/formatter được bật.

## Tiêu chí nghiệm thu

- CI chạy trên pull request và push; Python syntax/import nhẹ và contract/config checks đều chạy.
- Test không cần dataset, GPU, mạng ngoài việc cài dependency nhẹ trong job hoặc model weights.
- Không có training, GPU benchmark, secret bắt buộc hoặc download dataset/model weights.
- Lỗi test/YAML/JSON trả trạng thái fail rõ; workflow có thể tái chạy.
- Mỗi thay đổi workflow được mô tả và không giao trách nhiệm model cho người phụ trách CI.

## Lỗi thường gặp

- Unit test import model framework hoặc tìm local dataset/weights.
- Workflow tải artifact lớn hay đòi secret cho PR thường.
- Schema/config không được validate trong CI.
- YAML trigger key bị hiểu nhầm bởi parser local; cần nhớ workflow được GitHub Actions diễn giải theo cú pháp riêng.
- Action/tool đổi phiên bản nhưng workflow không review hoặc không pin theo chính sách nhóm.

## Việc chưa chốt (TODO)

- Nguyễn Quang Vũ Hoàng: chính sách pin/upgrade GitHub Actions và cadence; cần thống nhất với nhóm.
- Nguyễn Quang Vũ Hoàng: có bật format/lint không và chọn tool nào; chỉ quyết định kèm command và config được review.
- Nhóm: branch protection/required checks; cần thiết lập tại repository settings, không nằm trong scaffold file.
