# Plan 10: Nối chân & gán footprint EC11 cho 2 `RotaryEncoder_Switch` (`SW2`, `SW3`) trong `mcu.kicad_sch`

## Objective
Lên sơ đồ kết nối tối ưu bằng Hardware Timer Encoder Mode cho 2 bộ mã hóa vòng xoay `SW2` và `SW3` (`Device:RotaryEncoder_Switch`) trong `sound_sensor/mcu.kicad_sch`, nối đầy đủ tín hiệu về `IC1` (`STM32F411CCU6TR`) qua local label gọn gàng, và gán footprint chuẩn KiCad 9.0.9 cho encoder `EC11`.

## Verified Context
- Workspace: `d:\Project_Kicad\sound_sensor`
- KiCad 9.0.9 CLI: `D:\Kicad\bin\kicad-cli.exe`
- Executor policy (`/cmdc-orchestrator`): **CHỈ dùng `command-code` (`cmdc -p`)**, tuyệt đối không gọi `claude-code`.
- Lock guard: không có `~*.lck` trong `d:\Project_Kicad\sound_sensor\sound_sensor\`.
- Allowed File: `d:\Project_Kicad\sound_sensor\sound_sensor\mcu.kicad_sch` (instance path `/92a3d6fa-5518-4ec1-881a-e49db38cf71d/3d02391a-5394-4175-b0ee-8056b71e5712`, page `"2"`).
- **Placed symbols verified on disk:**
  - `SW2` (`Device:RotaryEncoder_Switch`, uuid `5d809297-81dd-46e2-aceb-601132e98c8d`, at `(135.255, 57.785, 0)`):
    - `A` at `(127.635, 55.245)` → wire to `(125.095, 55.245)` → `label "PA0"` (`TIM2_CH1` / `TIM5_CH1`, 32-bit Hardware Encoder 1)
    - `C` at `(127.635, 57.785)` → wire to `(125.095, 57.785)` → `power:GND` (`rot=90` pointing left) **hoặc** `label "GND"` (tốt nhất dùng `power:GND` ref `#PWR090`, kiểm tra không trùng `#PWR*` hiện có)
    - `B` at `(127.635, 60.325)` → wire to `(125.095, 60.325)` → `label "PA1"` (`TIM2_CH2` / `TIM5_CH2`)
    - `S1` at `(142.875, 55.245)` → wire to `(145.415, 55.245)` → `label "PA2"` (`GPIO_Input` / `EXTI2`, nút nhấn Encoder 1)
    - `S2` at `(142.875, 60.325)` → wire to `(145.415, 60.325)` → `(145.415, 62.865)` → `power:GND` (`rot=0`, ref `#PWR091`)
  - `SW3` (`Device:RotaryEncoder_Switch`, uuid `39003bf6-5211-4459-9105-ee736a980881`, at `(135.255, 76.835, 0)`):
    - `A` at `(127.635, 74.295)` → wire to `(125.095, 74.295)` → `label "PB4"` (`TIM3_CH1`, 16-bit Hardware Encoder 2)
    - `C` at `(127.635, 76.835)` → wire to `(125.095, 76.835)` → `power:GND` (`rot=90`, ref `#PWR092`)
    - `B` at `(127.635, 79.375)` → wire to `(125.095, 79.375)` → `label "PB5"` (`TIM3_CH2`)
    - `S1` at `(142.875, 74.295)` → wire to `(145.415, 74.295)` → `label "PB3"` (`GPIO_Input` / `EXTI3`, nút nhấn Encoder 2)
    - `S2` at `(142.875, 79.375)` → wire to `(145.415, 79.375)` → `(145.415, 81.915)` → `power:GND` (`rot=0`, ref `#PWR093`)
- **Note về hướng `power:GND` trong KiCad:** Trước khi đặt `power:GND` xoay `90`, kiểm tra tọa độ pin `1` của symbol `power:GND` trong `mcu.kicad_sch` (thường ở `(0, 0)` nhưng nên xác nhận!).
- **Verified KiCad 9.0.9 Footprint:**
  - `Rotary_Encoder:RotaryEncoder_Alps_EC11E-Switch_Vertical_H20mm` (pads `['A', 'B', 'C', 'MP', 'S1', 'S2']`, khớp 1:1 với chân `A, B, C, S1, S2` của `Device:RotaryEncoder_Switch`).
