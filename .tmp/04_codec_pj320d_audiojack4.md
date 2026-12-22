# Plan 04: Thay `J3 (MIC_IN)` và `J5 (SPEAKER_OUT)` sang jack 3.5mm 4 chân **PJ320D** (`Connector_Audio:AudioJack4`)

## Objective
Thay 2 jack 3.5mm TRS 3 cực (`J3`, `J5`) trên `sound_sensor/codec.kicad_sch` sang jack 3.5mm 4 chân **PJ320D** (`Connector_Audio:AudioJack4`, footprint `Connector_Audio:Jack_3.5mm_PJ320D_Horizontal`), nối `R2` và `S` xuống `GND` để cắm tương thích cả phích 3.5mm thường lẫn 4 cực.

## Verified Context
- Workspace: `d:\Project_Kicad\sound_sensor`
- KiCad 9.0 CLI: `D:\Kicad\bin\kicad-cli.exe`
- Verified KiCad 9.0 Symbol: `Connector_Audio:AudioJack4` trong `D:\Kicad\share\kicad\symbols\Connector_Audio.kicad_sym`
  - Pins (tất cả `rot=180`): `S (5.08, 2.54)`, `R2 (5.08, 0)`, `R1 (5.08, -2.54)`, `T (5.08, -5.08)`
- Verified KiCad 9.0 Footprint: `Connector_Audio:Jack_3.5mm_PJ320D_Horizontal` (pads: `R1`, `R2`, `S`, `T`, SMD 4-pin WQP-PJ320D-72)
- Session `claude-code` trước đó: `ed2c7bf2-8d4e-43c5-9138-174f48f88d31` (sở hữu `.tmp/p1/build_codec.py`)

## Allowed Files (Scope Lock)
- **[claude-code Level 1]**: `sound_sensor/codec.kicad_sch` (và `.tmp/p1/build_codec.py`, `.tmp/p1/codec_new.kicad_sch`).
- **Do NOT touch:** `sound_sensor/mcu.kicad_sch`, `sound_sensor/sound_sensor.kicad_sch`, `sound_sensor/sound_sensor.kicad_pro`, `sound_sensor/sound_sensor.kicad_pcb`, `sound_sensor/ref.kicad_sch`, `README.md`, `.tmp/01_*`, `.tmp/02_*`, `.tmp/03_*`.

## Constraints
- Chỉ sử dụng `claude-code` (`/claude-orchestrator`); KHÔNG gọi `command-code` / `cmdc`.
- Zero hallucination: nhúng đúng symbol chuẩn `Connector_Audio:AudioJack4` từ KiCad 9.0.
- Giữ nguyên toàn bộ linh kiện, net, nhãn, footprint khác trên `codec.kicad_sch`.
- Không `git commit`, `git push`, `git reset --hard`, `git clean -fd`.

## Atomic Tasks
- [ ] **[claude-code Level 1 (`--model sonnet --effort high`)]** Cập nhật `sound_sensor/codec.kicad_sch` qua `.tmp/p1/build_codec.py`:
  1. Nhúng định nghĩa `Connector_Audio:AudioJack4` từ `D:\Kicad\share\kicad\symbols\Connector_Audio.kicad_sym` vào `(lib_symbols ...)` (với prefix `"Connector_Audio:AudioJack4"`), xóa `Connector_Audio:AudioJack3` không còn dùng.
  2. Thay `J3` (`Value = "MIC_IN"`) bằng `Connector_Audio:AudioJack4`, footprint `Connector_Audio:Jack_3.5mm_PJ320D_Horizontal`:
     - `J3.T` → `/codec/MIC_IN` (`C24.1`, `J6.1`, `R4.2`)
     - `J3.R1` → `no_connect` (`unconnected-(J3-PadR1)`)
     - `J3.R2` và `J3.S` → `GND`
  3. Thay `J5` (`Value = "SPEAKER_OUT"`) bằng `Connector_Audio:AudioJack4`, footprint `Connector_Audio:Jack_3.5mm_PJ320D_Horizontal`:
     - `J5.T` → `/codec/SPEAKER_L` (`C11.2`, `J8.1`, `R5.2`)
     - `J5.R1` → `/codec/SPEAKER_R` (`C12.2`, `J8.2`, `R7.2`)
     - `J5.R2` và `J5.S` → `GND`
  4. Giữ nguyên `J6 (MIC_IN_PAD)`, `J8 (SPEAKER_OUT_PAD)`, và toàn bộ linh kiện/net/nhãn còn lại.
  5. Tự kiểm tra bằng `D:\Kicad\bin\kicad-cli.exe sch erc` và `sch export netlist` trên `sound_sensor/sound_sensor.kicad_sch`.

## Verification Checklist
- `D:\Kicad\bin\kicad-cli.exe sch erc --format json --output "$env:TEMP\erc_p4_final.json" "d:\Project_Kicad\sound_sensor\sound_sensor\sound_sensor.kicad_sch"`
- `D:\Kicad\bin\kicad-cli.exe sch export netlist --format kicadsexpr --output "$env:TEMP\net_p4_final.net" "d:\Project_Kicad\sound_sensor\sound_sensor\sound_sensor.kicad_sch"`
- Xác nhận `J3`, `J5` đều dùng `Connector_Audio:Jack_3.5mm_PJ320D_Horizontal`, nối đúng `T/R1/R2/S`, `0` lỗi nối dây/label/off-grid trên `/codec/` (chỉ còn `9` `hier_label_mismatch` + `4` `power_pin_not_driven`), `0` trùng reference (`52` linh kiện).
