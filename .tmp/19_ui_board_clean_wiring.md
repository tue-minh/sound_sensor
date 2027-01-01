# Plan 19: Vẽ lại schematic `ui_board.kicad_sch` với đường dây nối thật (chung thanh `UI_3V3` / `UI_GND` + `junction`)

## 1. Objective
Refactor [ui_board.kicad_sch](file:///d:/Project_Kicad/sound_sensor/sound_sensor/ui_board.kicad_sch) (qua [.tmp/p1/_gen_ui_board.py](file:///d:/Project_Kicad/sound_sensor/.tmp/p1/_gen_ui_board.py)) từ kiểu tách rời từng tụ/trở bằng label ngắn sang **schematic nối dây thật sạch sẽ, dễ đọc**:
- Gom chung các chân **`UI_GND`** và **`UI_3V3`** vào thanh nguồn/mass chung kèm `(junction ...)` đúng chuẩn KiCad.
- Nối dây trực tiếp linh kiện-tới-linh kiện (`C40, C41` nối thẳng chân bơm `J20`; `R30, C44, C45` nối thẳng chân `J20` xuống thanh `UI_GND`; `C42, C43, C52` đứng song song giữa thanh `UI_3V3` và `UI_GND`; mạch lọc RC `R_PU + R_SER + C_FLT` của 2 encoder `SW20/SW21` nối liền mạch; `U20` nối thẳng `R43..R46`, `C53..C54`, `A0..A2`, `#FLG201/#FLG202`; `J21.4/MP` nối thẳng chung `UI_GND` với `TP20`).
- **Giữ nguyên 100% kết nối điện (tương đương tuyệt đối với Plan 18)**, `127` linh kiện dự án (`43` linh kiện thực + `2` `PWR_FLAG` trên `ui_board`), `100%` cách ly với Board 1, `0` lỗi & `0` cảnh báo ERC trên `/ui_board/`.
- **KHÔNG sửa** `sound_sensor.kicad_sch`, `mcu.kicad_sch`, `codec.kicad_sch`, `power.kicad_sch`, `sound_sensor.kicad_pcb`.

## 2. Verified Context
- **KiCad version:** `9.0.9`
- **Root sheet UUID:** `92a3d6fa-5518-4ec1-881a-e49db38cf71d`
- **`ui_board` sheet UUID:** `2bc19bf3-a6dd-49c6-adb8-369631e526e3` (page `"5"`)
- **Pre-extracted symbols (KHÔNG đọc raw `*.kicad_sym`!):** `d:\Project_Kicad\sound_sensor\.tmp\p1\ui_board_syms.txt` (8 symbols: `Conn_01x30`, `Conn_01x04_MountingPin`, `TestPoint`, `MCP23008-xSO`, `RotaryEncoder_Switch`, `R`, `C`, `power:PWR_FLAG`).
- **Rotation math trong KiCad `.kicad_sch` (Y hướng xuống):**
  - `rot = 0`: pin `(px, py)` ở `(sx + px, sy - py)`. Với `R`/`C`: `pin 1 = (sx, sy - 3.81)`, `pin 2 = (sx, sy + 3.81)`.
  - `rot = 90`: pin `(px, py)` ở `(sx - py, sy - px)`. Với `R` ngang `rot=90`: `pin 1 = (sx - 3.81, sy)`, `pin 2 = (sx + 3.81, sy)` (lưu ý `pin 1` bên trái, `pin 2` bên phải — rất tiện cho `R_SER`!).
- **Junction S-expression:**
  ```lisp
  	(junction
  		(at <x> <y>)
  		(diameter 0)
  		(color 0 0 0 0)
  		(uuid "<uuid4>")
  	)
  ```
- **Allowed Files:**
  - MODIFY: `d:\Project_Kicad\sound_sensor\.tmp\p1\_gen_ui_board.py`
  - MODIFY: `d:\Project_Kicad\sound_sensor\sound_sensor\ui_board.kicad_sch`

## 3. Clean Wired Topology (4 khối thoáng trên khổ `A3`, mọi tọa độ bội số `1.27 mm`)

### 3.1. Block 1 — OLED `J20` (`Display:OLED-128O064D`) + Tụ/Trở nối thẳng
- **Shared vertical `UI_GND` bus** gom trực tiếp tất cả **15 chân GND của `J20`** (`1, 8, 10, 12, 13, 15, 16, 17, 21..25, 29, 30`) xuống **shared bottom `UI_GND` rail** của khối OLED (1 label `UI_GND`).
- **Bơm điện tích nối thẳng:**
  - `C40 (1uF/16V)`: nối trực tiếp giữa `J20.3 (C2P)` và `J20.2 (C2N)` (dây ngang ra trái + `C40` đứng — **KHÔNG dùng label `OLED_C2P/C2N`!**).
  - `C41 (1uF/16V)`: nối trực tiếp giữa `J20.4 (C1P)` và `J20.5 (C1N)` (dây ngang ra trái + `C41` đứng — **KHÔNG dùng label `OLED_C1P/C1N`!**).
- **Lọc `IREF / VCOMH / VCC` nối thẳng:**
  - `J20.26 (IREF)` → dây thẳng → `R30.1 (390k)`, `R30.2` → **shared bottom `UI_GND` rail** (**KHÔNG cần label `OLED_IREF`!**).
  - `J20.27 (VCOMH)` → dây thẳng → `C44.1 (4.7uF/16V)`, `C44.2` → **shared bottom `UI_GND` rail** (**KHÔNG cần label `OLED_VCOMH`!**).
  - `J20.28 (VCC)` → dây thẳng → `C45.1 (4.7uF/16V)`, `C45.2` → **shared bottom `UI_GND` rail** + gắn `1` label `OLED_VCC` (và gắn thẳng `TP24 TP_OLED_VCC` lên node này càng gọn!).
- **Tín hiệu I2C & Reset:**
  - Cầu nối thẳng `J20.19 (D1)` ↔ `J20.20 (D2)` + `1` label `UI_SDA`.
  - `J20.18 (D0)` → `1` label `UI_SCL`.
  - `J20.14 (RES#)` → `1` label `OLED_RST` (gắn `TP25 TP_OLED_RST` ngay trên đường này hoặc bên Block 4).
  - `J20.7 (NC)` → `no_connect`.
- **Shared `UI_3V3` rail của khối OLED:**
  - Nối chung trực tiếp `J20.6 (VBAT)`, `J20.9 (VDD)`, `J20.11 (BS1)` tới **3 tụ đứng song song** `C42 (1uF/16V)`, `C43 (1uF/16V)`, `C52 (10uF/16V)` — đầu trên chung thanh **`UI_3V3`**, đầu dưới chung thanh **`UI_GND`**!
- Lưu ý: nếu dây ngang tín hiệu đi cắt qua thanh dọc `UI_GND` (giao nhau vuông góc KHÔNG có `(junction ...)`), KiCad hiểu đúng là không nối — **nhưng** kiểm tra validator tuyệt đối không để đầu dây/chân/junction nào nằm nhầm trên dây khác net!

### 3.2. Block 2 — `U20` (`MCP23008-xSO`) + Pull-Up + Reset RC + Decoupling + `PWR_FLAG`s
- **Shared top `UI_3V3` rail:** nối thẳng `U20.18 (VDD)`, `C53.1 (100nF)`, `R43.1 (4.7k)`, `R44.1 (4.7k)`, `R46.1 (10k)`, `R45.1 (10k)`, `#FLG201 (PWR_FLAG)` — chỉ `1` label `UI_3V3`.
- **Shared bottom `UI_GND` rail:** nối thẳng `U20.9 (VSS)`, `U20.3 (A2)`, `U20.4 (A1)`, `U20.5 (A0)`, `C53.2`, `C54.2`, `#FLG202 (PWR_FLAG)` — chỉ `1` label `UI_GND`.
- **Nối thẳng tín hiệu:**
  - `R43.2` → `U20.1 (SCL)` + `1` label `UI_SCL`.
  - `R44.2` → `U20.2 (SDA)` + `1` label `UI_SDA`.
  - `R46.2` → `U20.6 (~RESET)` (**nối dây thẳng, KHÔNG cần label `MCP_RST`!**).
  - `U20.16 (GP6)` → `junction(R45.2, C54.1)` + `1` label `OLED_RST`.
  - `U20.8 (INT)`, `U20.17 (GP7)` → `no_connect`; `U20.7 (NC)` → hidden `no_connect`.
  - `U20.10..15 (GP0..GP5)` → dây ngắn + `ENC1_A, ENC1_B, ENC1_SW, ENC2_A, ENC2_B, ENC2_SW`.

### 3.3. Block 3 — `SW20` (`EC11_FREQ`) & `SW21` (`EC11_AMP`) mạch lọc RC liền mạch
- Mỗi encoder có **1 thanh trên `UI_3V3` chung** và **1 thanh dưới `UI_GND` chung**.
- `SW.C` và `SW.S2` nối dây thẳng xuống thanh `UI_GND` chung.
- Mỗi kênh (`A`, `B`, `S1`):
  - `SW.pin` nối dây thẳng tới `junction(R_PU.2, R_SER.1)` (`R_PU` đứng `10k` treo lên thanh `UI_3V3`, `R_SER` nằm ngang `rot=90` `10k`).
  - `R_SER.2` nối dây thẳng tới `C_FLT.1` (`100nF` đứng xuống thanh `UI_GND` chung) + `1` label đầu ra (`ENC1_A/B/SW` hoặc `ENC2_A/B/SW`).
  - **Loại bỏ hoàn toàn 6 cặp label rời `SW20_A/B/SW`, `SW21_A/B/SW`!**

### 3.4. Block 4 — `J21` (`B1_I2C2_EXT`) + 6 Test Point (`TP20..TP25`)
- Nối thẳng **`J21.4` và `J21.MP` chung 1 đường `UI_GND`** cùng `TP20 (TP_GND)` (chỉ `1` label `UI_GND`).
- Nối thẳng **`TP21 (TP_3V3)`** vào đường `J21.3` (`1` label `UI_3V3`).
- Nối thẳng **`TP22 (TP_SDA)`** vào đường `J21.1` (`1` label `UI_SDA`).
- Nối thẳng **`TP23 (TP_SCL)`** vào đường `J21.2` (`1` label `UI_SCL`).
- `TP24 (TP_OLED_VCC)` nối thẳng vào node `OLED_VCC` của `J20.28 / C45.1` (hoặc đứng ngay dưới `J21` với label `OLED_VCC`), `TP25 (TP_OLED_RST)` nối thẳng vào node `OLED_RST` của `J20.14` (hoặc `U20.16 / R45.2 / C54.1`) — ưu tiên nối thẳng vào node để càng ít label rời càng đẹp!

**Mục tiêu label:** Giảm mạnh từ **`122` label rời** (Plan 18) xuống còn **`~20–30` label bus** duy nhất!

## 4. Atomic Task
- **T1 `[cmdc Level 1: deepseek]`:**
  1. Refactor `.tmp/p1/_gen_ui_board.py` hỗ trợ `rot=90`, `(junction ...)`, rail nhiều đoạn, và validator chống chập dây/pin nhầm net (lưu ý: giao cắt vuông góc giữa 2 đoạn dây khác net KHÔNG có junction thì hợp lệ; điểm đầu mút dây/pin/label/junction chạm vào dây khác net thì lỗi!).
  2. Chạy `_gen_ui_board.py` sinh lại duy nhất `sound_sensor/ui_board.kicad_sch` (giữ nguyên toàn bộ `Reference`, `Value`, `Footprint`, `in_bom`, `on_board`, `dnp`, `0` named global `power:*` symbol, CRLF, paren cân bằng, UUIDv4 duy nhất, lưới `1.27 mm`).
  3. Chạy kiểm tra nội bộ `kicad-cli` (trên file scratchpad của `cmdc`) xác nhận `/ui_board/` `0` lỗi / `0` cảnh báo và `100%` tương đương netlist với Plan 18, rồi gửi `DONE` kèm thống kê trước/sau (số label, số junction, số wire).

## 5. Verification Checklist (Antigravity)
1. `git diff --stat -- sound_sensor/sound_sensor.kicad_sch sound_sensor/mcu.kicad_sch sound_sensor/codec.kicad_sch sound_sensor/power.kicad_sch` — không thay đổi thêm.
2. `kicad-cli sch erc` → `.tmp/p1/check_plan/erc_19_verify.json`: `/ui_board/` **`0` lỗi, `0` cảnh báo, `0` `endpoint_off_grid`, `0` `wire_dangling`, `0` `label_dangling`**.
3. `kicad-cli sch export netlist` → `.tmp/p1/check_plan/net_19_verify.net` + `_audit_19.py` so sánh **chính xác tập chân (pin-set equivalence)** giữa `net_18_verify.net` và `net_19_verify.net` (`127` comps, `0` dup refs, `0` missing fp, `0` mixed Board1+Board2 nets, `0` sai khác kết nối điện).
4. Kiểm tra CRLF (`LF_ONLY=0`), `0` named `power:*` symbols, và báo cáo mức giảm số label/tăng số junction.
