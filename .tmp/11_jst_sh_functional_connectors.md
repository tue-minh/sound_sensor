# Plan 11: Loại `J3`/`J4` khỏi PCB/BOM và thêm 4 cụm connector chức năng JST-SH 1.00mm (`J9`..`J12`)

## Objective
Giữ nguyên `J3` (`MCU_LEFT`) và `J4` (`MCU_RIGHT`) cùng toàn bộ dây/nhãn trên `sound_sensor/mcu.kicad_sch` nhưng đánh dấu loại khỏi PCB và BOM (`on_board no`, `in_bom no`, `dnp yes`), đồng thời thêm 4 cụm connector chức năng JST-SH bước chân `1.00mm` cắm ngang (`J9`..`J12`, `MP → GND`) trên trang `A4`.

## Verified Context
- Workspace: `c:\Users\nguye\OneDrive\Desktop\sound_sensor`
- KiCad CLI: `C:\Users\nguye\AppData\Local\Programs\KiCad\9.0\bin\kicad-cli.exe`
- KiCad Symbol Library: `C:\Users\nguye\AppData\Local\Programs\KiCad\9.0\share\kicad\symbols\Connector_Generic_MountingPin.kicad_sym`
- KiCad Footprint Library: `C:\Users\nguye\AppData\Local\Programs\KiCad\9.0\share\kicad\footprints\Connector_JST.pretty`
- Verified footprints & pads (1:1 với `Conn_01xNN_MountingPin`):
  - `Connector_JST:JST_SH_SM07B-SRSS-TB_1x07-1MP_P1.00mm_Horizontal` (pads `1..7, MP`)
  - `Connector_JST:JST_SH_SM05B-SRSS-TB_1x05-1MP_P1.00mm_Horizontal` (pads `1..5, MP`)
  - `Connector_JST:JST_SH_SM04B-SRSS-TB_1x04-1MP_P1.00mm_Horizontal` (pads `1..4, MP`)
- Lock files trong `sound_sensor/`: `0` (cần kiểm tra lại trước khi ghi).
- Target schematic: `sound_sensor/mcu.kicad_sch`:
  - Paper hiện tại: `A5` → nâng lên `A4` (`297 x 210 mm`).
  - Vùng symbol hiện tại: `X = 20.32..179.07`, `Y = 18.41..129.54`.
  - Hierarchy instance path: `/92a3d6fa-5518-4ec1-881a-e49db38cf71d/3d02391a-5394-4175-b0ee-8056b71e5712`.
  - Max `#PWR` trong `mcu.kicad_sch`: `#PWR093` (phải quét cả 4 sheet `.kicad_sch` để đảm bảo không trùng ref khi thêm `#PWR100+`).
- `J3` (`uuid "8fef2c61-1b28-491e-9f32-6c1e724effb4"`) và `J4` (`uuid "cb043b32-d478-4e22-8937-e2f31f5d3861"`): hiện có `(in_bom yes) (on_board yes) (dnp no)`.
- Loại nhãn mạng trong `mcu.kicad_sch`:
  - `3v3_sys`: `hierarchical_label "3v3_sys"`
  - `GND`: symbol `power:GND` (`#PWRxxx`)
  - GPIO (`PA3, PA4, PA5, PA7, PA8, PA9, PA10, PA15, PB0, PB8, PB9, PB10, PC13`): local `(label "<name>" ...)`
- Các `J*` hiện có trên toàn dự án: `J1` (root), `J2..J5` (mcu), `J6..J8` (codec) → `J9, J10, J11, J12` không trùng.

### Bảng chân chính xác (tất cả cắm ngang JST-SH 1.00mm, `MP` → `GND`)

