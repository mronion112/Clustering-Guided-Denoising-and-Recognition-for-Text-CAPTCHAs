# Hướng dẫn GitHub workflow và CI/CD

## Người phụ trách

- **Chính:** Nguyễn Quang Vũ Hoàng (2410313) — GitHub workflow, CI/CD và kiểm tra tự động nhẹ.
- Vai trò này không bao gồm phát triển model, preprocessing pipeline hoặc clustering metrics.

## Mục tiêu và phạm vi

CI kiểm tra scaffold và các contract hiện có mà không cần dataset CAPTCHA, GPU hoặc model weights. Workflow hiện chưa nghiệm thu data preprocessing Phase 1 và không chạy metric clustering Phase 2.

Một số test/schema hiện có thuộc phạm vi nhận diện cũ (COCO character annotation, bbox, prediction text). Chúng được giữ nguyên trong source; cần đọc [tests/README.md](../tests/README.md) để phân biệt test cũ với tiêu chí dự án hiện tại.

## Phụ thuộc

- Workflow tại `.github/workflows/`.
- `pyproject.toml` và dependency dev nhẹ.
- Các test hiện có trong `tests/`.
- Các GUIDE và schema được commit.

## Input

- Source code, config, schemas và test fixtures nhỏ trong repository.
- Không sử dụng raw/canonical dataset, encoder, API key, GPU hoặc secret cho pull request thông thường.

## Output

- Trạng thái pass/fail cùng log GitHub Actions.
- Không tạo embedding, cluster assignment, model checkpoint, data quality report hoặc benchmark result.

## Cấu trúc file

```text
.github/
├── GUIDE.md
└── workflows/
    ├── ci.yml
    └── tests.yml
```

## Các bước thực hiện

1. Duy trì các workflow nhẹ cho push/pull request.
2. Chạy syntax và contract tests không cần data/model/GPU.
3. Parse JSON/YAML hiện có; không coi đó là kiểm chứng chất lượng canonical images.
4. Không thêm bước tải dataset/weights, train model, chạy clustering hoặc benchmark GPU vào CI thông thường.
5. Khi Phase 1 có data-preparation code, chỉ thêm unit tests nhỏ với fixtures giả lập/nhỏ, không tải data nguồn trong CI.

## Cách chạy

- GitHub Actions chạy theo trigger trong `.github/workflows/ci.yml` và `.github/workflows/tests.yml`.
- Lệnh kiểm tra cục bộ hiện có được mô tả trong [tests/README.md](../tests/README.md).
- Chưa có CI job kiểm tra image quality hoặc chạy preprocessing thật.

## Tiêu chí nghiệm thu

- CI không cần dataset, GPU, model weights hoặc secret.
- Lỗi syntax/schema/test trả trạng thái fail rõ.
- Không chạy training, image clustering, profiling hay benchmark nặng trong PR workflow.
- Test cũ được nhận diện đúng là contract cũ; không tuyên bố đã kiểm tra Phase 1 data handoff.

## Lỗi thường gặp

- Thêm CI step tải ảnh/weights hoặc cần token riêng cho PR thường.
- Import model framework trong test scaffold nhẹ.
- Báo CI pass là bằng chứng data đã audit hoặc clustering đạt chất lượng.
- Thêm formatter/linter mà chưa thống nhất tool và documented command.

## Việc chưa chốt (TODO)

- **Nguyễn Quang Vũ Hoàng:** chính sách pin/upgrade GitHub Actions; cần thống nhất với nhóm.
- **Nguyễn Quang Vũ Hoàng:** có bật format/lint không; cần chọn tool và command trước khi cấu hình.
- **Nhóm:** branch protection/required checks; thiết lập trong repository settings.
- **Nguyễn Hoàng Anh + data owner:** xác định những unit checks nào cần có cho Phase 1 sau khi preprocessing contract được chốt.
