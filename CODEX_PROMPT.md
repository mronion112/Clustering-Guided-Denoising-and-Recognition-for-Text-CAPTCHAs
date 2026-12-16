# Hướng dẫn làm việc với repository

Tài liệu này xác định scope hiện tại và các ranh giới khi cập nhật dự án. README là phần tổng quan; yêu cầu chi tiết nằm trong `GUIDE.md` của từng module.

## Scope nghiên cứu

- Đề tài hiện tại là **Text CAPTCHA Visual Pattern Clustering**: phân nhóm ảnh theo hình thức thị giác toàn ảnh.
- Không nhận diện nội dung ký tự, không xây detector/OCR và không đánh giá khử nhiễu trong scope hiện tại. Tên repository là tên cũ được giữ lại.
- `captcha_text` và annotation nguồn có thể tồn tại để truy vết hoặc kiểm tra dữ liệu, nhưng không được đưa vào feature, encoder, fit hay lựa chọn cluster.

## Trạng thái theo phase

### Phase 1 — Hiện tại

Tập trung kiểm kê nguồn, license, chất lượng ảnh, duplicate/gần duplicate, provenance, canonical manifest, split và báo cáo chất lượng dữ liệu. Preprocessing cần giữ nguyên các yếu tố hình ảnh có ý nghĩa với việc phân cụm. Không chọn encoder, không chạy PCA/K-means, không huấn luyện hoặc benchmark model trong phase này.

### Phase 2 — Sau khi dữ liệu được nghiệm thu

Nhóm mới quyết định feature/encoder, thuật toán, tham số và chạy phân cụm. DINOv2/PCA/K-means trong các file cấu hình là khung/đề xuất trước đây, không phải quyết định bắt buộc hoặc kết quả đã chạy. Đánh giá theo 5 nhóm: cluster quality, semantic consistency bằng nhãn độc lập, stability, interpretability và data organization.

## Quy tắc dữ liệu và đánh giá

1. Không làm mất font, distortion, noise, màu sắc, tương phản, đường gạch hoặc bố cục bằng denoising, threshold, tăng tương phản, đổi màu hay crop không có lý do được duyệt.
2. Giữ ảnh nguồn; ghi lại checksum, kích thước, nguồn và mọi biến đổi tạo canonical image.
3. Dùng ID ổn định và đường dẫn tương đối. Không dùng thứ tự filesystem làm thứ tự dữ liệu hoặc làm mất liên hệ provenance.
4. Tách duplicate/gần duplicate và biến thể cùng mẫu vào cùng split khi có thể xác định quan hệ.
5. Nhãn tham chiếu thủ công cho đặc trưng thị giác phải độc lập với clustering; không dùng nhãn đó để tạo feature. `captcha_text` không phải nhãn thị giác.
6. So sánh Raw Dataset, Random Grouping và Clustering trên cùng ảnh. Random Grouping phải giữ số lượng/quy mô nhóm tương đương và ghi seed.
7. Không tạo số liệu, kết quả, số cluster hay encoder đã được chọn nếu chưa thực nghiệm.

## Quy tắc thay đổi repository

- Đọc README/GUIDE liên quan và kiểm tra working tree trước khi sửa. Bảo toàn dữ liệu, source và thay đổi có sẵn.
- Tài liệu phải phân biệt rõ quyết định đã chốt, đề xuất và TODO. Không gọi scaffold là pipeline đã triển khai.
- Các thay đổi phase hiện tại ưu tiên `data/GUIDE.md`, shared data contract và kế hoạch đánh giá; không thêm model implementation khi chưa có yêu cầu.
- Không commit dataset, weights, checkpoint, logs lớn, credentials hoặc `.env`.
- Không tải dataset/weights, gọi API tính phí hay chạy công việc GPU trong kiểm tra scaffold.

## Chủ sở hữu

- Nguyễn Hoàng Anh (2410064): điều phối scope, common contracts và đánh giá.
- Trần Đức Minh (23BI14280): nguồn dữ liệu, kiểm tra và canonical preprocessing — chủ trì Phase 1.
- Phạm Tuấn Tùng Lâm (2410566): encoder/feature/clustering trong Phase 2; hiện phối hợp xác định yêu cầu dữ liệu.
- Nguyễn Quang Vũ Hoàng (2410313): GitHub workflow và CI/CD.
- Vũ Minh Hoàng (2410325), Nguyễn Văn Đức (2411150), Nguyễn Hoàng Minh (2410601): model work theo kế hoạch cũ, để sau khi scope Phase 2 được xác nhận.

## Trước khi kết luận một thay đổi

- Nêu tài liệu đã sửa và lý do.
- Không tuyên bố data đã chuẩn hóa, clustering đã chạy hoặc metric đã đạt nếu chưa có artifact/bằng chứng.
- Nêu rõ dữ liệu/metadata nào đang thiếu để chuyển từ Phase 1 sang Phase 2.
