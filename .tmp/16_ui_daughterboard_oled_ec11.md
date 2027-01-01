# Plan 16: Thiết kế Board ghép nối UI (`ui_board.kicad_sch`) — OLED 0.96" SSD1306 30-pin FPC + 2× EC11

## 1. Objective
Tạo sub-sheet mới `sound_sensor/ui_board.kicad_sch` cho **Board 2 (board ghép nối giao diện ngoại vi)** gồm:
1. Jack FPC ZIF 30-pin 0.5 mm cho màn **OLED 0.96" 128×64 SSD1306 trần** (không module) chạy **SPI 4 dây** (bơm điện tích nội, 3.3 V) kèm đầy đủ tụ bơm điện tích & `R_IREF`.
2. **2× Rotary Encoder EC11 có nút nhấn** (`SW20` chỉnh tần số, `SW21` chỉnh biên độ) kèm mạch lọc RC chống dội (pull-up `10k` + series `10k` + tụ `100nF`).
3. **5× cổng JST-SH 4-pin** (`J21..J25`) đấu thẳng 1-1 với các cổng `J9..J13` trên Board 1.
4. Gắn đúng **1 ô `(sheet ...)` cô lập (0 hierarchical pin)** vào `sound_sensor/sound_sensor.kicad_sch`.

**Tuyệt đối cách ly nguồn & đất:** dùng toàn bộ **local label** `UI_3V3` và `UI_GND` (KHÔNG dùng `power:GND`, `power:+3V3`, hoặc bất kỳ global power symbol nào) để khi bấm F8 đổ sang PCB Editor, Board 2 hoàn toàn tách biệt 100% khỏi Board 1.

## 2. Verified Context
- **KiCad version:** `9.0.9` (`(version 20250114)`, `(generator "eeschema")`, `(generator_version "9.0")`, `(paper "A3")`)
- **Root sheet UUID:** `92a3d6fa-5518-4ec1-881a-e49db38cf71d` (`sound_sensor/sound_sensor.kicad_sch`)
- **New `ui_board` sheet UUID (CỐ ĐỊNH, dùng giống nhau ở cả 2 file):** `2bc19bf3-a6dd-49c6-adb8-369631e526e3`
- **New `ui_board` sheet page:** `"5"`
- **Sheet box position in `sound_sensor.kicad_sch`:** `(at 61.595 57.15)` `(size 20.32 10.16)`, placed right before `(sheet_instances`, with 0 `(pin ...)` entries.
- **Pre-extracted library symbols (KHÔNG đọc raw `*.kicad_sym`!):** `d:\Project_Kicad\sound_sensor\.tmp\p1\ui_board_syms.txt`
  - `Connector_Generic_MountingPin:Conn_01x30_MountingPin`
  - `Connector_Generic_MountingPin:Conn_01x04_MountingPin`
  - `Device:RotaryEncoder_Switch`
  - `Device:R`
  - `Device:C`
- **Verified Footprints:**
  - `J20`: `Connector_FFC-FPC:Hirose_FH12-30S-0.5SH_1x30-1MP_P0.50mm_Horizontal`
  - `J21..J25`: `Connector_JST:JST_SH_SM04B-SRSS-TB_1x04-1MP_P1.00mm_Horizontal`
  - `SW20, SW21`: `Rotary_Encoder:RotaryEncoder_Alps_EC11E-Switch_Vertical_H20mm`
  - `R30..R42`: `Resistor_SMD:R_0603_1608Metric_Pad0.98x0.95mm_HandSolder`
  - `C40..C52`: `Capacitor_SMD:C_0603_1608Metric_Pad1.08x0.95mm_HandSolder`