| Ref | Value | Symbol | Footprint | Pinout |
| :--- | :--- | :--- | :--- | :--- |
| **`J9`** | `LCD_SPI` | `Connector_Generic_MountingPin:Conn_01x07_MountingPin` | `Connector_JST:JST_SH_SM07B-SRSS-TB_1x07-1MP_P1.00mm_Horizontal` | `1: 3v3_sys`, `2: GND`, `3: PA5`, `4: PA7`, `5: PA4`, `6: PA3`, `7: PB0`, `MP: GND` |
| **`J10`** | `COMM_UART` | `Connector_Generic_MountingPin:Conn_01x05_MountingPin` | `Connector_JST:JST_SH_SM05B-SRSS-TB_1x05-1MP_P1.00mm_Horizontal` | `1: 3v3_sys`, `2: GND`, `3: PA9`, `4: PA10`, `5: PA8`, `MP: GND` |
| **`J11`** | `I2C1_EXT` | `Connector_Generic_MountingPin:Conn_01x04_MountingPin` | `Connector_JST:JST_SH_SM04B-SRSS-TB_1x04-1MP_P1.00mm_Horizontal` | `1: GND`, `2: 3v3_sys`, `3: PB9`, `4: PB8`, `MP: GND` |
| **`J12`** | `GPIO_TIM` | `Connector_Generic_MountingPin:Conn_01x05_MountingPin` | `Connector_JST:JST_SH_SM05B-SRSS-TB_1x05-1MP_P1.00mm_Horizontal` | `1: 3v3_sys`, `2: GND`, `3: PA15`, `4: PB10`, `5: PC13`, `MP: GND` |

## Allowed Files (Scope Lock)
- **P1 (`claude-code`):**
  - `sound_sensor/mcu.kicad_sch` (file schematic DUY NHẤT được phép sửa)
  - `.tmp/p1/mcu_pre_11.kicad_sch` (backup)
  - `.tmp/p1/apply_11.py` (script patch in-place)
  - `.tmp/p1/check_plan/erc_11.json` và `.tmp/p1/check_plan/net_11.net` (output kiểm tra)
- **P2 (`command-code`):**
  - Read-only Git Pre-Flight (không sửa file nào)
  - `.tmp/11_edited_jst_sh_functional_connectors.md` (chỉ tạo sau khi Orchestrator pass 4 gate)

## Constraints
- **Zero Hallucination:** Chỉ dùng đúng symbol, footprint, pin number, tên net và tọa độ xác minh được từ file thật trên đĩa. Không tự bịa.
- **Lock Guard:** Nếu phát hiện bất kỳ file `~*.lck` nào trong `sound_sensor/` thì DỪNG và báo `BLOCKED: KiCad đang mở file`.
- **In-place & CRLF:** Backup trước khi sửa; patch in-place tối thiểu, giữ nguyên UUID/tọa độ/dây/nhãn cũ (đặc biệt giữ nguyên toàn bộ dây & nhãn trên `J3`, `J4`), giữ line endings `CRLF`.
- **S-expression KiCad 9:**
  - Symbol top-level trong `lib_symbols` phải có tiền tố thư viện (`"Connector_Generic_MountingPin:Conn_01xNN_MountingPin"`), sub-symbol con giữ nguyên không tiền tố (`"Conn_01xNN_MountingPin_1_1"`).
  - Mọi `uuid` là UUIDv4 mới duy nhất.
  - Mọi symbol đặt trên sheet phải có block `instances` khớp hierarchy path `/92a3d6fa-5518-4ec1-881a-e49db38cf71d/3d02391a-5394-4175-b0ee-8056b71e5712`.
  - Mọi symbol, dây và nhãn đặt trên lưới `1.27mm` (50 mil) để tránh `endpoint_off_grid`.
  - Không dùng `python -c "..."` trên PowerShell 5.1; viết script `.tmp/p1/apply_11.py`.
- **Git Protection:** KHÔNG chạy `git commit`, `git push`, `git reset`, `git clean`.
- **Anti-Slop:** Script phẳng, tối giản, dễ đọc.

