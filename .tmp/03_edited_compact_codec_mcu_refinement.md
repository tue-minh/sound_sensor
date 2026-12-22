# Changelog 03: Tinh gọn `codec.kicad_sch` thành 2 cổng (`MIC_IN` + `SPEAKER_OUT` qua `HPL/HPR`) và đổi thạch anh `Y1` sang `8MHz`

## 1. Tóm tắt thay đổi
- **`claude-code` (Level 1 `--model sonnet --effort high`, session `ed2c7bf2-8d4e-43c5-9138-174f48f88d31`) — `sound_sensor/codec.kicad_sch`:**
  - **Loại bỏ hoàn toàn khối `LINE_IN`:** xóa `J4`, `J7`, `C9`, `C10`, nhãn cục bộ `LINE_IN_L`/`LINE_IN_R`, và 12 hierarchical labels dư (`MIC_in_L1/R1/L2/R2/L3/R3`, `u1_micbias`, `u1_miso{slash}mfp4`, `u1_sck{slash}mfp3`, `u1_mfp5`, `codec_lol`, `codec_lor`).
  - **Gắn `no_connect` cho toàn bộ 9 chân `U1` không dùng:** `U1.8 (SCLK/MFP3)`, `U1.11 (MISO/MFP4)`, `U1.15 (IN2_L)`, `U1.16 (IN2_R)`, `U1.20 (IN3_L)`, `U1.21 (IN3_R)`, `U1.22 (LOL)`, `U1.23 (LOR)`, `U1.32 (GPIO/MFP5)`.
  - **Sửa lỗi chập `J3.T/J3.R` ở cổng `MIC_IN`:**
    - `J3.T` → `/codec/MIC_IN` (`C24.1`, `J6.1`, `R4.2`) → `C24 (2.2uF)` → `U1.13 (IN1_L)`.
    - `J3.R` → `no_connect` (`unconnected-(J3-PadR)`), tránh chập `MIC_IN` xuống `GND` khi cắm phích mono TS 2 cực.
    - `J3.S` → `GND`.
    - Pad hàn dự phòng `J6 (MIC_IN_PAD)`: Pin 1 = `MIC_IN`, Pin 2 = `MICBIAS_FILT` (`R1.2 / C25.1 / R4.1`), Pin 3 = `GND`.
    - Giữ nguyên `C23 (2.2uF)` ghép AC `U1.14 (IN1_R)` xuống `GND` (tham chiếu mono pseudo-differential) và mạch lọc bias `R1 (1k) / C25 (10uF) / R4 (1k)` từ `U1.19 (MICBIAS)`.
  - **Chuyển ngõ ra phát sóng sine sang `HPL/HPR` (lái trực tiếp không cần `OPA1622`):**
    - Xóa `R6 (100R)` và `R8 (100R)`; gỡ `no_connect` trên `U1.25 (HPL)` và `U1.27 (HPR)`.
    - Đổi tên `J5` → `SPEAKER_OUT`, `J8` → `SPEAKER_OUT_PAD`.
    - Bổ sung `Device:C_Polarized` vào `lib_symbols`; nối `U1.25 (HPL)` → `C11.1 (+, 220uF, CP_Elec_6.3x5.4)` → `C11.2 (/codec/SPEAKER_L, R5=10k→GND)` → `J5.T`, `J8.1`; nối `U1.27 (HPR)` → `C12.1 (+, 220uF, CP_Elec_6.3x5.4)` → `C12.2 (/codec/SPEAKER_R, R7=10k→GND)` → `J5.R`, `J8.2`; `J5.S`, `J8.3` → `GND`.
  - **Giữ nguyên các khối đã chuẩn hóa:** tụ lọc nguồn (`C1/C27`, `C2/C26`, `C13`, `C3/C4/C5/C6`), `FB1 (600R@100MHz)` cách ly `3v3_analog` và `IOVDD`, `#FLG01`, `R9 (10k)` khóa I2C, pull-up `R10/R11 (4.7k)`, `R12 (10k)`, trở damping I2S `R13..R17 (27R)`.
  - Chỉ giữ lại **9 hierarchical labels** liên sheet: `3v3_analog`, `u1_mclk`, `u1_bclk`, `u1_wclk`, `u1_din`, `u1_dout`, `u1_scl{slash}ss`, `u1_sda{slash}mosi`, `u1_reset`.
- **`sound_sensor/mcu.kicad_sch` (áp dụng trước khi người dùng chuyển hẳn sang `/claude-orchestrator`, đã được Orchestrator xác minh lại trên disk):**
  - `Y1` (dòng 3357): `"25MHz"` → `"8MHz"` (giữ nguyên toàn bộ dòng, tọa độ và CRLF; `C17=4.7uF`, `R2=10k`, `R3=10k` còn nguyên).

