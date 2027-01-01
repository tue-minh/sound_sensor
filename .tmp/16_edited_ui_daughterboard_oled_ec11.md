# Nhật ký chỉnh sửa 16: Thiết kế Board ghép nối UI (`ui_board.kicad_sch`)

- **Kế hoạch gốc:** [.tmp/16_ui_daughterboard_oled_ec11.md](file:///d:/Project_Kicad/sound_sensor/.tmp/16_ui_daughterboard_oled_ec11.md)
- **Báo cáo thay đổi:** [.tmp/16_edited_ui_daughterboard_oled_ec11.md](file:///d:/Project_Kicad/sound_sensor/.tmp/16_edited_ui_daughterboard_oled_ec11.md)
- **Ngày thực hiện:** `2027-01-01`
- **Luồng thực thi:** `/cmdc-orchestrator` (`cmdc` qua `agent-bus` channel `sound_sensor`, kiểm tra 4 cổng bởi Antigravity)

## 1. Tóm tắt thay đổi
| File | Thao tác | Chi tiết |
|---|---|---|
| [ui_board.kicad_sch](file:///d:/Project_Kicad/sound_sensor/sound_sensor/ui_board.kicad_sch) | **Tạo mới & cập nhật `J20`** | Sub-sheet khổ `A3`, UUID `2bc19bf3-a6dd-49c6-adb8-369631e526e3`, page `"5"`. Chứa **34 linh kiện** (117 chân), 100% cách ly nguồn/đất bằng local label `UI_3V3` & `UI_GND` (0 ký hiệu `power:*`). |
| [sound_sensor.kicad_sch](file:///d:/Project_Kicad/sound_sensor/sound_sensor/sound_sensor.kicad_sch) | **Sửa tối thiểu (+42 dòng)** | Chỉ chèn đúng 1 ô `(sheet ...)` cô lập (0 hierarchical pin) cho `ui_board.kicad_sch` tại `(61.595, 57.15)`, kích thước `(20.32, 10.16)`, page `"5"`. Không đụng `mcu.kicad_sch`, `codec.kicad_sch`, `power.kicad_sch` hay dây/linh kiện cũ nào của Board 1. |
| [.tmp/p1/_extract_ui_syms.py](file:///d:/Project_Kicad/sound_sensor/.tmp/p1/_extract_ui_syms.py) | Tạo helper | Trích xuất 5 symbol cần thiết từ thư viện chính thức KiCad 9 sang [.tmp/p1/ui_board_syms.txt](file:///d:/Project_Kicad/sound_sensor/.tmp/p1/ui_board_syms.txt). |
| [.tmp/p1/_gen_ui_board.py](file:///d:/Project_Kicad/sound_sensor/.tmp/p1/_gen_ui_board.py) | Tạo helper | Sinh `ui_board.kicad_sch` tự động trên lưới `1.27/2.54 mm`, UUIDv4 mới, paren cân bằng, CRLF. |

## 2. BOM & Sơ đồ kết nối Board 2 (`ui_board`)
- **Màn OLED 0.96" 128×64 SSD1306 trần (SPI 4 dây, bơm điện tích nội 3.3V, pad hàn trực tiếp):**
  - `J20` (`OLED_0.96_SSD1306_30P`) — symbol `Connector_Generic:Conn_01x30`, footprint có sẵn KiCad **`Display:OLED-128O064D`** (30 pad SMD hàn trực tiếp, pitch `0.7 mm`, kích thước pad `0.4 × 2.0 mm`, không có chân `MP`).
  - Chân `1, 8, 10, 11, 12, 16, 17, 20..25, 29, 30` → `UI_GND` (`BS[2:0]=000` chọn SPI 4 dây)
  - Chân `2 (C2N) ↔ C40.2`, `3 (C2P) ↔ C40.1` (`1uF/16V`); `4 (C1P) ↔ C41.1`, `5 (C1N) ↔ C41.2` (`1uF/16V`)
  - Chân `6 (VBAT)` → `UI_3V3` (+ `C42 1uF/16V` → `UI_GND`); Chân `9 (VDD)` → `UI_3V3` (+ `C43 1uF/16V` → `UI_GND`)
  - Chân `7 (NC)` → `no_connect`
  - Chân `13 (CS#)` → `OLED_CS`, `14 (RES#)` → `OLED_RST`, `15 (D/C#)` → `OLED_DC`, `18 (D0/SCK)` → `OLED_SCK`, `19 (D1/MOSI)` → `OLED_MOSI`
  - Chân `26 (IREF)` → `R30 (390k)` → `UI_GND`
  - Chân `27 (VCOMH)` → `C44 (4.7uF/16V)` → `UI_GND`; Chân `28 (VCC)` → `C45 (4.7uF/16V)` → `UI_GND`
  - Tụ lọc nguồn chính: `C52 (10uF/16V)` giữa `UI_3V3` và `UI_GND`.
- **2× EC11 Rotary Encoder + lọc RC chống dội:**
  - `SW20` (`EC11_FREQ`): `C, S2` → `UI_GND`; `A/B/S1` qua pull-up `10k` (`R31, R33, R35`) + series `10k` (`R32, R34, R36`) + tụ lọc `100nF` (`C46, C47, C48`) → `ENC1_A, ENC1_B, ENC1_SW`.
  - `SW21` (`EC11_AMP`): `C, S2` → `UI_GND`; `A/B/S1` qua pull-up `10k` (`R37, R39, R41`) + series `10k` (`R38, R40, R42`) + tụ lọc `100nF` (`C49, C50, C51`) → `ENC2_A, ENC2_B, ENC2_SW`.
  - Footprint: `Rotary_Encoder:RotaryEncoder_Alps_EC11E-Switch_Vertical_H20mm`; trở `R30..R42`: `R_0603_1608Metric_Pad0.98x0.95mm_HandSolder`; tụ `C40..C52`: `C_0603_1608Metric_Pad1.08x0.95mm_HandSolder`.
- **5× Cổng JST-SH 4-pin nối cáp thẳng 1-1 với Board 1** (`Connector_JST:JST_SH_SM04B-SRSS-TB_1x04-1MP_P1.00mm_Horizontal`, tất cả `MP` → `UI_GND`):

| Cổng Board 2 | Cổng Board 1 | Pin 1 | Pin 2 | Pin 3 | Pin 4 |
|---|---|---|---|---|---|
| `J21` (`B1_LCD_SPI_1`) | `J9` (`LCD_SPI_1`) | `OLED_MOSI` (`PA7`) | `OLED_RST` (`PB0`) | `UI_3V3` (`3v3_sys`) | `UI_GND` (`GND`) |
| `J22` (`B1_LCD_SPI_2`) | `J13` (`LCD_SPI_2`) | `OLED_DC` (`PA3`) | `OLED_CS` (`PA4`) | `OLED_SCK` (`PA5`) | `UI_GND` (`GND`) |
| `J23` (`B1_ENC1_AB`) | `J12` (`GPIO_TIM`) | `UI_GND` (`GND`) | `UI_3V3` (`3v3_sys`) | `ENC1_A` (`PA0`) | `ENC1_B` (`PA1`) |
| `J24` (`B1_ENC2_AB`) | `J11` (`I2C2_EXT`) | `ENC2_A` (`PB3`) | `ENC2_B` (`PB10`) | `UI_3V3` (`3v3_sys`) | `UI_GND` (`GND`) |
| `J25` (`B1_ENC_SW`) | `J10` (`COMM_UART`) | `UI_GND` (`GND`) | `UI_3V3` (`3v3_sys`) | `ENC1_SW` (`PA9`) | `ENC2_SW` (`PA10`) |

## 3. Kết quả kiểm tra 4 cổng (Antigravity)
- **Scope (`git diff`):** Chỉ tạo mới `sound_sensor/ui_board.kicad_sch` và thêm đúng `+42` dòng (1 ô sheet 0 pin) vào `sound_sensor/sound_sensor.kicad_sch`.
- **ERC** ([erc_16_verify.json](file:///d:/Project_Kicad/sound_sensor/.tmp/p1/check_plan/erc_16_verify.json), exit `0`):
  - **`/ui_board/`:** `0` lỗi, `0` cảnh báo, `0` `endpoint_off_grid`.
  - Các sheet Board 1 không phát sinh lỗi/cảnh báo mới (`/`: `1E / 362W` giảm `1` so với `363W` cũ; `/mcu/`: `0`; `/codec/`: `3E`; `/power/`: `1E`).
- **Netlist & Cách ly** ([net_16_verify.net](file:///d:/Project_Kicad/sound_sensor/.tmp/p1/check_plan/net_16_verify.net), exit `0`):
  - `118` linh kiện, **`0` trùng ref**, **`0` thiếu footprint**.
  - **`MIXED_BOARD1_BOARD2_NETS = 0`** (cách ly điện 100% giữa Board 1 và Board 2).
  - **`116/116` chân khớp tuyệt đối**, `J20.7` = `unconnected-(J20-Pin_7-Pad7)`, `J20` footprint = `Display:OLED-128O064D`.
- **Định dạng file:** `ui_board.kicad_sch` (`CRLF=6687, LF_ONLY=0`, paren `4739=4739`, `388` UUIDv4 duy nhất, `0` hit `power:`), `sound_sensor.kicad_sch` (`CRLF=52762, LF_ONLY=0`).

## 4. Cập nhật bổ sung: Đổi `J20` từ jack ZIF sang pad hàn trực tiếp `Display:OLED-128O064D`
- Đã cập nhật [.tmp/p1/_extract_ui_syms.py](file:///d:/Project_Kicad/sound_sensor/.tmp/p1/_extract_ui_syms.py) lấy `Connector_Generic:Conn_01x30` (thay cho `Conn_01x30_MountingPin`) và làm mới [.tmp/p1/ui_board_syms.txt](file:///d:/Project_Kicad/sound_sensor/.tmp/p1/ui_board_syms.txt).
- Đã cập nhật [.tmp/p1/_gen_ui_board.py](file:///d:/Project_Kicad/sound_sensor/.tmp/p1/_gen_ui_board.py) đổi `J20` sang `Connector_Generic:Conn_01x30` + `Display:OLED-128O064D` (bỏ chân `MP`), giữ nguyên toàn bộ kết nối chân `1..30` và không đụng tới [sound_sensor.kicad_sch](file:///d:/Project_Kicad/sound_sensor/sound_sensor/sound_sensor.kicad_sch).
- Đã chạy lại ERC ([erc_16_verify.json](file:///d:/Project_Kicad/sound_sensor/.tmp/p1/check_plan/erc_16_verify.json), `/ui_board/` `0` lỗi / `0` cảnh báo) và netlist audit ([net_16_verify.net](file:///d:/Project_Kicad/sound_sensor/.tmp/p1/check_plan/net_16_verify.net), `116/116` chân khớp, `0` net trộn lẫn Board 1 ↔ Board 2).
