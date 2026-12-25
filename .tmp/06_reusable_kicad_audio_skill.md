# Plan 06: Đóng gói kinh nghiệm KiCad 9.0 + `TLV320AIC3204` + `STM32F411` thành Antigravity Skill tái sử dụng

## Objective
Tạo file Antigravity Workspace Skill chuẩn tại `.agents/skills/kicad-audio-stm32/SKILL.md` để tổng hợp toàn bộ kỹ thuật, quy trình kiểm chứng, bẫy phần cứng và checklist đã rút ra từ dự án `sound_sensor`, giúp tái sử dụng trực tiếp trong các cuộc chat mới và dự án mới mà không phải hỏi lại từ đầu.

## Verified Context
- Workspace: `d:\Project_Kicad\sound_sensor`
- Chuẩn Antigravity Workspace Skill (xác minh từ `agy-customizations/SKILL.md` & `docs/skills.md`):
  - Đường dẫn: `.agents/skills/<skill_name>/SKILL.md`
  - YAML frontmatter bắt buộc: `name` (lowercase hyphenated: `kicad-audio-stm32`) và `description` (ngôi thứ ba, nêu rõ **làm gì** và **khi nào kích hoạt**).
  - Ngắn gọn, có cấu trúc rõ ràng, dễ quét (progressive disclosure), không lặp lại kiến thức lập trình chung chung, có bước xác minh cụ thể.
