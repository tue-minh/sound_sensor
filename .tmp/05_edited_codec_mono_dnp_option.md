# Changelog 05: Đấu nối tùy chọn `MIC_IN` Mono (`J4` + `R8`) ở chế độ DNP / không xuất PCB trên `codec.kicad_sch`

## 1. Tóm tắt thay đổi
- **Thực thi bởi `claude-code` (Level 1 `--model sonnet --effort high`, session `13f7a139-199a-4ce9-accb-2b4f6b206f97`):**
  - Chỉnh sửa **gia tăng trực tiếp (in-place)** trên `sound_sensor/codec.kicad_sch` (không chạy `build_codec.py`), giữ nguyên 100% bố cục và giá trị người dùng đã chỉnh tay (`R1 = "100-220"`, `R4 = "2k2"`, `R6 = "2k2"`, `J3 = MIC_IN`, `J5 = SPEAKER_OUT`).
  - **`J4` (tại `51.435, 109.855, 0`):** đổi `Value = "MIC_IN_MONO"`, gắn cờ `(in_bom no)`, `(on_board no)`, `(dnp yes)` (gạch chéo trên schematic, không xuất sang PCB/BOM).
    - `J4.T (56.515, 114.935)` → nhãn cục bộ `"MIC_L"`
    - `J4.R1 (56.515, 112.395)` → giữ nguyên `no_connect`
    - `J4.S (56.515, 107.315)` và `J4.R2 (56.515, 109.855)` → nối chung có junction tới `power:GND` (`#PWR022`)
  - **Thêm `R8 (0R)` (tại `56.515, 124.46, 0`, `Resistor_SMD:R_0603_1608Metric`):** gắn cờ `(in_bom no)`, `(on_board no)`, `(dnp yes)` làm jumper giả vi sai cho chế độ Mono.
    - `R8.1 (56.515, 120.65)` → nhãn cục bộ `"MIC_R"`
    - `R8.2 (56.515, 128.27)` → `power:GND` (`#PWR023`)
  - Thêm nhãn chữ `"MONO"` tại `(41.91, 97.79, 0)` phía trên `J4` (bên cạnh chữ `"Mono"` nghiêng sẵn có của người dùng).

## 2. Danh sách file đã sửa
- `sound_sensor/codec.kicad_sch` (duy nhất file project này)
- Artifacts: `.tmp/05_codec_mono_dnp_option.md`, `.tmp/05_edited_codec_mono_dnp_option.md`
- Không chạm: `sound_sensor/mcu.kicad_sch`, `sound_sensor/sound_sensor.kicad_sch`, `sound_sensor/sound_sensor.kicad_pro`, `sound_sensor/sound_sensor.kicad_pcb`, `sound_sensor/ref.kicad_sch`, `README.md`, `.tmp/p1/*`.

## 3. Lệnh kiểm tra & kết quả thực tế
Kiểm chứng độc lập bởi Orchestrator bằng `D:\Kicad\bin\kicad-cli.exe` (exit code `0`):
- `sch erc --format json --output "$env:TEMP\erc_p5_orch.json" sound_sensor/sound_sensor.kicad_sch`
- `sch export netlist --format kicadsexpr --output "$env:TEMP\net_p5_orch.net" sound_sensor/sound_sensor.kicad_sch`

Kết quả:
- Sheet **`/codec/`**: **`13`** lỗi (`hier_label_mismatch: 9`, `power_pin_not_driven: 4`); **`0` `pin_not_connected`**, **`0` `wire_dangling`**, **`0` `label_dangling`**, **`0` `multiple_net_names`**, **`0` warning**.
- Sheet **`/`**: `103` vi phạm (`endpoint_off_grid: 87` do các tọa độ nửa lưới `0.635mm` / `25 mil` quanh các linh kiện người dùng đặt/kéo tay như `J4`, `R5`, `R7`, cùng `label_dangling: 5`, `pin_not_connected: 9`, `power_pin_not_driven: 1`, `lib_symbol_mismatch: 1`).
- Sheet **`/mcu/`**: `36` lỗi có sẵn; sheet **`/ref/`**: `0` vi phạm.
- Netlist xuất PCB: **`51` linh kiện on-board**, trùng reference: **`NONE`**.
  - `J4 in PCB netlist: False` | `R8 in PCB netlist: False` (đúng yêu cầu không xuất sang PCB/BOM).
  - `/codec/MIC_L`: `['C23.2', 'J3.T', 'R6.1']`
  - `/codec/MIC_R`: `['C9.2', 'J3.R1', 'R4.1']`
- Xác nhận giá trị người dùng được giữ nguyên: `R1 = "100-220"`, `R4 = "2k2"`, `R6 = "2k2"`.

## 4. Lưu ý / đề xuất / bước tiếp theo
- **`R1` đang để dải `"100-220"`:** nên chốt 1 giá trị cụ thể (ví dụ `220R` hoặc `470R`) trước khi xuất BOM/đặt mạch.
- **Lưới schematic (`endpoint_off_grid`):** một số linh kiện người dùng kéo tay và `J4` nằm trên lưới nửa bước `25 mil` (`0.635mm`) nên phát sinh cảnh báo `endpoint_off_grid` trên sheet `/`; không ảnh hưởng điện nhưng nếu muốn sạch ERC có thể chọn tất cả và *Snap to Grid 50 mil (1.27mm)* trong KiCad.
- **Lưu ý khi cần đặt PCB cả 2 option:** hiện `J4` và `R8` đang đặt `on_board no` + `dnp yes` + `in_bom no` để gạch chéo và ẩn hoàn toàn khỏi PCB đúng yêu cầu; nếu sau này muốn chừa sẵn footprint trên PCB (chỉ không hàn), đổi `on_board no` → `on_board yes`.
- **Chú thích chữ:** phía trên `J4` hiện có cả `"MONO"` mới thêm và `"Mono"` nghiêng sẵn có; bạn có thể gộp hoặc sửa lại theo ý thích trong KiCad.
