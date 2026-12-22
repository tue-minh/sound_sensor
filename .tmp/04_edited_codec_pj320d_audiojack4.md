# Changelog 04: Thay `J3 (MIC_IN)` và `J5 (SPEAKER_OUT)` sang jack 3.5mm 4 chân **PJ320D** (`Connector_Audio:AudioJack4`)

## 1. Tóm tắt thay đổi
- **Thực thi bởi `claude-code` (Level 1 `--model sonnet --effort high`, session `ed2c7bf2-8d4e-43c5-9138-174f48f88d31`):**
  - Nhúng định nghĩa chuẩn KiCad 9.0 `Connector_Audio:AudioJack4` (`S`, `R2`, `R1`, `T`) vào `(lib_symbols ...)` của `sound_sensor/codec.kicad_sch` và xóa `Connector_Audio:AudioJack3` không còn dùng (`AudioJack3` còn `0` lần xuất hiện).
  - **`J3 (MIC_IN)`** → `Connector_Audio:AudioJack4`, footprint `Connector_Audio:Jack_3.5mm_PJ320D_Horizontal`:
    - `J3.T` → `/codec/MIC_IN` (`C24.1`, `J6.1`, `R4.2`)
    - `J3.R1` → `no_connect` (`unconnected-(J3-PadR1)`)
    - `J3.R2`, `J3.S` → `GND`
  - **`J5 (SPEAKER_OUT)`** → `Connector_Audio:AudioJack4`, footprint `Connector_Audio:Jack_3.5mm_PJ320D_Horizontal`:
    - `J5.T` → `/codec/SPEAKER_L` (`C11.2`, `J8.1`, `R5.2`)
    - `J5.R1` → `/codec/SPEAKER_R` (`C12.2`, `J8.2`, `R7.2`)
    - `J5.R2`, `J5.S` → `GND`
  - Giữ nguyên `J6 (MIC_IN_PAD)`, `J8 (SPEAKER_OUT_PAD)` và toàn bộ linh kiện, net, nhãn, footprint khác trên `codec.kicad_sch`.

## 2. Danh sách file đã sửa
- `sound_sensor/codec.kicad_sch`
- Artifacts kế hoạch/hỗ trợ: `.tmp/04_codec_pj320d_audiojack4.md`, `.tmp/p1/build_codec.py`, `.tmp/p1/codec_new.kicad_sch`, `.tmp/p1/codec_new.pdf`
- Không chạm: `sound_sensor/mcu.kicad_sch`, `sound_sensor/sound_sensor.kicad_sch`, `sound_sensor/sound_sensor.kicad_pro`, `sound_sensor/sound_sensor.kicad_pcb`, `sound_sensor/ref.kicad_sch`, `README.md`, `.tmp/01_*`, `.tmp/02_*`, `.tmp/03_*`.

## 3. Lệnh kiểm tra & kết quả thực tế
Kiểm chứng độc lập bởi Orchestrator bằng `D:\Kicad\bin\kicad-cli.exe` (exit code `0`):
- `sch erc --format json --output "$env:TEMP\erc_p4_verify.json" sound_sensor/sound_sensor.kicad_sch`
- `sch export netlist --format kicadsexpr --output "$env:TEMP\net_p4_verify.net" sound_sensor/sound_sensor.kicad_sch`

Kết quả:
- Tổng vi phạm ERC toàn project: **`83`** (không phát sinh lỗi mới).
- Sheet **`/codec/`**: **`13`** lỗi (`hier_label_mismatch: 9`, `power_pin_not_driven: 4`); **`0` `pin_not_connected`**, **`0` `wire_dangling`**, **`0` `label_dangling`**, **`0` `endpoint_off_grid`**, **`0` `pin_not_driven`**, **`0` warning**.
- Tổng linh kiện: **`52`**, trùng reference: **`NONE`**.
- `AudioJack3 occurrences`: **`0`**; `AudioJack4 occurrences`: **`6`**.
- Xác nhận footprint & net chính:
  - `J3`: `MIC_IN`, `Connector_Audio:Jack_3.5mm_PJ320D_Horizontal`
  - `J5`: `SPEAKER_OUT`, `Connector_Audio:Jack_3.5mm_PJ320D_Horizontal`
  - `/codec/MIC_IN`: `['C24.1', 'J3.T', 'J6.1', 'R4.2']`
  - `unconnected-(J3-PadR1)`: `['J3.R1']`
  - `/codec/SPEAKER_L`: `['C11.2', 'J5.T', 'J8.1', 'R5.2']`
  - `/codec/SPEAKER_R`: `['C12.2', 'J5.R1', 'J8.2', 'R7.2']`
  - `/codec/MICBIAS_FILT`: `['C25.1', 'J6.2', 'R1.2', 'R4.1']`
  - `GND (J3/J5/J6/J8)`: `['J3.R2', 'J3.S', 'J5.R2', 'J5.S', 'J6.3', 'J8.3']`

## 4. Lưu ý / đề xuất / bước tiếp theo
- Mở lại project trong KiCad để tải bản `codec.kicad_sch` mới và kiểm tra trực quan kích thước/pad SMD của `Jack_3.5mm_PJ320D_Horizontal` trên PCB đúng với mã PJ320D thực tế bạn mua (trên thị trường có một số biến thể chân PJ320D hơi khác nhau giữa các nhà sản xuất).
- Bước kế tiếp: nối 9 sheet pins giữa `/codec/` và `/mcu/` trên sheet gốc `sound_sensor.kicad_sch`, bỏ `U3 (OPA1622)` nếu không dùng nữa, và hoàn thiện nguồn/`PWR_FLAG`.
