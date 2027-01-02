# Lịch sử phát hành (`CHANGELOG`)

## v1.0.0 — Bản phát hành chính thức đầu tiên (2027-01-02)

Bản phát hành đầu tiên dành cho **Starsector 0.98.5a-RC10**, hợp nhất toàn bộ dữ liệu dịch tiếng Việt có dấu (UTF-8 NFC, không BOM), 25 bộ font bitmap tự sinh, plugin hook PatchLib tối ưu hiệu năng và đợt trau chuốt câu chữ đầu tiên (`03_trau_chuot`).

### Độ phủ nội dung
- **Hội thoại & Cốt truyện**:
  - `data/campaign/rules.csv`: **9,424 / 9,424** rule hội thoại (Galatia Academy, Khủng hoảng Thuộc địa, Kanta, Planetkiller, Pilgrim's Path, Knight Errant, Abyss / Threat / Shrouded, Gate Hauler, sự kiện quán bar, nhiệm vụ liên hệ & ngẫu nhiên).
  - `data/campaign/rules/askoniaCrisis2.csv`: **4,871 / 4,871** rule (*The Usurpers* — Sindrian Diktat).
- **Giao diện, HUD & Plugin Java (`VietHoaMoTa.jar`)**:
  - `data/strings/ui_vi.json`: **1,067** chuỗi exact / **29** regex patterns (đã phủ thêm 5 màn hình chính trong `starfarer_obf.jar`: Tạo nhân vật, Codex & bộ lọc bản đồ, Thuộc địa/Học thuyết/Sản xuất/Bộ lọc hành tinh, Cài đặt/Save-Load, Triển khai/Mô phỏng trận đấu).
  - `data/strings/java_text_vi.json`: **3,423** chuỗi exact / **488** regex patterns (kỹ năng, năng lực, tooltip động, Survival Mode, Inactive Officers, `AddText`/`SetTooltip` trong script, 16 `MissionDefinition.java`).
  - `strings.json`, `tooltips.json`, `tips.json` (54 mẹo tải game), `tag_data.json`, `contact_tag_data.json`, `battle_objectives.json`.
- **Dữ liệu gameplay & Lore**:
  - `descriptions.csv`: **772 / 772** mục mô tả đầy đủ (tàu, vũ khí, hệ thống tàu, hành tinh, tài nguyên, địa điểm, `GALLERY`).
  - `ship_systems.csv` (**63 / 63** tên hệ thống tàu), `hull_mods.csv` (**132 / 132**), `skill_data.csv` (**54 / 54** tên kỹ năng), `abilities.csv`, `industries.csv`, `market_conditions.csv`, `commodities.csv`, `special_items.csv`, `submarkets.csv`, `reports.csv`, `aptitude_data.csv`, `personalities.csv`, `weapon_data.csv`, `wing_data.csv`, `ship_data.csv`.
  - **66 / 66** file `.skin` (gồm `executor.skin`), **16** nhiệm vụ mô phỏng (`descriptor.json` + `mission_text.txt`), `planets.json`, `channels.json`, `custom_entities.json`, **17** file cấp bậc/loại hạm đội phe phái (`data/world/factions/`, gồm `mercPrivateer` = `"Tàu lùng"`).
  - **3** tài liệu Codex (`spacers_manual_ui.txt`, `spacers_manual_combat.txt`, `spacers_manual_other.txt`).

### Font chữ & Kỹ thuật
- Tích hợp **25 bộ font bitmap** `.fnt` + `.png` (Segoe UI & Segoe UI Bold, RGB thuần trắng + Alpha) hỗ trợ đầy đủ 134 ký tự tiếng Việt chuẩn UTF-8 NFC (267 glyph giao chung).
- Tự động căn chỉnh ranh giới **1 MiB UTF-8** cho các file CSV lớn (`rules.csv`, `askoniaCrisis2.csv`) để tránh lỗi cắt đôi ký tự đa byte của Starsector `LoadingUtils`.
- Tối ưu hiệu năng `VietHoaTranslator`: cache Hit/Miss có giới hạn (`MAX_CACHE_SIZE = 8192`), 100% regex có bộ lọc `requiredPrefix`/`anchor` (`< 0.8 ms` cho 10,000 lệnh gọi warm/cached).
- Toàn bộ 10 hook PatchLib đều bọc `try-catch` và kiểm tra null an toàn, không chỉnh sửa bất kỳ file nào trong `starsector-core`.
- Tích hợp sẵn file `VietHoa.version` tương thích kiểm tra cập nhật tự động (Version Checker / LunaLib).

### Trau chuốt văn học (`03_trau_chuot`)
- Hợp nhất đợt biên tập văn phong đầu tiên từ **363 / 592** file (`1,800` mục cải thiện trong `rules.csv`, `askoniaCrisis2.csv`, `missions/`, `factions/`, `descriptions.csv`, `java_text_vi.json`).
