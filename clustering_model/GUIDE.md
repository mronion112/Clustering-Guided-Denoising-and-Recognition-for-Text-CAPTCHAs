# Hướng dẫn Vision Encoder, embedding và clustering

## Người phụ trách

- **Chính:** Phạm Tuấn Tùng Lâm (2410566) — Vision Encoder, trích xuất embedding, PCA/K-means, so sánh phương pháp embedding và clustered dataset.
- **Phối hợp dữ liệu:** Trần Đức Minh (23BI14280) — canonical dataset, manifest và annotation.
- **Điều phối contract/config:** Nguyễn Hoàng Anh (2410064).

## Mục tiêu và phạm vi

Chuyển mỗi CAPTCHA thành vector embedding thị giác bằng DINOv2 ViT-S/14 official pretrained, frozen. Tạo cả CLS và Mean Patch embedding để bắt buộc so sánh; Combined là phương pháp thứ ba được cấu hình mặc định. Embedding đi vào PCA/K-means. Encoder không nhận diện ký tự, không dùng `captcha_text`/annotation làm feature, và không fine-tune.

## Phụ thuộc

- Canonical data do `data/` bàn giao theo [data/GUIDE.md](../data/GUIDE.md) và [common/GUIDE.md](../common/GUIDE.md).
- `configs/encoder.yaml` và `configs/clustering.yaml`.
- Runtime encoder: PyTorch có CUDA, NumPy, Pillow, PyYAML; clustering diagnostics: NumPy, scikit-learn, matplotlib, PyYAML. PyTorch CUDA nên dùng từ Kaggle runtime; optional dependencies được khai báo trong `pyproject.toml`.
- Output embedding được module này và `clustering_guided_model/router/` dùng; baseline không dùng cluster.

## Input

Data owner sinh `data/canonical/vision_inputs.csv` chỉ gồm `image_id,file_name,split`. Ảnh được đọc từ `data/canonical/` theo `file_name` tương đối; grounding labels/annotations ở canonical manifest/COCO tách khỏi interface encoder.

Extractor chỉ đọc `vision_inputs.csv`, metadata model cần thiết và pixel ảnh. Không nạp canonical `manifest.csv`, `captcha_text`, source labels hoặc annotation JSON. `embedding_manifest.csv` chỉ giữ `image_id,file_name,split,embedding_index`. Text/annotation không được dùng cho embedding, PCA, K-means hoặc lựa chọn method. Các contract data còn lại do `data/` kiểm tra trước bàn giao.

## Model và preprocessing bắt buộc

- Model: `facebookresearch/dinov2`, PyTorch Hub entrypoint `dinov2_vits14`, `pretrained=true`, `frozen=true`; `eval()` + `torch.inference_mode()`, gradients bị tắt.
- Input RGB; target rộng `448`, cao `224`, patch size `14` (grid 32 × 16). Hai cạnh phải chia hết cho patch size.
- Resize theo scale nhỏ nhất để ảnh lọt trong canvas, giữ aspect ratio; center-pad, không kéo méo. Padding bằng zero sau normalization, tương đương pixel padding bằng mean RGB.
- Normalization mặc định: ImageNet RGB mean `[0.485, 0.456, 0.406]`, std `[0.229, 0.224, 0.225]`, đều cấu hình trong YAML.
- Model được load một lần và giữ nguyên weights qua cả train/valid/test. Ghi hub repository/revision, SHA-256 state dict, phiên bản PyTorch/CUDA, preprocessing và thiết bị.

