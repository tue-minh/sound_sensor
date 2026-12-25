# Changelog — Kết nối STM32F411CCUx ↔ TLV320AIC3204IRHBR (Plan 08)

## 1. Tóm tắt thay đổi & phân bổ theo mức độ ưu tiên (P1 claude-code vs P2 command-code)

### P1 — `claude-code` (Level 1, sonnet, effort high, session `6805f089-90e9-4cb5-9c4f-d5ec367b8f4b`)
- `sound_sensor/mcu.kicad_sch` (+172 dòng): thêm 8 `hierarchical_label` bidirectional nối vào các chân `PA6/PB13/PB12/PB15/PB14/PB6/PB7/PB1` của `U2` (STM32F411CCUx), và 21 cờ `no_connect` cho các GPIO chưa dùng.
- `sound_sensor/sound_sensor.kicad_sch` (+320 dòng): mở rộng chiều cao sheet `mcu` từ 25.4 mm lên 31.115 mm, thêm 8 sheet pin, đi dây vuông góc 24 đoạn về phía đông `PA11/PA12` tại `x = 160.02..177.8`, nối 1-1 tới sheet `codec`.

### P2 — `command-code` (Level 2, deepseek/deepseek-v4.1-flash, effort high)
- `sound_sensor/codec.kicad_sch` (1 dòng): `R1` Value `'100-220'` → `'220R'`.
- Giữ nguyên `J4 MIC_IN_MONO` DNP (không chạm).
- Xác minh read-only 8 label `u1_*` trên `codec.kicad_sch`.

## 2. Danh sách file & net đã sửa/xác minh

| Tín hiệu | Chân U2 (STM32F411CCUx) | AF | Sheet pin | Chân U1 (TLV320AIC3204) | Linh kiện trung gian |
| :--- | :--- | :--- | :--- | :--- | :--- |
| MCLK | PA6 (Pin 16) | I2S2_MCK (AF06) | `u1_mclk` | Pin 1 (MCLK) | R13 27R |
| BCLK | PB13 (Pin 26) | I2S2_CK (AF05) | `u1_bclk` | Pin 2 (BCLK) | R14 27R |
| WCLK | PB12 (Pin 25) | I2S2_WS (AF05) | `u1_wclk` | Pin 3 (WCLK) | R15 27R |
| I2S TX | PB15 (Pin 28) | I2S2_SD (AF05) | `u1_din` | Pin 4 (DIN/MFP1) | R16 27R |
| I2S RX | PB14 (Pin 27) | I2S2ext_SD (AF06) | `u1_dout` | Pin 5 (DOUT/MFP2) | R17 27R |
| I2C SCL | PB6 (Pin 42) | I2C1_SCL (AF04) | `u1_scl{slash}ss` | Pin 9 (SCL/~{SS}) | R10 4.7k (pull-up) |
| I2C SDA | PB7 (Pin 43) | I2C1_SDA (AF04) | `u1_sda{slash}mosi` | Pin 10 (SDA/MOSI) | R11 4.7k (pull-up) |
| RESET | PB1 (Pin 19) | GPIO_Output | `u1_reset` | Pin 31 (~{RESET}) | R12 10k (pull-up) |

**Audio analog giữ nguyên (không chạm):**
- MIC_IN J3 (Stereo): `J3.T` → `/codec/MIC_L` → `C23` → `U1.13 (IN1_L)`; `J3.R1` → `/codec/MIC_R` → `C9` → `U1.14 (IN1_R)`.
- SPEAKER_OUT J4: `U1.25 (HPL)` → `C11` → `/codec/SPEAKER_L` → `J4.T`; `U1.27 (HPR)` → `C12` → `/codec/SPEAKER_R` → `J4.R1`.
- `J4 MIC_IN_MONO` vẫn DNP (đã xác minh).

## 3. Lệnh kiểm tra & kết quả thực tế

- `kicad-cli.exe 9.0.9 sch erc --severity-all` → `erc_after.json` (exit 0, 213 vi phạm, giảm từ 238):
  - `pin_not_connected`: 8 → 0
  - `/mcu/`: 28 → 0
  - `label_dangling`: 5 → 0
  - `wire_dangling`: 0
  - `multiple_net_names`: 0
  - `pin_to_pin`: 0
- `kicad-cli.exe 9.0.9 sch export netlist` → `net_after.net` (exit 0): 62 linh kiện, 0 duplicate refs, `R1 = 220R`, 0 placeholder range (chỉ `U3 = AMS1117-3.3` là part number thực).

**Cảnh báo ERC có sẵn (pre-existing):** `lib_symbol_issues`: 17, `global_label_dangling`: 3 (`SWD_IO`, `SWD_CLK`, `BOOT0`), `footprint_link_issues`: 1, `lib_symbol_mismatch`: 1, `pin_not_driven`: 1 (`BOOT0`), `power_pin_not_driven`: 4 (`/codec/`: 3, `/power/`: 1), `endpoint_off_grid`: 186 (+16 do sheet pin codec sẵn có trên bước 1.905 mm).

## 4. Đề xuất / lưu ý firmware / bước tiếp theo

- Mở KiCad, chạy Inspect/ERC + Update PCB from Schematic để kiểm tra trực quan dây giữa sheet `mcu` và `codec`.
- Cấu hình firmware STM32F411: I2S2 Full-Duplex Master (PA6 AF06 MCK, PB13 AF05 CK, PB12 AF05 WS, PB15 AF05 SD TX, PB14 AF06 ext_SD RX) dùng PLLI2S từ tinh thể Y1 8 MHz; I2C1 (PB6 AF04 SCL, PB7 AF04 SDA, địa chỉ codec 7-bit `0x18`); PB1 GPIO Output cho ~RESET.
- MIC_IN J3 Stereo: tắt MICBIAS qua I2C (Page 1, Reg `0x33`) nếu cấp tín hiệu line-level/analog trực tiếp, bật nếu dùng micro electret và chỉnh gain PGA.
- SPEAKER_OUT J4: phát bảng tra sine qua DMA I2S2_TX, điều chỉnh biên độ qua DAC digital volume / sample scaling và gain analog HPL/HPR qua I2C.
- Hoàn thiện sau: thêm header lập trình SWD (SWD_IO, SWD_CLK), mạch kéo xuống BOOT0, và xóa cảnh báo `power_pin_not_driven` bằng PWR_FLAG nếu cần.
