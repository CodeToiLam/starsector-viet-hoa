# HIẾN PHÁP BIÊN TẬP VĂN HỌC — TRAU CHUỐT BẢN DỊCH HIỆN TẠI (v3.5.0)

Tài liệu này là **kim chỉ nam bắt buộc** khi trau chuốt bản dịch hiện tại trong `export/03_trau_chuot/` (Claude, Gemini, GPT...). Đọc kèm `PROMPT_FOR_CLOUD_AI.md`.

## 0. Quy trình làm việc chuẩn với repo `starsector-viet-hoa`

- Đọc file gốc trong `export/03_trau_chuot/<nhóm>/<tên>.json` (mỗi mục có `en` gốc + `vi` hiện tại; rule có thể có thêm `opts_en`, `opts_vi`, `highlights`).
- Ghi kết quả vào **đúng đường dẫn tương đối** trong `import/03_trau_chuot/<nhóm>/<tên>.json`, định dạng JSON tối giản:
  - Mục thường (không phải rule có lựa chọn): `"<id>": "<chuỗi tiếng Việt đã trau chuốt>"`.
  - Rule có lựa chọn (`opts_en`/`opts_vi`): `"<id>": { "t": "<văn bản đã trau chuốt>", "o": ["<nhãn 0>", "..."] }`; nếu mục chỉ có `opts_vi` mà không có văn bản thì có thể ghi `{ "o": [...] }`.
  - Mục nào đã đạt chuẩn thì **giữ nguyên chuỗi `vi` hiện tại** (vẫn phải ghi đủ key trong file import).
- **BẮT BUỘC đủ 100% key** của file export tương ứng (không dùng `...`, không bỏ mục, không thêm key lạ).
- Chỉ ghi **UTF-8 KHÔNG BOM**, **Unicode NFC**; ngoặc thẳng ASCII `'`, `"`; gạch ngang ASCII `-` (tuyệt đối không dùng ngoặc cong, `–`, `—`).
- Không sửa `en`/`opts_en`/`highlights`, chỉ sửa phần tiếng Việt.

## 1. An toàn kỹ thuật (TUYỆT ĐỐI KHÔNG VI PHẠM)

- **Biến định dạng printf** (`%s`, `%d`, `%.1f`, `%%`, ...): giữ **CHÍNH XÁC** số lượng, kiểu, thứ tự.
- **Biến động `$token`**: giữ nguyên chính tả và viết hoa/thường (`$market` khác `$Market`, `$playerName`, `$shipOrFleet`, `$credits`, ...). **CẤM** thêm bất kỳ `$token` nào không có trong bản gốc vanilla. Chỉ được lược bỏ đại từ/mạo từ thuần tiếng Anh khi câu tiếng Việt tự nhiên hơn: `$aOrAn`, `$AOrAn`, `$heOrShe`, `$HeOrShe`, `$himOrHer`, `$HimOrHer`, `$hisOrHer`, `$HisOrHer`, `$himOrHerself`, `$bcb_target*`, `$gaFC_KBA*`, `$gaOp_leader*`, `$gaTJ_*`, `$gaVIP_VIPhisOrHer`.
- **Dòng tách biến thể `OR`**: giữ nguyên **CHÍNH XÁC số lượng** dòng đứng độc lập là `OR`.
- **Không đặt dấu hai chấm `:` trong nhãn lựa chọn (`o`)**: Starsector tách cột `options` bằng `String.split(":")`; thay bằng `-`, `,` hoặc `( )`. Giữ đúng **số phần tử** của `o` bằng `opts_en`/`opts_vi`.
- **Highlight**: nếu mục có `highlights`, phải giữ nguyên văn từng chuỗi trong bản dịch (nếu không sẽ mất màu nhấn mạnh trong game). Với `SHIP_SYSTEM::text*` trong `descriptions.csv`, giữ nguyên đúng cặp ngoặc `{{...}}` quanh thông số/từ khóa (ví dụ `{{100%}}`, `{{200 High Explosive}}`).
- **Nhãn UI (`ui_vi`)**: ngắn gọn xấp xỉ độ dài tiếng Anh để không tràn nút/tab. Không dịch các khóa logic/ID nội bộ.
- **Số liệu**: giữ phân cách hàng nghìn bằng dấu phẩy chuẩn Starsector (`10,000`, `500,000`, KHÔNG dùng `10.000`).
- **Thuật ngữ chuẩn**: `Chấp chính Tối cao` (cấm `Đấng Chấp chính Tối cao`), `High Hegemon`, `Cận vệ Sư tử`, `Hiệp sĩ Ludd`, `Core Worlds`, `Gate Hauler`, `sóng trượt`, `màng trường động cơ`, `N-space`, `AI Core`, `Credits`, `Flux`, `Phase`, `Overload`, `Shield`, `Armor`, `Hull`, `CR`, `DP`, `OP`, `S-mod`, `D-mod`, `Hyperspace`, `Domain`, `Sector`, `hải tặc` (không dùng `cướp biển`), `ma túy` (không nói giảm nói tránh), `Nội tạng thu hoạch`, `thủy thủ`, `thủy quân`, `vật tư`, `nhiên liệu`, `hàng hóa`, `thuộc địa`, `hạm đội`. Không kiểm duyệt chửi thề, bạo lực, đe dọa hay mỉa mai cay độc.

