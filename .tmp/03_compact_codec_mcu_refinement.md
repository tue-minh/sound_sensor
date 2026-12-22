# Plan 03: Tinh gọn `codec.kicad_sch` thành 2 cổng (`MIC_IN` + `SPEAKER_OUT` qua `HPL/HPR`) và đổi thạch anh `Y1` sang `8MHz` trên `mcu.kicad_sch`

## Objective
Tinh gọn `sound_sensor/codec.kicad_sch` theo đúng kiến trúc compact 2 cổng thay thế USB soundcard (bỏ hoàn toàn `LINE_IN`, sửa lỗi chập `J3.T/J3.R` ở `MIC_IN`, chuyển ngõ ra phát sóng sine sang `HPL/HPR` nối trực tiếp với tụ `220uF` + trở xả `10k`, dọn sạch hierarchical labels dư thừa và gắn `no_connect` cho chân không dùng), đồng thời đổi giá trị thạch anh `Y1` trên `sound_sensor/mcu.kicad_sch` từ `25MHz` sang `8MHz`.

## Verified Context
- Workspace: `d:\Project_Kicad\sound_sensor`
- KiCad 9.0 CLI: `D:\Kicad\bin\kicad-cli.exe`
- Previous P1 script & backup exist at `.tmp/p1/build_codec.py` and `.tmp/p1/codec_orig_backup.kicad_sch` (P1 previous session: `ed2c7bf2-8d4e-43c5-9138-174f48f88d31`).
- Verified KiCad 9.0 footprints:
  - `Capacitor_SMD:CP_Elec_6.3x5.4` (exists, pads `1,2` — dùng cho `C11`, `C12` `220uF`; đặt pin `1` hướng về `U1.25/27 (HPL/HPR)` có DC bias dương, pin `2` hướng về `SPEAKER_L/R`)
  - `Connector_Audio:Jack_3.5mm_CUI_SJ1-3523N_Horizontal` (pads `R,S,T`)
  - `Connector_PinHeader_2.54mm:PinHeader_1x03_P2.54mm_Vertical` (pads `1,2,3`)
  - `Resistor_SMD:R_0603_1608Metric`, `Capacitor_SMD:C_0603_1608Metric`, `Inductor_SMD:L_0603_1608Metric`
- Verified target in `sound_sensor/mcu.kicad_sch`:
  - Line 3357: `(property "Value" "25MHz"` (symbol `Y1`).
- Note: `sound_sensor/ref.kicad_sch` exists as an untracked file — DO NOT touch it. `sound_sensor/~sound_sensor.kicad_sch.lck` exists (KiCad may be open) — DO NOT delete `.lck`.

## Allowed Files (Scope Lock — Disjoint Partition)
- **[P1: claude-code]**: `sound_sensor/codec.kicad_sch` (and helper script under `.tmp/p1/` if updating it).
- **[P2: command-code]**: `sound_sensor/mcu.kicad_sch`.
- **Do NOT touch:** `sound_sensor/sound_sensor.kicad_sch`, `sound_sensor/sound_sensor.kicad_pro`, `sound_sensor/sound_sensor.kicad_pcb`, `sound_sensor/ref.kicad_sch`, `README.md`, `.tmp/01_*`, `.tmp/02_*`.

## Constraints
- Zero hallucination: valid KiCad 9.0 S-expression syntax, unique UUIDv4s, clean non-overlapping A3 layout.
- Anti-slop: flat, minimal, clean changes. On `mcu.kicad_sch`, change ONLY `Y1`'s `Value` from `"25MHz"` to `"8MHz"` (preserve all other lines, coordinates, and CRLF).
- No `git commit`, `git push`, `git reset --hard`, or `git clean -fd`.
- Preserve all `.tmp/` plan and changelog artifacts.

