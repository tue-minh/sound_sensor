# Plan 02: Sửa lỗi connector, nguồn, I2C/I2S trên `codec.kicad_sch` và sửa giá trị lỗi nghiêm trọng trên `mcu.kicad_sch`

## Objective
Cập nhật `sound_sensor/codec.kicad_sch` (thay jack 3.5mm TRS chuẩn + pad hàn dự phòng, nối đầy đủ mạch `MIC_IN`, `LINE_IN`, `LINE_OUT`, bổ sung tụ lọc cao tần, ferrite bead cách ly `IOVDD`, cấu hình cứng `I2C` + pull-up, trở damping I2S, và gán footprint chuẩn KiCad 9.0) và sửa 3 lỗi giá trị linh kiện nghiêm trọng trên `sound_sensor/mcu.kicad_sch` (`C17 = 4.7uF`, `R2 = 10k`, `R3 = 10k`).

## Verified Context
- Workspace: `d:\Project_Kicad\sound_sensor`
- KiCad 9.0 CLI: `D:\Kicad\bin\kicad-cli.exe`
- KiCad 9.0 Symbol Libraries:
  - `D:\Kicad\share\kicad\symbols\Connector_Audio.kicad_sym` → `AudioJack3`
  - `D:\Kicad\share\kicad\symbols\Connector_Generic.kicad_sym` → `Conn_01x03`
  - `D:\Kicad\share\kicad\symbols\Device.kicad_sym` → `FerriteBead`
- KiCad 9.0 Verified Footprints:
  - `Connector_Audio:Jack_3.5mm_CUI_SJ1-3523N_Horizontal` (verified pads: `R`, `S`, `T` — khớp chính xác chân `AudioJack3`)
  - `Connector_PinHeader_2.54mm:PinHeader_1x03_P2.54mm_Vertical` (backup solder pads `1x03` 2.54mm)
  - `Resistor_SMD:R_0603_1608Metric`
  - `Capacitor_SMD:C_0603_1608Metric`
  - `Inductor_SMD:L_0603_1608Metric`
- Existing Reference Designators across all 3 sheets (DO NOT collide):
  - `codec.kicad_sch`: `C1..C6, C13, C23..C25, J3..J5, R1, R4, U1`
  - `mcu.kicad_sch`: `C14..C22, J2, R2, R3, SW1, U2, Y1`
  - `sound_sensor.kicad_sch`: `C7, C8, J1, U3, U4`
- Existing new designators assigned for `codec.kicad_sch`:
  - Connectors (backup pads): `J6 (MIC_IN_PAD)`, `J7 (LINE_IN_PAD)`, `J8 (LINE_OUT_PAD)`
  - Capacitors: `C9 (2.2uF)`, `C10 (2.2uF)`, `C11 (10uF)`, `C12 (10uF)`, `C26 (100nF)`, `C27 (100nF)`
  - Resistors: `R5 (47k)`, `R6 (100R)`, `R7 (47k)`, `R8 (100R)`, `R9 (10k)`, `R10 (4.7k)`, `R11 (4.7k)`, `R12 (10k)`, `R13 (27R)`, `R14 (27R)`, `R15 (27R)`, `R16 (27R)`, `R17 (27R)`
  - Ferrite Bead: `FB1 (600R@100MHz)`
- Existing `codec.kicad_sch` key nodes verified on disk:
  - `U1` (`TLV320AIC3204IRHBR:TLV320AIC3204IRHBR`) at `(182.88, 87.63)`
  - `C1 (10uF)` on `U1.29 (DVDD)`, `C2 (10uF)` on `U1.24 (AVDD)`, `C13 (10uF)` on `U1.18 (REF)`
  - `C3 (100nF)`, `C4 (10uF)`, `C5 (1uF)`, `C6 (100nF)` on `3v3_analog` (`U1.26 LDOIN/HPVDD`, `U1.30 LDO_SELECT`, `U1.6 IOVDD`)
  - `R1 (1k)` from `U1.19 (MICBIAS)` → `C25 (10uF)` to `GND` & `R4 (1k)` → `C24 (2.2uF)` → `U1.13 (IN1_L)` (`MIC_in_L1`)
  - `C23 (2.2uF)` from `U1.14 (IN1_R)` (`MIC_in_R1`) to `GND`
  - Stray `no_connect` at `(71.12, 110.49)`