## 2. Hiến pháp xưng hô (khóa cứng)

- **CẤM dùng `"anh"` cho người chơi** (vì nhân vật có thể là nữ), trừ khi bản gốc tiếng Anh gắn biến giới tính `$playerSirOrMadam`/`$manOrWoman`. Dùng trung tính: `thuyền trưởng`, `ngài`, `cậu`, `ngươi`, `mày` tùy vai.
- **CẤM tuyệt đối cặp xưng hô quái thai `tôi - ngươi`**.
- **Theo từng nhân vật / phe**:
  1. **Baird & Coureuse**: `tôi - thuyền trưởng` *(Baird sắc lạnh, quyền uy, gọn gàng; Coureuse cứng cỏi, thực dụng, thẳng thắn; xóa sạch `anh`/`bạn` nhảy ngôi)*.
  2. **Gargoyle**: `tôi - thuyền trưởng / anh bạn / cậu` *(lém lỉnh, nhây, mỉa mai sắc như dao; xóa sạch `tôi - ngươi`)*.
  3. **Sư huynh Cotton**: `tôi/ta - ngài / thưa thuyền trưởng` *(chú ý phân biệt `chúng tôi` vs `chúng ta`; giọng Kinh Thánh cổ kính rợn người, bỏ giọng bồi bàn kiểu "xin được phục vụ")*.
  4. **Kanta**: `ta - ngươi` hoặc `tao - mày` *(uy áp điên loạn; xóa sạch `tôi - bạn` và `cậu`)*.
  5. **Baikal Daud & Sĩ quan Hegemony**: Daud `tôi - thuyền trưởng / ngài`; sĩ quan cấp dưới (như Rivas, thiếu úy) bắt buộc gọi người chơi là `ngài / thưa thuyền trưởng` (xóa sạch `tôi - bạn` trong lời thoại trực tiếp).
  6. **Reynard Hannan & Arroyo**: `tôi - ngài / thuyền trưởng` *(Hannan: quý tộc đạo đức giả trơn tuột; Arroyo: tư bản lịch thiệp bóng bẩy - dẹp loạn `anh`/`cậu`/`bạn`)*.
  7. **Askonia (Andrada, Macario, Dolos, Hyder, Inesis)**: `tôi - ngài / thuyền trưởng` *(quan chức độc tài giả tạo/âm mưu)* hoặc `ta - ngươi` khi lật mặt. **Xóa sạch `tôi - bạn`!**
  8. **Luddic Church / Path**: trang nghiêm cổ điển (`ta/chúng tôi - ngài / kẻ lữ hành / ngươi`), xóa sạch `tôi - bạn` hiện đại.
  9. **Hải tặc thù địch (`gaDataPirateConv*` & lời đe dọa)**: `bọn tao - mày / lũ chúng mày` hoặc `ta - ngươi`, xóa sạch `bọn tôi - bạn` lịch sự!
  10. **Các nhân vật khác**: theo tính cách gốc (Zal ấm áp thận trọng; Sebestyen lịch sự hơi lúng túng; Elek tự phụ cầu kỳ; Siyavong lạnh lùng kiệm lời; Callisto kỳ cựu ngang tàng; Caspian Sang/Nerie quý tộc Eventide kiêu ngạo). Tên riêng người/địa danh giữ nguyên tiếng Anh.

