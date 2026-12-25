# Changelog 06: Reusable KiCad Audio STM32 Skill

## 1. Tóm tắt thay đổi & phân bổ theo mức độ ưu tiên
- **P1 (`claude-code`, Level 1 `--model sonnet --effort high`, session `39a3c916-93e0-41ab-b19f-885aef4923fd`)**: tạo mới `.agents/skills/kicad-audio-stm32/SKILL.md` (183 dòng, chuẩn UTF-8 không BOM) gồm:
  - YAML frontmatter hợp lệ (`name: kicad-audio-stm32`, `description` ngôi thứ ba nêu rõ trigger).
  - Mục 1: KiCad 9.0 Schematic Editing & Verification Playbook (Windows) — tool/library discovery (`D:\Kicad\bin\kicad-cli.exe`), lock-file guard (`~*.lck`), quy tắc sửa gia tăng in-place (không chạy lại script generator), quy tắc S-expression (`lib_symbols` prefix, UUIDv4, `instances` path, kiểm tra pad/pin `.kicad_mod`), phân biệt DNP (`on_board yes` vs `on_board no`), và lệnh ERC/netlist bắt buộc trên root `.kicad_sch`.
  - Mục 2: Quy tắc phần cứng `TLV320AIC3204IRHBR` — nguồn/LDO nội (`AVDD` 24, `DVDD` 29, `REF` 18, `LDO_SELECT` 30, `LDOIN/HPVDD` 26, ferrite bead `600R@100MHz` + `PWR_FLAG`), I2C `0x18` (`SPI_SELECT` 12 kéo `10k` xuống `GND`, pull-up `4.7k`/`10k`, trở damping I2S `27R`), jack 3.5mm 4 chân `PJ320D` (`AudioJack4`, `T/R1/R2/S`, nối `R2+S` xuống `GND`), bẫy `MIC_IN` + sơ đồ ASCII Stereo 2 kênh bias riêng (`2.2uF`, `fc ≈ 7.2 Hz`) + tùy chọn Mono pseudo-differential, và bảng so sánh `HPL/HPR` (`220uF` + `10k`, không `100R`) với `LOL/LOR` (`10uF` + `47k` + `100R`).
  - Mục 3: Checklist tích hợp `STM32F411` (`VCAP1 = 4.7uF`, `BOOT0`/`NRST = 10k`, thạch anh `8 MHz` với `PLLM=4/PLLN=96/PLLP=2/PLLQ=4` → USB `48.000 MHz` và `PLLI2SM=4/PLLI2SN=129/PLLI2SR=3/I2SDIV=3/ODD=1` → `47,991 Hz`, sai số `0.018%`), full-duplex I2S đồng bộ cho lock-in/Goertzel.
  - Mục 4: Checklist Pre-BOM & Review (rà giá trị dải kiểu `100-220`, `endpoint_off_grid`, đối chiếu datasheet footprint `PJ320D`, điện áp tụ `220uF` ≥ 6.3V/10V) và hướng dẫn 3 bước tái sử dụng.
- **P2 (`command-code`, Level 1 `reflection/beam-contributor:free`)**: chạy Git Pre-Flight Check (`main`, `0 ahead, 0 behind`) và ghi file changelog này.

## 2. Danh sách file đã tạo
- `.agents/skills/kicad-audio-stm32/SKILL.md`
- `.tmp/06_reusable_kicad_audio_skill.md`
- `.tmp/06_edited_reusable_kicad_audio_skill.md`
- Không chạm: toàn bộ file `.kicad_sch`, `.kicad_pro`, `.kicad_pcb`, `README.md`, `.tmp/01..05_*`, `~/.gemini/`.

## 3. Lệnh kiểm tra & kết quả thực tế
- `git status --porcelain`: xác nhận chỉ thêm mới `.agents/` và `.tmp/06_*` (các thay đổi KiCad có sẵn từ trước khi chạy Plan 06 không bị động tới).
- Orchestrator đã đọc toàn bộ `.agents/skills/kicad-audio-stm32/SKILL.md` (183 dòng), kiểm tra YAML frontmatter, đánh số mục `1`–`4`, tham chiếu chéo (`§1.2`, `§1.5`, `§1.6`, `§2`, `§4`) và kiểm toán lại phép tính clock (`192 MHz`, `48.000 MHz`, `258 MHz`, `86 MHz`, `47,991 Hz`, `0.018%`) + tần số cắt (`7.23 Hz`, `33.86 Hz`).

## 4. Đề xuất / lưu ý / bước tiếp theo
- Khi mở chat mới ngay trong repo `sound_sensor`, Antigravity tự động nhận diện `.agents/skills/kicad-audio-stm32/SKILL.md`.
- Khi mang sang dự án KiCad khác: copy thư mục `.agents/skills/kicad-audio-stm32/` sang `<dự_án_mới>\.agents\skills\kicad-audio-stm32\` hoặc copy vào `C:\Users\ADMIN\.gemini\config\skills\kicad-audio-stm32\` để dùng toàn cục cho mọi dự án trên máy.
- Lưu ý: nếu bạn đang mở KiCad (`~sound_sensor.kicad_sch.lck` đang tồn tại), skill cũng nhắc agent phải dừng lại và hỏi trước khi sửa schematic.
