# Canonical CAPTCHA image subset

This directory contains the project's 6,500-image canonical subset. The image
files are copied without pixel changes from the listed source exports; the
project selected a subset, assigned canonical IDs, and created train/valid/test
splits. The original source datasets and their licenses remain applicable.

## Source attribution and licenses

- **CAPTCHA 4 Characters, version 4** — Bi B Trng, Roboflow Universe.
  Source: <https://universe.roboflow.com/bi-b-trng/captcha-4-characters>.
  License: [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/).
- **Yolo Captcha Test, version 7** — Testing, Roboflow Universe.
  Source: <https://universe.roboflow.com/testing-a8gzs/yolo-captcha-test>.
  License: [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/).

The canonical dataset is a modified selection of these sources: files were
selected, assigned stable IDs, and organized into splits. Image pixel data was
copied unchanged. These credits do not imply endorsement by the original
dataset creators.

This folder intentionally contains images only. Raw exports, source
annotations, ground-truth CAPTCHA text, and private credentials are kept out of
the public repository.
