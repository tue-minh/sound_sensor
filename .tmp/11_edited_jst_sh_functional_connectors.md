# Changelog 11: Loại `J3`/`J4` khỏi PCB/BOM và thêm 4 cụm connector chức năng JST-SH 1.00mm (`J9`..`J12`)

## 1. Tóm tắt thay đổi & phân bổ ưu tiên (P1 vs P2)
- **Git Pre-Flight (Orchestrator trực tiếp):** Wrapper subagent `command-code` lỗi registry (`tool "call_mcp_tool" not found`), nên Orchestrator chạy trực tiếp `git status --porcelain` & `git fetch` (`main...origin/main`, `0 ahead / 0 behind`, `sound_sensor/sound_sensor.kicad_pcb` đã dirty từ trước, `0` lock file).
- **P1 (`claude-code` Level 1: `sonnet --effort high`, gọi trực tiếp qua MCP `run_claude`):** Backup `sound_sensor/mcu.kicad_sch` sang `.tmp/p1/mcu_pre_11.kicad_sch`, viết và chạy `.tmp/p1/apply_11.py` patch in-place (diff so với backup: **`+2115 / -7` dòng**, giữ nguyên **CRLF**: `11557` CRLF / `0` LF-only):
  - Nâng khổ giấy `(paper "A5")` → `(paper "A4")`.
  - Giữ nguyên `J3` (`MCU_LEFT`) và `J4` (`MCU_RIGHT`) cùng toàn bộ dây/nhãn trên schematic, đặt cờ `(in_bom no) (on_board no) (dnp yes)` để loại khỏi PCB và BOM.
  - Nhúng phẳng 3 symbol `Conn_01x04_MountingPin`, `Conn_01x05_MountingPin`, `Conn_01x07_MountingPin` từ `Connector_Generic_MountingPin.kicad_sym`.
  - Đặt 4 connector cắm ngang **JST-SH 1.00mm** (`J9`..`J12`) ở vùng phải trang `A4` trên lưới `1.27mm`, tất cả chân cơ khí `MP` nối `GND`.
- **P2 (`command-code` Level 1 free `reflection/beam-contributor:free`):** Bị `STALLED` (`idle_timeout`) khi viết changelog nên Orchestrator ghi trực tiếp file này.

## 2. Danh sách file & bảng kết nối đã xác minh
- **File schematic duy nhất đã sửa:** `sound_sensor/mcu.kicad_sch`
- **Connector cũ (giữ schematic, loại khỏi PCB/BOM):**
  - `J3` (`MCU_LEFT`, `(177.165, 55.88)`): `(in_bom no) (on_board no) (dnp yes)`
  - `J4` (`MCU_RIGHT`, `(172.72, 81.28)`): `(in_bom no) (on_board no) (dnp yes)`
- **4 cụm connector mới (JST-SH 1.00mm cắm ngang, `MP → GND`):**

| Ref | Value | Tọa độ | Footprint | Pinout (đã đối chiếu `net_11.net`) |
| :--- | :--- | :---: | :--- | :--- |
| **`J9`** | `LCD_SPI` | `(228.6, 38.1)` | `JST_SH_SM07B-SRSS-TB_1x07-1MP_P1.00mm_Horizontal` | `1: /mcu/3v3_sys`, `2: GND`, `3: /mcu/PA5 (IC1.15)`, `4: /mcu/PA7 (IC1.17)`, `5: /mcu/PA4 (IC1.14)`, `6: /mcu/PA3 (IC1.13)`, `7: /mcu/PB0 (IC1.18)`, `MP: GND` |
| **`J10`** | `COMM_UART` | `(228.6, 88.9)` | `JST_SH_SM05B-SRSS-TB_1x05-1MP_P1.00mm_Horizontal` | `1: /mcu/3v3_sys`, `2: GND`, `3: /mcu/PA9 (IC1.30)`, `4: /mcu/PA10 (IC1.31)`, `5: /mcu/PA8 (IC1.29)`, `MP: GND` |
| **`J11`** | `I2C1_EXT` | `(266.7, 38.1)` | `JST_SH_SM04B-SRSS-TB_1x04-1MP_P1.00mm_Horizontal` | `1: GND`, `2: /mcu/3v3_sys`, `3: /mcu/PB9 (IC1.46)`, `4: /mcu/PB8 (IC1.45)`, `MP: GND` |
| **`J12`** | `GPIO_TIM` | `(266.7, 88.9)` | `JST_SH_SM05B-SRSS-TB_1x05-1MP_P1.00mm_Horizontal` | `1: /mcu/3v3_sys`, `2: GND`, `3: /mcu/PA15 (IC1.38)`, `4: /mcu/PB10 (IC1.21)`, `5: /mcu/PC13 (IC1.2)`, `MP: GND` |