- **Pin geometry (từ `ui_board_syms.txt`, origin tại `(0,0)` của symbol):**
  - `Conn_01x30_MountingPin`: pins `1..30` at `(-5.08, 35.56 - (n-1)*2.54)` angle `0`, `MP` at `(0, -43.18)` angle `90`
  - `Conn_01x04_MountingPin`: pins `1..4` at `(-5.08, 2.54 - (n-1)*2.54)` angle `0`, `MP` at `(0, -10.16)` angle `90`
  - `RotaryEncoder_Switch`: `A (-7.62, 2.54)`, `C (-7.62, 0)`, `B (-7.62, -2.54)`, `S1 (7.62, 2.54)`, `S2 (7.62, -2.54)`
  - `R`: `1 (0, 3.81)`, `2 (0, -3.81)` (vertical when rot=0; when rot=90: `1 (-3.81, 0)`, `2 (3.81, 0)`)
  - `C`: `1 (0, 3.81)`, `2 (0, -3.81)` (vertical when rot=0; when rot=90: `1 (-3.81, 0)`, `2 (3.81, 0)`)
  - **Lưu ý tọa độ KiCad `.kicad_sch`:** trục Y hướng **XUỐNG**, khác với symbol library (trục Y hướng LÊN). Khi đặt symbol ở `(sx, sy)` với `rot=0`, một pin ở `(px, py)` trong symbol sẽ nằm tại **`(sx + px, sy - py)`** trên sheet! Khi xoay `rot=90` (CCW trong hệ symbol): `(px, py) -> (-py, px)`, trên sheet là `(sx - py, sy - px)`. Kiểm tra lại bằng `kicad-cli` sau khi tạo!

## 3. Allowed Files
- **CREATE:** `d:\Project_Kicad\sound_sensor\sound_sensor\ui_board.kicad_sch`
- **MODIFY (chỉ chèn 1 khối `(sheet ...)` 0 pin):** `d:\Project_Kicad\sound_sensor\sound_sensor\sound_sensor.kicad_sch`
- **Helper script (trong `.tmp/`):** `d:\Project_Kicad\sound_sensor\.tmp\p1\_gen_ui_board.py`
- **KHÔNG ĐỘNG TỚI:** `mcu.kicad_sch`, `codec.kicad_sch`, `power.kicad_sch`, `sound_sensor.kicad_pcb`, hoặc bất kỳ linh kiện/dây cũ nào trên `sound_sensor.kicad_sch`.

## 4. Constraints & Exact Netlist Specification
- **Không dùng** `power:GND`, `power:+3V3`, hoặc global power symbol. Toàn bộ nguồn/mass dùng `(label "UI_3V3" ...)` và `(label "UI_GND" ...)`.
- **Mọi tọa độ** (`at`, `xy`) phải là bội số chính xác của `1.27` (khuyến nghị `2.54`) để đạt `0 endpoint_off_grid`.
- **Instance path** cho mọi symbol đặt trên `ui_board.kicad_sch`:
  ```lisp
  (instances
  	(project "sound_sensor"
  		(path "/92a3d6fa-5518-4ec1-881a-e49db38cf71d/2bc19bf3-a6dd-49c6-adb8-369631e526e3"
  			(reference "<REF>")
  			(unit 1)
  		)
  	)
  )
  ```
- **Line endings:** CRLF (`\r\n`, `LF_ONLY=0`) cho cả 2 file.
- **Mỗi UUID** phải là UUIDv4 duy nhất (`uuid.uuid4()`), không trùng lặp.
- **Không tạo dangling wire / label / unconnected pin** (`J20.7` đặt `(no_connect (at x y) (uuid ...))`).
- **Tài liệu ghi chú trên schematic:** Đặt vài `(text ...)` gọn gàng làm tiêu đề khối ("OLED 0.96 SSD1306 30P FPC (SPI 4-wire)", "EC11 Encoders + RC Debounce", "Board 1 <-> Board 2 Connectors (JST-SH 4P)").

