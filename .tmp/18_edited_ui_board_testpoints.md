# Nhật ký chỉnh sửa 18: Thêm 6 Test Point đặt tên rõ ràng vào Board 2 (`ui_board`)

- **Kế hoạch gốc:** [.tmp/18_ui_board_testpoints.md](file:///d:/Project_Kicad/sound_sensor/.tmp/18_ui_board_testpoints.md)
- **Báo cáo thay đổi:** [.tmp/18_edited_ui_board_testpoints.md](file:///d:/Project_Kicad/sound_sensor/.tmp/18_edited_ui_board_testpoints.md)
- **Ngày thực hiện:** `2027-01-01`
- **Luồng thực thi:** `/cmdc-orchestrator` (`cmdc` resume qua bản vá mới của `cli-subagents` — trả về `cmdc_resume_needs_trigger: true` & `cmdc_trigger_prompt` — kiểm tra 4 cổng bởi Antigravity)

## 1. Tóm tắt thay đổi
- **Chỉ cập nhật Board 2:** [ui_board.kicad_sch](file:///d:/Project_Kicad/sound_sensor/sound_sensor/ui_board.kicad_sch) (qua [.tmp/p1/_gen_ui_board.py](file:///d:/Project_Kicad/sound_sensor/.tmp/p1/_gen_ui_board.py) dùng `Connector:TestPoint` từ [.tmp/p1/ui_board_syms.txt](file:///d:/Project_Kicad/sound_sensor/.tmp/p1/ui_board_syms.txt)).
- **Không đụng tới Board 1:** `mcu.kicad_sch`, `codec.kicad_sch`, `power.kicad_sch` nguyên vẹn; [sound_sensor.kicad_sch](file:///d:/Project_Kicad/sound_sensor/sound_sensor/sound_sensor.kicad_sch) giữ nguyên `+42` dòng ô sheet cũ.

## 2. Danh sách 6 Test Point (`TP20..TP25`, `TestPoint:TestPoint_Pad_D1.5mm`)
| Ref | Tên (`Value`) | Net | Tọa độ | Mục đích |
|---|---|---|---|---|
| `TP20` | `TP_GND` | `/ui_board/UI_GND` | `(327.66, 111.76)` | Kẹp mass đồng hồ / Logic Analyzer |
| `TP21` | `TP_3V3` | `/ui_board/UI_3V3` | `(353.06, 111.76)` | Đo nguồn `3.3V` sau cáp `J21` |
| `TP22` | `TP_SDA` | `/ui_board/UI_SDA` | `(378.46, 111.76)` | Soi gói I2C (`0x20`, `0x3C`) |
| `TP23` | `TP_SCL` | `/ui_board/UI_SCL` | `(327.66, 132.08)` | Soi clock I2C `400 kHz` |
| `TP24` | `TP_OLED_VCC` | `/ui_board/OLED_VCC` | `(353.06, 132.08)` | Đo điện áp charge pump OLED (`~7.2–7.5V`) |
| `TP25` | `TP_OLED_RST` | `/ui_board/OLED_RST` | `(378.46, 132.08)` | Kiểm tra tín hiệu reset từ `U20.GP6` |

## 3. Kết quả kiểm tra 4 cổng (Antigravity)
- **ERC** ([erc_18_verify.json](file:///d:/Project_Kicad/sound_sensor/.tmp/p1/check_plan/erc_18_verify.json), exit `0`): `/ui_board/` **`0` lỗi, `0` cảnh báo, `0` `endpoint_off_grid`**.
- **Netlist & Cách ly** ([net_18_verify.net](file:///d:/Project_Kicad/sound_sensor/.tmp/p1/check_plan/net_18_verify.net), exit `0`): **`127` linh kiện**, **`0` trùng ref**, **`0` thiếu footprint**, **`MIXED_BOARD1_BOARD2_NETS = 0`**, **`129/129` chân khớp tuyệt đối** (`6` TP + `123` chân Plan 17).
- **Định dạng file:** `ui_board.kicad_sch` (`CRLF=8372, LF_ONLY=0`, chỉ dùng `power:PWR_FLAG`, `0` ký hiệu `power:*` có tên net).
