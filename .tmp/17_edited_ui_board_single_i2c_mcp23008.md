# Nhật ký chỉnh sửa 17: Chuyển Board 2 (`ui_board`) sang Hướng A — 1 cáp JST-SH 4P duy nhất (`I2C2` + `MCP23008-xSO` + OLED `SSD1306` I2C)

- **Kế hoạch gốc:** [.tmp/17_ui_board_single_i2c_mcp23008.md](file:///d:/Project_Kicad/sound_sensor/.tmp/17_ui_board_single_i2c_mcp23008.md)
- **Báo cáo thay đổi:** [.tmp/17_edited_ui_board_single_i2c_mcp23008.md](file:///d:/Project_Kicad/sound_sensor/.tmp/17_edited_ui_board_single_i2c_mcp23008.md)
- **Ngày thực hiện:** `2027-01-01`
- **Luồng thực thi:** `/cmdc-orchestrator` (`cmdc` phiên mới `17_ui_board_i2c` qua `agent-bus` channel `sound_sensor`, kiểm tra 4 cổng bởi Antigravity)

## 1. Tóm tắt thay đổi
- **Giảm từ 5 cáp JST-SH xuống còn 1 cáp duy nhất (`J21` ↔ Board 1 `J11 I2C2_EXT`).** Xóa hoàn toàn `J22..J25`. Chừa trống toàn bộ `J9, J10, J12, J13` trên Board 1.
- **Không đụng tới Board 1:** giữ nguyên [mcu.kicad_sch](file:///d:/Project_Kicad/sound_sensor/sound_sensor/mcu.kicad_sch), [codec.kicad_sch](file:///d:/Project_Kicad/sound_sensor/sound_sensor/codec.kicad_sch), [power.kicad_sch](file:///d:/Project_Kicad/sound_sensor/sound_sensor/power.kicad_sch) và ô sheet duy nhất trong [sound_sensor.kicad_sch](file:///d:/Project_Kicad/sound_sensor/sound_sensor/sound_sensor.kicad_sch).
- **File cập nhật:** [ui_board.kicad_sch](file:///d:/Project_Kicad/sound_sensor/sound_sensor/ui_board.kicad_sch) (sinh lại từ [.tmp/p1/_gen_ui_board.py](file:///d:/Project_Kicad/sound_sensor/.tmp/p1/_gen_ui_board.py) dùng 7 symbol trong [.tmp/p1/ui_board_syms.txt](file:///d:/Project_Kicad/sound_sensor/.tmp/p1/ui_board_syms.txt)).

## 2. Sơ đồ cáp nối & Địa chỉ I2C2 (400 kHz)

### Cáp duy nhất: Board 2 `J21` (`B1_I2C2_EXT`) ↔ Board 1 `J11` (`I2C2_EXT`)
| Pin | Net Board 2 | Chân Board 1 `J11` | Chức năng |
|---|---|---|---|
| `1` | `UI_SDA` | `PB3` | `I2C2_SDA` (`AF09`, nhớ bật SWD-only nhả `JTDO`) |
| `2` | `UI_SCL` | `PB10` | `I2C2_SCL` (`AF04`) |
| `3` | `UI_3V3` | `3v3_sys` | Nguồn 3.3V |
| `4` | `UI_GND` | `GND` | Mass |
| `MP` | `UI_GND` | `GND` | Vỏ chống nhiễu/giữ cơ khí |

### Địa chỉ thiết bị trên bus `I2C2`
| Linh kiện | IC / Model | Địa chỉ 7-bit | Cấu hình chân |
|---|---|---|---|
| `J20` (`Display:OLED-128O064D`) | `SSD1306` 0.96" 128×64 | **`0x3C`** | `BS[2:0] = 010` (`BS1=UI_3V3`), `SA0 (D/C#) = 0`, `D1 = D2 = UI_SDA` |
| `U20` (`SOIC-18W_7.5x11.6mm_P1.27mm`) | `MCP23008-xSO` | **`0x20`** | `A2 = A1 = A0 = UI_GND` |

### Phân bổ GPIO của `U20` (`MCP23008-xSO`) & linh kiện bổ sung
- `GP0..GP2` → `ENC1_A, ENC1_B, ENC1_SW` (`SW20 EC11_FREQ` qua lọc RC `R31..R36`, `C46..C48`)
- `GP3..GP5` → `ENC2_A, ENC2_B, ENC2_SW` (`SW21 EC11_AMP` qua lọc RC `R37..R42`, `C49..C51`)
- `GP6` → `OLED_RST` (điều khiển cứng `RES#` của `J20`, pull-up `R45 10k` + tụ `C54 100nF`)
- `GP7`, `INT`, `NC` → `unconnected`
- `~RESET` → `MCP_RST` (pull-up `R46 10k` lên `UI_3V3`)
- Pull-up I2C: `R43 (4.7k)` trên `UI_SCL`, `R44 (4.7k)` trên `UI_SDA`
- Decoupling `U20`: `C53 (100nF)` cạnh chân `VDD (18)`
- `#FLG201 / #FLG202` (`power:PWR_FLAG`): gắn trên local label `UI_3V3` / `UI_GND` (dập `power_pin_not_driven`, không tạo global net)

## 3. Kết quả kiểm tra 4 cổng (Antigravity)
- **ERC** ([erc_17_verify.json](file:///d:/Project_Kicad/sound_sensor/.tmp/p1/check_plan/erc_17_verify.json), exit `0`):
  - **`/ui_board/`:** **`0` lỗi, `0` cảnh báo, `0` `endpoint_off_grid`**.
  - Các sheet Board 1 không phát sinh lỗi/cảnh báo mới (`/`: `1E/362W`, `/mcu/`: `0`, `/codec/`: `3E`, `/power/`: `1E`).
- **Netlist & Cách ly** ([net_17_verify.net](file:///d:/Project_Kicad/sound_sensor/.tmp/p1/check_plan/net_17_verify.net), exit `0`):
  - `121` linh kiện, **`0` trùng ref**, **`0` thiếu footprint**, **`J22..J25` đã xóa sạch**.
  - **`MIXED_BOARD1_BOARD2_NETS = 0`** (cách ly điện 100% giữa Board 1 và Board 2).
  - **`123/123` chân khớp tuyệt đối** (`J20.7`, `U20.7`, `U20.8`, `U20.17` đều `unconnected`).
- **Định dạng file:** `ui_board.kicad_sch` (`CRLF=7750, LF_ONLY=0`, **chỉ có `power:PWR_FLAG`, `0` ký hiệu `power:*` có tên net**).
