# Starsector Việt Hóa (`starsector-viet-hoa`)

Kho dữ liệu ngôn ngữ JSON chia nhỏ cho dự án Việt hóa **Starsector 0.98.5a-RC10** (chuẩn **UTF-8 không BOM, Unicode NFC**), tối ưu để dịch bằng Cloud AI / Google AI Studio Build mà **không chứa file nhị phân** (`.jar`, `.fnt`, `.png`) hay file CSV thô lớn.

## Trạng thái hiện tại
- Mod local `VietHoa` (`VietHoaMoTa`) đã hoàn tất **v2.5.0** có dấu UTF-8 NFC (25 bộ font Segoe UI / Bold, toàn bộ UI/HUD, Java hooks, 9 CSV, 3 Codex và 4.117 rule `rules.csv`).
- Repo này gồm:
  - `export/01_them_dau/` — Bản trích từ **v2.4.0 không dấu** (kèm `en` gốc + `vi_old`) để rà soát / đánh bóng lại qua Cloud AI nếu cần.
  - `export/02_dich_moi/` — **Toàn bộ phần chưa dịch còn lại** của game:
    - `3b_colony_crises/` — Khủng hoảng Thuộc địa, Kanta, Baikal Daud, Reynard Hannan, Arroyo, Planetkiller / Sentinel...
    - `3c_luddic_endgame_misc/` — Chuỗi Luddic (`lpp`, `lke`, `BFFI`), Endgame 0.98.5a (Abyss, Shrouded, Threat, Onslaught Mk.I, Gate Hauler), phần còn lại của `rules.csv`.
    - `3d_diktat_askonia/` — Diktat hooks + toàn bộ `askoniaCrisis2.csv` (*The Usurpers*).
    - `4_descriptions_lore/` — Các mục `CUSTOM`, `GALLERY` và 42 ô `SHIP_SYSTEM::text4/text5` chưa dịch trong `descriptions.csv`.
    - `5_extra_csv/` — `aptitude_data.csv` (4 nhóm kỹ năng) và `reports.csv` (mẫu báo cáo intel cũ).
  - `import/` — Thư mục trống cùng cấu trúc để Cloud AI ghi kết quả tối giản (`id -> tiếng Việt mới`).
  - `PROMPT_FOR_CLOUD_AI.md` — Cẩm nang dịch thuật, từ điển thuật ngữ, xưng hô nhân vật & 2 mẫu câu lệnh chạy nhanh.
  - `INDEX.json` — Mục lục chi tiết số file & số mục từng phần.
  - `index.html` & `package.json` — Vỏ web tĩnh siêu nhẹ để import vào Google AI Studio Build mượt mà (không import JSON từ `export/` hay `import/`).
  - `import_from_external.py` — Script chạy ở máy local để kiểm tra và nhập ngược kết quả từ `import/` vào mod `VietHoaMoTa`.

## Cách dùng
1. Dùng Cloud AI / Google AI Studio Build dịch từng 1–2 file từ `export/` sang `import/` theo mẫu trong `PROMPT_FOR_CLOUD_AI.md`.
2. Trên máy local, chạy:
   ```powershell
   git pull
   python import_from_external.py --dry-run
   ```
   Nếu 0 lỗi, chạy thật để gộp vào mod chính (tự né ranh giới UTF-8 1 MiB) và chạy đủ 3 bộ verify:
   ```powershell
   python import_from_external.py
   ```
   *(Mặc định script nhập `import/02_dich_moi/` và bất kỳ file nào đã có trong `import/01_them_dau/`; dùng `--only 02_dich_moi` hoặc `--only 01_them_dau` để chỉ nhập một nhánh.)*