## Atomic Tasks
- [ ] **[P1: claude-code | Level 1 (`--model sonnet --effort high`)]** Update `sound_sensor/codec.kicad_sch`:
  1. **Remove `LINE_IN` block completely:**
     - Remove `J4 (LINE_IN)`, `J7 (LINE_IN_PAD)`, `C9`, `C10`, and local labels `LINE_IN_L`, `LINE_IN_R`.
     - Remove unused hierarchical labels: `MIC_in_L2`, `MIC_in_R2`, `MIC_in_L3`, `MIC_in_R3`, `MIC_in_L1`, `MIC_in_R1`, `u1_micbias`, `u1_miso{slash}mfp4`, `u1_sck{slash}mfp3`, `u1_mfp5`, `codec_lol`, `codec_lor`.
     - Place `no_connect` flags on all unused `U1` pins: `U1.8 (SCLK/MFP3)`, `U1.11 (MISO/MFP4)`, `U1.15 (IN2_L)`, `U1.16 (IN2_R)`, `U1.20 (IN3_L)`, `U1.21 (IN3_R)`, `U1.22 (LOL)`, `U1.23 (LOR)`, `U1.32 (GPIO/MFP5)`.
  2. **Fix `MIC_IN` (`J3` + `J6`):**
     - `J3` (`MIC_IN`, `Connector_Audio:AudioJack3`, `Connector_Audio:Jack_3.5mm_CUI_SJ1-3523N_Horizontal`):
       - `J3.T` → `MIC_IN` (`R4.2 / C24.1` → `C24 = 2.2uF` → `U1.13 IN1_L`).
       - `J3.R` → `no_connect` (MUST NOT connect to `J3.T` or `MIC_IN`).
       - `J3.S` → `GND`.
     - `J6` (`MIC_IN_PAD`, `Connector_Generic:Conn_01x03`, `Connector_PinHeader_2.54mm:PinHeader_1x03_P2.54mm_Vertical`):
       - `J6.1` → `MIC_IN` (`R4.2 / C24.1`).
       - `J6.2` → `MICBIAS_FILT` (`R1.2 / C25.1 / R4.1`) — add local net label `MICBIAS_FILT` on that node.
       - `J6.3` → `GND`.
     - Keep `C23 (2.2uF)` AC-coupling `U1.14 (IN1_R)` to `GND` (mono pseudo-differential reference) and `R1 (1k) / C25 (10uF) / R4 (1k)` bias filter from `U1.19 (MICBIAS)`.
  3. **Switch Output to `HPL/HPR` (`SPEAKER_OUT` `J5` + `J8`):**
     - Remove `R6 (100R)` and `R8 (100R)`.
     - Remove `no_connect` flags from `U1.25 (HPL)` and `U1.27 (HPR)`.
     - Rename `J5` Value → `"SPEAKER_OUT"`, `J8` Value → `"SPEAKER_OUT_PAD"`.
     - Wire `U1.25 (HPL)` → `C11.1` (`220uF`, footprint `Capacitor_SMD:CP_Elec_6.3x5.4`) → `C11.2` (`SPEAKER_L`, with `R5 = 10k` to `GND`) → `J5.T` & `J8.1`.
     - Wire `U1.27 (HPR)` → `C12.1` (`220uF`, footprint `Capacitor_SMD:CP_Elec_6.3x5.4`) → `C12.2` (`SPEAKER_R`, with `R7 = 10k` to `GND`) → `J5.R` & `J8.2`.
     - `J5.S` & `J8.3` → `GND`.
  4. **Preserve Power, Decoupling, I2C, and I2S Damping:**
     - Keep `C1 (10uF) + C27 (100nF)` on `DVDD`, `C2 (10uF) + C26 (100nF)` on `AVDD`, `C13 (10uF)` on `REF`, `FB1 (600R@100MHz)` isolating `3v3_analog` (`C3/C4/C5`, `U1.26`, `U1.30`) from `IOVDD` (`U1.6`, `C6`, `#FLG01`).
     - Keep `R9 (10k)` on `U1.12 (SPI_SELECT)` → `GND`, `R10 (4.7k)` on `SCL`, `R11 (4.7k)` on `SDA`, `R12 (10k)` on `~RESET`, and `R13..R17 (27R)` on `MCLK/BCLK/WCLK/DIN/DOUT`.
     - Keep ONLY the 9 inter-sheet hierarchical labels: `3v3_analog`, `u1_mclk`, `u1_bclk`, `u1_wclk`, `u1_din`, `u1_dout`, `u1_scl{slash}ss`, `u1_sda{slash}mosi`, `u1_reset`.
  5. **Self-Verify** with `D:\Kicad\bin\kicad-cli.exe sch erc --format json` and `sch export netlist --format kicadsexpr` on `sound_sensor/sound_sensor.kicad_sch`.
- [ ] **[P2: command-code | Level 1 free]** Update `sound_sensor/mcu.kicad_sch`:
  1. `Y1` (line 3357): change `(property "Value" "25MHz"` → `(property "Value" "8MHz"`.
  2. Verify via `D:\Kicad\bin\kicad-cli.exe sch export netlist` that `Y1 = 8MHz` and `C17 = 4.7uF`, `R2 = 10k`, `R3 = 10k` remain intact.

## Verification Checklist
- `D:\Kicad\bin\kicad-cli.exe sch erc --format json --output "$env:TEMP\erc_p3_root.json" "d:\Project_Kicad\sound_sensor\sound_sensor\sound_sensor.kicad_sch"`
- `D:\Kicad\bin\kicad-cli.exe sch export netlist --format kicadsexpr --output "$env:TEMP\net_p3_root.net" "d:\Project_Kicad\sound_sensor\sound_sensor\sound_sensor.kicad_sch"`
- Confirm:
  - `Y1 = 8MHz`, `C17 = 4.7uF`, `R2 = 10k`, `R3 = 10k`.
  - `J4`, `J7`, `C9`, `C10`, `R6`, `R8` removed from `codec.kicad_sch`.
  - `J3.T` on `/codec/MIC_IN` (`C24.1`, `J6.1`, `R4.2`), `J3.R` unconnected (`unconnected-(J3-PadR)`), `J6.2` on `/codec/MICBIAS_FILT` (`C25.1`, `R1.2`, `R4.1`).
  - `U1.25 (HPL)` → `C11.1` (`220uF`), `C11.2` → `/codec/SPEAKER_L` (`R5.2` 10k→GND, `J5.T`, `J8.1`).
  - `U1.27 (HPR)` → `C12.1` (`220uF`), `C12.2` → `/codec/SPEAKER_R` (`R7.2` 10k→GND, `J5.R`, `J8.2`).
  - `/codec/` in `erc_p3_root.json`: `0` `pin_not_connected`, `0` `wire_dangling`, `0` `label_dangling`, `0` `endpoint_off_grid`, `0` `pin_not_driven`, only `9` `hier_label_mismatch` + `4` `power_pin_not_driven`.
  - `0` duplicate references across the project.
