# HƯỚNG DẪN DỊCH THUẬT CHO CLOUD AI / GOOGLE AI STUDIO BUILD

Tài liệu này là **System Prompt / Cẩm nang bắt buộc** khi dùng AI trên Cloud (Google AI Studio Build, Gemini, Claude, GPT...) để xử lý các file JSON trong repo `starsector-viet-hoa` cho **Starsector 0.98.5a-RC10**.

> **Lưu ý trạng thái local (mới nhất)**: Bản mod `VietHoa` trên máy local đã hoàn tất **v3.4.0** (02/01/2026) — bản dịch tiếng Việt có dấu UTF-8 NFC 100% toàn bộ game (rules, askonia, UI, Java hooks, descriptions, CSV, Codex, missions, skins, factions...). **`export/03_trau_chuot/` chứa chính bản dịch hiện tại (cặp `en` + `vi`) để trau chuốt văn phong**; đây là trọng tâm hiện tại và có kèm `STYLE_BIBLE_TRAU_CHUOT.md`. `export/01_them_dau/` (v2.4.0 không dấu) và `export/02_dich_moi/` (đợt dịch mới trước đây) chỉ còn là lưu trữ lịch sử.

---

## 1. Cấu Trúc Thư Mục & Nhiệm Vụ

- `export/01_them_dau/` — Chế độ `add_diacritics`: mỗi mục có `en` gốc và `vi_old` không dấu. Hãy **thêm dấu tiếng Việt chuẩn xác** dựa vào đối chiếu `en` (tránh nhầm từ đồng âm) và chỉnh nhẹ cho tự nhiên nếu câu cũ hơi cứng.
- `export/02_dich_moi/` — Chế độ `translate_new`: mỗi mục chỉ có `en` (và `opts` / `highlights` nếu có). Hãy **dịch thẳng sang tiếng Việt có dấu** chất lượng văn chương hard sci-fi quân sự / viễn tưởng.
  - `3b_colony_crises/` — Khủng hoảng Thuộc địa, Kanta, Baikal Daud, Reynard Hannan, Arroyo, Planetkiller / Sentinel, ZGR, Imoinu, Shrine.
  - `3c_luddic_endgame_misc/` — Chuỗi Luddic (`lpp*`, `lke*`, `BFFI*`, `BFIN*`), Endgame 0.98.5a (Abyss, Shrouded, Threat, Onslaught Mk.I, Gate Hauler), Nomios / Gallu Blanc, Retirement & phần lẻ `rules.csv`.
  - `3d_diktat_askonia/` — Các rule Sindrian Diktat lẻ trong `rules.csv` + toàn bộ `askoniaCrisis2.csv` (**The Usurpers** — giọng văn châm biếm chính trị).
  - `4_descriptions_lore/` — Các mục `CUSTOM`, `GALLERY` và 42 ô `SHIP_SYSTEM::text4/text5` (giữ nguyên cặp dấu `{{...}}` highlight!) chưa dịch trong `descriptions.csv`.
  - `5_extra_csv/` — `aptitude_data.csv` (4 nhóm kỹ năng) và `reports.csv` (mẫu báo cáo intel cũ).
  - `6_secondary/` — Toàn bộ văn bản phụ còn lại: `personalities.csv` (tính cách sĩ quan), `skills_scope` (11 cụm `scopeStr` còn thiếu), `weapons_extra` (tooltip vũ khí trong `weapon_data.csv`), `skins` (18 tiền tố biến thể `.skin`), `missions` (16 nhiệm vụ mô phỏng), `planets`, `channels`, `wings`, `ship_designations`, `entities` (`custom_entities.json`).
