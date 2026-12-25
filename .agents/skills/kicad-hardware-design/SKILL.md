---
name: kicad-hardware-design
description: Guides an agent through editing and verifying KiCad schematics and PCBs safely. Covers kicad-cli ERC and netlist verification, S-expression rules, DNP handling, mixed-signal power and decoupling, analog front-ends, multi-pole connectors, clocking, and pre-BOM and pre-PCB reviews. Use when modifying .kicad_sch or .kicad_pcb files, auditing a design, or preparing a schematic for BOM or layout.
---

# KiCad Hardware Design

Chip-agnostic and project-agnostic rules. Always confirm part-specific values (capacitance, ESR, pinout, footprint) against the vendor datasheet before applying them.

## 1. KiCad Schematic Editing & Verification Workflow

### 1.1 Discover `kicad-cli` and official libraries (PowerShell)

```powershell
$kc = (Get-Command kicad-cli -ErrorAction SilentlyContinue).Source
if (-not $kc) {
  $kc = Get-ChildItem "C:\Program Files\KiCad" -Recurse -Filter kicad-cli.exe -ErrorAction SilentlyContinue |
        Select-Object -First 1 -ExpandProperty FullName
}
$kcRoot  = Split-Path (Split-Path $kc)                      # ...\KiCad\<ver>
$symDir  = Join-Path $kcRoot "share\kicad\symbols"          # *.kicad_sym
$fpDir   = Join-Path $kcRoot "share\kicad\footprints"       # *.pretty\*.kicad_mod
& $kc --version; Test-Path $symDir, $fpDir
```

If the paths differ, search for `*.kicad_sym` / `*.pretty` instead of guessing.

### 1.2 Lock-file guard

KiCad writes `~<name>.kicad_sch.lck` (and `~<name>.kicad_pcb.lck`) while a file is open. Check before any write:

```powershell
Get-ChildItem <sch_dir> -Filter "~*.lck" -Force
```

If a lock exists, stop and ask the user to close the editor (or confirm the lock is stale). Never edit a file KiCad has open: its in-memory copy overwrites your change on save.

### 1.3 In-place incremental edit rule

- Patch the existing file in place with the smallest possible change. Do not regenerate or reformat a whole sheet.
- Preserve existing coordinates, UUIDs, values, reference designators, and line endings (CRLF stays CRLF).
- Touch only the symbols, wires, and labels the task requires. Re-read the diff afterwards.

### 1.4 KiCad S-expression rules

- `lib_symbols`: each top-level symbol is **library-prefixed** (`"Lib:Name"`). Its inner sub-symbols (unit/body-style) are **unprefixed** (`"Name_1_1"`).
- Every `uuid` is a unique UUIDv4. Never reuse or hand-type a UUID; generate with `[guid]::NewGuid()`.
- Each placed symbol needs a valid `instances` block whose `path` matches the real hierarchy: `/<root-sheet-uuid>/<sheet-symbol-uuid>`.
- Parentheses must balance. Reload in KiCad or run ERC after every edit.
- Footprint check: each symbol pin **number** must match a pad **name** in the assigned `.kicad_mod` 1:1 (no missing, extra, or renamed pads).

### 1.5 DNP vs Exclude-from-PCB

| Intent | Flags | Behaviour |
|---|---|---|
| Do Not Populate (footprint stays on the board, not fitted) | `(dnp yes) (on_board yes) (in_bom no)` | Appears in the netlist and on the PCB; omitted from the BOM |
| Exclude from PCB (schematic-only, no footprint on the board) | `(dnp yes) (on_board no) (in_bom no)` | Not placed on the PCB. The default `sch export netlist` omits `on_board no` parts, so they will not show in that netlist |

Pick deliberately. A part marked `on_board no` is invisible in the default netlist, so verify it separately.

### 1.6 Mandatory root-sheet ERC + netlist verification

Always run on the **root sheet**, not a sub-sheet, so hierarchical connections are checked.

```powershell
$root = "<sch_dir>\<root>.kicad_sch"
$out  = "<sch_dir>\.verify"; New-Item -ItemType Directory -Force $out | Out-Null

& $kc sch erc --severity-all --format json --exit-code-violations --output "$out\erc.json" $root
"ERC exit code: $LASTEXITCODE"

$v = (Get-Content "$out\erc.json" -Raw | ConvertFrom-Json).sheets.violations
$v | Group-Object type | Sort-Object Count -Descending | Format-Table Count, Name

& $kc sch export netlist --format kicadsexpr --output "$out\net.net" $root
$refs = Select-String -Path "$out\net.net" -Pattern '\(comp \(ref "([^"]+)"\)' |
        ForEach-Object { $_.Matches[0].Groups[1].Value }
"Duplicate refs: " + (($refs | Group-Object | Where-Object Count -gt 1 | Measure-Object).Count)
```

**Pass criteria** (all required):

- ERC exit code `0`
- 0 duplicate reference designators
- 0 `pin_not_connected`
- 0 `wire_dangling`
- 0 `label_dangling`
- 0 `multiple_net_names`
- Manual pin-by-pin netlist audit: for every IC and connector, read each pin's net in `net.net` and confirm it against the datasheet. A clean ERC does not prove the wiring is correct.

