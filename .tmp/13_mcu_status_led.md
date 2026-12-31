# Plan 13: Thêm LED báo trạng thái MCU (`D2` + `R30 1k`, Active-Low trên `PC13`)

## Objective
Thêm mạch LED báo trạng thái MCU (`D2` `LED_0603` + trở hạn dòng `R30 1k` `0603`, nối active-low `3v3_sys → R30 → D2(A→K) → PC13`) vào vùng trống rộng rãi trong `sound_sensor/mcu.kicad_sch` trên chân **`PC13` (`IC1.2`)** — góc thoáng nhất của gói `UFQFPN-48` (`PC13`, `PC14`, `PC15` đều trống kề nhau, cực kỳ dễ đi dây PCB).

## Verified Context
- Workspace: `d:\Project_Kicad\sound_sensor`
- KiCad 9.0.9 CLI: `D:\Kicad\bin\kicad-cli.exe`
- KiCad 9.0.9 Symbol Library: `D:\Kicad\share\kicad\symbols\Device.kicad_sym`
- Executor policy (`/cmdc-orchestrator`): **CHỈ dùng `command-code` (`cmdc -p`)**.
- Allowed File: `d:\Project_Kicad\sound_sensor\sound_sensor\mcu.kicad_sch` (instance path `/92a3d6fa-5518-4ec1-881a-e49db38cf71d/3d02391a-5394-4175-b0ee-8056b71e5712`, page `"2"`).
- Backup: `.tmp/p1/mcu_pre_13.kicad_sch`.
- **Refs chưa dùng đã xác minh:** `D2` (`D1` đã có), `R30` (`R1..R29` đã có).
- **Lý do chọn `PC13` (`IC1.2`):**
  - Cạnh `IC1` quanh `PC13/PC14/PC15` (`Pin 2/3/4`) hoàn toàn trống (`PC14, PC15` đang `no_connect`), dễ thoát dây PCB nhất.
  - Chuẩn kit STM32F411 Black Pill.
  - Dòng active-low: `I_LED = (3.3V - 2.0V) / 1000Ω ≈ 1.3 mA < 3 mA` (an toàn tuyệt đối cho giới hạn Backup Domain của `PC13`).
- **Symbol cần nhúng vào `lib_symbols` của `mcu.kicad_sch` (copy trực tiếp từ `Device.kicad_sym`, không có `extends`):**
  - `Device:LED`: đổi `(symbol "LED"` → `(symbol "Device:LED"`, giữ sub-symbols `"LED_0_1"`, `"LED_1_1"`. Pins: `1=K` at `(-3.81, 0, 0)`, `2=A` at `(3.81, 0, 180)`.
  - `Device:R`: đổi `(symbol "R"` → `(symbol "Device:R"`, giữ sub-symbols `"R_0_1"`, `"R_1_1"`. Pins: `1` at `(0, 3.81, 270)`, `2` at `(0, -3.81, 90)`.
- **Vùng trống đặt mạch trong `mcu.kicad_sch` (`x = 130..160, y = 25.4`):**
  - `label "PC13"` tại `(132.08, 25.4, 180)` (`justify right bottom`) → wire `(132.08, 25.4) -> (134.62, 25.4)`
  - `D2` (`Device:LED`, `Value = "LED_STATUS"`, `Footprint = "LED_SMD:LED_0603_1608Metric"`) tại `(138.43, 25.4, 0)`: `1(K)` tại `(134.62, 25.4)`, `2(A)` tại `(142.24, 25.4)`
  - wire `(142.24, 25.4) -> (144.78, 25.4)`
  - `R30` (`Device:R`, `Value = "1k"`, `Footprint = "Resistor_SMD:R_0603_1608Metric"`) tại `(148.59, 25.4, 90)`: 2 đầu chân nằm tại `(144.78, 25.4)` và `(152.40, 25.4)`
  - wire `(152.40, 25.4) -> (154.94, 25.4)` → `hierarchical_label "3v3_sys"` (`shape input`) tại `(154.94, 25.4, 0)` (`justify left`).

## Allowed Files (Scope Lock)
- `sound_sensor/mcu.kicad_sch` (DUY NHẤT file schematic này)
- Script tạm đặt tại `d:\Project_Kicad\sound_sensor\.tmp\p1\`
- **Không chạm:** `sound_sensor/sound_sensor.kicad_sch`, `sound_sensor/codec.kicad_sch`, `sound_sensor/power.kicad_sch`, `*.kicad_pro`, `*.kicad_pcb`.

## Verification Checklist
- `D:\Kicad\bin\kicad-cli.exe sch erc --severity-all --format json --output "d:\Project_Kicad\sound_sensor\.tmp\p1\check_plan\erc_13.json" "d:\Project_Kicad\sound_sensor\sound_sensor\sound_sensor.kicad_sch"`
- `D:\Kicad\bin\kicad-cli.exe sch export netlist --format kicadsexpr --output "d:\Project_Kicad\sound_sensor\.tmp\p1\check_plan\net_13.net" "d:\Project_Kicad\sound_sensor\sound_sensor\sound_sensor.kicad_sch"`
- Tiêu chí đạt:
  - `/mcu/` đạt **0** ERC errors và **0** non-grid warnings.
  - **84/84** linh kiện đủ footprint, **0** duplicate refs.
  - Netlist xác nhận: `D2.1 (K) → /mcu/PC13 (IC1.2)`, `D2.2 (A) → Net-(D2-A) (R30.1)`, `R30.2 → /mcu/3v3_sys`.
