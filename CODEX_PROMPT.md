# Hướng dẫn làm việc với repository

Tài liệu này giữ các ranh giới dự án cho những lần làm việc sau. README là phần tổng quan; yêu cầu chi tiết và hợp đồng dữ liệu nằm trong `GUIDE.md` của từng module.

## Phạm vi hiện tại

- Dự án nhận diện CAPTCHA theo ký tự: detection bounding box, phân loại ký tự, ghép thành chuỗi và hỗ trợ hiển thị confidence.
- So sánh Traditional / All-for-One CNN với Proposed / Clustering-Guided dùng một shared backbone và kernel chuyên biệt theo cluster ở một số layer.
- Proposed tự định tuyến ảnh bằng Vision Encoder → PCA transform → K-means predict khi inference. Caller không truyền `cluster_id`.
- Encoder chỉ tạo embedding cho clustering, không nhận diện ký tự. Dùng DINOv2 ViT-S/14 official pretrained, frozen; input RGB 448×224 giữ aspect ratio và center-pad. Trích CLS/mean-patch (384D) và combined (768D), L2 normalize.
- Denoising độc lập chưa nằm trong phạm vi. Không thêm module hay báo cáo kết quả denoising nếu chưa có phê duyệt và hợp đồng/metrics riêng.

## Quy tắc thay đổi

1. Đọc README, GUIDE liên quan, trạng thái Git và file đích trước khi sửa. Giữ nguyên dữ liệu, source và thay đổi có sẵn.
2. Đặt các hợp đồng dùng chung một lần trong `common/`; model, clustering và benchmark phải tham chiếu thay vì tự định nghĩa biến thể.
3. Dùng YAML với đường dẫn tương đối. Đánh dấu quyết định chưa chốt bằng TODO, người chịu trách nhiệm và bằng chứng cần có.
4. Không tự tạo số liệu, kết quả, cấu hình cuối cùng, kiến trúc model hoặc số cluster. Không hardcode K=5.
5. Benchmark chính thức fit PCA và K-means trên embedding train; valid/test chỉ được transform và gán cluster bằng artifacts đã fit. Baseline và Proposed dùng cùng test `image_id`, ground truth và prediction schema.
6. Không tải dataset/model weights, huấn luyện, chạy benchmark GPU hoặc gọi API tính phí trong CI/scaffold checks. Encoder runtime chỉ chạy trong môi trường Kaggle đã có canonical data và CUDA phù hợp.
7. Không commit dataset lớn, checkpoint, logs, credentials hoặc `.env`. CI không tải dữ liệu/weights và không cần secret cho PR thông thường.
8. Không triển khai model giả để lấp cấu trúc thư mục. Lệnh chưa có implementation phải được ghi rõ là dự kiến, không chạy được.

## Chủ sở hữu

- Nguyễn Hoàng Anh (2410064): kiến trúc tổng thể, configs, common, benchmark và điều phối tích hợp.
- Vũ Minh Hoàng (2410325): thiết kế shared backbone và cluster-specific kernels trong Proposed.
- Nguyễn Quang Vũ Hoàng (2410313): GitHub workflow, CI/CD và kiểm tra tự động; không nhận việc model.
- Nguyễn Văn Đức (2411150): training, validation, inference, evaluation và test của Proposed theo thiết kế đã thống nhất.
- Nguyễn Hoàng Minh (2410601): Traditional / All-for-One baseline.
- Trần Đức Minh (23BI14280): dữ liệu nguồn, kiểm tra annotation và canonical dataset.
- Phạm Tuấn Tùng Lâm (2410566): Vision Encoder, embedding, PCA/K-means, chọn K và clustered dataset; phối hợp với phụ trách data.

## Trước khi kết luận một thay đổi

- Nêu file đã đổi và lý do; không tuyên bố test pass nếu chưa chạy.
- Chạy chỉ các kiểm tra nhẹ phù hợp với thay đổi, không cần dataset, GPU, mạng hoặc weights.
- Giữ TODO cho revision commit của DINOv2, so sánh embedding, K, vocabulary, kiến trúc detection/recognition, layer/kernel mechanism và quy tắc CAPTCHA nhiều dòng.
