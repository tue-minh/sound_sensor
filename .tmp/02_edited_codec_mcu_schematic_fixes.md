# Changelog: Sửa lỗi schematic codec.kicad_sch và mcu.kicad_sch (Step 4)

## 1. Tóm tắt thay đổi & phân bổ theo mức độ ưu tiên

### P1 (`claude-code`, Level 1 `sonnet --effort high`, session `ed2c7bf2-8d4e-43c5-9138-174f48f88d31`) — `sound_sensor/codec.kicad_sch`

- Nâng khổ giấy `(paper A4)` -> `(paper A3)`, sắp xếp sạch không chồng lấp, UUIDv4 duy nhất.
- Nhúng symbol chuẩn KiCad 9.0 có prefix thư viện: `Connector_Audio:AudioJack3`, `Connector_Generic:Conn_01x03`, `Device:FerriteBead`, `power:PWR_FLAG` (`#FLG01`); xóa `Connector_Audio:AudioJack5` không dùng.
- Thay `J3 (MIC_IN)`, `J4 (LINE_IN)`, `J5 (LINE_OUT)` bằng `AudioJack3` (`Connector_Audio:Jack_3.5mm_CUI_SJ1-3523N_Horizontal`, chân `T/R/S`) và thêm pad hàn dự phòng song song `J6 (MIC_IN_PAD)`, `J7 (LINE_IN_PAD)`, `J8 (LINE_OUT_PAD)` (`Connector_PinHeader_2.54mm:PinHeader_1x03_P2.54mm_Vertical`).
- Nối đầy đủ mạch `MIC_IN` (`J3.T/R`, `J6.1/2` -> `R4.2/C24.1` -> `C24=2.2uF` -> `U1.13 IN1_L`; `C23=2.2uF` nối `U1.14 IN1_R` xuống `GND`), `LINE_IN` (`J4.T/J7.1` -> `C9=2.2uF` -> `U1.15 IN2_L`; `J4.R/J7.2` -> `C10=2.2uF` -> `U1.16 IN2_R`), `LINE_OUT` (`U1.22 LOL` -> `C11=10uF` -> `codec_lol` + `R5=47k` xuống `GND` + `R6=100R` -> `J5.T/J8.1`; `U1.23 LOR` -> `C12=10uF` -> `codec_lor` + `R7=47k` xuống `GND` + `R8=100R` -> `J5.R/J8.2`).
- Gắn `no_connect` cho `U1.25 (HPL)`, `U1.27 (HPR)`; xóa `no_connect` rơi lơ lửng tại `(71.12, 110.49)`.
- Nguồn & lọc nhiễu: thêm `C26 (100nF)` song song `C2` trên `AVDD`, `C27 (100nF)` song song `C1` trên `DVDD`, thêm `FB1 (600R@100MHz)` cách ly `3v3_analog` (`U1.26, U1.30, C3/C4/C5`) và `IOVDD` (`U1.6, C6`).
- Điều khiển I2C & toàn vẹn tín hiệu I2S: bỏ nhãn `u1_select`, kéo `U1.12 (SPI_SELECT)` xuống `GND` qua `R9 (10k)` (khóa I2C địa chỉ `0x18`); thêm pull-up lên `IOVDD` gồm `R10 (4.7k)` (`SCL`), `R11 (4.7k)` (`SDA`), `R12 (10k)` (`~RESET`); thêm trở damping `27R` gồm `R13` (`MCLK`), `R14` (`BCLK`), `R15` (`WCLK`), `R16` (`DIN`), `R17` (`DOUT`).
- Gán footprint KiCad 9.0 chuẩn (`R_0603_1608Metric`, `C_0603_1608Metric`, `L_0603_1608Metric`, `Jack_3.5mm_CUI_SJ1-3523N_Horizontal`, `PinHeader_1x03_P2.54mm_Vertical`).

### P2 (`command-code`, Level 1 `reflection/beam-contributor:free`) — `sound_sensor/mcu.kicad_sch`

- `C17` (`U2.22 VCAP1`): `22pf` -> `4.7uF`
- `R2` (`U2.44 BOOT0`): `R` -> `10k`
- `R3` (`U2.7 NRST`): `R` -> `10k`
- Giữ nguyên tọa độ, format và CRLF.