### 4.1. `J20` (`OLED_0.96_SSD1306_30P`) — Pin-to-Net
| Pin | Tên SSD1306 | Net |
|---|---|---|
| 1, 8, 10, 11, 12, 16, 17, 20, 21, 22, 23, 24, 25, 29, 30, MP | GND/VSS/BS0-2/RW/RD/D2-D7/VLSS/GND | `UI_GND` |
| 2 | C2N | `OLED_C2N` ↔ `C40.2` (`1uF/16V`) |
| 3 | C2P | `OLED_C2P` ↔ `C40.1` (`1uF/16V`) |
| 4 | C1P | `OLED_C1P` ↔ `C41.1` (`1uF/16V`) |
| 5 | C1N | `OLED_C1N` ↔ `C41.2` (`1uF/16V`) |
| 6 | VBAT | `UI_3V3` (+ `C42` `1uF/16V` → `UI_GND`) |
| 7 | NC | `no_connect` |
| 9 | VDD | `UI_3V3` (+ `C43` `1uF/16V` → `UI_GND`) |
| 13 | CS# | `OLED_CS` |
| 14 | RES# | `OLED_RST` |
| 15 | D/C# | `OLED_DC` |
| 18 | D0/SCLK | `OLED_SCK` |
| 19 | D1/MOSI | `OLED_MOSI` |
| 26 | IREF | `OLED_IREF` ↔ `R30.1` (`390k`), `R30.2` → `UI_GND` |
| 27 | VCOMH | `OLED_VCOMH` ↔ `C44.1` (`4.7uF/16V`), `C44.2` → `UI_GND` |
| 28 | VCC | `OLED_VCC` ↔ `C45.1` (`4.7uF/16V`), `C45.2` → `UI_GND` |

### 4.2. `J21..J25` (JST-SH 4P, tất cả `MP` → `UI_GND`, đấu thẳng 1-1 với Board 1)
| Ref | Value | Ghép với Board 1 | Pin 1 | Pin 2 | Pin 3 | Pin 4 |
|---|---|---|---|---|---|---|
| `J21` | `B1_LCD_SPI_1` | `J9` (`LCD_SPI_1`) | `OLED_MOSI` | `OLED_RST` | `UI_3V3` | `UI_GND` |
| `J22` | `B1_LCD_SPI_2` | `J13` (`LCD_SPI_2`) | `OLED_DC` | `OLED_CS` | `OLED_SCK` | `UI_GND` |
| `J23` | `B1_ENC1_AB` | `J12` (`GPIO_TIM`) | `UI_GND` | `UI_3V3` | `ENC1_A` | `ENC1_B` |
| `J24` | `B1_ENC2_AB` | `J11` (`I2C2_EXT`) | `ENC2_A` | `ENC2_B` | `UI_3V3` | `UI_GND` |
| `J25` | `B1_ENC_SW` | `J10` (`COMM_UART`) | `UI_GND` | `UI_3V3` | `ENC1_SW` | `ENC2_SW` |

### 4.3. `SW20`, `SW21` (EC11) + RC Debounce + Bulk Cap
- `SW20` (`EC11_FREQ`):
  - `C`, `S2` → `UI_GND`
  - `A` → net `SW20_A`: nối `R31.2` (`10k`, `R31.1` → `UI_3V3`) và `R32.1` (`10k`, `R32.2` → `ENC1_A`); `C46` (`100nF`) giữa `ENC1_A` và `UI_GND`
  - `B` → net `SW20_B`: nối `R33.2` (`10k`, `R33.1` → `UI_3V3`) và `R34.1` (`10k`, `R34.2` → `ENC1_B`); `C47` (`100nF`) giữa `ENC1_B` và `UI_GND`
  - `S1` → net `SW20_SW`: nối `R35.2` (`10k`, `R35.1` → `UI_3V3`) và `R36.1` (`10k`, `R36.2` → `ENC1_SW`); `C48` (`100nF`) giữa `ENC1_SW` và `UI_GND`
- `SW21` (`EC11_AMP`):
  - `C`, `S2` → `UI_GND`
  - `A` → net `SW21_A`: nối `R37.2` (`10k`, `R37.1` → `UI_3V3`) và `R38.1` (`10k`, `R38.2` → `ENC2_A`); `C49` (`100nF`) giữa `ENC2_A` và `UI_GND`
  - `B` → net `SW21_B`: nối `R39.2` (`10k`, `R39.1` → `UI_3V3`) và `R40.1` (`10k`, `R40.2` → `ENC2_B`); `C50` (`100nF`) giữa `ENC2_B` và `UI_GND`
  - `S1` → net `SW21_SW`: nối `R41.2` (`10k`, `R41.1` → `UI_3V3`) và `R42.1` (`10k`, `R42.2` → `ENC2_SW`); `C51` (`100nF`) giữa `ENC2_SW` và `UI_GND`
- `C52` (`10uF/16V`): giữa `UI_3V3` và `UI_GND`.