## 3. Diệt dịch Tây & nâng chuẩn "11/10 Absolute Cinema"

- **Diệt sạch**: `bị ... bởi`, `được ... bởi` (chuyển sang câu chủ động!), `thứ mà`, `người mà`, `nơi mà`, `điều mà`, `Điều đó đưa chúng ta đến...`, `tổ chức một phản ứng...`, `Sự chú ý của bạn...`, lặp `thực sự`, lặp đại từ đầu câu, câu dài > 55 từ (tách thành 2-3 vế ngắn, giàu nhịp điệu). Tránh lối bám chữ: `một cách [tính từ]`, `được thiết kế để`, `được sử dụng để`, `cung cấp một`, `mang lại một`, `tạo ra một`.
- **Mức chuẩn bắt buộc tham chiếu**:
  - **Gargoyle (hài sắc)**: *"Đời tôi mà phải 'đi làm' dù chỉ một ngày, làm ơn đá thẳng tôi ra khỏi khoang giảm áp - rồi tống luôn cái khoang đó xuống hố đen cho khuất mắt."*
  - **Cotton (rợn cổ điển)**: *"hoài thai từ tử cung lòng tham của Tri-Tachyon"*, *"thói chọc ngoáy vào những chốn bàn tay phàm trần tuyệt đối không được phép bén mảng"*.
  - **Kanta (uy áp điện ảnh)**: *"Ngự trên hết thảy là bóng hình phì phò, rền rĩ của Lãnh chúa Jorien Kanta - giờ đây sắt thép đã lấn át cả máu thịt."*
  - **Askonia (châm biếm sắc lạnh)**: *"lắp lên gương mặt nụ cười nhã nhặn như lập trình sẵn... hẳn ngài tìm đến đây là để bàn cách giáng trả màn vu khống trơ trẽn của Macario."*
  - **Kinh dị vũ trụ**: *"Tâm trí bạn bỗng lơ đãng khi một dư âm mơ hồ tựa tiếng nhạc từ cõi xa xăm len lỏi vào đầu - như có cả một dàn hợp xướng đang ngân vang tận phương trời nào, bị cơn gió vô tình thổi vẳng lại."* / *"Ánh sáng lạnh toát choán kín màn hình, cắt ngọt qua màn đêm đặc quánh của vực thẳm Hyperspace."*

## 4. Thứ tự ưu tiên gợi ý khi trau chuốt

1. `export/03_trau_chuot/rules/` + `askonia/` — hội thoại, cốt truyện, nhân vật (hiệu quả văn học cao nhất; chú ý `highlights`, `opts_en`, `$token`, `OR`).
2. `export/03_trau_chuot/descriptions/` — mô tả vũ khí, hệ thống tàu, lore (`{{...}}` highlight).
3. `export/03_trau_chuot/java_text_vi/` + `ui_vi/` — hội thoại Java, tên kỹ năng, năng lực; UI phải ngắn gọn.
4. `csv_data/`, `missions/`, `skins/`, `factions/`, `labels/`, `json_data/`, `codex/` — văn bản phụ, tooltip, tên riêng.
