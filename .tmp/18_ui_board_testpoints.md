# Plan 18: Thêm 6 Test Point đặt tên rõ ràng vào Board 2 (`ui_board.kicad_sch`)

## 1. Objective
Thêm 6 pad **Test Point** (`TP20..TP25`, SMD tròn `D1.5mm`, không tốn linh kiện BOM) vào riêng **Board 2 ([ui_board.kicad_sch](file:///d:/Project_Kicad/sound_sensor/sound_sensor/ui_board.kicad_sch))** để thuận tiện đo nguồn, kẹp Logic Analyzer soi I2C và kiểm tra điện áp bơm charge pump OLED `~7.5V` khi bring-up.

**KHÔNG đụng tới Board 1** (`sound_sensor.kicad_sch`, `mcu.kicad_sch`, `codec.kicad_sch`, `power.kicad_sch`, `sound_sensor.kicad_pcb`).

## 2. Verified Context
- **KiCad version:** `9.0.9`
- **Root sheet UUID:** `92a3d6fa-5518-4ec1-881a-e49db38cf71d`
- **`ui_board` sheet UUID:** `2bc19bf3-a6dd-49c6-adb8-369631e526e3` (page `"5"`)
- **Pre-extracted symbols (KHÔNG đọc raw `*.kicad_sym`!):** `d:\Project_Kicad\sound_sensor\.tmp\p1\ui_board_syms.txt` — đã thêm **`Connector:TestPoint`**:
  - Pin `1` (`passive`), at `(0, 0, 90)`, `len=2.54` (hướng lên; đặt symbol ở `(x, y)` rot=0 thì đầu pin nằm ngay tại `(x, y)` — nối 1 đoạn wire thẳng xuống `(x, y + 2.54)` rồi gắn local label tương ứng).
- **Verified Footprint:** `TestPoint:TestPoint_Pad_D1.5mm`
- **Allowed Files:**
  - MODIFY: `d:\Project_Kicad\sound_sensor\.tmp\p1\_gen_ui_board.py`
  - MODIFY: `d:\Project_Kicad\sound_sensor\sound_sensor\ui_board.kicad_sch`

## 3. Danh sách 6 Test Point (`TP20..TP25`)
Đặt thành 1 khối gọn gàng ngay dưới `J21` (vùng trống `x ≈ 315..385, y ≈ 101..145`), tiêu đề `"Test Points (D1.5mm)"` ở `(320.04, 99.06)`:

| Ref | Value (tên hiển thị) | Net | Tọa độ gợi ý `(x, y)` | Mục đích đo |
|---|---|---|---|---|
| `TP20` | `TP_GND` | `UI_GND` | `(327.66, 111.76)` | Kẹp mass đồng hồ / Logic Analyzer |
| `TP21` | `TP_3V3` | `UI_3V3` | `(353.06, 111.76)` | Kiểm tra nguồn 3.3V qua cáp `J21` |
| `TP22` | `TP_SDA` | `UI_SDA` | `(378.46, 111.76)` | Soi gói I2C `0x20` / `0x3C` |
| `TP23` | `TP_SCL` | `UI_SCL` | `(327.66, 132.08)` | Soi clock I2C 400 kHz |
| `TP24` | `TP_OLED_VCC` | `OLED_VCC` | `(353.06, 132.08)` | Đo điện áp charge pump OLED (`~7.2–7.5V`) |
| `TP25` | `TP_OLED_RST` | `OLED_RST` | `(378.46, 132.08)` | Kiểm tra tín hiệu reset từ `U20.GP6` |

- `Reference` & `Value` đều **hiển thị rõ** (không hide), `Footprint = "TestPoint:TestPoint_Pad_D1.5mm"`, `in_bom yes`, `on_board yes`, `dnp no`.
- Giữ nguyên 100% các linh kiện & kết nối cũ của Plan 17 (`J20`, `J21`, `U20`, `SW20`, `SW21`, `R30..R46`, `C40..C54`, `#FLG201`, `#FLG202`).
- Giữ nguyên cách ly 100% (`0` global named `power:*` symbol), lưới `1.27 mm`, UUIDv4 duy nhất, paren cân bằng, CRLF (`LF_ONLY=0`).

## 4. Atomic Task
- **T1 `[cmdc Level 1: deepseek]`:**
  1. Cập nhật `.tmp/p1/_gen_ui_board.py` thêm `Connector:TestPoint` vào `lib_symbols` (đọc từ `.tmp/p1/ui_board_syms.txt`) và đặt 6 test point `TP20..TP25` theo bảng Mục 3.
  2. Chạy `_gen_ui_board.py` sinh lại `sound_sensor/ui_board.kicad_sch` (KHÔNG sửa `sound_sensor.kicad_sch` hay Board 1!).
  3. Xác nhận paren cân bằng, `LF_ONLY=0`, UUIDv4 duy nhất, `0` named `power:*` symbol, rồi gửi `DONE`.

## 5. Verification Checklist (Antigravity)
1. `git diff --stat -- sound_sensor/sound_sensor.kicad_sch sound_sensor/mcu.kicad_sch sound_sensor/codec.kicad_sch sound_sensor/power.kicad_sch` — không thay đổi thêm.
2. `kicad-cli sch erc` → `.tmp/p1/check_plan/erc_18_verify.json`: `/ui_board/` **`0` lỗi, `0` cảnh báo, `0` `endpoint_off_grid`**.
3. `kicad-cli sch export netlist` → `.tmp/p1/check_plan/net_18_verify.net` + `_audit_18.py`: **`127` linh kiện**, **`0` trùng ref**, **`0` thiếu footprint**, **`0` net trộn lẫn Board 1 ↔ Board 2**, kiểm tra `TP20..TP25` + `123` chân cũ đều khớp tuyệt đối.
4. Kiểm tra CRLF (`LF_ONLY=0`) trên `ui_board.kicad_sch`.