> PyTorch Hub và entrypoint `dinov2_vits14` được công bố trong [repository chính thức DINOv2](https://github.com/facebookresearch/dinov2). Interface `forward_features()` trả `x_norm_clstoken` và `x_norm_patchtokens` trong [source Vision Transformer chính thức](https://github.com/facebookresearch/dinov2/blob/main/dinov2/models/vision_transformer.py); nền tảng phương pháp được mô tả trong [paper DINOv2](https://arxiv.org/abs/2304.07193).

## Phương pháp embedding

`forward_features()` cung cấp CLS token và patch tokens sau final norm. Với mỗi ảnh:

- **CLS:** L2 normalize CLS vector, shape `(384,)`.
- **Mean Patch:** mean theo patch-token axis, sau đó L2 normalize, shape `(384,)`; CLS không được đưa vào phép mean.
- **Combined:** nối CLS và mean patch trước bước L2 normalization cuối, shape `(768,)`.

Mặc định xuất cả ba; CLS và Mean Patch là bắt buộc. Không mặc định representation nào thắng.

## Output và contract

```text
data/embeddings/
├── cls/embeddings_{train,valid,test}.npy          # N × 384
├── mean_patch/embeddings_{train,valid,test}.npy   # N × 384
├── combined/embeddings_{train,valid,test}.npy     # N × 768
├── embedding_manifest.csv
├── encoder_config.yaml
├── embedding_report.json
└── diagnostics/
    ├── pca_2d_cls.png
    ├── pca_2d_mean_patch.png
    ├── pca_2d_combined.png
    └── embedding_comparison.{csv,json}
```

`embedding_manifest.csv` có đúng các cột `image_id,file_name,split,embedding_index`. Thứ tự row theo canonical manifest; trong mỗi split, `embedding_index` bắt đầu từ 0 và trỏ trực tiếp tới row trong cả ba NPY. Không enumerate folder hoặc phụ thuộc thứ tự filesystem. Mỗi ảnh có đúng một vector trong từng method. NPY, resume state và weights không commit Git; giữ artifacts trên Kaggle Dataset/storage nhóm.

`embedding_report.json` ghi tổng số ảnh, số lượng theo split, dimensions, xác nhận finite/NaN/Inf, norm min/mean/max, thời gian encoding tích lũy qua resume, GPU/index/count, tổng VRAM, peak allocated và reserved VRAM. `encoder_config.yaml` lưu config hiệu lực, preprocessing, phiên bản thư viện và weights hash.

## Cấu trúc file

```text
clustering_model/
├── GUIDE.md
├── encoder/
│   ├── preprocessing.py
│   └── extract_embeddings.py
├── dimensionality_reduction/  # PCA production artifacts/logic sẽ thuộc clustering implementation
├── algorithms/                 # K-means và diagnostic implementation
├── scripts/
│   └── diagnose_embeddings.py  # PCA plot và so sánh cluster diagnostics
└── tests/
data/embeddings/                # generated NPY, manifests và reports
```

## Các bước thực hiện

1. Data owner bàn giao canonical images/annotations, `manifest.csv` và `vision_inputs.csv`; xác nhận `vision_inputs.csv` không chứa label. Kiểm tra đủ ba split, ảnh mở được, RGB conversion và relative paths.
2. Chọn phiên bản/revision chính thức của DINOv2 trong `configs/encoder.yaml`; cấu hình Kaggle CUDA T4, batch size và preprocessing.
3. Chạy extractor theo thứ tự manifest. Extractor load model một lần, không shuffle; batch ảnh, inference mode, L2 normalize rồi ghi NPY memory-mapped theo split.
4. Sau mỗi batch, flush array và ghi resume journal atomically. Khi restart, chỉ tiếp tục nếu input image metadata, model hash và preprocessing signature khớp; batch size có thể giảm để vượt OOM.
5. Kết thúc mỗi split chỉ khi mọi vector hữu hạn, đúng dimension và norm gần 1; xuất embedding manifest, effective config và report.
6. Điền PCA dimension, candidate K, seed, `n_init`, `max_iter` và metric sample size trong `configs/clustering.yaml`; các giá trị này vẫn là quyết định thực nghiệm. Dùng `metric_sample_size: "all"` chỉ khi toàn bộ split đủ nhỏ.
7. Chạy diagnostics: fit PCA/K-means trên embedding train, predict valid bằng artifacts train; so sánh Silhouette (cao hơn tốt hơn), Davies–Bouldin (thấp hơn tốt hơn), Calinski–Harabasz (cao hơn tốt hơn) giữa các method/K. Không dùng test để chọn representation/K.
8. PCA 2D visualization fit projection chỉ trên train; transform valid/test bằng projection đó. Plot tô màu theo split, không dùng ground truth.
9. Chọn method/K sau khi review diagnostics/validation; sau đó mới xuất PCA/K-means artifacts, `assignments.csv` và clustered dataset cho Proposed.

## Cách chạy

Từ repository root trong Kaggle có canonical data và CUDA runtime:

```bash
python -m clustering_model.encoder.extract_embeddings --config configs/encoder.yaml
python -m clustering_model.scripts.diagnose_embeddings --config configs/clustering.yaml
```

Lệnh đầu tải official pretrained weights qua PyTorch Hub nếu chưa có trong cache; lần chạy lại dùng weights trong cache cùng cấu hình/hash tương ứng. Extractor không train model. Lệnh thứ hai yêu cầu đã có NPY và phải điền `n_components`, `candidate_k`, seed, `n_init`, `max_iter` trước chạy. Test cục bộ không cần Torch/data/weights: `python -m unittest discover -s tests -v`.

## Resume và tính toàn vẹn

- `.resume/{train,valid,test}.json` lưu signature, số row đã flush và thời gian/peak VRAM. Chỉ prefix hoàn tất mới được đánh dấu.
- Nếu crash giữa batch, batch đó được chạy lại; nếu crash lúc finalize, các method đã finalize được kiểm tra rồi tiếp tục.
- Signature gồm IDs/path/split, size/mtime ảnh, preprocessing, method, revision và SHA-256 weights. Mismatch thì dừng, không ghi đè; dùng output root mới khi đổi dataset/model/preprocessing.
- Tất cả method viết cùng batch/range, validate shape `N×D`, finite values và L2 norm trước finalize.

## Tiêu chí nghiệm thu

- DINOv2 ViT-S/14 pretrained chính thức được load frozen/eval; output feature dimension kiểm tra là 384.
- 448×224, patch 14; RGB, aspect ratio không đổi, padding deterministic, normalization đồng nhất giữa splits.
- CLS/mean-patch arrays đúng `(N,384)`, Combined `(N,768)`, đủ mỗi ảnh một vector; embedding manifest đối chiếu ID/path/split/index không lệch.
- Không dùng ground truth text hay annotation cho model input, PCA/K-means hoặc method comparison.
- Resume chạy tiếp mà không đổi weights/preprocessing và không làm sai thứ tự; NaN/Inf/norm errors làm job fail.
- Report ghi count, dimensions, thời gian, GPU/VRAM, model/preprocessing version; diagnostics sinh PCA 2D và bảng so sánh CLS/Mean Patch/Combined mà không fit PCA/K-means trên valid/test.

## Lỗi thường gặp

- Resize trực tiếp sang 448×224, làm méo ảnh; quên center padding hoặc patch divisibility.
- Trộn CLS vào mean patch, normalize sai vị trí với Combined, hoặc bỏ L2 normalization.
- Đưa `captcha_text`, annotation, filename-derived labels vào feature/selection.
- Đọc canonical ground-truth manifest trong encoder; chỉ dùng `vision_inputs.csv` làm danh sách input ảnh.
- Dùng thứ tự `glob`/filesystem thay cho canonical manifest order hoặc làm `embedding_index` global thay vì per split.
- Ghi resume state trước khi array flush, resume với signature khác, hoặc đổi weights giữa split.
- Dùng K-means/PCA fit trên validation/test; lấy test score để chọn representation/K.
- CUDA OOM: giảm `runtime.batch_size`; batch size không thay model/preprocessing signature và có thể resume.

## Việc chưa chốt (TODO)

- Phạm Tuấn Tùng Lâm: pin revision của official DINOv2 về commit SHA để tái lập lâu dài; weights SHA-256 vẫn được ghi mỗi run.
- Phạm Tuấn Tùng Lâm + Nguyễn Hoàng Anh: chọn PCA dimension, candidate K, seed, K-means settings và metric sample size sau kiểm tra quy mô train.
- Nhóm: chọn representation sau diagnostics/validation; chưa có kết quả nào để kết luận CLS, Mean Patch hay Combined tốt hơn.
- Trần Đức Minh: đảm bảo mọi canonical image có annotation và ground truth hợp lệ; extractor không đọc các nhãn này.
- Nhóm: cấu hình Kaggle T4 và batch size thực tế; ghi theo phiên chạy, không coi tên GPU trong config là kết quả đã đo.
