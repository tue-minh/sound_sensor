# Changelog — SWD & Ideal Diode ORing Headers (Plan 09)

## 1. Tóm tắt thay đổi & phân bổ theo mức độ ưu tiên (P1 claude-code vs P2 command-code)

- **P2 (command-code Level 2, deepseek/deepseek-v4.1-flash, --effort high)** thực hiện bước **Git Pre-Flight (Level 1 free)** và **pre-extract thư viện raw KiCad 9** (`ext_dmg.txt`, `ext_bjt.txt`, `ext_R.txt`, `ext_FLG.txt`); chạm max-turns 2 lần nên escalate `power.kicad_sch` và `codec.kicad_sch` lên P1 theo đúng quy tắc `/team-orchestrator`.
- **P1 (claude-code Level 1, sonnet, --effort high, session `6805f089-90e9-4cb5-9c4f-d5ec367b8f4b`)** hoàn tất cả 4 file:
  - `sound_sensor/mcu.kicad_sch` (nâng giấy A5 → A4): sửa dây hở 1.27 mm ở BOOT0 ((142.875,42.545) → (144.145,42.545) + junction), gán footprint `PinHeader_1x02_P2.54mm_Vertical` cho J2; thêm **J5 (SWD, Conn_01x04, PinHeader_1x04_P2.54mm_Vertical)** gồm `3v3_swd`, `SWD_IO`, `SWD_CLK`, `GND`; xóa 21 cờ `no_connect` trên U2 và gắn nhãn local chia đôi ra 2 hàng rào 2x6 (J6 MCU_LEFT, J7 MCU_RIGHT, `PinHeader_2x06_P2.54mm_Vertical`); thêm `#PWR040..#PWR042`.
  - `sound_sensor/sound_sensor.kicad_sch`: thêm sheet pin `3v3_swd` (bidirectional) tại y = 48.26 trên mcu (x = 101.6) và power (x = 81.915), nối bằng 1 dây ngang thẳng nằm giữa `3v3_analog` (46.355) và `3v3_sys` (50.165); giữ nguyên 8 đường codec ↔ mcu từ Plan 08.
  - `sound_sensor/power.kicad_sch` (nâng giấy A5 → A4): nhúng symbol phẳng (0 extends) `Transistor_FET:DMG2301L` (Q1, Q4 = SI2301, SOT-23), `Transistor_BJT:SS8550` (Q2, Q3, Q5, Q6 = SS8550, SOT-23), `Device:R` (R26..R29 = 10k, `R_0603_1608Metric`), `power:PWR_FLAG`; tách U3.2 + C24.2 thành `3v3_ldo`; thêm hierarchical_label `3v3_swd`; dựng 2 nhánh Ideal Diode ORing + chống ngược cực (`3v3_ldo` → `3v3_sys` và `3v3_swd` → `3v3_sys`); thêm C30 (10uF, `C_0603_1608Metric`) đầu ra `3v3_sys`; thêm `#FLG01` (5v), `#FLG02` (GND), `#FLG03` (`3v3_sys`) và `#PWR043..#PWR047`; giữ nguyên U4 (LP5907MFX-3.3) → `3v3_analog`.
  - `sound_sensor/codec.kicad_sch`: đổi tên `#FLG01` cũ (IOVDD) thành `#FLG06` tránh trùng ref; thêm `#FLG04` (AVDD) và `#FLG05` (DVDD); giữ nguyên R1 = 220R, J3, J4, J4 `MIC_IN_MONO` DNP và 8 nhãn `u1_*`.

## 2. Danh sách file, linh kiện & bảng kết nối đã xác minh