- Existing `mcu.kicad_sch` targets verified on disk:
  - `C17` (on `U2.22 VCAP1`): currently `(property "Value" "22pf"`
  - `R2` (on `U2.44 BOOT0`): currently `(property "Value" "R"`
  - `R3` (on `U2.7 NRST`): currently `(property "Value" "R"`
- Note: `sound_sensor/~sound_sensor.kicad_sch.lck` exists (KiCad may be open). Do NOT delete `.lck`. Warn user to close/reopen without saving from stale KiCad session.

## Allowed Files (Scope Lock — Disjoint Partition)
- **[P1: claude-code]**: `sound_sensor/codec.kicad_sch` (only this project file; temporary scripts if needed must go under `.tmp/` or scratch or be cleaned up—do NOT leave stray `.py` files in repo root or `sound_sensor/`).
- **[P2: command-code]**: `sound_sensor/mcu.kicad_sch` (only this project file).
- **Do NOT touch:** `sound_sensor/sound_sensor.kicad_sch`, `sound_sensor/sound_sensor.kicad_pro`, `sound_sensor/sound_sensor.kicad_pcb`, `README.md`, or `.tmp/01_*`.

## Constraints
- Zero hallucination: copy exact official KiCad 9.0 symbol definitions from `D:\Kicad\share\kicad\symbols\`.
- Valid KiCad 9.0 S-expression syntax, unique UUIDv4 for every new element, clean non-overlapping placement (upgrade `(paper "A4")` to `(paper "A3")` on `codec.kicad_sch` if helpful).
- Anti-slop: flat, minimal, clean changes. On `mcu.kicad_sch`, change ONLY the 3 `Value` strings for `C17`, `R2`, `R3` (do not alter coordinates or formatting).
- No `git commit`, `git push`, `git reset --hard`, or `git clean -fd`.
- Preserve all `.tmp/` plan and changelog artifacts.

## Atomic Tasks
- [ ] **[P1: claude-code | Level 1 (`--model sonnet --effort high`)]** Update `sound_sensor/codec.kicad_sch`:
  1. Embed official KiCad 9.0 definitions of `Connector_Audio:AudioJack3`, `Connector_Generic:Conn_01x03`, `Device:FerriteBead` into `(lib_symbols ...)`. Remove unused `Connector_Audio:AudioJack5`.
  2. Replace `J3/J4/J5` with `Connector_Audio:AudioJack3` and add parallel backup solder pads `J6/J7/J8` (`Connector_Generic:Conn_01x03`):
     - `J3 (MIC_IN)` + `J6 (MIC_IN_PAD)`: `J3.T`, `J3.R`, `J6.1`, `J6.2` → node `R4.2 / C24.1` (Mic input to `U1.13 IN1_L` with filtered `MICBIAS`); `J3.S`, `J6.3` → `GND`. Keep `C23 (2.2uF)` AC-coupling `U1.14 (IN1_R)` to `GND`.
     - `J4 (LINE_IN)` + `J7 (LINE_IN_PAD)`: `J4.T`, `J7.1` → `C9 (2.2uF)` → `U1.15 (IN2_L)` (keep `MIC_in_L2` label); `J4.R`, `J7.2` → `C10 (2.2uF)` → `U1.16 (IN2_R)` (keep `MIC_in_R2` label); `J4.S`, `J7.3` → `GND`.
     - `J5 (LINE_OUT)` + `J8 (LINE_OUT_PAD)`:
       - `U1.22 (LOL)` → `C11 (10uF)` → AC-coupled node (label `codec_lol`, shape `output`) + bleed `R5 (47k)` to `GND` → `R6 (100R)` → `J5.T` & `J8.1`.
       - `U1.23 (LOR)` → `C12 (10uF)` → AC-coupled node (label `codec_lor`, shape `output`) + bleed `R7 (47k)` to `GND` → `R8 (100R)` → `J5.R` & `J8.2`.
       - `J5.S`, `J8.3` → `GND`.
     - Place `no_connect` flags on unused `U1.25 (HPL)` and `U1.27 (HPR)`.
     - Remove stray floating `no_connect` at `(71.12, 110.49)`.
  3. Power & decoupling:
     - Add `C26 (100nF)` parallel to `C2 (10uF)` from `U1.24 (AVDD)` to `GND`.
     - Add `C27 (100nF)` parallel to `C1 (10uF)` from `U1.29 (DVDD)` to `GND`.
     - Insert `FB1` (`Device:FerriteBead`, `Value = "600R@100MHz"`) isolating `3v3_analog` (`U1.26 LDOIN/HPVDD`, `U1.30 LDO_SELECT`, `C3/C4/C5`) from `IOVDD` (`U1.6`, decoupled by `C6 = 100nF`). Place local net label `IOVDD` on the isolated `IOVDD` rail.
  4. Control (I2C) & I2S signal integrity:
     - Remove `u1_select` hierarchical label from `U1.12 (SPI_SELECT)`; tie `U1.12` to `GND` via `R9 (10k)` (locks I2C mode, 7-bit address `0x18`).
     - Add `R10 (4.7k)` pull-up from `U1.9 (SCL/~{SS})` (`u1_scl{slash}ss`) to `IOVDD`.
     - Add `R11 (4.7k)` pull-up from `U1.10 (SDA/MOSI)` (`u1_sda{slash}mosi`) to `IOVDD`.
     - Add `R12 (10k)` pull-up from `U1.31 (~{RESET})` (`u1_reset`) to `IOVDD`.
     - Insert `27R` series damping resistors between `U1` pins and their hierarchical labels: `R13 (27R)` on `U1.1 (MCLK) ↔ u1_mclk`, `R14 (27R)` on `U1.2 (BCLK) ↔ u1_bclk`, `R15 (27R)` on `U1.3 (WCLK) ↔ u1_wclk`, `R16 (27R)` on `U1.4 (DIN/MFP1) ↔ u1_din`, `R17 (27R)` on `U1.5 (DOUT/MFP2) ↔ u1_dout`.
  5. Assign verified KiCad 9.0 footprints:
     - `J3..J5`: `Connector_Audio:Jack_3.5mm_CUI_SJ1-3523N_Horizontal`
     - `J6..J8`: `Connector_PinHeader_2.54mm:PinHeader_1x03_P2.54mm_Vertical`
     - `R1, R4, R5..R17`: `Resistor_SMD:R_0603_1608Metric`
     - `C1..C6, C9..C13, C23..C27`: `Capacitor_SMD:C_0603_1608Metric`
     - `FB1`: `Inductor_SMD:L_0603_1608Metric`
  6. Run self-verification via `D:\Kicad\bin\kicad-cli.exe sch erc --format json` and `D:\Kicad\bin\kicad-cli.exe sch export netlist --format kicadsexpr` on `sound_sensor/codec.kicad_sch`.
- [ ] **[P2: command-code | Level 1 free (or Level 2 if needed)]** Update `sound_sensor/mcu.kicad_sch`:
  1. `C17` (on `U2.22 VCAP1`): change `(property "Value" "22pf"` → `(property "Value" "4.7uF"`.
  2. `R2` (on `U2.44 BOOT0`): change `(property "Value" "R"` → `(property "Value" "10k"`.
  3. `R3` (on `U2.7 NRST`): change `(property "Value" "R"` → `(property "Value" "10k"`.

## Verification Checklist
- `D:\Kicad\bin\kicad-cli.exe sch erc --format json --output "$env:TEMP\erc_codec.json" "d:\Project_Kicad\sound_sensor\sound_sensor\codec.kicad_sch"`
- `D:\Kicad\bin\kicad-cli.exe sch export netlist --format kicadsexpr --output "$env:TEMP\net_codec.net" "d:\Project_Kicad\sound_sensor\sound_sensor\codec.kicad_sch"`
- `D:\Kicad\bin\kicad-cli.exe sch erc --format json --output "$env:TEMP\erc_mcu.json" "d:\Project_Kicad\sound_sensor\sound_sensor\mcu.kicad_sch"`
- `D:\Kicad\bin\kicad-cli.exe sch export netlist --format kicadsexpr --output "$env:TEMP\net_mcu.net" "d:\Project_Kicad\sound_sensor\sound_sensor\mcu.kicad_sch"`
- `D:\Kicad\bin\kicad-cli.exe sch erc --format json --output "$env:TEMP\erc_root.json" "d:\Project_Kicad\sound_sensor\sound_sensor\sound_sensor.kicad_sch"`
- `D:\Kicad\bin\kicad-cli.exe sch export netlist --format kicadsexpr --output "$env:TEMP\net_root.net" "d:\Project_Kicad\sound_sensor\sound_sensor\sound_sensor.kicad_sch"`
- Verify zero syntax errors, zero unintended shorts, zero duplicate references across all 3 sheets, and every required net/value matches the spec above.