- `export/03_trau_chuot/` — Chế độ `polish_current`: **bản dịch hiện tại v3.4.0** (592 file / 23.295 mục), mỗi mục có `en` gốc và `vi` hiện tại (rule có thể có `opts_en`/`opts_vi`, `highlights`; pattern có `en`/`vi`/`note`). Nhiệm vụ: **trau chuốt văn phong tiếng Việt** theo `STYLE_BIBLE_TRAU_CHUOT.md`, giữ nguyên ý nghĩa, thuật ngữ, kỹ thuật (token, printf, `OR`, highlight, độ dài UI). Mục nào đã đạt chuẩn thì giữ nguyên `vi` hiện tại (vẫn ghi đủ key). Các nhóm:
  - `ui_vi/` (1.096 mục), `java_text_vi/` (3.911 mục) — UI, kỹ năng, năng lực, hội thoại Java.
  - `json_data/` (358 mục) — strings, tooltips, tips, tag_data, contact_tag_data, battle_objectives.
  - `codex/` (58 mục), `csv_data/` (1.795 mục), `descriptions/` (1.230 mục).
  - `rules/` (9.424 mục) — toàn bộ `rules.csv`; `askonia/` (4.871 mục) — toàn bộ `askoniaCrisis2.csv`.
  - `missions/` (32), `skins/` (65), `labels/` (169), `factions/` (286).
- `import/` — Nơi **GHI KẾT QUẢ**. Đường dẫn và tên file phải **trùng khớp 100%** với file trong `export/`. Ví dụ:
  - Đọc `export/02_dich_moi/3b_colony_crises/crisis_3b_001.json`
  - Ghi `import/02_dich_moi/3b_colony_crises/crisis_3b_001.json`
  - Đọc `export/03_trau_chuot/rules/rules_001.json`
  - Ghi `import/03_trau_chuot/rules/rules_001.json`

*(Ghi chú Codex: `text_codex_entries.csv` chỉ chứa danh sách tên file, `game_mechanics.txt` bị comment không sử dụng trong vanilla, và `spacers_manual_campaign.txt` rỗng 0 byte trong bản 0.98.5a-RC10.)*

---

## 2. Định Dạng JSON Đầu Ra Tối Giản (Bắt Buộc)

**TUYỆT ĐỐI KHÔNG** lặp lại tiếng Anh (`en`), `vi_old`, `opts_en`, `highlights`, hay `meta` trong file `import/`. Chỉ ghi **ID → chuỗi tiếng Việt mới**:

### A. Với file không phải `rules` (`ui_vi`, `java_text_vi`, `json_data`, `codex`, `csv_data`, `descriptions`, `4_descriptions_lore`):
```json
{
  "ue0001": "Tiếp tục",
  "ue0002": "Trò chơi mới",
  "up001": "Điểm OP: $1"
}
```

### B. Với file `rules` (`01_them_dau/rules`, `3b_colony_crises`, `3c_luddic_endgame_misc`, `3d_diktat_askonia`, `03_trau_chuot/rules`, `03_trau_chuot/askonia`):
- Nếu mục **KHÔNG** có `opts` (chỉ có `en`): ghi thẳng `"<rule_id>": "<chuỗi tiếng Việt>"`.
- Nếu mục **CÓ** `opts`: ghi `"<rule_id>": { "t": "<chuỗi tiếng Việt hoặc rỗng>", "o": ["<nhãn nút 0>", "<nhãn nút 1>"] }` (nếu mục chỉ có `opts` mà không có `en`, có thể chỉ ghi `{ "o": ["..."] }`).

```json
{
  "marketOpen": "$shipOrFleet của bạn tiếp cận $entityName.",
  "marketOptBar": {
    "o": ["Bắt tàu con xuống ghé quán bar bến cảng"]
  },
  "gaOpenDialogDuringTutorialStart": {
    "t": "Khi con tàu của bạn tiến lại gần Galatia Academy Station...",
    "o": ["Rời đi"]
  }
}
```

*(Mã `order:optionId:` đã được tách riêng ra khỏi file export — script local sẽ tự ghép lại nguyên vẹn khi nhập ngược.)*

