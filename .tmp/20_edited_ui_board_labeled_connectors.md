# Nhật ký chỉnh sửa 20: Giữ nguyên nhãn tín hiệu trên `J20` / `J21`, gom thanh nguồn/GND cho cụm tụ-trở

- **Kế hoạch gốc:** [.tmp/20_ui_board_labeled_connectors.md](file:///d:/Project_Kicad/sound_sensor/.tmp/20_ui_board_labeled_connectors.md)
- **Báo cáo thay đổi:** [.tmp/20_edited_ui_board_labeled_connectors.md](file:///d:/Project_Kicad/sound_sensor/.tmp/20_edited_ui_board_labeled_connectors.md)
- **Ngày thực hiện:** `2027-01-01`
- **Luồng thực thi:** `/claude-orchestrator` (`claude` đang lắng nghe trực tiếp trên `agent-bus`, hoàn thành trong 53 giây; kiểm tra 4 cổng bởi Antigravity; giữ `claude` ở chế độ chờ)

## 1. Tóm tắt thay đổi
Chỉ chỉnh sửa [ui_board.kicad_sch](file:///d:/Project_Kicad/sound_sensor/sound_sensor/ui_board.kicad_sch) và [.tmp/p1/_gen_ui_board.py](file:///d:/Project_Kicad/sound_sensor/.tmp/p1/_gen_ui_board.py) — không đụng Board 1 hay `sound_sensor.kicad_sch`.

- **`J20` (`OLED_0.96_SSD1306_30P`):** sạch sẽ, không nối thẳng tụ/trở vào chân. Giữ nguyên nhãn gốc (`OLED_C2N/C2P`, `OLED_C1P/C1N`, `UI_3V3` trên `6/9/11`, `OLED_RST` trên `14`, `UI_SCL` trên `18`, cầu nối `19/20` `UI_SDA`, `OLED_IREF` trên `26`, `OLED_VCOMH` trên `27`, `OLED_VCC` trên `28`, `no_connect` trên `7`). Các chân `UI_GND` gom thành 7 cụm liền kề (`1`, `8`, `10`, `12-13`, `15-17`, `21-25`, `29-30`) — **0 dây cắt nhau**.
- **Cụm tụ/trở OLED riêng (`C40..C45, R30, C52`):** đặt ngay cạnh phải `J20`, nối theo nhãn; `C42, C43, C52` chung thanh `UI_3V3` trên; **`C42, C43, C52, R30, C44, C45` đều chung 1 thanh `UI_GND` dưới**.
- **`J21` (`B1_I2C2_EXT`):** sạch sẽ, giữ nguyên nhãn (`1=UI_SDA`, `2=UI_SCL`, `3=UI_3V3`, `4+MP=UI_GND`).
- **6 Test Point (`TP20..TP25`):** gom thành cụm 2×3 riêng gọn ngay dưới `J21`, nối theo nhãn.
- **Giữ nguyên Plan 19:** `U20` (`MCP23008-xSO` + thanh `UI_3V3`/`UI_GND` + `R43..R46`, `C53..C54`, `#FLG201/#FLG202`) và `SW20/SW21` (mạch lọc RC liền mạch trên thanh nguồn/đất chung).

| Chỉ số | Plan 19 | Plan 20 |
|---|---:|---:|
| **Local labels** | `31` | **`60`** (giảm một nửa so với `120` ban đầu, vẫn giữ rõ tên trên `J20/J21`) |
| **Junctions** | `57` | **`46`** |
| **Wire segments** | `196` | **`193`** |

## 2. Kết quả kiểm tra 4 cổng (Antigravity)
- **ERC** ([erc_20_verify.json](file:///d:/Project_Kicad/sound_sensor/.tmp/p1/check_plan/erc_20_verify.json), exit `0`): `/ui_board/` **`0` lỗi, `0` cảnh báo, `0` `endpoint_off_grid`, `0` `wire_dangling`, `0` `label_dangling`**.
- **Netlist** ([net_20_verify.net](file:///d:/Project_Kicad/sound_sensor/.tmp/p1/check_plan/net_20_verify.net), [_audit_20.py](file:///d:/Project_Kicad/sound_sensor/.tmp/p1/check_plan/_audit_20.py)):
  - `127` linh kiện (`COMP_VAL_FP_DIFFS = 0`), `120` nets, **`0` trùng ref**, **`0` thiếu footprint**, **`MIXED_BOARD1_BOARD2_NETS = 0`**.
  - **`PIN_SET_EQUIVALENT = True`** so với `net_18_verify.net`.
  - **`RESTORED_NAMES_OK = True`** (`/ui_board/OLED_C1P, C1N, C2P, C2N, IREF, VCOMH, VCC, RST, UI_SDA, UI_SCL, UI_3V3, UI_GND` đều đầy đủ).
- **Định dạng file:** `ui_board.kicad_sch` (`CRLF=8559, LF_ONLY=0`, chỉ có `power:PWR_FLAG`).
