<div align="center">

# Starsector Việt Hóa (`VietHoa`)

**Bản mod Việt hóa có dấu toàn diện cho Starsector `0.98.5a-RC10`**

[![Starsector](https://img.shields.io/badge/Starsector-0.98.5a--RC10-00a8e8?style=flat-square)](https://fractalsoftworks.com/)
[![Release](https://img.shields.io/badge/Release-v1.0.0-2ea44f?style=flat-square)](https://github.com/CodeToiLam/starsector-viet-hoa/releases/tag/v1.0.0)
[![Encoding](https://img.shields.io/badge/Encoding-UTF--8%20NFC-orange?style=flat-square)](#%C4%91i%E1%BB%83m-n%E1%BB%95i-b%E1%BA%ADt-k%E1%BB%B9-thu%E1%BA%ADt)
[![Dependency](https://img.shields.io/badge/Requires-PatchLib%201.1.2%2B-blueviolet?style=flat-square)](#c%C3%A0i-%C4%91%E1%BA%B7t-nhanh)

*Tự sinh 25 bộ font bitmap tiếng Việt sắc nét · Phủ trọn cốt truyện, giao diện, thuộc địa & lore · An toàn, không đụng file game gốc*

[Tải bản v1.0.0](https://github.com/CodeToiLam/starsector-viet-hoa/releases/latest) · [Hướng dẫn cài đặt](#cài-đặt-nhanh) · [Độ phủ dịch thuật](#độ-phủ-việt-hóa-v100) · [Đóng góp](#đóng-góp--trau-chuốt-bản-dịch) · [Lịch sử phiên bản](CHANGELOG.md)

</div>

---

## Giới thiệu

**VietHoa** là bản mod Việt hóa **tiếng Việt có dấu (UTF-8 NFC)** dành cho **Starsector 0.98.5a-RC10**, hướng tới văn phong viễn tưởng quân sự mạch lạc, tự nhiên và giữ nguyên độ gai góc nguyên bản của game.

Bản dịch theo định hướng chuẩn cộng đồng (tương tự bản Hàn/Trung): **giữ nguyên tiếng Anh** cho tên riêng tàu, vũ khí, phe phái, nhân vật, địa danh và các thuật ngữ chiến đấu cốt lõi (`Flux`, `CR`, `OP`, `DP`, `Phase`, `Overload`...) để người chơi dễ tra cứu wiki/diễn đàn, đồng thời Việt hóa trọn vẹn giao diện, hội thoại, nhiệm vụ, thuộc địa và lore.

## Cài đặt nhanh

> **Yêu cầu bắt buộc**
> - **Starsector `0.98.5a-RC10`**
> - **[PatchLib](https://fractalsoftworks.com/forum/index.php?topic=25868.0) `1.1.2+`** *(mod phụ thuộc dùng để hook chữ UI cứng trong Java mà không sửa file game gốc)*

1. Tải file **`VietHoa-v1.0.0.zip`** tại trang [Releases](https://github.com/CodeToiLam/starsector-viet-hoa/releases/latest).
2. Giải nén thư mục **`VietHoa/`** vào thư mục `mods/` của game (ví dụ: `D:\Game\Starsector\mods\VietHoa\mod_info.json`).
   *(Đảm bảo không cài lồng 2 lớp thư mục `VietHoa\VietHoa\` và xóa bản mod Việt hóa cũ nếu có.)*
3. Mở Starsector Launcher → mục **Mods** → tick bật cả **`PatchLib`** và **`VietHoa`**, sau đó nhấn **Play**.

## Độ phủ Việt hóa (v1.0.0)

| Nhóm nội dung | File chính | Độ phủ |
| :--- | :--- | :---: |
| **Cốt truyện chính & Sự kiện** | `data/campaign/rules.csv` | **9,424 / 9,424** rule |
| **Sindrian Diktat (*The Usurpers*)** | `data/campaign/rules/askoniaCrisis2.csv` | **4,871 / 4,871** rule |
| **Lore tàu, vũ khí, hành tinh, địa điểm** | `data/strings/descriptions.csv` | **772 / 772** mục |
| **Giao diện & HUD (UI hook)** | `data/strings/ui_vi.json` | **1,067** exact / **29** patterns |
| **Tooltip, Kỹ năng, Sự kiện Java** | `data/strings/java_text_vi.json` | **3,423** exact / **488** patterns |
| **Hệ thống tàu** | `data/shipsystems/ship_systems.csv` | **63 / 63** |
| **Hullmod / Kỹ năng / Năng lực** | `hull_mods.csv`, `skill_data.csv`, `abilities.csv` | **132** / **54** / **13** |
| **Skin tàu** | `data/hulls/skins/*.skin` | **66 / 66** |
| **Nhiệm vụ mô phỏng** | `data/missions/*` | **16 / 16** nhiệm vụ |
| **Cấp bậc & Loại hạm đội phe phái** | `data/world/factions/*` | **17** file |
| **Kinh tế, Thuộc địa, Báo cáo, Khác** | `industries`, `market_conditions`, `commodities`, `special_items`, `submarkets`, `reports`, `personalities`, `aptitude_data`, `weapon_data`, `wing_data`, `ship_data`, `planets`, `channels`, `custom_entities` | Đã phủ kín |
| **Mẹo tải game & Hệ thống** | `strings.json`, `tooltips.json`, `tips.json` | **54** mẹo + **100%** chuỗi hệ thống |
| **Codex (*Spacer's Manual*)** | `data/codex/*.txt` | **3 / 3** file |
| **Bộ font tiếng Việt** | `graphics/fonts/*.fnt` + `*.png` | **25 / 25** font bitmap |

> Đợt trau chuốt văn học (`03_trau_chuot`) hiện đã hợp nhất **363 / 592** file (**1,800** mục cải thiện trong `rules.csv`, `askoniaCrisis2.csv`, `missions/`, `factions/`, `descriptions.csv`, `java_text_vi.json`).

## Điểm nổi bật kỹ thuật

- **Không sửa `starsector-core`**: Mọi thay đổi đều đóng gói gọn trong thư mục mod và hoạt động qua **PatchLib** — gỡ mod là game quay về tiếng Anh nguyên bản.
- **25 bộ font bitmap tự sinh** từ `Segoe UI` & `Segoe UI Bold` (kênh RGB thuần trắng `255,255,255` + Alpha) giúp hiển thị sắc nét, không viền đen khi game tô màu chữ; phủ đủ **134/134** ký tự tiếng Việt chuẩn NFC (tập giao chung **267** glyph).
- **Hiệu năng cao**: `VietHoaTranslator` dùng cache Hit/Miss có giới hạn (`8,192` mục), tách riêng luồng UI nhẹ (`translate`) và luồng tooltip/hội thoại (`translateRich`), cùng **100%** bộ lọc tiền tố `requiredPrefix`/`anchor` cho toàn bộ `29 + 488` mẫu regex (`< 0.8 ms` cho 10,000 lần gọi đã cache).
- **An toàn ranh giới 1 MiB UTF-8**: Tự động căn chỉnh bằng comment an toàn để `LoadingUtils` của Starsector không cắt đôi ký tự đa byte trên `rules.csv` (`4.61 MiB`) và `askoniaCrisis2.csv` (`2.17 MiB`).
- **Tối ưu đa mod**: Toàn bộ 10 hook PatchLib đều bọc `try-catch` và kiểm tra null; `LabelPatch` tự động bỏ qua `TextFieldAPI` để không bao giờ sửa chuỗi người chơi gõ vào ô nhập liệu.

## Quy ước thuật ngữ

| Giữ nguyên tiếng Anh | Việt hóa chuẩn |
| :--- | :--- |
| `Flux`, `hard Flux`, `soft Flux`, `Overload`, `Vent`, `CR`, `DP`, `OP`, `PD`, `EMP`, `ECM`, `Phase`, `Burn`, `S-mod`, `D-mod` | `Fleet` → **Hạm đội** · `Ship` → **Tàu / Chiến hạm** · `Officer` → **Sĩ quan** |
| `Hyperspace`, `Domain`, `Sector`, `Core Worlds`, `Collapse`, `Credits`, `AI Core`, `Gate Hauler`, `High Hegemon`, `N-space` | `Crew` → **Thủy thủ** · `Marine` → **Thủy quân** · `Supplies` → **Vật tư** · `Fuel` → **Nhiên liệu** |
| Tên phe (`Hegemony`, `Tri-Tachyon`, `Persean League`, `Sindrian Diktat`, `Luddic Church`, `Luddic Path`, `Pirates`, `Remnant`...) | `Supreme Executor` → **Chấp chính Tối cao** · `Lion's Guard` → **Cận vệ Sư tử** · `Knights of Ludd` → **Hiệp sĩ Ludd** |
| Tên riêng tàu (`hullName`), vũ khí (`weapon_data.csv` `name`), cấu hình `.variant`, nhân vật, hành tinh, nhãn GL `HULL`/`FLUX` | `Privateer` (`mercPrivateer`) → **Tàu lùng** · `Slipstream` → **sóng trượt** · `pirate(s)` → **hải tặc** |

## Tương thích & Câu hỏi thường gặp

- **Có dùng được cho file save đang chơi dở không?**
  Có. Mod chỉ thay đổi văn bản hiển thị và font chữ, không thay đổi logic save. Tuy nhiên vẫn nên sao lưu save trước khi cài/gỡ mod.
- **Có chơi chung được với `LunaLib`, `LazyLib`, `MagicLib`, `GraphicsLib`, `Stelnet`, `SpeedUp`, `Nexerelin` không?**
  Mod không ghi đè khóa của `LunaLib` hay `Version Checker` và đã kiểm định sạch với bộ thư viện phổ biến (`PatchLib`, `LunaLib`, `LazyLib`, `MagicLib`, `GraphicsLib`, `Stelnet`, `SpeedUp`, `RefitFilters`, `Combat Chatter`, `DetailedCombatResults`). Với các mod thêm cốt truyện riêng, nội dung mod đó sẽ hiển thị tiếng Anh bình thường.
- **Tại sao cửa sổ Launcher (chọn mod, RAM, Play) vẫn là tiếng Anh?**
  `StarfarerLauncher` chạy *trước* khi game nạp mod và PatchLib, nên mod không thể can thiệp vào giao diện Launcher mà không sửa file JAR gốc của game.
- **Gặp lỗi hoặc muốn báo câu dịch chưa ổn?**
  Mở [GitHub Issues](https://github.com/CodeToiLam/starsector-viet-hoa/issues), đính kèm ảnh chụp màn hình hoặc đoạn `ERROR`/`Exception` trong `starsector-core/starsector.log`.

## Đóng góp & Trau chuốt bản dịch

Repo này đồng thời lưu trữ bộ công cụ chia nhỏ JSON phục vụ cộng đồng dịch thuật và trau chuốt câu chữ:

```text
starsector-viet-hoa/
├── mod_info.json, VietHoa.version   # Metadata mod & Version Checker
├── data/, graphics/, jars/, src/    # Toàn bộ file mod chạy được & mã nguồn Java
├── export/03_trau_chuot/            # 592 file JSON (EN + VI) để biên tập câu chữ
├── import/03_trau_chuot/            # Nơi đặt kết quả đã trau chuốt (đã xong 363/592)
├── import_from_external.py          # Script kiểm tra & gộp bản dịch an toàn
├── PROMPT_FOR_CLOUD_AI.md           # Hướng dẫn định dạng & quy tắc kỹ thuật
└── STYLE_BIBLE_TRAU_CHUOT.md        # Quy chuẩn văn phong & xưng hô nhân vật
```

Quy trình đóng góp nhanh:
1. Fork repo và chỉnh sửa các file JSON tương ứng từ `export/03_trau_chuot/` sang `import/03_trau_chuot/` (tuân thủ `PROMPT_FOR_CLOUD_AI.md` và `STYLE_BIBLE_TRAU_CHUOT.md`).
2. Kiểm tra trước khi mở Pull Request:
   ```powershell
   python import_from_external.py --dry-run --only 03_trau_chuot
   ```
3. Với người đóng góp mã nguồn Java, biên dịch lại `jars/VietHoaMoTa.jar` bằng JDK 17 đi kèm Starsector với `-encoding UTF-8 -implicit:none -processor patchlib.api.processor.PatchLibProcessor`.

> [!NOTE]
> Lưu ý kỹ thuật khi clone/chỉnh sửa: repo đã cấu hình `.gitattributes` để giữ line ending `LF` nhằm bảo toàn an toàn ranh giới `1 MiB` UTF-8 của Starsector. **Không** lưu file `.csv`/`.json` có UTF-8 BOM.

## Ghi công & Giấy phép

- **Starsector** thuộc bản quyền của [Fractal Softworks](https://fractalsoftworks.com/). Bản mod này là dự án cộng đồng phi thương mại và không phân phối kèm bất kỳ file nhị phân gốc nào của game.
- Sử dụng **[PatchLib](https://fractalsoftworks.com/forum/index.php?topic=25868.0)** của Lukas04 để hook văn bản UI an toàn.
- Duy trì và phát hành bởi [@CodeToiLam](https://github.com/CodeToiLam).