### C. Riêng `03_trau_chuot` (trau chuốt bản dịch hiện tại)
- Vẫn dùng đúng định dạng tối giản A/B: mục thường ghi `"<id>": "<chuỗi tiếng Việt đã trau chuốt>"`; rule có lựa chọn ghi `{"t": "...", "o": ["..."]}` (nếu mục chỉ có `opts_vi` và không có văn bản thì ghi `{"o": [...]}`).
- Mục nào không cần sửa thì **trả lại đúng chuỗi `vi` hiện tại** (vẫn phải ghi đủ key, không được bỏ trống).
- Đọc kèm `STYLE_BIBLE_TRAU_CHUOT.md` để thống nhất xưng hô, thuật ngữ và chuẩn văn phong "11/10 Absolute Cinema".

---

## 3. Quy Tắc Kỹ Thuật Sống Còn (Cấm Vi Phạm)

1. **Encoding & Font chữ (25 bộ font bitmap `Segoe UI` / `Segoe UI Bold`)**:
   - Ghi **UTF-8 KHÔNG BOM**, **Unicode NFC** (`unicodedata.normalize("NFC", s) == s`, cấm NFD tách dấu rời).
   - **CẤM** dùng dấu ngoặc cong (`‘’“”`) — chỉ dùng ngoặc thẳng ASCII (`'`, `"`) và gạch ngang ASCII (`-`).
   - 100% ký tự tiếng Việt (134 ký tự hoa/thường NFC) và `¢ × — – … • °` đều có sẵn trong cả 25 font.
2. **Biến định dạng printf (`%s`, `%d`, `%.1f`, `%%`, ...)**:
   - Giữ **CHÍNH XÁC số lượng, kiểu dữ liệu và THỨ TỰ** của mọi `%` specifier. Không dùng `%` trần thay cho `%%`.
3. **Nhóm regex `$1`, `$2`, ...** (trong `ui_pat_*`, `java_pat_*`):
   - Giữ nguyên chính xác mọi `$1`, `$2`, ... như trong `vi_old`.
4. **Biến động `$token`** (trong `rules`, `strings`, `descriptions`, ...):
   - Giữ nguyên chính xác chính tả và viết hoa/thường (`$market` khác `$Market`, `$playerName`, `$shipOrFleet`, `$PlayerSirOrMadam`, `$credits`, ...).
   - **CẤM** tự thêm bất kỳ `$token` nào không có trong bản gốc.
   - Chỉ được lược bỏ đại từ/mạo từ thuần tiếng Anh khi viết câu tiếng Việt tự nhiên: `$aOrAn`, `$AOrAn`, `$heOrShe`, `$HeOrShe`, `$himOrHer`, `$HimOrHer`, `$hisOrHer`, `$HisOrHer`, `$himOrHerself`, `$bcb_target*`, `$gaFC_KBA*`, `$gaOp_leader*`, `$gaTJ_*`, `$gaVIP_VIPhisOrHer`.
   - **Không để ghép câu gượng** kiểu `$person's` hoặc `$faction's`; viết tự nhiên `của $person`, `của $faction`.
5. **Dòng tách biến thể `OR`**:
   - Nếu `en` có dòng đứng độc lập là `OR`, giữ nguyên **CHÍNH XÁC số lượng** dòng đứng độc lập là `OR` trong bản dịch.
6. **Không đặt dấu hai chấm `:` trong nhãn lựa chọn (`o`)**:
   - Starsector tách cột `options` bằng `String.split(":")`! Trong mọi chuỗi thuộc mảng `"o"`, **CẤM** dùng dấu `:`, thay bằng `-`, `,`, hoặc `( )`.
   - Giữ đúng **số lượng phần tử** trong `"o"` bằng đúng số lượng phần tử trong `opts` / `opts_en`.
7. **Highlight màu chữ (`highlights` và `{{...}}`)**:
   - Nếu mục có mảng `highlights`, cố gắng giữ nguyên **nguyên văn** chuỗi đó trong bản dịch `t` để không mất màu vàng/đỏ nhấn mạnh.
   - Với `SHIP_SYSTEM::text5` trong `descriptions.csv` có cặp ngoặc kép `{{...}}` (ví dụ `{{100%}}`, `{{200 High Explosive}}`), giữ nguyên đúng cặp dấu `{{...}}` bao quanh thông số/từ khóa được nhấn mạnh.
