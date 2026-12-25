# Plan 09: SWD 1×4, Ideal Diode ORing (`SI2301` + `SS8550`), Hàng rào MCU `2×6` đôi, Sửa `BOOT0` & `PWR_FLAG`

## Objective
Hoàn thiện toàn bộ các phần còn lại trên schematic `sound_sensor`: thêm header nạp `SWD 1×4` (`J5`), mạch **Ideal Diode ORing + chống ngược cực** dùng P-MOSFET `SI2301` + cặp PNP `SS8550` giữa `3v3_ldo` (`U3 AMS1117-3.3`) và `3v3_swd` (`J5.1`), chia đôi 21 GPIO trống của `STM32F411CCUx` ra 2 hàng rào `2×6` (`J6`, `J7`), sửa lỗi dây hở `1.27 mm` ở `BOOT0` (`J2`) kèm gán footprint `PinHeader_1x02_P2.54mm_Vertical`, và bổ sung `PWR_FLAG` để xử lý `power_pin_not_driven`.

## Verified Context
- Workspace: `d:\Project_Kicad\sound_sensor`
- KiCad 9.0.9 CLI: `D:\Kicad\bin\kicad-cli.exe`
- KiCad 9.0.9 Libraries: `D:\Kicad\share\kicad\symbols\`, `D:\Kicad\share\kicad\footprints\`
- Lock guard: không có `~*.lck` trong `sound_sensor\`.
- Git pre-flight: branch `main`, `0 ahead / 0 behind` (có thay đổi chưa commit của người dùng — không hoàn tác/ghi đè/commit).
- **Existing Reference Designators (KHÔNG trùng):**
  `C1..C29`, `FB1`, `J1..J4`, `R1..R25`, `SW2`, `TP1`, `U1..U4`, `Y1`
- **Verified Sheet Hierarchy & Instance Paths:**
  - Root (`sound_sensor.kicad_sch`): `/92a3d6fa-5518-4ec1-881a-e49db38cf71d` (page `"1"`)
  - `mcu` (`mcu.kicad_sch`): `/92a3d6fa-5518-4ec1-881a-e49db38cf71d/3d02391a-5394-4175-b0ee-8056b71e5712` (page `"2"`)
    - Sheet block on root: `(at 101.6 45.085)` `(size 40.005 31.115)`; left edge `x = 101.6`, existing pin `3v3_sys` at `(101.6, 50.165, 180)`.
  - `codec` (`codec.kicad_sch`): `/92a3d6fa-5518-4ec1-881a-e49db38cf71d/9f968dbb-035b-4515-9c38-77d77b53f72f` (page `"3"`)
  - `power` (`power.kicad_sch`): `/92a3d6fa-5518-4ec1-881a-e49db38cf71d/802301aa-b722-40aa-bd0d-a7dcaf1cdd58` (page `"4"`)
    - Sheet block on root: `(at 61.595 44.45)` `(size 20.32 7.62)`; right edge `x = 81.915`, existing pins `3v3_analog` at `(81.915, 46.355, 0)` and `3v3_sys` at `(81.915, 50.165, 0)`.
- **Verified KiCad 9.0.9 Symbols & Footprints (bắt buộc flatten `extends` khi nhúng vào `lib_symbols` — KHÔNG để `(extends ...)` trong `.kicad_sch`):**
  - `Transistor_FET:DMG2301L` (extends `TP0610T`, Pin `1=G, 2=S, 3=D`) → đặt `Value = "SI2301"`, `Footprint = "Package_TO_SOT_SMD:SOT-23"`
  - `Transistor_BJT:SS8550` (extends `Q_PNP_BEC`, Pin `1=B, 2=E, 3=C`) → đặt `Value = "SS8550"`, `Footprint = "Package_TO_SOT_SMD:SOT-23"`
  - `Connector_Generic:Conn_01x04` → `Connector_PinHeader_2.54mm:PinHeader_1x04_P2.54mm_Vertical`
  - `Connector_Generic:Conn_02x06_Odd_Even` → `Connector_PinHeader_2.54mm:PinHeader_2x06_P2.54mm_Vertical`
  - `Connector_PinHeader_2.54mm:PinHeader_1x02_P2.54mm_Vertical` (gán cho `J2` hiện có)
  - `Device:R` → `Resistor_SMD:R_0603_1608Metric`
  - `Device:C` → `Capacitor_SMD:C_0603_1608Metric`
  - `power:PWR_FLAG`
- **Verified `BOOT0` bug in `sound_sensor/mcu.kicad_sch`:**
  - Wire `(137.16, 42.545) -> (142.875, 42.545)` dừng ở `x = 142.875`, còn `global_label "BOOT0"` nằm ở `(144.145, 42.545, 0)` (hở `1.27 mm`).
  - `J2` (`Connector_Generic:Conn_01x02` at `130.81, 42.545, 180`) đang có `Footprint ""`.
- **Shared Hierarchical Label Contract:** **`3v3_swd`** (chữ thường, thống nhất giữa `mcu.kicad_sch` → `sound_sensor.kicad_sch` → `power.kicad_sch`).

## Allowed Files (Scope Lock — Disjoint Partition)
- **[P1: `claude-code`]** (chỉ sửa 2 file này):
  - `sound_sensor/mcu.kicad_sch`
  - `sound_sensor/sound_sensor.kicad_sch`
- **[P2: `command-code`]** (chỉ sửa 2 file này):
  - `sound_sensor/power.kicad_sch`
  - `sound_sensor/codec.kicad_sch`
- **Không được chạm:** `sound_sensor/sound_sensor.kicad_pro`, `sound_sensor/sound_sensor.kicad_pcb`, `README.md`, `.agents/`, và `.tmp/01_*`..`.tmp/08_*`. Script tạm đặt trong `d:\Project_Kicad\sound_sensor\.tmp\p1\`.

## Constraints
- Minimal in-place KiCad 9.0 S-expression edit; giữ nguyên CRLF, UUID cũ, tọa độ cũ, không chạm 8 đường kết nối codec-MCU đã hoàn thành ở Plan 08, không chạm `MIC_IN J3`, `SPEAKER_OUT J4`, hay `J4 (MIC_IN_MONO)` DNP.
- UUIDv4 duy nhất cho mọi phần tử mới; đúng `(instances ...)` path của từng sheet.
- Không để `(extends ...)` trong `lib_symbols` của `.kicad_sch`; kiểm tra mọi pin số khớp pad footprint 1:1.
- Không chạy `git commit`, `git push`, `git reset --hard`, `git clean -fd`. Không xóa `.tmp/`.

## Atomic Tasks

- [ ] **[P1: `claude-code` | Level 1 (`--model sonnet --effort high`)]**
  1. Trong `sound_sensor/mcu.kicad_sch` (giữ giấy `A5` hoặc nâng lên `A4` nếu cần bố trí thoáng, sạch, không chồng lấp):
     - **Sửa `BOOT0` (`J2`):** nối dây `(142.875, 42.545) -> (144.145, 42.545)` để kết nối `J2.1 / R2.1 / C29.1` vào `global_label "BOOT0"` (`U2.44`), và gán `Footprint` của `J2` thành `Connector_PinHeader_2.54mm:PinHeader_1x02_P2.54mm_Vertical`.
     - **Thêm header nạp `SWD` (`J5`, `Connector_Generic:Conn_01x04`, `Value = "SWD"`, `Footprint = "Connector_PinHeader_2.54mm:PinHeader_1x04_P2.54mm_Vertical"`):**
       - Pin 1 → `hierarchical_label "3v3_swd"` (`shape output` hoặc `bidirectional`)
       - Pin 2 → `global_label "SWD_IO"` (khớp `U2.34 PA13`)
       - Pin 3 → `global_label "SWD_CLK"` (khớp `U2.37 PA14`)
       - Pin 4 → `GND` (`power:GND`)
     - **Xóa 21 cờ `no_connect` cũ trên `U2`** (các chân `PC13, PC14, PC15, PA0..PA5, PA7..PA10, PA15, PB0, PB3..PB5, PB8..PB10`) và gắn nhãn local (`label`) tương ứng trực tiếp vào đầu mỗi chân đó.
     - **Thêm 2 hàng rào Pinout MCU `2×6` (`Connector_Generic:Conn_02x06_Odd_Even`, `Footprint = "Connector_PinHeader_2.54mm:PinHeader_2x06_P2.54mm_Vertical"`):**
       - `J6` (`Value = "MCU_LEFT"`):
         - Chân lẻ (`1, 3, 5, 7, 9, 11`): `PC13`, `PC14`, `PC15`, `PA0`, `PA1`, `PA2`
         - Chân chẵn (`2, 4, 6, 8, 10, 12`): `PA3`, `PA4`, `PA5`, `PA7`, `PB0`, `GND`
       - `J7` (`Value = "MCU_RIGHT"`):
         - Chân lẻ (`1, 3, 5, 7, 9, 11`): `PB10`, `PA8`, `PA9`, `PA10`, `PA15`, `3v3_sys` (dùng `hierarchical_label "3v3_sys"` giống các chân VDD khác trong `mcu.kicad_sch`)
         - Chân chẵn (`2, 4, 6, 8, 10, 12`): `PB3`, `PB4`, `PB5`, `PB8`, `PB9`, `GND`
     - Nhúng symbol `Connector_Generic:Conn_01x04` và `Connector_Generic:Conn_02x06_Odd_Even` chuẩn từ `D:\Kicad\share\kicad\symbols\Connector_Generic.kicad_sym` vào `lib_symbols` nếu chưa có.
  2. Trong `sound_sensor/sound_sensor.kicad_sch`:
     - Thêm sheet pin `"3v3_swd"` (`bidirectional`) trên cạnh trái block `mcu` (`x = 101.6`, ví dụ `y = 52.705` hoặc `y = 47.625` — không đụng `3v3_sys` tại `50.165`) và trên cạnh phải block `power` (`x = 81.915`, mở rộng nhẹ chiều cao `power` từ `7.62` → `10.16 mm` nếu đặt tại `y = 52.705`, tránh đụng `3v3_analog` `46.355` và `3v3_sys` `50.165`).
     - Đi dây vuông góc sạch nối 1-1 `mcu:3v3_swd` ↔ `power:3v3_swd` (không giao/chập vào `3v3_sys` hay `3v3_analog`, không junction thừa).
     - Chú ý giữ nguyên toàn bộ 8 đường dây `codec` ↔ `mcu` từ Plan 08.

- [ ] **[P2: `command-code` | Level 2 (`deepseek/deepseek-v4.1-flash --effort high`)]**
  1. Trong `sound_sensor/power.kicad_sch`:
     - Nâng giấy `(paper "A5")` → `(paper "A4")` để bố trí rộng rãi, rõ ràng.
     - Nhúng các symbol phẳng (KHÔNG `(extends ...)`) từ thư viện KiCad 9.0.9:
       - `Transistor_FET:DMG2301L` (flatten từ `TP0610T`, Pin `1=G, 2=S, 3=D`) — dùng cho `Q1, Q4` với `Value = "SI2301"`, `Footprint = "Package_TO_SOT_SMD:SOT-23"`
       - `Transistor_BJT:SS8550` (flatten từ `Q_PNP_BEC`, Pin `1=B, 2=E, 3=C`) — dùng cho `Q2, Q3, Q5, Q6` với `Value = "SS8550"`, `Footprint = "Package_TO_SOT_SMD:SOT-23"`
       - `Device:R` (`Resistor_SMD:R_0603_1608Metric`) — nếu chưa có trong `lib_symbols`
       - `power:PWR_FLAG` — từ `D:\Kicad\share\kicad\symbols\power.kicad_sym`
     - Tách `U3 (AMS1117-3.3)` pin `2 (VO)` + `C24.2` khỏi `hierarchical_label "3v3_sys"` và gắn local label **`3v3_ldo`** (đầu vào Nhánh 1).
     - Thêm `hierarchical_label "3v3_swd"` (`shape input`) làm đầu vào Nhánh 2.
     - **Nhánh 1 — Ideal Diode (`3v3_ldo` → `3v3_sys`):**
       - `Q1` (`SI2301`): `Pin 3 (D)` → `3v3_ldo`; `Pin 2 (S)` → `3v3_sys`; `Pin 1 (G)` → `Q3.3 (C)` + `R27.1`
       - `Q2` (`SS8550`): `Pin 2 (E)` → `3v3_ldo`; `Pin 1 (B)` nối chung `Pin 3 (C)` + `Q3.1 (B)` + `R26.1`
       - `Q3` (`SS8550`): `Pin 2 (E)` → `3v3_sys`; `Pin 1 (B)` → `Q2.1/Q2.3`; `Pin 3 (C)` → `Q1.1 (G)` + `R27.1`
       - `R26` (`10k`, `R_0603_1608Metric`): `Q2.1/Q2.3/Q3.1` → `GND`
       - `R27` (`10k`, `R_0603_1608Metric`): `Q1.1/Q3.3` → `GND`
     - **Nhánh 2 — Ideal Diode (`3v3_swd` → `3v3_sys`):**
       - `Q4` (`SI2301`): `Pin 3 (D)` → `3v3_swd`; `Pin 2 (S)` → `3v3_sys`; `Pin 1 (G)` → `Q6.3 (C)` + `R29.1`
       - `Q5` (`SS8550`): `Pin 2 (E)` → `3v3_swd`; `Pin 1 (B)` nối chung `Pin 3 (C)` + `Q6.1 (B)` + `R28.1`
       - `Q6` (`SS8550`): `Pin 2 (E)` → `3v3_sys`; `Pin 1 (B)` → `Q5.1/Q5.3`; `Pin 3 (C)` → `Q4.1 (G)` + `R29.1`
       - `R28` (`10k`, `R_0603_1608Metric`): `Q5.1/Q5.3/Q6.1` → `GND`
       - `R29` (`10k`, `R_0603_1608Metric`): `Q4.1/Q6.3` → `GND`
     - **Tụ lọc đầu ra ORing:** `C30` (`10uF`, `Capacitor_SMD:C_0603_1608Metric`) từ `3v3_sys` đến `GND`, và đặt `hierarchical_label "3v3_sys"` lên nút ORing chung (`Q1.S`, `Q3.E`, `Q4.S`, `Q6.E`, `C30.1`).
     - **`PWR_FLAG` (`power:PWR_FLAG`):** đặt `#FLG01` trên `5v` (cạnh `U3.VI`), `#FLG02` trên `GND`, `#FLG03` trên `3v3_sys` (vì sau MOSFET nguồn `3v3_sys` không còn nối trực tiếp `power_out` của `U3`).
     - Giữ nguyên khối `U4 (LP5907MFX-3.3)` → `3v3_analog` (`C7`, `C8`).
  2. Trong `sound_sensor/codec.kicad_sch`:
     - Nhúng `power:PWR_FLAG` nếu chưa có.
     - Đặt `#FLG04` trên net `AVDD` (`U1.24` / `C2` / `C26`) và `#FLG05` trên net `DVDD` (`U1.29` / `C1` / `C27`) để dọn 2 lỗi `power_pin_not_driven` (riêng `#PWR01` GND sẽ tự hết khi `power.kicad_sch` có `PWR_FLAG` trên `GND`).
     - Giữ nguyên toàn bộ linh kiện và net khác (`R1 = 220R`, `J3`, `J4`, `J4 MIC_IN_MONO` DNP, 8 nhãn `u1_*`).