- KiCad 9.0 verified environment trên máy Windows này:
  - CLI: `D:\Kicad\bin\kicad-cli.exe` (fallback: `C:\Program Files\KiCad\9.0\bin\kicad-cli.exe`)
  - Symbols: `D:\Kicad\share\kicad\symbols\`
  - Footprints: `D:\Kicad\share\kicad\footprints\`
- Các kết quả & bài học đã xác minh thực tế qua Plans 02–05:
  - `sound_sensor/codec.kicad_sch`: `TLV320AIC3204IRHBR`, `Connector_Audio:AudioJack4` (`Jack_3.5mm_PJ320D_Horizontal`), `Connector_PinHeader_2.54mm:PinHeader_1x03_P2.54mm_Vertical`, `Device:FerriteBead` (`600R@100MHz`), `Device:C_Polarized` (`220uF`, `CP_Elec_6.3x5.4`), `R_0603_1608Metric`, `C_0603_1608Metric`, `L_0603_1608Metric`.
  - `sound_sensor/mcu.kicad_sch`: `STM32F411CCUx`, `VCAP1 = 4.7uF` (sửa từ `22pF`), `BOOT0 = 10k`, `NRST = 10k`, `Y1 = 8MHz` (sửa từ `25MHz`).
  - Lỗi thực tế từng gặp và đã xử lý:
    1. `J3.T` nối tắt với `J3.R` ở cổng Mono → chập xuống `GND` khi cắm phích TS 2 cực.
    2. `MIC_L` nối nhầm vào tụ lọc `C25 (10uF→GND)` → ngắn mạch AC tín hiệu mic xuống mass.
    3. `MIC_R` chạm `GND` và thiếu trở kéo `MICBIAS`.
    4. Dùng tụ `0.47uF` (`474`) ở đầu vào `10kΩ` → suy hao tần số `20 Hz` (`f_c ≈ 34 Hz`); dùng `2.2uF` (`f_c ≈ 7.2 Hz`).
    5. Dùng `LOL/LOR` (trở kháng cao ≥ 10 kΩ) cho tải loa nhỏ/màng silicon trở kháng thấp thay vì `HPL/HPR` (`220uF` + `10k`).
    6. Ghi giá trị dải `"100-220"` trên `R1` chưa chốt 1 giá trị cụ thể cho BOM.
    7. `endpoint_off_grid` trên lưới nửa bước `0.635mm` (`25 mil`) khi kéo tay trong KiCad.
    8. `on_board no` làm `sch export netlist` ẩn hoàn toàn linh kiện DNP khỏi PCB netlist (khác với `on_board yes` + `dnp yes` để giữ pad trên PCB).
    9. Chạy `kicad-cli sch erc` / `export netlist` trên child sheet đơn lẻ gây báo giả `wire_dangling` / `lib_symbol_issues` → luôn chạy trên **root `.kicad_sch`**.
    10. Khi người dùng đã chỉnh sửa tay file `.kicad_sch` trong KiCad, tuyệt đối KHÔNG chạy lại script generator ghi đè → chỉ patch gia tăng in-place.

## Allowed Files (Scope Lock)
- **[P1: claude-code]**: `d:\Project_Kicad\sound_sensor\.agents\skills\kicad-audio-stm32\SKILL.md` (duy nhất file này).
- **Do NOT touch:** bất kỳ file `.kicad_sch`, `.kicad_pro`, `.kicad_pcb`, `README.md`, `.tmp/01..05_*`, `.tmp/p1/*`, hay thư mục `C:\Users\ADMIN\.gemini\`.

## Constraints
- Zero hallucination: chỉ đưa vào các đường dẫn, tham số, mã linh kiện, footprint, công thức và lệnh đã kiểm chứng.
- Anti-slop: ngắn gọn, thực chiến, dạng checklist/bảng/code snippet dễ quét; không viết lan man.
- No `git commit`, `git push`, `git reset --hard`, `git clean -fd`.
- Giữ nguyên toàn bộ artifacts trong `.tmp/`.

## Atomic Tasks
- [ ] **[P1: claude-code | Level 1 (`--model sonnet --effort high`)]** Tạo `d:\Project_Kicad\sound_sensor\.agents\skills\kicad-audio-stm32\SKILL.md` đầy đủ 5 phần:
  1. YAML frontmatter chuẩn (`name: kicad-audio-stm32`, `description:` ngôi thứ ba nêu rõ trigger).
  2. KiCad 9.0 Schematic Editing & Verification Playbook (Windows) — gồm tool discovery, lock guard, quy tắc patch in-place, S-expression rules, DNP vs exclude-from-PCB, và lệnh verification bắt buộc trên root `.kicad_sch`.
  3. Audio Codec (`TLV320AIC3204`) Hardware Design Rules — nguồn/LDO/decoupling/FB, I2C lock `0x18` + pull-up + I2S damping `27R`, `PJ320D` (`AudioJack4`), bẫy & topology `MIC_IN` (Stereo 2 kênh bias riêng vs Mono pseudo-differential DNP), và `SPEAKER_OUT (HPL/HPR)` vs `LINE_OUT (LOL/LOR)` cho dải `20 Hz – 20 kHz`.
  4. `STM32F411` Audio Integration Checklist — `VCAP1 = 4.7uF`, `BOOT0`/`NRST = 10k`, thạch anh `8 MHz` (`PLLM=4, PLLN=96, PLLP=2, PLLQ=4` cho USB `48.000 MHz`; `PLLI2SM=4, PLLI2SN=129, PLLI2SR=3, I2SDIV=3, ODD=1` → `47,991 Hz`, sai số `0.018%`), full-duplex I2S đồng bộ cho lock-in/Goertzel.
  5. Pre-BOM / Review Checklist — kiểm tra giá trị dải (`"100-220"`), `endpoint_off_grid`, đối chiếu footprint pad `PJ320D` với linh kiện thật mua về, và bước xác minh trước khi bàn giao.

## Verification Checklist
- File `d:\Project_Kicad\sound_sensor\.agents\skills\kicad-audio-stm32\SKILL.md` tồn tại, UTF-8 sạch.
- YAML frontmatter hợp lệ (`name: kicad-audio-stm32`, có `description` ngôi thứ ba).
- `git status --porcelain` xác nhận chỉ tạo mới `.agents/skills/kicad-audio-stm32/SKILL.md` và `.tmp/06_*` (không chạm bất kỳ file `.kicad_*` hay file cũ nào).
- Nội dung ngắn gọn, chính xác, bao phủ đầy đủ 5 phần và không bịa thông số.