8. **Chống tràn khung UI & chính tả đồng âm**:
   - Nhãn nút/tab UI (`ui_exact_*`, `ui_pat_*`) phải ngắn gọn xấp xỉ độ dài tiếng Anh.
   - Khi thêm dấu, **luôn đối chiếu `en`** để tránh sai từ đồng âm (`bạn/bán/bắn/bản`, `có/cơ/cờ/cổ`, `giáp/giặp`, `từ/tự/tù/tủ`, `là/lá/lạ`, `số/sở/sợ`, `dùng/đúng/đứng/dũng`, ...).
9. **Rule debug `DEV` / `>>(dev)`**:
   - Nếu gặp rule debug kiểu `DEV*` hoặc nhãn bắt đầu bằng `>>(dev)`, có thể dịch cực ngắn (ví dụ `"Xong."`) hoặc giữ nguyên tiếng Anh để tiết kiệm công sức, nhưng **vẫn phải giữ đủ key** trong file `import/`.
10. **CẤM rút gọn / bỏ sót dòng**:
    - Mỗi file `import/.../*.json` phải có **ĐỦ 100% số key** của file `export/.../*.json` tương ứng. Tuyệt đối không dùng `...`, `// các mục còn lại giữ nguyên`, hay bỏ qua bất kỳ ID nào!
11. **Trau chuốt (`03_trau_chuot`) — chỉ nâng văn phong, không phá chuẩn kỹ thuật**:
    - Đối chiếu `en` gốc để không đổi nghĩa, không thêm/bớt chi tiết, không đổi tên riêng/địa danh.
    - Giữ nguyên mọi ràng buộc ở mục 3 (token, printf, `OR`, highlight, cấm `:` trong `o`, độ dài nhãn UI).
    - Tuân thủ tuyệt đối `STYLE_BIBLE_TRAU_CHUOT.md` (xưng hô theo nhân vật, diệt lối dịch Tây, thuật ngữ chuẩn hóa, không kiểm duyệt lời thoại).
    - Không tự ý thêm `{{...}}` hoặc `highlights` mới; giữ đúng số cặp `{{...}}` của bản gốc/descriptions.

---

## 4. Từ Điển Thuật Ngữ Thống Nhất & Bảng Xưng Hô Nhân Vật (Chuẩn NFC)

### A. Thuật ngữ giữ nguyên tiếng Anh
- **Cơ chế chiến đấu / tàu**: `Flux`, `hard Flux`, `soft Flux`, `Overload`, `Vent`, `CR`, `DP`, `OP`, `PD`, `EMP`, `ECM`, `Phase`, `Burn`, `Shield`, `Armor`, `Hull`, `Fighter`, `Bomber`, `Interceptor`, `Carrier`, `Frigate`, `Destroyer`, `Cruiser`, `Capital`, `Low Tech`, `Midline`, `High Tech`, `Autopulse`, `Tachyon`, `Antimatter`.
- **Chiến dịch / Kinh tế**: `Hyperspace`, `Domain`, `Sector`, `Collapse`, `Credits`, `Story Point`, `S-mod`, `D-mod`, `Transponder`, `Go Dark`, `Emergency Burn`, `AI Core`.
- **Phe phái**: `Hegemony`, `Tri-Tachyon`, `Persean League`, `Sindrian Diktat`, `Luddic Church`, `Luddic Path`, `Independents`, `Pirates`, `Remnant`.

