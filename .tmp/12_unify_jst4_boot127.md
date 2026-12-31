# Plan 12: Đồng nhất 6× `JST-SH 4-pin` & thu nhỏ `J2 (BOOT0)` xuống `1.27 mm` THT

## Objective
Đổi footprint đầu `BOOT0` (`J2`) từ `PinHeader_1x02_P2.54mm_Vertical` sang `PinHeader_1x02_P1.27mm_Vertical` (lỗ cắm THT nhỏ gọn 1 nửa), và đồng nhất toàn bộ cổng JST-SH trong `sound_sensor/mcu.kicad_sch` về **đúng 1 mã duy nhất** (`Connector_JST:JST_SH_SM04B-SRSS-TB_1x04-1MP_P1.00mm_Horizontal` — 6 cái `J5, J9, J10, J11, J12, J13`) để tối ưu chi phí mua linh kiện.

## Verified Context
- Workspace: `d:\Project_Kicad\sound_sensor`
- KiCad 9.0.9 CLI: `D:\Kicad\bin\kicad-cli.exe`
- Executor policy (`/cmdc-orchestrator`): **CHỈ dùng `command-code` (`cmdc -p`)**.
- Allowed File: `d:\Project_Kicad\sound_sensor\sound_sensor\mcu.kicad_sch` (instance path `/92a3d6fa-5518-4ec1-881a-e49db38cf71d/3d02391a-5394-4175-b0ee-8056b71e5712`, page `"2"`).
- `Connector_Generic_MountingPin:Conn_01x04_MountingPin` **đã có sẵn** trong `lib_symbols` (`Pin 1..4` tại `rel (-5.08, 2.54/0/-2.54/-5.08)`, `MP` tại `rel (0, -10.16, 90)`).
- `#PWR` max hiện tại: `#PWR102` → dùng `#PWR103`, `#PWR104` cho `J13`.
- Backup: `.tmp/p1/mcu_pre_12.kicad_sch`.

## Exact Edits in `sound_sensor/mcu.kicad_sch`
1. **`J2` (`BOOT0`, uuid `f15d63c3-a4e6-41a0-815a-ab74d35ad3b2`):**
   - Đổi `Footprint` → `"Connector_PinHeader_1.27mm:PinHeader_1x02_P1.27mm_Vertical"`.
2. **`J9` (`LCD_SPI` → `LCD_SPI_1`, uuid `0c0cf91e-8c2d-4e88-99d6-65b82ef1a821`):**
   - `lib_id` → `"Connector_Generic_MountingPin:Conn_01x04_MountingPin"`, `Value` → `"LCD_SPI_1"`, `Footprint` → `"Connector_JST:JST_SH_SM04B-SRSS-TB_1x04-1MP_P1.00mm_Horizontal"`.
   - Di chuyển `(at 228.6 38.1 0)` → `(at 228.6 33.02 0)` (giữ Pins 1–4 tại `y = 30.48, 33.02, 35.56, 38.1` = `3v3_sys, GND, PA5, PA7`). Xóa `(pin "5"..)`, `(pin "6"..)`, `(pin "7"..)`.
   - Xóa 3 wire & 3 label (`PA4`, `PA3`, `PB0`) tại `x = 218.44, y in {40.64, 43.18, 45.72}`.
   - Cập nhật MP wire của `J9` từ `(228.6, 50.8) -> (228.6, 55.88)` thành `(228.6, 43.18) -> (228.6, 48.26)`, và di chuyển `#PWR095` (`uuid 443e0b55-1f78-4f3d-b5b3-a32100779853`) từ `(228.6, 55.88, 0)` lên `(228.6, 48.26, 0)`.
