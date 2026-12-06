# DHH Store

Kho gói của DHH-AI OS (định dạng `javis-pack`), do DHH phát hành. DHH-AI OS đọc danh mục tại:

`https://raw.githubusercontent.com/mrhim08/dhh-ai-store/main/index.json`

## Cấu trúc

```
index.json                       danh mục gói (do tools/build.py sinh)
packs/<id>/javis-pack.yaml       manifest của gói
packs/<id>/skills/<slug>/SKILL.md
dist/<id>-<version>.zip          gói đã đóng (javis-pack.yaml nằm ở gốc zip, không thư mục bọc)
tools/build.py                   đóng gói và cập nhật index.json
```

## Quy ước

- Mọi gói của kho này có id bắt đầu bằng `dhh.`, khớp `^[a-z0-9][a-z0-9._-]{0,63}$` và trùng tên thư mục trong `packs/`.
- Không khai `verified` và `replaces` trong index.

## Gói hiện có

- `dhh.tu-hoc` 1.0.0: skill `tu-hoc`, tự phản biện 5 vòng trước khi ghi `JAVIS_LESSON`.

## Build

```
python3 tools/build.py
```

Chỉ dùng thư viện chuẩn của Python. Zip tái lập được (mtime, thứ tự tệp và quyền cố định), nên chạy lại cho cùng sha256. Script ghi `sha256` và `size` vào `index.json`. Thêm gói mới: tạo `packs/dhh.<tên>/`, khai gói trong `PACKS` của `tools/build.py`, rồi chạy lại.
