# Plan 17: Chuyển Board 2 (`ui_board.kicad_sch`) sang Hướng A — 1 cáp JST-SH 4P duy nhất (`I2C2` + `MCP23008-xSO` + OLED `SSD1306` I2C)

## 1. Objective
Tối giản [ui_board.kicad_sch](file:///d:/Project_Kicad/sound_sensor/sound_sensor/ui_board.kicad_sch) từ **5 cáp JST-SH** xuống còn **1 cáp JST-SH 4-pin duy nhất (`J21` ↔ Board 1 `J11 I2C2_EXT`)**:
- **OLED 0.96" 128×64 `SSD1306` (`J20`, `Display:OLED-128O064D`):** chuyển từ SPI 4 dây sang **I2C 400 kHz** (địa chỉ 7-bit **`0x3C`**), giữ nguyên cụm tụ bơm điện tích & `R30 = 390k`.
- **IC mở rộng GPIO I2C 8-bit (`U20`, `MCP23008-xSO`, SOIC-18W, 400 kHz, địa chỉ 7-bit `0x20`):** đọc toàn bộ 6 tín hiệu của 2× `EC11` (`GP0..GP5`), dùng `GP6` điều khiển cứng chân `~RES` của OLED.
- **Giữ nguyên 2× `EC11` (`SW20`, `SW21`)** kèm đầy đủ lọc RC chống dội (`R31..R42`, `C46..C51`) và tụ nguồn chính `C52`.
- **Xóa `J22..J25`.** Chừa trống hoàn toàn `J9, J10, J12, J13` trên Board 1.
- **100% cách ly nguồn & đất** với Board 1 (`UI_3V3`, `UI_GND` là local label; `0` global power net).

## 2. Verified Context
- **KiCad version:** `9.0.9`
- **Root sheet UUID:** `92a3d6fa-5518-4ec1-881a-e49db38cf71d` (KHÔNG sửa `sound_sensor.kicad_sch`)
- **`ui_board` sheet UUID:** `2bc19bf3-a6dd-49c6-adb8-369631e526e3` (page `"5"`)
- **Pre-extracted symbols (KHÔNG đọc raw `*.kicad_sym`!):** `d:\Project_Kicad\sound_sensor\.tmp\p1\ui_board_syms.txt`
  - `Connector_Generic:Conn_01x30`
  - `Connector_Generic_MountingPin:Conn_01x04_MountingPin`
  - `Interface_Expansion:MCP23008-xSO`
  - `Device:RotaryEncoder_Switch`
  - `Device:R`
  - `Device:C`
  - `power:PWR_FLAG`
- **Pin geometry của `MCP23008-xSO` (hệ symbol Y hướng LÊN; trên sheet đặt ở `(sx, sy)` rot=0 thì pin ở `(sx+px, sy-py)`):**
  - Trái (`px = -12.7`): `6 ~RESET (10.16)`, `1 SCL (7.62)`, `2 SDA (5.08)`, `8 INT (0)`, `3 A2 (-5.08)`, `4 A1 (-7.62)`, `5 A0 (-10.16)`
  - Ẩn `no_connect`: `7 NC (-10.16, -2.54)` — KHÔNG nối dây, KHÔNG đặt flag `no_connect` (vẫn liệt kê `(pin "7" (uuid ...))` trong instance)
  - Trên/Dưới: `18 VDD (0, 15.24)`, `9 VSS (0, -15.24)`
  - Phải (`px = +12.7`): `10 GP0 (10.16)`, `11 GP1 (7.62)`, `12 GP2 (5.08)`, `13 GP3 (2.54)`, `14 GP4 (0)`, `15 GP5 (-2.54)`, `16 GP6 (-5.08)`, `17 GP7 (-7.62)`
- **Pin geometry của `power:PWR_FLAG`:** `1 (~)` at `(0, 0)`, type `power_out`, `len=0`. Gắn trực tiếp `#FLG201` (`UI_3V3`) và `#FLG202` (`UI_GND`) để dập ERC `power_pin_not_driven` trên `U20.VDD/VSS`. (KHÔNG dùng `power:GND`, `power:+3V3` hay bất kỳ global power symbol nào có tên net!)
- **Verified Footprints:**
  - `J20`: `Display:OLED-128O064D`
  - `J21`: `Connector_JST:JST_SH_SM04B-SRSS-TB_1x04-1MP_P1.00mm_Horizontal`
  - `U20`: `Package_SO:SOIC-18W_7.5x11.6mm_P1.27mm`
  - `SW20, SW21`: `Rotary_Encoder:RotaryEncoder_Alps_EC11E-Switch_Vertical_H20mm`
  - `R30..R46`: `Resistor_SMD:R_0603_1608Metric_Pad0.98x0.95mm_HandSolder`
  - `C40..C54`: `Capacitor_SMD:C_0603_1608Metric_Pad1.08x0.95mm_HandSolder`

## 3. Allowed Files
- **MODIFY:** `d:\Project_Kicad\sound_sensor\sound_sensor\ui_board.kicad_sch` (sinh lại qua `.tmp/p1/_gen_ui_board.py`)
- **MODIFY:** `d:\Project_Kicad\sound_sensor\.tmp\p1\_gen_ui_board.py`
- **KHÔNG ĐỘNG TỚI:** `sound_sensor.kicad_sch`, `mcu.kicad_sch`, `codec.kicad_sch`, `power.kicad_sch`, `sound_sensor.kicad_pcb`.

## 4. Exact BOM & Pinout (`33` linh kiện thực + `2` `PWR_FLAG`)

### 4.1. `J21` (`B1_I2C2_EXT`, duy nhất 1 cổng JST-SH 4P — cáp thẳng 1-1 với Board 1 `J11`)
| Pin | Board 2 Net | Board 1 `J11` (`I2C2_EXT`) |
|---|---|---|
| `1` | `UI_SDA` | `PB3` (`I2C2_SDA AF09`) |
| `2` | `UI_SCL` | `PB10` (`I2C2_SCL AF04`) |
| `3` | `UI_3V3` | `3v3_sys` |
| `4` | `UI_GND` | `GND` |
| `MP` | `UI_GND` | `GND` |

### 4.2. `U20` (`MCP23008-xSO`, SOIC-18W, I2C addr `0x20`)
| Pin | Name | Net | Ghi chú |
|---|---|---|---|
| `1` | `SCL` | `UI_SCL` | Pull-up `R43 (4.7k)` → `UI_3V3` |
| `2` | `SDA` | `UI_SDA` | Pull-up `R44 (4.7k)` → `UI_3V3` |
| `3, 4, 5` | `A2, A1, A0` | `UI_GND` | 7-bit addr `0x20` |
| `6` | `~RESET` | `MCP_RST` | Pull-up `R46 (10k)` → `UI_3V3` |
| `7` | `NC` | *(hidden no_connect)* | Không wire, không đặt flag |
| `8` | `INT` | `no_connect` | Đặt flag `no_connect` |
| `9` | `VSS` | `UI_GND` | — |
| `10` | `GP0` | `ENC1_A` | `SW20.A` sau lọc RC |
| `11` | `GP1` | `ENC1_B` | `SW20.B` sau lọc RC |
| `12` | `GP2` | `ENC1_SW` | `SW20.S1` sau lọc RC |
| `13` | `GP3` | `ENC2_A` | `SW21.A` sau lọc RC |
| `14` | `GP4` | `ENC2_B` | `SW21.B` sau lọc RC |
| `15` | `GP5` | `ENC2_SW` | `SW21.S1` sau lọc RC |
| `16` | `GP6` | `OLED_RST` | Pull-up `R45 (10k)` → `UI_3V3` + `C54 (100nF)` → `UI_GND` |
| `17` | `GP7` | `no_connect` | Đặt flag `no_connect` |
| `18` | `VDD` | `UI_3V3` | Decoupling `C53 (100nF)` → `UI_GND` |

### 4.3. `J20` (`OLED_0.96_SSD1306_30P`, `Display:OLED-128O064D`, I2C addr `0x3C`)
| Pin | Tên SSD1306 | Net | Ghi chú |
|---|---|---|---|
| `1, 8, 10, 12, 13, 15, 16, 17, 21, 22, 23, 24, 25, 29, 30` | GND/VSS/BS0/BS2/CS#/SA0/RW/RD/D3-D7/VLSS/GND | `UI_GND` | `BS[2:0]=010` (I2C), `SA0=0` (`0x3C`) |
| `11` | `BS1` | `UI_3V3` | Bắt buộc kéo cao chọn I2C! |
| `14` | `RES#` | `OLED_RST` | Điều khiển từ `U20.16 (GP6)` |
| `18` | `D0 (SCL)` | `UI_SCL` | — |
| `19` | `D1 (SDA_IN)` | `UI_SDA` | Nối chung pin 20! |
| `20` | `D2 (SDA_OUT)` | `UI_SDA` | **Bắt buộc nối chung pin 19** để OLED gửi I2C ACK! |
| `2` / `3` | `C2N` / `C2P` | `OLED_C2N` / `OLED_C2P` | `C40 (1uF/16V)`: `1=C2P, 2=C2N` |
| `4` / `5` | `C1P` / `C1N` | `OLED_C1P` / `OLED_C1N` | `C41 (1uF/16V)`: `1=C1P, 2=C1N` |
| `6` | `VBAT` | `UI_3V3` | `C42 (1uF/16V)` → `UI_GND` |
| `7` | `NC` | `no_connect` | Đặt flag `no_connect` |
| `9` | `VDD` | `UI_3V3` | `C43 (1uF/16V)` → `UI_GND` |
| `26` | `IREF` | `OLED_IREF` | `R30 (390k)` → `UI_GND` |
| `27` | `VCOMH` | `OLED_VCOMH` | `C44 (4.7uF/16V)` → `UI_GND` |
| `28` | `VCC` | `OLED_VCC` | `C45 (4.7uF/16V)` → `UI_GND` |

### 4.4. `SW20`, `SW21`, RC Debounce & Passives mới
- `SW20` (`EC11_FREQ`), `SW21` (`EC11_AMP`), `R31..R42 (10k)`, `C46..C51 (100nF)`, `C52 (10uF/16V)`: **giữ nguyên** sơ đồ cũ.
- Thêm mới:
  - `R43 (4.7k)`: `UI_3V3` ↔ `UI_SCL`
  - `R44 (4.7k)`: `UI_3V3` ↔ `UI_SDA`
  - `R45 (10k)`: `UI_3V3` ↔ `OLED_RST`
  - `R46 (10k)`: `UI_3V3` ↔ `MCP_RST`
  - `C53 (100nF)`: `UI_3V3` ↔ `UI_GND` (gần `U20.18 VDD`)
  - `C54 (100nF)`: `OLED_RST` ↔ `UI_GND` (lọc/POR trễ cho `OLED_RST`)
- `#FLG201` (`power:PWR_FLAG`, value `PWR_FLAG`, `in_bom yes`, `on_board yes`, Footprint `""`): `1` → `UI_3V3`
- `#FLG202` (`power:PWR_FLAG`, value `PWR_FLAG`, `in_bom yes`, `on_board yes`, Footprint `""`): `1` → `UI_GND`

## 5. Atomic Tasks
- **T1 `[cmdc Level 1: deepseek]`:**
  1. Cập nhật `.tmp/p1/_gen_ui_board.py` đọc đầy đủ 7 symbol từ `.tmp/p1/ui_board_syms.txt` để sinh lại `sound_sensor/ui_board.kicad_sch` đúng BOM & Pinout Mục 4 (KHÔNG sửa `sound_sensor.kicad_sch`!).
  2. Giữ bố cục 4 vùng rõ ràng trên khổ `A3`:
     - Trái: `J20` (OLED 30P) + tụ/trở OLED (`C40..C45`, `R30`, `C52`)
     - Giữa trên: `U20` (`MCP23008-xSO`) + `R43..R46`, `C53..C54`, `#FLG201`, `#FLG202`
     - Giữa dưới / phải dưới: `SW20`, `SW21` + lọc RC `R31..R42`, `C46..C51`
     - Phải trên: `J21` (`B1_I2C2_EXT`, duy nhất 1 cổng)
  3. Kiểm tra tự động: `LF_ONLY=0`, paren cân bằng, mọi UUIDv4 duy nhất, mọi tọa độ trên lưới `1.27 mm`, **không có `power:GND`, `power:+3V3`, hay bất kỳ global power symbol nào ngoài `power:PWR_FLAG`**, rồi gửi `DONE`.

## 6. Verification Checklist (Antigravity)
1. `git status --porcelain` & `git diff --stat`: chỉ `sound_sensor/ui_board.kicad_sch` thay đổi (trong các sheet đã commit, `sound_sensor.kicad_sch` không đổi thêm so với Plan 16).
2. `kicad-cli sch erc` → `.tmp/p1/check_plan/erc_17_verify.json`: `/ui_board/` **`0` lỗi, `0` cảnh báo, `0` `endpoint_off_grid`**.
3. `kicad-cli sch export netlist` → `.tmp/p1/check_plan/net_17_verify.net` + `_audit_17.py`: **`0` dup refs, `0` missing footprints, `0` mixed Board1+Board2 nets**, kiểm tra pin-by-pin `J20`, `J21`, `U20`, `SW20`, `SW21`, `R30..R46`, `C40..C54`.
4. Xác nhận `ui_board.kicad_sch` giữ CRLF (`LF_ONLY=0`).