## Atomic Tasks
- [ ] `[P2: command-code Level 1]` Git Pre-Flight (`git status --porcelain`, `git fetch`), báo nhánh, file dirty (`sound_sensor/sound_sensor.kicad_pcb`), trạng thái behind/ahead (không pull nếu dirty & behind).
- [ ] `[P1: claude-code Level 1]` Kiểm tra 0 lock file; backup `mcu.kicad_sch` sang `.tmp/p1/mcu_pre_11.kicad_sch`; viết và chạy `.tmp/p1/apply_11.py` để:
  1. Đổi `(paper "A5")` → `(paper "A4")` trong `sound_sensor/mcu.kicad_sch`.
  2. Đặt `(in_bom no)`, `(on_board no)`, `(dnp yes)` cho `J3` và `J4` (giữ nguyên toàn bộ dây/nhãn/footprint/UUID).
  3. Nhúng phẳng 3 symbol `Conn_01x04_MountingPin`, `Conn_01x05_MountingPin`, `Conn_01x07_MountingPin` từ `Connector_Generic_MountingPin.kicad_sym` vào `(lib_symbols ...)` của `mcu.kicad_sch`.
  4. Quét max `#PWR` toàn bộ 4 file `.kicad_sch` và cấp ref `#PWR` mới không trùng (vd. bắt đầu từ `max + 1`).
  5. Đặt `J9` (`LCD_SPI`), `J10` (`COMM_UART`), `J11` (`I2C1_EXT`), `J12` (`GPIO_TIM`) ở vùng phải trang `A4` (`X >= 215.9`, lưới `1.27mm`, bố trí gọn 2 cột hoặc dọc không chồng chéo), nối dây ngang `5.08mm` tới đúng từng đầu chân (`1..N`, `MP`) và đặt đúng `hierarchical_label "3v3_sys"`, `power:GND` (xoay đúng hướng vào đầu dây/pin), local `label` cho các chân GPIO.
  6. Chạy `kicad-cli sch erc` và `kicad-cli sch export netlist` trên root sheet `sound_sensor/sound_sensor.kicad_sch`, tự sửa nếu còn lỗi phát sinh.
- [ ] `[Orchestrator]` Final 4-Gate Verification (`git status --porcelain`, đọc kiểm tra `erc_11.json`, audit pin-by-pin `net_11.net`, kiểm tra cờ `J3/J4` trong `mcu.kicad_sch`).
- [ ] `[P2: command-code Level 1]` Viết changelog tiếng Việt `.tmp/11_edited_jst_sh_functional_connectors.md`.

## Verification Checklist
- `C:\Users\nguye\AppData\Local\Programs\KiCad\9.0\bin\kicad-cli.exe sch erc --severity-all --format json --output .tmp/p1/check_plan/erc_11.json sound_sensor/sound_sensor.kicad_sch`:
  - `0` errors trên cả 4 sheet (`/`, `/mcu/`, `/codec/`, `/power/`).
  - `0` `pin_not_connected`, `0` `wire_dangling`, `0` `label_dangling`, `0` `footprint_link_issues`, và `0` `endpoint_off_grid` mới do `J9..J12`.
- `C:\Users\nguye\AppData\Local\Programs\KiCad\9.0\bin\kicad-cli.exe sch export netlist --format kicadsexpr --output .tmp/p1/check_plan/net_11.net sound_sensor/sound_sensor.kicad_sch`:
  - `0` duplicate refs.
  - `J3` và `J4` KHÔNG xuất hiện trong `net_11.net` (xác nhận `on_board no`), nhưng VẪN còn nguyên trong `sound_sensor/mcu.kicad_sch` với `(in_bom no) (on_board no) (dnp yes)`.
  - Audit pin-by-pin đủ 100% chân (`1..N` và `MP`) của `J9, J10, J11, J12` khớp chính xác bảng trên.
- `git status --porcelain` chỉ có `sound_sensor/mcu.kicad_sch` mới bị sửa (cộng với `sound_sensor/sound_sensor.kicad_pcb` đã dirty từ trước và các file `.tmp/`).
