# Nhật ký chỉnh sửa 19: Vẽ lại `ui_board.kicad_sch` với dây nối thật (thanh `UI_3V3` / `UI_GND` chung + `junction`)

- **Kế hoạch gốc:** [.tmp/19_ui_board_clean_wiring.md](file:///d:/Project_Kicad/sound_sensor/.tmp/19_ui_board_clean_wiring.md)
- **Báo cáo thay đổi:** [.tmp/19_edited_ui_board_clean_wiring.md](file:///d:/Project_Kicad/sound_sensor/.tmp/19_edited_ui_board_clean_wiring.md)
- **Ngày thực hiện:** `2027-01-01`
- **Luồng thực thi:** `/claude-orchestrator` (`claude` phiên mới tự động 100% qua bản vá plugin mới nhất, kiểm tra 4 cổng bởi Antigravity; giữ `claude` ở chế độ chờ `wait_for_message`)

## 1. Tóm tắt thay đổi
Chỉ chỉnh sửa [ui_board.kicad_sch](file:///d:/Project_Kicad/sound_sensor/sound_sensor/ui_board.kicad_sch) và [.tmp/p1/_gen_ui_board.py](file:///d:/Project_Kicad/sound_sensor/.tmp/p1/_gen_ui_board.py) — không đụng `sound_sensor.kicad_sch`, `mcu.kicad_sch`, `codec.kicad_sch`, `power.kicad_sch`, `sound_sensor.kicad_pcb`.

| Chỉ số | Trước (trên đĩa lúc `15:29`) | Sau (Plan 19) |
|---|---:|---:|
| **Local labels** | `120` | **`31`** (-89 nhãn rời) |
| **Junctions** | `9` | **`57`** |
| **Wire segments** | `143` | **`196`** |
| **Symbols** | `43` (thiếu `#FLG201/#FLG202`) | **`45`** (`43` linh kiện + `2` `PWR_FLAG`) |

### Topology mới gọn & đúng chuẩn schematic
- **OLED `J20` + Passives:** gom toàn bộ 15 chân `UI_GND` của `J20` vào thanh dọc chung xuống thanh `UI_GND` đáy; nối thẳng `C40` (`C2P–C2N`), `C41` (`C1P–C1N`), `R30`, `C44`, `C45` xuống `UI_GND`; nối chung `J20.6/9/11` vào thanh `UI_3V3` với 3 tụ song song `C42, C43, C52`; cầu nối trực tiếp `J20.19/20` (`UI_SDA`).
- **`U20` (`MCP23008-xSO`):** thanh `UI_3V3` trên nối chung `VDD, C53, R43..R46, #FLG201`; thanh `UI_GND` dưới nối chung `VSS, A0..A2, C53, C54, #FLG202`; nối thẳng `R46 → ~RESET`, `R43 → SCL`, `R44 → SDA`, `GP6 → R45/C54`.
- **2× `EC11` (`SW20`, `SW21`):** lật gương để `A/B/C` quay vào mạch lọc RC; nối thẳng thanh `UI_3V3` trên / `UI_GND` dưới chung, `R_PU` đứng + `R_SER` ngang (`rot=90`) + `C_FLT` đứng liền mạch (xóa sạch 6 cặp label rời `SW20_*/SW21_*`).
- **`J21` + Test Points:** nối chung `J21.4/MP` với `TP20 (TP_GND)`; gắn trực tiếp `TP21 (UI_3V3)`, `TP22 (UI_SDA)`, `TP23 (UI_SCL)`, `TP24 (OLED_VCC)`, `TP25 (OLED_RST)` lên đúng đường dây tương ứng.

## 2. Kết quả kiểm tra 4 cổng (Antigravity)
- **ERC** ([erc_19_verify.json](file:///d:/Project_Kicad/sound_sensor/.tmp/p1/check_plan/erc_19_verify.json), exit `0`): `/ui_board/` **`0` lỗi, `0` cảnh báo, `0` `endpoint_off_grid`, `0` `wire_dangling`, `0` `label_dangling`**.
- **Tương đương netlist** ([net_19_verify.net](file:///d:/Project_Kicad/sound_sensor/.tmp/p1/check_plan/net_19_verify.net) vs `net_18_verify.net`, [_audit_19.py](file:///d:/Project_Kicad/sound_sensor/.tmp/p1/check_plan/_audit_19.py)):
  - `127` linh kiện (`COMP_VAL_FP_DIFFS = 0`), `120` nets, **`0` trùng ref**, **`0` thiếu footprint**, **`MIXED_BOARD1_BOARD2_NETS = 0`**.
  - **`PIN_SET_EQUIVALENT = True`** (100% giống hệt kết nối điện Plan 18; 13 net nội bộ đã bỏ label rời nên KiCad tự đặt tên `Net-(...)`).
- **Định dạng file:** `ui_board.kicad_sch` (`CRLF=8343, LF_ONLY=0`, chỉ có `power:PWR_FLAG`, `0` ký hiệu `power:*` có tên net).
- **Backup file tay `15:29`:** Claude có sao lưu tạm tại `C:/Users/ADMIN/AppData/Local/Temp/claude/s/068242758786/scratchpad/before/ui_board.kicad_sch`.
