# Plan 05: Đấu nối tùy chọn `MIC_IN` Mono (`J4` + `R8`) ở chế độ DNP / không xuất PCB trên `codec.kicad_sch`

## Objective
Giữ nguyên 100% các chỉnh sửa tay của người dùng trên `sound_sensor/codec.kicad_sch`, chỉ chỉnh sửa **gia tăng (in-place)** để đấu nối `J4` người dùng mới đặt thành tùy chọn **Mono `MIC_IN`** (`MIC_IN_MONO`) và bổ sung cầu nối giả vi sai `R8 (0R)`, đánh dấu cả `J4` và `R8` là **`dnp yes`, `on_board no`, `in_bom no`** để gạch chéo trên schematic và không xuất sang PCB/BOM.

## Verified Context
- Workspace: `d:\Project_Kicad\sound_sensor`
- KiCad 9.0 CLI: `D:\Kicad\bin\kicad-cli.exe`
- **CẢNH BÁO:** Người dùng đã chỉnh sửa tay `sound_sensor/codec.kicad_sch` (`LastWriteTime: 2026-12-22 11:36:07 PM`). **TUYỆT ĐỐI KHÔNG chạy `.tmp/p1/build_codec.py`.** Chỉ sửa gia tăng tại chỗ.
- `J4` đã có sẵn trong `codec.kicad_sch` tại `(51.435, 109.855, 0)`:
  - `lib_id`: `"Connector_Audio:AudioJack4"`, `Footprint`: `"Connector_Audio:Jack_3.5mm_PJ320D_Horizontal"`
  - `uuid`: `"b6ae1831-9c8d-426a-b516-99393be851b8"`
  - instance path: `"/92a3d6fa-5518-4ec1-881a-e49db38cf71d/9f968dbb-035b-4515-9c38-77d7b53f72f"`
  - Pins: `S (56.515, 107.315)`, `R2 (56.515, 109.855)`, `R1 (56.515, 112.395)` (đã có `no_connect`), `T (56.515, 114.935)`
- `R8` chưa dùng trên toàn project.
- Các giá trị người dùng đang giữ nguyên (KHÔNG sửa): `R1 = "100-220"`, `R4 = "2k2"`, `R6 = "2k2"`, `J3 = MIC_IN`, `J5 = SPEAKER_OUT`, `C23 = 2.2uf`, `C9 = 2.2uf`, `C25 = 10uf`, `C11/C12 = 220uF`, `R5/R7 = 10k`, `R9..R17`, `FB1`.

## Allowed Files (Scope Lock)
- **[claude-code Level 1]**: `sound_sensor/codec.kicad_sch` (DUY NHẤT file này; sửa in-place, không chạy `build_codec.py`).
- **Do NOT touch:** `sound_sensor/mcu.kicad_sch`, `sound_sensor/sound_sensor.kicad_sch`, `sound_sensor/sound_sensor.kicad_pro`, `sound_sensor/sound_sensor.kicad_pcb`, `sound_sensor/ref.kicad_sch`, `README.md`, `.tmp/p1/*`, `.tmp/01_*`..`.tmp/04_*`.

## Constraints
- Chỉ sử dụng `claude-code` (`/claude-orchestrator`); KHÔNG gọi `command-code` / `cmdc`.
- Không `git commit`, `git push`, `git reset --hard`, `git clean -fd`.
- Dùng UUIDv4 duy nhất cho mọi phần tử mới, tọa độ khớp lưới, không chồng lấp.

## Atomic Tasks
- [ ] **[claude-code Level 1 (`--model sonnet --effort high`)]** Sửa in-place `sound_sensor/codec.kicad_sch`:
  1. **Đánh dấu `J4` DNP / không xuất PCB/BOM:**
     - `(in_bom yes)` → `(in_bom no)`
     - `(on_board yes)` → `(on_board no)`
     - `(dnp no)` → `(dnp yes)`
     - `(property "Value" "MIC_IN"` → `(property "Value" "MIC_IN_MONO"`
  2. **Nối dây `J4` (Mono `MIC_IN`):**
     - `J4.T` `(56.515, 114.935)` → dây ngang tới `(61.595, 114.935)` + nhãn cục bộ `"MIC_L"` tại `(61.595, 114.935, 0)`.
     - `J4.R1` `(56.515, 112.395)`: giữ nguyên `no_connect`.
     - `J4.S` `(56.515, 107.315)` và `J4.R2` `(56.515, 109.855)` → nối chung qua dây ngang tới `(61.595, 107.315)` / `(61.595, 109.855)`, nối dọc lên `(61.595, 104.775)` (thêm junction tại `(61.595, 107.315)` nếu có giao T) và gắn `power:GND` mới (reference `#PWR` không trùng).
  3. **Thêm jumper `R8 (0R)` DNP / không xuất PCB/BOM** ở vùng trống bên dưới `J4` (ví dụ quanh `(56.515, 124.46)`):
     - `lib_id = "Device:R"`, `Reference = "R8"`, `Value = "0R"`, `Footprint = "Resistor_SMD:R_0603_1608Metric"`, `(in_bom no)`, `(on_board no)`, `(dnp yes)`, UUIDv4 mới và khối `(instances ...)` hợp lệ.
     - `R8.1` nối nhãn cục bộ `"MIC_R"`, `R8.2` nối `power:GND` mới.
  4. **Thêm ghi chú `(text ...)` ngắn** phía trên `J4`: `"MONO OPTION (DNP / Not on PCB):\nUse J4 + R8 (0R) instead of J3 + R4"`.
  5. **Tự kiểm chứng** bằng `D:\Kicad\bin\kicad-cli.exe sch erc --format json` và `sch export netlist --format kicadsexpr` trên `sound_sensor/sound_sensor.kicad_sch`.

## Verification Checklist
- `D:\Kicad\bin\kicad-cli.exe sch erc --format json --output "$env:TEMP\erc_p5_verify.json" "d:\Project_Kicad\sound_sensor\sound_sensor\sound_sensor.kicad_sch"`
- `D:\Kicad\bin\kicad-cli.exe sch export netlist --format kicadsexpr --output "$env:TEMP\net_p5_verify.net" "d:\Project_Kicad\sound_sensor\sound_sensor\sound_sensor.kicad_sch"`
- Xác nhận: `J4` (`MIC_IN_MONO`) và `R8` (`0R`) đều có `(dnp yes)`, `(on_board no)`, `(in_bom no)`; `/codec/MIC_L` gồm `C23.2, J3.T, J4.T, R6.1`; `/codec/MIC_R` gồm `C9.2, J3.R1, R4.1, R8.1`; `GND` gồm `J4.R2, J4.S, R8.2`; `J4.R1` trên `unconnected-(J4-PadR1)`; `/codec/` ERC có `0` `pin_not_connected`, `0` `wire_dangling`, `0` `label_dangling`, `0` `endpoint_off_grid`, `0` `multiple_net_names`, `0` warning (chỉ `9` `hier_label_mismatch` + `4` `power_pin_not_driven`).