## 2. Danh sách file đã sửa

- `sound_sensor/codec.kicad_sch`
- `sound_sensor/mcu.kicad_sch`
- Artifacts kế hoạch/hỗ trợ: `.tmp/02_codec_mcu_schematic_fixes.md`, `.tmp/p1/`
- Không chạm: `sound_sensor/sound_sensor.kicad_sch`, `sound_sensor/sound_sensor.kicad_pro`, `sound_sensor/sound_sensor.kicad_pcb`, `README.md`.

## 3. Lệnh kiểm tra & kết quả thực tế (do Orchestrator xác minh lại trên disk bằng `D:\Kicad\bin\kicad-cli.exe`)

- `sch export netlist` & `sch erc` cho `codec.kicad_sch`, `mcu.kicad_sch`, `sound_sensor.kicad_sch`: tất cả exit code `0`.
- Tổng linh kiện trên `net_final_root.net`: `59`, trùng reference: `NONE`.
- `erc_final_root.json` sheet `/codec/`: `29` errors (`hier_label_mismatch: 21`, `power_pin_not_driven: 4`, `pin_not_driven: 4`), **`pin_not_connected: 0`**, **`wire_dangling: 0`**, **`label_dangling: 0`**, **`endpoint_off_grid: 0`**, `0` warnings.
- `erc_final_mcu.json`: `41` violations (`pin_not_connected: 38`, `power_pin_not_driven: 2`, `wire_dangling: 1` — có sẵn từ trước do các chân MCU chưa nối sang sheet khác).
- `erc_final_codec.json` (chạy rời không qua root sheet): `55` violations (`label_dangling: 10`, `pin_not_connected: 25`, `pin_not_driven: 4`, `power_pin_not_driven: 2`, `wire_dangling: 12`, `footprint_link_issues: 1`, `lib_symbol_issues: 1` — liên quan đến ngữ cảnh standalone / thư viện ngoài `TLV320AIC3204IRHBR`).
- Đã kiểm chứng toàn bộ net chính trên `net_final_root.net`: `/codec/3v3_analog`, `/codec/IOVDD`, `/codec/MIC_IN`, `/codec/MIC_in_L1`, `/codec/MIC_in_R1`, `/codec/LINE_IN_L`, `/codec/MIC_in_L2`, `/codec/LINE_IN_R`, `/codec/MIC_in_R2`, `/codec/codec_lol`, `/codec/codec_lor`, `/codec/LINE_OUT_L`, `/codec/LINE_OUT_R`, `Net-(U1-AVDD)`, `Net-(U1-DVDD)`, `Net-(U1-SPI_SELECT)`, `Net-(C25-Pad1)`, `unconnected-(U1-HPL-Pad25)`, `unconnected-(U1-HPR-Pad27)`, các đường damping I2S `R13..R17`, và `GND`.

## 4. Đề xuất / lưu ý / bước tiếp theo

- Đóng và mở lại project trong KiCad (không lưu đè từ cửa sổ cũ nếu còn mở) để tải file `codec.kicad_sch` và `mcu.kicad_sch` mới.
- Bước tiếp theo nên nối sheet pins giữa `mcu`, `codec` và sheet gốc `sound_sensor.kicad_sch` (xử lý `hier_label_mismatch: 21` trên `/codec/`, `label_dangling: 10` trên `/` và nối `U3 OPA1622` nếu cần đệm công suất), đồng thời cấp nguồn/ground cho các chân nguồn chưa có `PWR_FLAG` và xử lý nốt footprint cho linh kiện trên `mcu.kicad_sch` + `sound_sensor.kicad_sch`.
- Kiểm tra trực quan schematic và footprint của `U1` (`TLV320AIC3204IRHBR:QFN50P500X500X100-33N`) trong KiCad GUI.
- Lưu ý: khi dùng jack 3.5mm `MIC_IN` với mic electret mono 2 cực hoặc TRS 3 cực, `Tip` và `Ring` đã nối chung để tương thích rộng; nếu sau này dùng mic TRRS 4 cực kiểu tai nghe điện thoại (CTIA/OMTP), cần sơ đồ jack khác.
- Lưu ý: `.commandcode/` là thư mục metadata do CLI `cmdc` tạo ra; không commit nếu không cần.
