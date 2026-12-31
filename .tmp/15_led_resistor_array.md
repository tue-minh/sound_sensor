# Plan 15: Thay 3 trở rời `R30/R31/R32` bằng trở băng 4 (`RN1` `Device:R_Pack04`, `R_Array_Convex_4x0603`, `1.5k`)

## Objective
Thay thế 3 điện trở rời `R30`, `R31`, `R32` (`0603`) trên mạch 3 LED báo trạng thái (`D2, D3, D4` — `PC13/PC14/PC15`) trong `sound_sensor/mcu.kicad_sch` bằng **1 trở băng 4 (`RN1`, `Device:R_Pack04`, `1.5k`, `Resistor_SMD:R_Array_Convex_4x0603`)**; bỏ trống (`no_connect`) phần tử thứ 4 (`RN1.4` và `RN1.5`).

## Verified Context
- Workspace: `d:\Project_Kicad\sound_sensor`
- KiCad 9.0.9 CLI: `D:\Kicad\bin\kicad-cli.exe`
- **Pre-extracted symbol (DO NOT read `Device.kicad_sym`!):** `d:\Project_Kicad\sound_sensor\.tmp\p1\r_pack04_sym.txt` (đã đổi `"R_Pack04"` → `"Device:R_Pack04"`, giữ `"R_Pack04_0_1"`, `"R_Pack04_1_1"`, đã indent sẵn để nhúng thẳng vào `(lib_symbols ...)`).
- Executor policy (`/live-bus-orchestrator`, channel `sound_sensor`): **live `cmdc` TUI** thực thi `P15-T1`, live `claude` TUI sẵn sàng hỗ trợ peer-to-peer nếu cần.
- Allowed File: `d:\Project_Kicad\sound_sensor\sound_sensor\mcu.kicad_sch` (instance path `/92a3d6fa-5518-4ec1-881a-e49db38cf71d/3d02391a-5394-4175-b0ee-8056b71e5712`, page `"2"`).
- Backup: `.tmp/p1/mcu_pre_15.kicad_sch`.
- `RN1` chưa được dùng trong toàn bộ project.
- Footprint: `Resistor_SMD:R_Array_Convex_4x0603` (pads `1..8` khớp 1:1).
- **Tọa độ chính xác khi đặt `RN1` tại `(152.4, 33.02, 270)`:**
  - Trái: `1=(147.32, 27.94)`, `2=(147.32, 30.48)`, `3=(147.32, 33.02)`, `4=(147.32, 35.56)`
  - Phải: `8=(157.48, 27.94)`, `7=(157.48, 30.48)`, `6=(157.48, 33.02)`, `5=(157.48, 35.56)`

## Atomic Tasks
- [ ] **[P2: `cmdc` | `P15-T1`]** Viết & chạy `.tmp/p1/patch_plan15.py` để sửa `sound_sensor/mcu.kicad_sch` từ `.tmp/p1/mcu_pre_15.kicad_sch`:
  1. Đọc và nhúng `.tmp/p1/r_pack04_sym.txt` vào `(lib_symbols ...)` của `mcu.kicad_sch`. (KHÔNG đọc `Device.kicad_sym`!).
  2. Xóa `R30`, `R31`, `R32`, 6 dây cũ ở `x >= 142.24` (`y in {25.4, 33.02, 40.64}`: `(142.24, y)->(144.78, y)` và `(152.4, y)->(154.94, y)`), và 3 `hierarchical_label "3v3_sys"` tại `(154.94, 25.4/33.02/40.64)`. Giữ nguyên `D2, D3, D4` (`LED_0603_1608Metric_Pad1.05x0.95mm_HandSolder`) và phía `PC13/PC14/PC15`.
  3. Đặt `RN1` (`Device:R_Pack04`, `Value = "1.5k"`, `Footprint = "Resistor_SMD:R_Array_Convex_4x0603"`) tại `(152.4, 33.02, 270)` với fresh UUIDv4 cho symbol và cả 8 pin.
  4. Đi dây nối `D2/D3/D4` (Anode `x=142.24`) tới `RN1` chân `1/2/3`:
     - `D2.2 (142.24, 25.4)` → `(144.78, 25.4)` → `(144.78, 27.94)` → `RN1.1 (147.32, 27.94)`
     - `D3.2 (142.24, 33.02)` → `(143.51, 33.02)` → `(143.51, 30.48)` → `RN1.2 (147.32, 30.48)`
     - `D4.2 (142.24, 40.64)` → `(144.78, 40.64)` → `(144.78, 33.02)` → `RN1.3 (147.32, 33.02)`
  5. Nối chung `RN1` chân `8, 7, 6` vào `3v3_sys`:
     - `(157.48, 27.94)->(160.02, 27.94)`, `(157.48, 30.48)->(160.02, 30.48)`, `(157.48, 33.02)->(160.02, 33.02)`
     - `(160.02, 27.94)->(160.02, 30.48)`, `(160.02, 30.48)->(160.02, 33.02)`, `(160.02, 30.48)->(162.56, 30.48)`
     - `junction` tại `(160.02, 30.48)`
     - `hierarchical_label "3v3_sys"` (`shape input`) tại `(162.56, 30.48, 0)` (`justify left`).
  6. Đặt `no_connect` lên phần tử thứ 4 bỏ trống: `RN1.4 (147.32, 35.56)` và `RN1.5 (157.48, 35.56)`.
  7. Giữ nguyên CRLF, cân bằng ngoặc, đúng instance path; chạy `kicad-cli` ERC và netlist để tự kiểm chứng trước khi gửi `DONE` qua `agent-bus`.

## Verification Checklist
- `D:\Kicad\bin\kicad-cli.exe sch erc --severity-all --format json --output "d:\Project_Kicad\sound_sensor\.tmp\p1\check_plan\erc_15.json" "d:\Project_Kicad\sound_sensor\sound_sensor\sound_sensor.kicad_sch"`
- `D:\Kicad\bin\kicad-cli.exe sch export netlist --format kicadsexpr --output "d:\Project_Kicad\sound_sensor\.tmp\p1\check_plan\net_15.net" "d:\Project_Kicad\sound_sensor\sound_sensor\sound_sensor.kicad_sch"`
- Tiêu chí đạt: `/mcu/` **0** ERC error, **0** non-grid warning, **0** `off_grid`; **86/86** linh kiện đủ footprint, **0** duplicate refs, `RN1` khớp 1:1 (`1↔D2.2, 2↔D3.2, 3↔D4.2, 6/7/8↔3v3_sys, 4/5 unconnected`).