- **J2 (BOOT0):** 1 → BOOT0 (U2.44, R2.1, C29.1); 2 → `/power/3v3_sys`.
- **J5 (SWD 1x4):** 1 → `/power/3v3_swd`; 2 → SWD_IO (U2.34); 3 → SWD_CLK (U2.37); 4 → GND.
- **J6 (MCU_LEFT 2x6):** Lẻ 1,3,5,7,9,11 = PC13, PC14, PC15, PA0, PA1, PA2; Chẵn 2,4,6,8,10,12 = PA3, PA4, PA5, PA7, PB0, GND.
- **J7 (MCU_RIGHT 2x6):** Lẻ 1,3,5,7,9,11 = PB10, PA8, PA9, PA10, PA15, `/power/3v3_sys`; Chẵn 2,4,6,8,10,12 = PB3, PB4, PB5, PB8, PB9, GND.
- **Ideal Diode Nhánh 1 (`3v3_ldo` → `3v3_sys`):** Q1 (SI2301) D(3)→`3v3_ldo`, S(2)→`3v3_sys`, G(1)→{Q3.3, R27.1}; Q2 (SS8550) E(2)→`3v3_ldo`, B(1)+C(3)→{Q3.1, R26.1}; Q3 (SS8550) E(2)→`3v3_sys`; R26/R27 (10k)→GND.
- **Ideal Diode Nhánh 2 (`3v3_swd` → `3v3_sys`):** Q4 (SI2301) D(3)→`3v3_swd`, S(2)→`3v3_sys`, G(1)→{Q6.3, R29.1}; Q5 (SS8550) E(2)→`3v3_swd`, B(1)+C(3)→{Q6.1, R28.1}; Q6 (SS8550) E(2)→`3v3_sys`; R28/R29 (10k)→GND.
- **Tụ C30 (10uF):** `3v3_sys` ↔ GND.
- **8 net codec ↔ mcu** (`u1_mclk`, `u1_bclk`, `u1_wclk`, `u1_din`, `u1_dout`, `u1_scl{slash}ss`, `u1_sda{slash}mosi`, `u1_reset`) giữ nguyên 100%.

## 3. Lệnh kiểm tra & kết quả thực tế

- `kicad-cli.exe 9.0.9 sch erc --severity-all` → `erc_09_final.json` (exit 0): **0 ERROR** trên cả 4 sheet (`/`, `/mcu/`, `/codec/`, `/power/`). 207 violations toàn bộ là warning cũ: `endpoint_off_grid`: 188, `lib_symbol_issues`: 17 (`/`), `footprint_link_issues`: 1 (`/` — SW2), `lib_symbol_mismatch`: 1 (`/` — U1); `/mcu/`, `/codec/`, `/power/` đạt 0 warning ngoài grid.
- `kicad-cli.exe 9.0.9 sch export netlist` → `net_09_final.net` (exit 0): **76 linh kiện**, 0 duplicate refs, toàn bộ footprint và pin numbers khớp 1:1.
## 4. Đề xuất / lưu ý layout PCB & bước tiếp theo

- Khi layout PCB đặt cặp PNP Q2/Q3 và Q5/Q6 (SS8550) sát cạnh nhau cùng hướng nhiệt để giảm lệch $V_{BE}$.
- Chỉ cấp nguồn ngược tối đa 3.3V ở đầu SWD (do giới hạn $V_{EBO(\max)} = 5\text{ V}$ của SS8550).
- Đặt J6 (MCU_LEFT) và J7 (MCU_RIGHT) đối xứng 2 cạnh board như kit STM32; đặt C30 sát sau 2 MOSFET ORing và C24 sát U3.
- Mở KiCad, kiểm tra trực quan 4 trang schematic (chú ý mcu và power đã nâng lên A4), nhấn **Update PCB from Schematic** để bắt đầu sắp linh kiện và đi mạch.
- Lưu ý cảnh báo tồn đọng cũ (không chặn layout): SW2 thiếu thư viện footprint cục bộ `tue_SMD_SW_3x6x2`, 17 symbol thuộc thư viện cũ `Library`, U1 mismatch nhẹ với bản lib gốc.