Any remaining warning must be explained and accepted by the user; never silence it with a blanket exclusion.

## 2. Power, Decoupling & Mixed-Signal Integrity

- **Internal regulator/LDO outputs:** never drive them from an external source or tie them to another rail. Decouple with a bulk capacitor in parallel with an HF ceramic, placed close to the pin.
- **Core regulator and reference pins** (`VCAP`, `VREF`, `REF`, and similar): follow the datasheet capacitance and ESR range exactly. A different value or a high-ESR part can cause instability or noise.
- **Analog vs digital rails:**
  - Separate the analog supply from the digital supply with a ferrite bead, and add local decoupling on each side.
  - Add `PWR_FLAG` where a rail is fed through a connector, bead, or other passive so ERC sees a power source.
  - Keep digital return current out of the analog ground region; join grounds at one deliberate point.
- **Strapping, mode-select, boot, and reset pins:** never leave them floating. Use a pull-up or pull-down per the datasheet default state.
- **Unused pins:** mark intentional unused pins with a `no_connect` flag. Do not leave them ambiguous.
- **Fast digital clocks and buses:** place a 22-33 ohm series damping resistor near the driver to limit ringing and EMI.

## 3. Analog Front-End, Connectors & Clocking Principles

### 3.1 AC coupling and impedance matching

- High-pass corner: `f_c = 1 / (2 * pi * R * C)`. Choose `f_c << f_min` of the signal band (at least a decade below). Use the real load `R` the cap sees (input impedance, bias network).
- Match drive to load: a high-Z line input tolerates a series R; a low-Z transducer or speaker driver does not. Avoid a large series R into a low-Z load, since it divides the signal and wastes power.

### 3.2 Single-supply AC outputs

- Output sits on a DC bias, so add a DC-blocking cap in series.
- If the cap is polarized, orient it with `+` facing the higher DC side.
- Add a high-value bleed resistor from the output (load side) to GND to discharge the cap and prevent pop on connect and power-up.

### 3.3 Biased sensor / active-transducer inputs

Filter the bias source once, then split it per channel. Never tie the AC signal directly to the bulk filter cap, and keep a separate `R_bias` for each channel:

```
BIAS --[ R_filt ]--+-- (node F) -------------+----------------+
                   |                         |                |
                 C_filt                   R_bias_1         R_bias_2
                   |                         |                |
                  GND                        +--> signal_1    +--> signal_2
                                             |                |
                                           C_ac_1           C_ac_2
                                             |                |
                                          ADC/AFE in 1     ADC/AFE in 2
```

- `R_filt` + `C_filt` form the bias low-pass filter (to GND).
- Each channel gets its own `R_bias` from node F to its signal line, which carries the DC bias.
- `C_ac` blocks DC into the ADC/AFE input. Do not connect the signal line to `C_filt` or node F directly, or the channels couple through the shared filter.

### 3.4 Multi-pole connector compatibility

- Never hard-short signal poles together.
- On a 4-pole jack that must accept 2- or 3-pole plugs, tie **all** sleeve-zone contacts to GND, so a shorter plug never leaves a contact floating or shorted to a signal.
- Verify pad geometry and pin mapping against the vendor datasheet drawing before layout.

### 3.5 Clocking and synchronous measurement

- Pick an oscillator frequency that divides cleanly into both the communication baud/bit rates and the sampling rates. Check the integer or fractional divider error against the allowed tolerance.
- When a stimulus (DAC/driver) and a capture (ADC) must compare phase or amplitude, run both from the same clock domain. Independent clocks add drift and break the measurement.

## 4. Pre-BOM, Pre-PCB & Reuse Checklist

- [ ] **Placeholder / range values:** no unresolved values such as `R`, `C`, `?`, or ranges like `100-220`.

  ```powershell
  Select-String -Path "<sch_dir>\*.kicad_sch" `
    -Pattern '\(property "Value" "(R|C|L|\?|~|[^"]*\d+\s*-\s*\d+[^"]*)"' |
    Select-Object Filename, LineNumber, Line
  ```

- [ ] **Voltage derating:** capacitor rated voltage >= 2x the working voltage (more for DC-bias-sensitive ceramics). Re-check the effective capacitance at bias.
- [ ] **Power dissipation:** resistor `P = I^2 * R` (or `V^2 / R`) and regulator `P = (Vin - Vout) * I` are within the rating with margin, and the package suits the heat.
- [ ] **Grid:** place symbols and wires on the 50 mil / 1.27 mm grid to avoid `endpoint_off_grid`.
- [ ] **References:** 0 duplicate reference designators after annotation.
- [ ] **Footprints:** each footprint matches the vendor datasheet land pattern and the pad names match symbol pins 1:1 (section 1.4).
- [ ] **Final gate:** re-run the section 1.6 ERC + netlist verification on the root sheet.

### Reuse (3 steps)

1. Copy `.agents/skills/kicad-hardware-design/` into the target project's `.agents/skills/` folder (workspace scope).
2. Or copy it to `~/.gemini/config/skills/kicad-hardware-design/` for global use across all projects.
3. Replace `<sch_dir>` and `<root>` in the snippets with the project's schematic folder and root-sheet name. Nothing else needs editing.