- **Các file phụ trợ dưới `.tmp/`:** `.tmp/p1/mcu_pre_11.kicad_sch`, `.tmp/p1/apply_11.py`, `.tmp/p1/check_plan/erc_baseline.json`, `.tmp/p1/check_plan/erc_11.json`, `.tmp/p1/check_plan/net_11.net`.

## 3. Lệnh kiểm tra & kết quả thực tế
- **KiCad CLI:** `C:\Users\nguye\AppData\Local\Programs\KiCad\9.0\bin\kicad-cli.exe`
- **ERC (`erc_baseline.json` vs `erc_11.json`):** Giống hệt 100% — `errors = 5` (đều là `power_pin_not_driven` tồn đọng cũ ở `/`, `/codec/` ×3, `/power/`; **`/mcu/`: `0` violations**), `total_violations = 358` (`endpoint_off_grid: 337`, `lib_symbol_issues: 15`, `lib_symbol_mismatch: 1` đều tồn đọng cũ ở `/`). **0 lỗi mới**, **0 `pin_not_connected`**, **0 `wire_dangling`**, **0 `label_dangling`**, **0 `footprint_link_issues`**.
- **Netlist (`net_11.net`):**
  - Tổng **`81` linh kiện**, **`0` duplicate refs**.
  - **`J3` và `J4` không xuất hiện trong `net_11.net`** (xác nhận `on_board no`).
  - Cả 3 footprint `JST_SH_SM04B/05B/07B-SRSS-TB_1x0N-1MP_P1.00mm_Horizontal` tồn tại đầy đủ trong `Connector_JST.pretty`.
  - Đã kiểm tra pin-by-pin đủ **100% chân** (`1..N` và `MP`) của `J9..J12`, khớp đúng `IC1`, `/mcu/3v3_sys` (23 node), và `GND` (69 node).
- **Diff & phạm vi:**
  - `git status --porcelain`: chỉ có `sound_sensor/mcu.kicad_sch` mới bị sửa (cộng với `sound_sensor/sound_sensor.kicad_pcb` đã dirty từ trước và các file `.tmp/`).
  - `git diff --stat sound_sensor/mcu.kicad_sch` báo `+5365 / -3257` do chênh lệch so với bản commit cũ trên git; diff trực tiếp so với `.tmp/p1/mcu_pre_11.kicad_sch` chỉ **`+2115 / -7` dòng**.

## 4. Lưu ý / bước tiếp theo
- Mở KiCad, kiểm tra trực quan [mcu.kicad_sch](file:///c:/Users/nguye/OneDrive/Desktop/sound_sensor/sound_sensor/mcu.kicad_sch) (trang A4, 4 cụm `J9..J12` bên phải, `J3`/`J4` có đánh dấu DNP/exclude), sau đó nhấn **Update PCB from Schematic** để tự gỡ footprint `J3`/`J4` và nạp 4 footprint `JST-SH 1.00mm` cắm ngang mới.
- **Lưu ý Timer (firmware):** Nên gán `SW2` (`PA0/PA1`) vào `TIM5` (Encoder Mode) để `TIM2` hoàn toàn rảnh phục vụ PWM / Input Capture trên `PA15` (`TIM2_CH1`) và `PB10` (`TIM2_CH3`) ở `J12`.
- `PC13` (`J12.5`) thuộc backup domain (dòng tải thấp ≤ 3 mA, tốc độ chậm).
- Lưu ý môi trường: `command-code` free model (`reflection/beam-contributor:free`) bị `idle_timeout` ở `effort: high`, và wrapper subagent `command-code` đang báo thiếu `call_mcp_tool` trong registry sau khi restart server; gọi trực tiếp MCP `run_claude` / `run_cmdc` vẫn hoạt động.