### B. Thuật ngữ tiếng Việt chuẩn hóa thống nhất
- `Fleet` -> **Hạm đội** (thống nhất mọi nơi, không trộn `Đội tàu` cho nút tab Fleet)
- `Ship` -> **Tàu** / **Chiến hạm**; `Hull` -> **Thân tàu**; `Shield` -> **Khiên**; `Armor` -> **Giáp**
- `Officer` -> **Sĩ quan**; `Crew` -> **Thủy thủ**; `Marine` -> **Thủy quân**; `Supplies` -> **Vật tư**; `Fuel` -> **Nhiên liệu**; `Cargo` -> **Hàng hóa**
- `Combat Readiness (CR)` -> **Độ sẵn sàng chiến đấu (CR)**; `Ordnance points (OP)` -> **Điểm OP**; `Deployment points (DP)` -> **Điểm triển khai (DP)**
- `Colony` -> **Thuộc địa**; `Station` -> **Trạm**; `Bar` -> **Quán bar**; `Salvage` -> **Trục vớt**; `Raid` -> **Đột kích**; `Slipstream` -> **Sóng trượt**
- `Character` -> **Nhân vật**; `Refit` -> **Trang bị**; `Intel` -> **Tin tức**; `Map` -> **Bản đồ**; `Continue` -> **Tiếp tục**; `New Game` -> **Trò chơi mới**; `Settings` -> **Cài đặt**; `next tip` -> **Mẹo tiếp**

### C. Bảng nhân vật & giọng văn (giữ nguyên tên riêng tiếng Anh)
- **Viện trưởng Anahita Baird** (`Provost Anahita Baird`): Lạnh lùng, sắc sảo, mưu lược, quyền uy, câu ngắn gọn dứt khoát.
- **Học giả Alviss Sebestyen** (`Academician Alviss Sebestyen`): Nhiệt tình, lịch sự, hơi lúng túng/lắp bắp, tận tâm.
- **Scylla Coureuse**: Cứng cỏi, thực dụng, thẳng thắn, từng trải và cảnh giác.
- **Gargoyle**: Lém lỉnh, châm biếm, nhanh trí, kiểu hacker ngầm sắc sảo.
- **Zal**: Chững chạc, thực tế, ấm áp nhưng thận trọng.
- **Sư huynh Cotton** (`Brother Cotton`): Điềm đạm đến rợn người, triết lý, lịch thiệp kiểu tu sĩ Luddic Path cực đoan (giữ nguyên `Ludd`, `Moloch`, `Mammon`, `Domain`).
- **Học giả Cornelius Elek** (`Academician Cornelius Elek`): Tự phụ, cầu kỳ, ám ảnh bởi dị thường Hyperspace.
- **Kanta**: Trùm hải tặc điên loạn mà khôn ngoan, nguy hiểm.
- **Arroyo**: Giám đốc Tri-Tachyon bóng bẩy, lạnh lùng tính toán.
- **Baikal Daud**: Quân nhân Hegemony kỷ luật, nghiêm nghị.
- **Reynard Hannan**: Chính khách Persean League quý tộc, mưu mô, đạo mạo mà thực dụng.
- **Siyavong**: Điệp viên lạnh lùng, kiệm lời.
- **Callisto Ibrahim**: Thuyền trưởng kỳ cựu ngang tàng, phóng khoáng.
- **Caspian Sang / Nerie**: Quý tộc quân phiệt Eventide kiêu ngạo, xã giao đầy gai góc.
- **Philip Andrada / Macario / Dolos / Horacio Caden / Hyder** (Sindrian Diktat — *The Usurpers*): Châm biếm chính trị sắc lạnh, kẻ cuồng sùng lãnh tụ, kẻ nịnh thần đấu đá ngầm, kẻ tỉnh táo mệt mỏi.

*(Tên riêng người và địa danh luôn giữ nguyên tiếng Anh: `Baird`, `Sebestyen`, `Coureuse`, `Gargoyle`, `Zal`, `Elek`, `Cotton`, `Kanta`, `Arroyo`, `Daud`, `Hannan`, `Siyavong`, `Callisto`, `Ibrahim`, `Ancyra`, `Fikenhild`, `Eventide`, `Chicomoztoc`, `Kazeron`, `Kapteyn`, `Laicaille`, `Epiphany`, `Chalcedon`, `Astraia`, `Adonya`, `Jove`, `Coat`, `Sindria`, `Umbra`, `Volturn`, `Askonia`, `Galatia Academy`, `Janus Device`, `Ziggurat`, `Alpha Site`, `Kallichore Archive`, `Sentinel`, ...)*