**Mẹo nối gọn & sạch tuyệt đối (0 dây chồng chéo, 0 ERC warning):**
Đặt các linh kiện thành 3 khu vực thoáng trên khổ `A3` (`420 × 297 mm`):
- Trái (`x ≈ 60..190`): `J20` (OLED 30P) ở `(96.52, 114.30)` — nối mỗi chân ra một đoạn wire ngắn nằm ngang + `(label ...)` tương ứng; đặt cụm tụ/trở OLED (`C40, C41, C42, C43, C44, C45, R30, C52`) xếp hàng dọc/ngang gọn gàng ở phía phải/dưới `J20` với wire ngắn + label tương ứng.
- Giữa (`x ≈ 210..330`): `SW20` ở `(241.30, 88.90)` và `SW21` ở `(241.30, 177.80)` — mỗi kênh `A/B/S1` đặt cặp `R_PU`, `R_SER`, `C_FLT` nối dây trực tiếp gọn gàng (hoặc dùng local label `SW20_A`/`ENC1_A`, `UI_3V3`, `UI_GND`). **Lưu ý:** KiCad kiểm tra `endpoint_off_grid` trên cả wire và symbol pin; đảm bảo nối trực tiếp `R_PU.2`, `R_SER.1`, `SW.pin` bằng wire chính xác trên lưới `1.27`/`2.54 mm` để không có `label_dangling` hay `pin_not_connected`.
- Phải (`x ≈ 340..400`): `J21..J25` xếp thành 1 cột dọc cách nhau `30.48 mm` (`y = 63.50, 93.98, 124.46, 154.94, 185.42`), mỗi pin nối wire ngang ngắn + `(label ...)`, `MP` nối wire ngắn xuống + `(label "UI_GND")`.

## 5. Atomic Tasks
- **T1 `[cmdc Level 1: deepseek]`:**
  1. Viết script Python `.tmp/p1/_gen_ui_board.py` đọc `.tmp/p1/ui_board_syms.txt` để sinh `sound_sensor/ui_board.kicad_sch` (CRLF, paren cân bằng, mọi UUIDv4 mới, mọi tọa độ trên lưới `1.27 mm`/`2.54 mm`, `0` global power symbols).
  2. Chèn đúng **1 khối `(sheet ...)` cô lập (0 pin)** vào `sound_sensor/sound_sensor.kicad_sch` ngay trước `(sheet_instances` (giữ nguyên CRLF và mọi nội dung cũ).
     - `uuid`: `"2bc19bf3-a6dd-49c6-adb8-369631e526e3"`
     - `(at 61.595 57.15)` `(size 20.32 10.16)`
     - `Sheetname`: `"ui_board"`, `Sheetfile`: `"ui_board.kicad_sch"`, `page`: `"5"`
  3. Kiểm tra nhanh: paren cân bằng, `LF_ONLY=0` trên cả 2 file, không có `power:` trong `ui_board.kicad_sch`, và gửi `DONE` kèm tóm tắt số linh kiện/uuid.

## 6. Verification Checklist (Antigravity chạy sau khi `cmdc` báo `DONE`)
1. `git status --porcelain` & `git diff --stat` — chỉ có `sound_sensor/ui_board.kicad_sch` (mới) và `sound_sensor/sound_sensor.kicad_sch` (+1 sheet block) thay đổi trong thư mục dự án.
2. `kicad-cli sch erc --format json -o .tmp/p1/check_plan/erc_16_verify.json sound_sensor/sound_sensor.kicad_sch` — `/ui_board/` có **0 lỗi, 0 cảnh báo, 0 `endpoint_off_grid`**; các sheet cũ không phát sinh lỗi/cảnh báo mới so với `erc_r13_verify.json`.
3. `kicad-cli sch export netlist -o .tmp/p1/check_plan/net_16_verify.net sound_sensor/sound_sensor.kicad_sch` — **0 duplicate refs**, **0 missing footprints**, **100% isolation** (không net nào chứa cả linh kiện Board 1 và Board 2), kiểm tra pin-by-pin toàn bộ `J20..J25`, `SW20..SW21`, `R30..R42`, `C40..C52`.
4. Kiểm tra CRLF (`LF_ONLY=0`) trên cả `ui_board.kicad_sch` và `sound_sensor.kicad_sch`.