## Verification Checklist
- `D:\Kicad\bin\kicad-cli.exe sch erc --severity-all --format json --output "d:\Project_Kicad\sound_sensor\.tmp\p1\check_plan\erc_09.json" "d:\Project_Kicad\sound_sensor\sound_sensor\sound_sensor.kicad_sch"`
- `D:\Kicad\bin\kicad-cli.exe sch export netlist --format kicadsexpr --output "d:\Project_Kicad\sound_sensor\.tmp\p1\check_plan\net_09.net" "d:\Project_Kicad\sound_sensor\sound_sensor\sound_sensor.kicad_sch"`
- Tiêu chí đạt:
  - 0 duplicate reference designators.
  - 0 `pin_not_connected`, 0 `label_dangling`, 0 `wire_dangling`, 0 `multiple_net_names`, 0 `global_label_dangling`, 0 `power_pin_not_driven` trên tất cả các sheet.
  - Audit netlist pin-by-pin xác nhận chính xác: `BOOT0`, `SWD 1×4 (J5)`, `Ideal Diode Branch 1 (Q1/Q2/Q3/R26/R27)`, `Ideal Diode Branch 2 (Q4/Q5/Q6/R28/R29)`, `C30`, `J6 (2×6 Left)`, `J7 (2×6 Right)`, `PWR_FLAG`s, cùng toàn bộ 8 net codec-MCU + `J3`/`J4` từ Plan 08.
