# Starsector Việt Hóa (`starsector-viet-hoa`)

Kho dữ liệu ngôn ngữ JSON chia nhỏ cho dự án Việt hóa **Starsector 0.98.5a-RC10** (chuẩn **UTF-8 không BOM, Unicode NFC**), tối ưu để dịch / trau chuốt bằng Cloud AI (Claude, Gemini, Google AI Studio Build...) mà **không chứa file nhị phân** (`.jar`, `.fnt`, `.png`) hay file CSV thô lớn.

## Trạng thái hiện tại

- Mod local `VietHoa` (`VietHoaMoTa`) đã hoàn tất **v3.4.0** (cập nhật 02/01/2026): bản dịch tiếng Việt có dấu UTF-8 NFC 100% cho toàn bộ `rules.csv` (9.424 rule), `askoniaCrisis2.csv` (4.871 rule), `ui_vi.json`, `java_text_vi.json`, `descriptions.csv`, 15 CSV, 3 Codex, 16 nhiệm vụ mô phỏng, 66 `.skin`, nhãn `planets/channels/custom_entities` và 17 file phe phái.
- Repo này gồm:
  - `export/03_trau_chuot/` — **BẢN DỊCH HIỆN TẠI v3.4.0** (592 file / 23.295 mục): mỗi mục lưu cặp `en` (gốc) + `vi` (bản dịch hiện tại) để Cloud AI như **Claude** trau chuốt văn phong trực tiếp trên bản dịch có sẵn (giữ nguyên thuật ngữ, kỹ thuật). Gồm:
    - `ui_vi/` (1.096 mục), `java_text_vi/` (3.911 mục) — UI, kỹ năng, năng lực tàu, hội thoại Java.
    - `json_data/` (358 mục) — `strings.json`, `tooltips.json`, `tips.json`, `tag_data.json`, `contact_tag_data.json`, `battle_objectives.json`.
    - `codex/` (58 mục) — 3 file Codex thuộc tài liệu "Spacer's Manual".
    - `csv_data/` (1.795 mục) — abilities, submarkets, commodities, industries, market_conditions, special_items, skill_data, hull_mods, aptitude_data, reports, personalities, ship_systems, weapon_data, wing_data, ship_data.
    - `descriptions/` (1.230 mục) — `descriptions.csv` (`WEAPON`, `SHIP_SYSTEM`, `CUSTOM`, `GALLERY`...).
    - `rules/` (9.424 mục) — toàn bộ `rules.csv`, kèm `opts_en`/`opts_vi` và `highlights` khi có.
    - `askonia/` (4.871 mục) — toàn bộ `askoniaCrisis2.csv` (*The Usurpers*), kèm `opts_en`/`opts_vi` và `highlights`.
    - `missions/` (32 mục), `skins/` (65 mục), `labels/` (169 mục), `factions/` (286 mục).
  - `export/01_them_dau/` — Lưu trữ bản trích **v2.4.0 không dấu** (kèm `en` + `vi_old`) để đối chiếu lịch sử; không còn là trạng thái hiện tại.
  - `export/02_dich_moi/` — Lưu trữ đợt dịch mới trước đây (169 file, chỉ có `en`).
  - `import/` — Thư mục cùng cấu trúc với `export/` (ví dụ `import/03_trau_chuot/...`) để ghi kết quả tối giản `id -> chuỗi tiếng Việt mới` (với rule có lựa chọn: `{ "t": "...", "o": ["..."] }`). Đường dẫn và tên file phải trùng khớp 100% với `export/`.
  - `PROMPT_FOR_CLOUD_AI.md` — Cẩm nang hệ thống: định dạng JSON, quy tắc kỹ thuật sống còn, từ điển thuật ngữ, bảng xưng hô nhân vật và 3 mẫu câu lệnh (dịch mới, thêm dấu, **trau chuốt bản dịch hiện tại**).
  - `STYLE_BIBLE_TRAU_CHUOT.md` — Hiến pháp biên tập văn học cho Claude: xưng hô khóa cứng theo nhân vật, diệt lối dịch Tây, chuẩn "Absolute Cinema".
  - `INDEX.json` — Mục lục chi tiết số file & số mục từng phần.
  - `index.html` & `package.json` — Vỏ web tĩnh siêu nhẹ để import vào Google AI Studio Build mượt mà (không import JSON từ `export/` hay `import/`).
  - `import_from_external.py` — Script chạy ở máy local để kiểm tra và nhập ngược kết quả từ `import/` vào mod `VietHoaMoTa` (hỗ trợ `--only 01_them_dau | 02_dich_moi | 03_trau_chuot`), tự động chạy đủ 3 bộ verify.

## Cách dùng

### Trau chuốt bản dịch hiện tại (Claude / Cloud AI)
1. Giao cho Claude đọc `PROMPT_FOR_CLOUD_AI.md` + `STYLE_BIBLE_TRAU_CHUOT.md`, dùng **Mẫu 3** để xử lý từng 1–2 file từ `export/03_trau_chuot/` sang `import/03_trau_chuot/` (đúng đường dẫn tương đối).
2. Trên máy local, kéo kết quả về và kiểm tra:
   ```powershell
   git pull
   python import_from_external.py --dry-run --only 03_trau_chuot
   ```
3. Nếu 0 ERRORS, chạy thật để gộp vào mod chính (tự né ranh giới UTF-8 1 MiB cho `rules.csv`/`askoniaCrisis2.csv`) rồi chạy đủ 3 bộ verify:
   ```powershell
   python import_from_external.py --only 03_trau_chuot
   ```

### Nhập kết quả từ các nhánh cũ (`01_them_dau`, `02_dich_moi`)
```powershell
python import_from_external.py --dry-run
python import_from_external.py
```
*(Mặc định script nhập mọi file `.json` tìm thấy trong `import/`; dùng `--only <tên nhánh>` để chỉ nhập một nhánh.)*