## 2. Danh sách file đã sửa
- `sound_sensor/codec.kicad_sch`
- `sound_sensor/mcu.kicad_sch`
- Artifacts kế hoạch/hỗ trợ: `.tmp/03_compact_codec_mcu_refinement.md`, `.tmp/p1/build_codec.py`, `.tmp/p1/codec_new.kicad_sch`
- Không chạm: `sound_sensor/sound_sensor.kicad_sch`, `sound_sensor/sound_sensor.kicad_pro`, `sound_sensor/sound_sensor.kicad_pcb`, `sound_sensor/ref.kicad_sch`, `README.md`, `.tmp/01_*`, `.tmp/02_*`.

## 3. Lệnh kiểm tra & kết quả thực tế
Kiểm chứng độc lập bởi Orchestrator bằng `D:\Kicad\bin\kicad-cli.exe` (exit code `0`):
- `sch erc --format json --output "$env:TEMP\erc_p3_final.json" sound_sensor/sound_sensor.kicad_sch`
- `sch export netlist --format kicadsexpr --output "$env:TEMP\net_p3_final.net" sound_sensor/sound_sensor.kicad_sch`

Kết quả:
- Tổng vi phạm ERC toàn project giảm từ **`115` → `83`**:
  - Sheet `/codec/`: **`13`** lỗi (`hier_label_mismatch: 9`, `power_pin_not_driven: 4`), **`0` `pin_not_connected`**, **`0` `wire_dangling`**, **`0` `label_dangling`**, **`0` `endpoint_off_grid`**, **`0` `pin_not_driven`**, **`0` warning**.
  - Sheet `/mcu/`: `36` lỗi có sẵn (`hier_label_mismatch: 1`, `pin_not_connected: 34`, `power_pin_not_driven: 1`).
  - Sheet `/`: `34` vi phạm có sẵn (`label_dangling: 5`, `pin_not_connected: 9`, `power_pin_not_driven: 1`, `endpoint_off_grid: 18`, `lib_symbol_mismatch: 1`).
  - Sheet `/ref/`: `0` vi phạm.
- Tổng linh kiện trong netlist gốc: **`52`**, trùng reference: **`NONE`**.
- Xác nhận linh kiện đã xóa: `J4`, `J7`, `C9`, `C10`, `R6`, `R8` → `REMOVED`.
- Xác nhận linh kiện MCU: `Y1 = 8MHz`, `C17 = 4.7uF`, `R2 = 10k`, `R3 = 10k`.
- Xác nhận net chính trên `codec.kicad_sch`:
  - `/codec/MIC_IN`: `C24.1, J3.T, J6.1, R4.2` | `unconnected-(J3-PadR)`: `J3.R`
  - `/codec/MICBIAS_FILT`: `C25.1, J6.2, R1.2, R4.1` | `Net-(U1-MICBIAS)`: `R1.1, U1.19`
  - `Net-(U1-HPL)`: `C11.1, U1.25` | `/codec/SPEAKER_L`: `C11.2, J5.T, J8.1, R5.2`
  - `Net-(U1-HPR)`: `C12.1, U1.27` | `/codec/SPEAKER_R`: `C12.2, J5.R, J8.2, R7.2`
  - `C11`, `C12`: `220uF` (`Capacitor_SMD:CP_Elec_6.3x5.4`); `R5`, `R7`: `10k`.
  - `GND` (codec): gồm `J3.S, J5.S, J6.3, J8.3, R5.1, R7.1, R9.1, C23.2, C25.2`, cùng các tụ lọc nguồn & chân mass `U1`.

## 4. Lưu ý / đề xuất / bước tiếp theo
- Đóng và mở lại project trong KiCad (không lưu đè từ cửa sổ cũ nếu còn mở) để tải `codec.kicad_sch` và `mcu.kicad_sch` mới.
- Bước kế tiếp: nối 9 sheet pins giữa `/codec/` với `/mcu/` trên sheet gốc `sound_sensor.kicad_sch`, bỏ hoặc tái sử dụng `U3 (OPA1622)` nếu không dùng nữa, gắn `PWR_FLAG`/cấp nguồn đầy đủ cho các rail nguồn và kiểm tra trực quan footprint `CP_Elec_6.3x5.4` (điện áp định mức ≥ 6.3V/10V) và `U1` (`QFN50P500X500X100-33N`).
- Khi cấu hình firmware STM32F411 + TLV320AIC3204 với thạch anh `8MHz`: thiết lập `PLLI2S` để tạo đúng `48 kHz` (`MCLK = 12.288 MHz` hoặc `256 × fs`).
- Đã chuyển hẳn sang quy trình `/claude-orchestrator`: toàn bộ subagent `command-code` đã được hủy và sẽ không được gọi lại.
