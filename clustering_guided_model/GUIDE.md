# Hướng dẫn thư mục Clustering-Guided Model — để sau Phase 1

## Người phụ trách

- **Theo phân công trước đây, thiết kế:** Vũ Minh Hoàng (2410325).
- **Theo phân công trước đây, training/validation/inference:** Nguyễn Văn Đức (2411150).
- **Điều phối scope:** Nguyễn Hoàng Anh (2410064).

## Mục tiêu và phạm vi

Đây là thư mục model theo kế hoạch cũ, hiện chưa thuộc Phase 1. Mục tiêu hiện hành là chuẩn bị dữ liệu để phân cụm CAPTCHA theo hình thức thị giác tổng thể; không triển khai detection/recognition, OCR, text reconstruction hoặc model denoising.

Phase 2 trước tiên sẽ chốt feature/encoder và clustering method. Chỉ sau khi có cluster assignments được đánh giá theo năm nhóm tiêu chí, nhóm mới quyết định có câu hỏi downstream nào cần model hay không. Không mặc định shared CNN, cluster-specific kernels hoặc một kiến trúc cụ thể.

## Phụ thuộc

- Canonical data handoff theo [data/GUIDE.md](../data/GUIDE.md).
- Feature/clustering protocol theo [clustering_model/GUIDE.md](../clustering_model/GUIDE.md).
- Evaluation framework theo [benchmark/GUIDE.md](../benchmark/GUIDE.md).
- Nếu được mở lại sau này, phải có objective Phase 2 rõ ràng và contract được nhóm phê duyệt.

## Input

Phase 1 không có model input contract. Một nghiên cứu downstream tương lai có thể nhận canonical images hoặc validated cluster assignment; cách dùng phải được xác định sau khi có research question.

`captcha_text`, annotation ký tự và cluster reference labels không được coi tự động là model input. Chúng chỉ có thể được dùng theo protocol riêng đã được duyệt.

## Output

Phase 1 không tạo model checkpoint, prediction, routing output hoặc training metrics từ thư mục này. Cluster assignments, cluster summaries, representative images và cluster-evaluation results thuộc `clustering_model/`/`benchmark/`, không phải model outputs.

## Cấu trúc file

```text
clustering_guided_model/
├── GUIDE.md
├── models/
├── shared_backbone/
├── cluster_kernels/
├── router/
├── training/
├── inference/
├── evaluation/
└── tests/
```

Đây là placeholder structure theo kế hoạch trước đây; không hàm ý các thành phần đã được thiết kế hoặc triển khai.

## Các bước thực hiện

1. Hoàn tất Phase 1 và nghiệm thu canonical data.
2. Hoàn tất Phase 2 clustering methodology, assignments và năm nhóm đánh giá.
3. Xác định một research question downstream cụ thể và giải thích vì sao cần model.
4. Thống nhất input, target/label, metric, split và quan hệ với cluster grouping trước khi chọn kiến trúc.
5. Cập nhật GUIDE/config sau quyết định; chỉ khi đó mới bắt đầu implementation/model testing.

## Cách chạy

Không có model/router/training command nào được xác nhận cho scope mới. Không chạy hoặc mô tả command của kế hoạch cũ như pipeline đang hoạt động.

## Tiêu chí nghiệm thu

- Phase 1/visual clustering có thể hoàn thành mà không phụ thuộc thư mục này.
- Không có kiến trúc hoặc kết quả model được giả định trước khi thống nhất mục tiêu.
- Nếu mở lại ở Phase 2, model đánh giá cùng canonical IDs và không dùng ground-truth text để tạo cluster.
- Model metrics không thay thế năm nhóm tiêu chí đánh giá chất lượng phân cụm.

## Lỗi thường gặp

- Đồng nhất “clustering-guided” với việc bắt buộc phải huấn luyện CNN.
- Tạo một model cho mỗi cluster trước khi có giả thuyết và protocol.
- Dùng recognition accuracy để thay cho semantic consistency/cluster quality.
- Truyền cluster ID giả lập hoặc chưa được kiểm chứng như thể là routing output thật.

## Việc chưa chốt (TODO)

- **Vũ Minh Hoàng + Nguyễn Văn Đức + Nguyễn Hoàng Anh:** xác nhận có downstream model question sau Phase 2 hay không; cần proposal nêu input, target và metric.
- Nếu không có câu hỏi được duyệt, giữ module ở trạng thái placeholder và không thêm model implementation.
