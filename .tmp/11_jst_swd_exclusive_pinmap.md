# Plan 11: Chuyển `J5 (SWD)` sang JST-SH 4-pin & tái ánh xạ `J11 (I2C2_EXT)` / `J12 (GPIO_TIM)` độc lập 100%

## Objective
Đổi connector nạp `J5 (SWD)` từ `PinHeader_1x04_P2.54mm_Vertical` sang `JST_SH_SM04B-SRSS-TB_1x04-1MP_P1.00mm_Horizontal` (đồng bộ với `J9..J12`), đồng thời tái ánh xạ `J11` (`I2C1_EXT` → `I2C2_EXT` trên `PB3/PB10`) và `J12` (`GPIO_TIM` sang `PA0/PA1/PA2`) để mọi ngoại vi I2C/I2S nối codec `TLV320AIC3204` và tất cả connector ngoài đều duy nhất, không xung đột.

## Verified Context
- Workspace: `d:\Project_Kicad\sound_sensor`
- KiCad 9.0.9 CLI: `D:\Kicad\bin\kicad-cli.exe`
- Executor policy (`/cmdc-orchestrator`): **CHỈ dùng `command-code` (`cmdc -p`)** — không gọi `claude-code`. (Ghi chú: runtime `invoke_subagent` cho `command-code` gặp lỗi `unknown component: tool "call_mcp_tool" not found in registry`, nên gọi `cmdc -p` trực tiếp qua shell nếu sẵn sàng.)
- Lock guard: không có `~*.lck` trong `d:\Project_Kicad\sound_sensor\sound_sensor\`.
- Git pre-flight: branch `main`, `0 ahead / 0 behind` so với `origin/main`.
- Allowed File: `d:\Project_Kicad\sound_sensor\sound_sensor\mcu.kicad_sch` (instance path `/92a3d6fa-5518-4ec1-881a-e49db38cf71d/3d02391a-5394-4175-b0ee-8056b71e5712`, page `"2"`).
- Existing `#PWR` max in `mcu.kicad_sch`: `#PWR101` → dùng `#PWR102` cho `J5.MP`.
- **Verified pin offsets:**
  - `Connector_Generic:Conn_01x04`: pins `1..4` tại `(-5.08, 2.54/0/-2.54/-5.08)`.
  - `Connector_Generic_MountingPin:Conn_01x04_MountingPin` (**đã có sẵn** trong `lib_symbols`): pins `1..4` cùng tọa độ, thêm `MP` tại `(0, -10.16, 90)` → với `J5` tại `(179.07, 24.13, 0)`, chân `MP` nằm tại `(179.07, 34.29)`.
- **Giữ nguyên các linh kiện `on_board=no, in_bom=no, dnp=yes`:** `SW2`, `SW3`, `J3`, `J4` (đã loại khỏi PCB netlist). Giữ nguyên nhãn `PC13, PA15, PB4, PB5, PB8, PB9` trên `IC1` vì chúng đang nối sơ đồ sang các phần DNP này (không xóa để tránh tạo dây hở).
- **Exact Edits in `sound_sensor/mcu.kicad_sch`:**
  1. **`J5` (`SWD`, uuid `0761923d-1260-41ab-b503-12593d83cd14`, at `(179.07, 24.13, 0)`):**
     - `lib_id` → `"Connector_Generic_MountingPin:Conn_01x04_MountingPin"`
     - `Footprint` → `"Connector_JST:JST_SH_SM04B-SRSS-TB_1x04-1MP_P1.00mm_Horizontal"`
     - Thêm `(pin "MP" (uuid "<new-uuid>"))`
     - Đặt `power:GND` `#PWR102` tại `(179.07, 34.29, 0)` (hoặc đi đoạn dây ngắn xuống `(179.07, 36.83)` rồi gắn `#PWR102` cho gọn đẹp).
     - Giữ nguyên pins `1..4`: `1→3v3_swd`, `2→SWD_CLK`, `3→SWD_IO`, `4→GND`.
  2. **`J11` (`I2C1_EXT` → `I2C2_EXT`, at `(266.7, 38.1, 0)`):**
     - Đổi `Value` từ `"I2C1_EXT"` → `"I2C2_EXT"`.
     - Đổi label tại `(256.54, 40.64, 180)`: `"PB9"` → `"PB3"` (`I2C2_SDA`, AF09).
     - Đổi label tại `(256.54, 43.18, 180)`: `"PB8"` → `"PB10"` (`I2C2_SCL`, AF04).
  3. **`J12` (`GPIO_TIM`, at `(266.7, 88.9, 0)`):**
     - Đổi label tại `(256.54, 88.9, 180)`: `"PA15"` → `"PA0"` (`TIM2_CH1` / `TIM5_CH1` / `ADC1_IN0`).
     - Đổi label tại `(256.54, 91.44, 180)`: `"PB10"` → `"PA1"` (`TIM2_CH2` / `TIM5_CH2` / `ADC1_IN1`).
     - Đổi label tại `(256.54, 93.98, 180)`: `"PC13"` → `"PA2"` (`TIM2_CH3` / `TIM5_CH3` / `ADC1_IN2`).