- **Existing MCU pin connections:** `PA0, PA1, PA2` đang nối `IC1.10/11/12` ↔ `J3.7/9/11`; `PB3, PB4, PB5` đang nối `IC1.39/40/41` ↔ `J4.2/4/6` (nên gắn cùng `label` sẽ nối song song với `IC1` và hàng rào breakout `J3`/`J4` để tiện đo/debug).

## Allowed Files (Scope Lock)
- `sound_sensor/mcu.kicad_sch` (DUY NHẤT 1 file schematic này)
- Script tạm đặt tại `d:\Project_Kicad\sound_sensor\.tmp\p1\`
- **Không chạm:** `sound_sensor/sound_sensor.kicad_sch`, `sound_sensor/codec.kicad_sch`, `sound_sensor/power.kicad_sch`, `*.kicad_pro`, `*.kicad_pcb`, `README.md`, `.agents/`, `.tmp/01_*`..`.tmp/09_*`.

## Constraints
- Minimal in-place KiCad 9.0 S-expression edit; giữ nguyên CRLF, UUID cũ, tọa độ cũ, không chạm bất kỳ linh kiện nào ngoài `SW2`, `SW3`.
- UUIDv4 duy nhất cho mọi phần tử mới; đúng `(instances ...)` path của `mcu.kicad_sch`.
- Kiểm tra không trùng `#PWR*` across toàn bộ project trước khi chọn ref cho 4 ký hiệu `power:GND`.
- Không chạy `git commit`, `git push`, `git reset --hard`, `git clean -fd`. Không xóa `.tmp/`.

## Atomic Tasks
- [ ] **[command-code Level 2 (`deepseek/deepseek-v4.1-flash --effort high`)]**
  1. Backup `sound_sensor/mcu.kicad_sch` sang `.tmp/p1/mcu_pre_10.kicad_sch`.
  2. Gán `(property "Footprint" "Rotary_Encoder:RotaryEncoder_Alps_EC11E-Switch_Vertical_H20mm"` cho `SW2` và `SW3`.
  3. Viết & chạy 1 script Python ngắn `.tmp/p1/apply_10.py` nối dây + `label` + 4 ký hiệu `power:GND` (đúng instance path) cho 10 chân của `SW2` và `SW3` như bảng trên, kiểm tra cân bằng dấu ngoặc và CRLF.
  4. Kiểm chứng bằng `D:\Kicad\bin\kicad-cli.exe sch erc --severity-all --format json` và `sch export netlist --format kicadsexpr` trên root sheet `sound_sensor/sound_sensor.kicad_sch`.

## Verification Checklist
- `D:\Kicad\bin\kicad-cli.exe sch erc --severity-all --format json --output "d:\Project_Kicad\sound_sensor\.tmp\p1\check_plan\erc_10.json" "d:\Project_Kicad\sound_sensor\sound_sensor\sound_sensor.kicad_sch"`
- `D:\Kicad\bin\kicad-cli.exe sch export netlist --format kicadsexpr --output "d:\Project_Kicad\sound_sensor\.tmp\p1\check_plan\net_10.net" "d:\Project_Kicad\sound_sensor\sound_sensor\sound_sensor.kicad_sch"`
- Tiêu chí đạt:
  - **0** ERC errors trên cả 4 sheet.
  - **0** `pin_not_connected`, **0** `wire_dangling`, **0** `label_dangling`, **0** `footprint_link_issues`, **0** duplicate refs, **0** missing footprints (`80` linh kiện).
  - Netlist audit xác nhận:
    - `SW2` (`Rotary_Encoder:RotaryEncoder_Alps_EC11E-Switch_Vertical_H20mm`): `A → /mcu/PA0 (IC1.10, J3.7)`, `B → /mcu/PA1 (IC1.11, J3.9)`, `C → GND`, `S1 → /mcu/PA2 (IC1.12, J3.11)`, `S2 → GND`.
    - `SW3` (`Rotary_Encoder:RotaryEncoder_Alps_EC11E-Switch_Vertical_H20mm`): `A → /mcu/PB4 (IC1.40, J4.4)`, `B → /mcu/PB5 (IC1.41, J4.6)`, `C → GND`, `S1 → /mcu/PB3 (IC1.39, J4.2)`, `S2 → GND`.
