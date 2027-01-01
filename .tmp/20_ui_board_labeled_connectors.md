# Plan 20: Giữ nguyên nhãn tín hiệu trên connector `J20` / `J21`, gom thanh nguồn/GND cho cụm tụ-trở & giữ gọn `U20` / `SW20–SW21`

## 1. Objective
Chỉnh lại bố cục [ui_board.kicad_sch](file:///d:/Project_Kicad/sound_sensor/sound_sensor/ui_board.kicad_sch) (qua [.tmp/p1/_gen_ui_board.py](file:///d:/Project_Kicad/sound_sensor/.tmp/p1/_gen_ui_board.py)) đúng theo ý người dùng:
- **KHÔNG nối thẳng tụ/trở vào chân connector OLED `J20` hay kéo Test Point vào `J21`.** Giữ nguyên các nhãn tín hiệu rõ ràng trên `J20` và `J21` để dễ tra chân.
- **Đặt cụm tụ/trở OLED (`C40–C45, R30, C52`) thành 1 khối riêng bên cạnh `J20`**, nối theo đúng nhãn đó, **gom chung thanh `UI_3V3` trên và thanh `UI_GND` dưới** cho các tụ lọc/bơm.
- **Giữ nguyên phần nối dây gọn của Plan 19** cho `U20` (`MCP23008-xSO` + `R43..R46`, `C53..C54`, `#FLG201/#FLG202`) và 2 encoder `SW20/SW21` (mạch lọc RC liền mạch trên thanh `UI_3V3`/`UI_GND` chung).
- **Giữ nguyên 100% kết nối điện** (tương đương `net_18_verify.net` / `net_19_verify.net`), `127` linh kiện dự án, `100%` cách ly Board 1, `/ui_board/` `0` lỗi & `0` cảnh báo ERC, CRLF (`LF_ONLY=0`), lưới `1.27 mm`.
- **KHÔNG sửa** `sound_sensor.kicad_sch`, `mcu.kicad_sch`, `codec.kicad_sch`, `power.kicad_sch`, `sound_sensor.kicad_pcb`.

## 2. Layout Specification (`sound_sensor/ui_board.kicad_sch`, A3)

### 2.1. Connector `J20` (`OLED_0.96_SSD1306_30P`) — sạch, giữ nhãn gốc, không kéo tụ/trở vào
- Toàn bộ 15 chân `UI_GND` của `J20` (`1, 8, 10, 12, 13, 15, 16, 17, 21..25, 29, 30`): gom chung 1 thanh dọc `UI_GND` ở ngay sát trái `J20` (chỉ `1` label `UI_GND`, có `junction` đúng chuẩn).
- Các chân không phải GND đi dây ngang ngắn (không nối thẳng vào linh kiện nào) và **giữ nguyên đúng nhãn tín hiệu gốc**:
  - `2`: `OLED_C2N`
  - `3`: `OLED_C2P`
  - `4`: `OLED_C1P`
  - `5`: `OLED_C1N`
  - `6`: `UI_3V3`
  - `7`: `no_connect`
  - `9`: `UI_3V3`
  - `11`: `UI_3V3`
  - `14`: `OLED_RST`
  - `18`: `UI_SCL`
  - `19 & 20`: cầu nối chung + `1` label `UI_SDA`
  - `26`: `OLED_IREF`
  - `27`: `OLED_VCOMH`
  - `28`: `OLED_VCC`
- Lưu ý: nếu dây ngang của các nhãn đi qua thanh dọc `UI_GND` thì KHÔNG có `(junction ...)` tại điểm giao cắt (hoặc rút thanh `UI_GND` thành 2–3 đoạn không cắt ngang, mỗi đoạn 1 label `UI_GND` càng sạch mắt — ưu tiên cách ít cắt dây nhất!).

### 2.2. Khối riêng: Cụm tụ/trở OLED (`C40..C45, R30, C52`)
Đặt thành 1 khối thoáng ngay cạnh phải `J20` (ví dụ `x ≈ 127..185`):
- `C40 (1uF/16V)`: `pin 1` nhãn `OLED_C2P`, `pin 2` nhãn `OLED_C2N`.
- `C41 (1uF/16V)`: `pin 1` nhãn `OLED_C1P`, `pin 2` nhãn `OLED_C1N`.
- **6 linh kiện nối chung đáy `UI_GND` đứng thành 1 hàng (hoặc 2 hàng gọn):**
  - `C42 (1uF/16V)`, `C43 (1uF/16V)`, `C52 (10uF/16V)`: đầu trên nối chung **1 thanh `UI_3V3`** (`1` label `UI_3V3`), đầu dưới nối chung **1 thanh `UI_GND`** (`1` label `UI_GND`).
  - `R30 (390k)`, `C44 (4.7uF/16V)`, `C45 (4.7uF/16V)`: đầu dưới (`pin 2`) nối chung **cùng thanh `UI_GND` đó**, đầu trên (`pin 1`) gắn đúng nhãn `OLED_IREF`, `OLED_VCOMH`, `OLED_VCC`.

### 2.3. Connector `J21` (`B1_I2C2_EXT`) — sạch, giữ nhãn gốc
- `1`: `UI_SDA`
- `2`: `UI_SCL`
- `3`: `UI_3V3`
- `4 & MP`: nối chung + `1` label `UI_GND`
- **Không kéo Test Point nối thẳng vào chân `J21`.**

### 2.4. Khối riêng: 6 Test Point (`TP20..TP25`, `TestPoint:TestPoint_Pad_D1.5mm`)
- Đặt gọn thành 1 hàng/cụm riêng dưới `J21` (ví dụ `x ≈ 325..385, y ≈ 104..135`), mỗi pad có dây ngắn + nhãn đúng tên net:
  - `TP20 (TP_GND)` → `UI_GND`
  - `TP21 (TP_3V3)` → `UI_3V3`
  - `TP22 (TP_SDA)` → `UI_SDA`
  - `TP23 (TP_SCL)` → `UI_SCL`
  - `TP24 (TP_OLED_VCC)` → `OLED_VCC`
  - `TP25 (TP_OLED_RST)` → `OLED_RST`

### 2.5. Giữ nguyên từ Plan 19
- **Block 2 (`U20` `MCP23008-xSO`):** thanh `UI_3V3` trên chung (`VDD, C53.1, R43..R46.1, #FLG201`), thanh `UI_GND` dưới chung (`VSS, A0..A2, C53.2, C54.2, #FLG202`), nối thẳng `R46 → ~RESET`, `R43 → SCL`, `R44 → SDA`, `GP6 → R45/C54`.
- **Block 3 (`SW20` & `SW21`):** giữ nguyên mạch lọc RC liền mạch trên thanh `UI_3V3` trên và `UI_GND` dưới chung (không cần thêm lại nhãn `SW20_*/SW21_*`).

## 3. Atomic Task
- **T1 `[claude]`:**
  1. Cập nhật `.tmp/p1/_gen_ui_board.py` theo Mục 2 và sinh lại duy nhất `sound_sensor/ui_board.kicad_sch` (giữ nguyên toàn bộ `Reference`, `Value`, `Footprint`, UUID của symbol cũ nếu có, `CRLF`, paren cân bằng, lưới `1.27 mm`, chỉ `power:PWR_FLAG`).
  2. Tự kiểm tra bằng `kicad-cli` trên bản scratchpad xác nhận `/ui_board/` `0` lỗi / `0` cảnh báo, `100%` tương đương pin-set với `net_18_verify.net`, và các nhãn `OLED_C1P/C1N/C2P/C2N/IREF/VCOMH/VCC/RST` xuất hiện đúng trên netlist. Reply `DONE` kèm thống kê số label / wire / junction.

## 4. Verification Checklist (Antigravity)
1. `kicad-cli sch erc` → `.tmp/p1/check_plan/erc_20_verify.json`: `/ui_board/` **`0` lỗi, `0` cảnh báo, `0` `endpoint_off_grid`, `0` `wire_dangling`, `0` `label_dangling`**.
2. `kicad-cli sch export netlist` → `.tmp/p1/check_plan/net_20_verify.net` + `_audit_20.py`: **`PIN_SET_EQUIVALENT = True`** vs `net_18_verify.net`, `127` comps, `0` dup refs, `0` missing fp, `0` mixed Board1+Board2 nets, **khôi phục đúng tên net `/ui_board/OLED_C1P`, `OLED_C1N`, `OLED_C2P`, `OLED_C2N`, `OLED_IREF`, `OLED_VCOMH`, `OLED_VCC`, `OLED_RST`**.
3. `CRLF` (`LF_ONLY=0`), chỉ dùng `power:PWR_FLAG`, không đụng Board 1 hay `sound_sensor.kicad_sch`.