3. **Thêm `J13` (`LCD_SPI_2`, mới, `Conn_01x04_MountingPin`, `JST_SH_SM04B-SRSS-TB_1x04-1MP_P1.00mm_Horizontal`) tại `(228.6, 60.96, 0)`:**
   - `Pin 1 (223.52, 58.42)` → wire tới `(218.44, 58.42)` → `label "PA4"` (`ang 180`, `justify right bottom`)
   - `Pin 2 (223.52, 60.96)` → wire tới `(218.44, 60.96)` → `label "PA3"` (`ang 180`, `justify right bottom`)
   - `Pin 3 (223.52, 63.50)` → wire tới `(218.44, 63.50)` → `label "PB0"` (`ang 180`, `justify right bottom`)
   - `Pin 4 (223.52, 66.04)` → wire tới `(218.44, 66.04)` → `power:GND` `#PWR103` tại `(218.44, 66.04, 270)`
   - `Pin MP (228.6, 71.12)` → wire tới `(228.6, 76.20)` → `power:GND` `#PWR104` tại `(228.6, 76.20, 0)`
4. **`J10` (`COMM_UART`, uuid `8036b38e-1d8f-45ff-9a60-a4e6ade82650`):**
   - `lib_id` → `"Connector_Generic_MountingPin:Conn_01x04_MountingPin"`, `Footprint` → `"Connector_JST:JST_SH_SM04B-SRSS-TB_1x04-1MP_P1.00mm_Horizontal"`.
   - Di chuyển `(at 228.6 88.9 0)` → `(at 228.6 86.36 0)` (giữ Pins 1–4 tại `y = 83.82, 86.36, 88.9, 91.44` = `3v3_sys, GND, PA9, PA10`). Xóa `(pin "5"..)`.
   - Xóa wire & label `"PA8"` tại `(218.44, 93.98)`.
   - Cập nhật MP wire từ `(228.6, 99.06) -> (228.6, 104.14)` thành `(228.6, 96.52) -> (228.6, 104.14)`.
5. **`J12` (`GPIO_TIM`, uuid `3f291882-3f7f-47ae-a717-bb690baa0094`):**
   - `lib_id` → `"Connector_Generic_MountingPin:Conn_01x04_MountingPin"`, `Footprint` → `"Connector_JST:JST_SH_SM04B-SRSS-TB_1x04-1MP_P1.00mm_Horizontal"`.
   - Di chuyển `(at 266.7 88.9 0)` → `(at 266.7 86.36 0)` (giữ Pins 1–4 tại `y = 83.82, 86.36, 88.9, 91.44` = `3v3_sys, GND, PA0, PA1`). Xóa `(pin "5"..)`.
   - Xóa wire & label `"PA2"` tại `(256.54, 93.98)`.
   - Cập nhật MP wire từ `(266.7, 99.06) -> (266.7, 104.14)` thành `(266.7, 96.52) -> (266.7, 104.14)`.
6. **`J5` (`SWD`) & `J11` (`I2C2_EXT`):** giữ nguyên (đã là `JST-SH 4-pin`).

## Verification Checklist
- `D:\Kicad\bin\kicad-cli.exe sch erc --severity-all --format json --output "d:\Project_Kicad\sound_sensor\.tmp\p1\check_plan\erc_12.json" "d:\Project_Kicad\sound_sensor\sound_sensor\sound_sensor.kicad_sch"`
- `D:\Kicad\bin\kicad-cli.exe sch export netlist --format kicadsexpr --output "d:\Project_Kicad\sound_sensor\.tmp\p1\check_plan\net_12.net" "d:\Project_Kicad\sound_sensor\sound_sensor\sound_sensor.kicad_sch"`
- Tiêu chí đạt:
  - `/mcu/` đạt **0** ERC errors và **0** non-grid warnings.
  - **82/82** linh kiện đủ footprint, **0** duplicate refs, **0** `footprint_link_issues`.
  - Tất cả 6 cổng JST-SH (`J5, J9, J10, J11, J12, J13`) dùng **chung duy nhất 1 footprint** `Connector_JST:JST_SH_SM04B-SRSS-TB_1x04-1MP_P1.00mm_Horizontal`.
  - `J2` dùng `Connector_PinHeader_1.27mm:PinHeader_1x02_P1.27mm_Vertical`.
  - Mọi chân của 6 cổng JST-SH nối đúng 1-1 vào `IC1` và `GND`/`3v3_sys`/`3v3_swd`.