- **Bảng phân bổ ngoại vi độc lập 100% sau chỉnh sửa (active `on_board=yes`):**
  - Codec `U2` (`TLV320AIC3204`): `I2C1` (`PB6/PB7`) + `I2S2` (`PA6, PB12..PB15`) + `PB1 (RESET)`
  - USB `J1`: `PA11 (D-)`, `PA12 (D+)`
  - `J2` (`BOOT0`): `BOOT0`, `3v3_sys`
  - `J5` (`SWD`, JST-SH 4P): `1:3v3_swd`, `2:SWD_CLK (PA14)`, `3:SWD_IO (PA13)`, `4:GND`, `MP:GND`
  - `J9` (`LCD_SPI`, JST-SH 7P): `1:3v3_sys`, `2:GND`, `3:PA5 (SPI1_SCK)`, `4:PA7 (SPI1_MOSI)`, `5:PA4 (CS)`, `6:PA3 (DC)`, `7:PB0 (RST/BLK)`, `MP:GND`
  - `J10` (`COMM_UART`, JST-SH 5P): `1:3v3_sys`, `2:GND`, `3:PA9 (USART1_TX)`, `4:PA10 (USART1_RX)`, `5:PA8 (MCO1/AUX)`, `MP:GND`
  - `J11` (`I2C2_EXT`, JST-SH 4P): `1:GND`, `2:3v3_sys`, `3:PB3 (I2C2_SDA)`, `4:PB10 (I2C2_SCL)`, `MP:GND`
  - `J12` (`GPIO_TIM`, JST-SH 5P): `1:3v3_sys`, `2:GND`, `3:PA0 (TIM2_CH1/ADC1_0)`, `4:PA1 (TIM2_CH2/ADC1_1)`, `5:PA2 (TIM2_CH3/ADC1_2)`, `MP:GND`

## Allowed Files (Scope Lock)
- `sound_sensor/mcu.kicad_sch` (DUY NHẤT file schematic này)
- Script tạm đặt tại `d:\Project_Kicad\sound_sensor\.tmp\p1\`
- **Không chạm:** `sound_sensor/sound_sensor.kicad_sch`, `sound_sensor/codec.kicad_sch`, `sound_sensor/power.kicad_sch`, `*.kicad_pro`, `*.kicad_pcb`.

## Verification Checklist
- `D:\Kicad\bin\kicad-cli.exe sch erc --severity-all --format json --output "d:\Project_Kicad\sound_sensor\.tmp\p1\check_plan\erc_11.json" "d:\Project_Kicad\sound_sensor\sound_sensor\sound_sensor.kicad_sch"`
- `D:\Kicad\bin\kicad-cli.exe sch export netlist --format kicadsexpr --output "d:\Project_Kicad\sound_sensor\.tmp\p1\check_plan\net_11.net" "d:\Project_Kicad\sound_sensor\sound_sensor\sound_sensor.kicad_sch"`
- Tiêu chí đạt:
  - `/mcu/` đạt **0** ERC errors và **0** non-grid warnings.
  - **81/81** linh kiện đủ footprint, **0** duplicate refs, **0** `footprint_link_issues`, **0** `pin_not_connected`.
  - Netlist audit xác nhận `J5`, `J11`, `J12`, `J9`, `J10`, `J2`, `J1`, `U2` khớp 100% bảng phân bổ độc lập trên; `0` single-pin nets trên các chân active!