---

## 5. Ba Mẫu Câu Lệnh Ngắn (Copy-Dán Chạy Từng 1–2 File Mỗi Lượt)

### Mẫu 1 — Dịch mới (`export/02_dich_moi/...`)
```text
Đọc PROMPT_FOR_CLOUD_AI.md và INDEX.json. Dịch mới sang tiếng Việt có dấu (UTF-8 NFC, không BOM, ngoặc thẳng ASCII ' ") cho file:
- export/02_dich_moi/3b_colony_crises/crisis_3b_001.json
Ghi kết quả JSON tối giản (KHÔNG lặp lại en/meta/highlights, giữ đủ 100% key, giữ nguyên $token, %s, %%, dòng OR, highlights, cấm dấu ':' trong mảng "o") vào đúng đường dẫn:
- import/02_dich_moi/3b_colony_crises/crisis_3b_001.json
Xong kiểm tra lại số key khớp 100% và báo kết quả ngắn gọn.
```

### Mẫu 2 — Thêm dấu / đánh bóng lại (`export/01_them_dau/...`)
```text
Đọc PROMPT_FOR_CLOUD_AI.md. Dựa vào en gốc để đặt dấu chính xác nghĩa (tránh từ đồng âm) cho file:
- export/01_them_dau/rules/rules_001.json
Ghi kết quả JSON tối giản (UTF-8 NFC không BOM, ngoặc thẳng ASCII ' ", KHÔNG lặp lại en/vi_old, giữ đủ 100% key, $token, %s, %%, dòng OR, highlights, cấm dấu ':' trong mảng "o") vào đúng đường dẫn:
- import/01_them_dau/rules/rules_001.json
Xong kiểm tra lại số key khớp 100% và báo kết quả ngắn gọn.
```

### Mẫu 3 — Trau chuốt bản dịch hiện tại (`export/03_trau_chuot/...`) — dành cho Claude
```text
Đọc PROMPT_FOR_CLOUD_AI.md và STYLE_BIBLE_TRAU_CHUOT.md. Trau chuốt văn phong tiếng Việt (giữ nguyên ý nghĩa, thuật ngữ, tên riêng, xưng hô theo Hiến pháp văn học, không kiểm duyệt lời thoại) cho file bản dịch hiện tại:
- export/03_trau_chuot/rules/rules_001.json
Quy tắc bắt buộc: chỉ sửa phần tiếng Việt dựa trên đối chiếu en gốc; giữ đủ 100% key; giữ nguyên $token, printf %s/%d/%%, đúng số dòng OR, nguyên văn highlights, đúng số phần tử opts; cấm dấu ':' trong nhãn lựa chọn "o"; mục nào đã tốt thì giữ nguyên chuỗi vi hiện tại. Ghi kết quả JSON tối giản (UTF-8 NFC không BOM, ngoặc thẳng ASCII ' ", KHÔNG lặp lại en/opts_en/highlights, mục thường là "id": "chuỗi", rule có lựa chọn là {"t":"...","o":[...]}) vào đúng đường dẫn:
- import/03_trau_chuot/rules/rules_001.json
Xong kiểm tra lại số key khớp 100%, soát token/printf/OR/highlights và báo cáo ngắn gọn các điểm đã trau chuốt.
```

*(Gợi ý thứ tự xử lý cho Claude: ưu tiên `rules/` và `askonia/` (hội thoại/cốt truyện), rồi `descriptions/`, `java_text_vi/`, `ui_vi/`, cuối cùng là `csv_data/`, `missions/`, `skins/`, `factions/`, `labels/`, `json_data/`, `codex/`.)*
