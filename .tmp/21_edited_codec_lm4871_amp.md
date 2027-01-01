# Nhật ký chỉnh sửa 21: Thêm ampli Class AB `LM4871M` (`U5`, BTL) vào `codec.kicad_sch` và đánh X cụm loa cũ

- **Kế hoạch gốc:** [.tmp/21_codec_lm4871_amp.md](file:///d:/Project_Kicad/sound_sensor/.tmp/21_codec_lm4871_amp.md)
- **Báo cáo thay đổi:** [.tmp/21_edited_codec_lm4871_amp.md](file:///d:/Project_Kicad/sound_sensor/.tmp/21_edited_codec_lm4871_amp.md)
- **Ngày thực hiện:** `2027-01-01`
- **Luồng thực thi:** `/claude-orchestrator` (`claude` resume qua `agent-bus`, kiểm tra 4 cổng bởi Antigravity; giữ `claude` ở chế độ chờ)

## 1. Tóm tắt thay đổi
- **[codec.kicad_sch](file:///d:/Project_Kicad/sound_sensor/sound_sensor/codec.kicad_sch):**
  - Đánh **X (`in_bom no / on_board no / dnp yes`)** lên **`J8`, `C23`, `C24`, `R23`, `R24`** (**KHÔNG xóa** để sau có thể back lại), gắn local label `HPL_OUT` lên dây `U2.25 → C23.1`.
  - Đổi khổ giấy `A4 → A3` (giữ nguyên toàn bộ tọa độ cũ), nhúng symbol `Amplifier_Audio:LM4871M` (SOIC-8 chuẩn TI) và vẽ khối khuếch đại mới `U5 + J14 + R50..R52 + C30..C33 + #FLG21` (`power:PWR_FLAG` trên `5v`).
- **[sound_sensor.kicad_sch](file:///d:/Project_Kicad/sound_sensor/sound_sensor/sound_sensor.kicad_sch):** thêm đúng 1 pin hierarchical `"5v"` (`input`, `(101.6, 30.48)`) trên ô `codec` và nối vào nhánh `5v` tại `x=58.42` (tránh `TP1`, `0` giao cắt).
- **Không đụng tới:** `mcu.kicad_sch`, `power.kicad_sch`, `ui_board.kicad_sch`, `sound_sensor.kicad_pcb`.

## 2. BOM khối ampli mới (`A_V = 2× R51/R50 = 2× = +6 dB`)
| Ref | Value | Footprint | Kết nối chính |
|---|---|---|---|
| `U5` | `LM4871M` | `Package_SO:SOIC-8_3.9x4.9mm_P1.27mm` | `1=SHDN`, `2/3=BYP/+IN`, `4=-IN`, `5=VO1`, `6=VDD(5v)`, `7=GND`, `8=VO2` |
| `J14` | `SPEAKER_AMP_BTL` | `Connector_Audio:Jack_3.5mm_PJ320D_Horizontal` | `T=VO2`, `S/R2=VO1`, `R1=NC` (**tách mass hoàn toàn**) |
| `R50, R51` | `20k` | `R_0603_1608Metric_Pad0.98x0.95mm_HandSolder` | `R50`: `C30→U5.4`; `R51`: `U5.4→U5.5` |
| `R52` | `10k` | `R_0603_1608Metric_Pad0.98x0.95mm_HandSolder` | `U5.1 (SHDN) → GND` (luôn bật) |
| `C30, C31` | `1uF/16V` | `C_0603_1608Metric_Pad1.08x0.95mm_HandSolder` | `C30`: coupling `HPL_OUT→R50`; `C31`: bypass `U5.2/3→GND` |
| `C32` | `100nF/16V` | `C_0603_1608Metric_Pad1.08x0.95mm_HandSolder` | Lọc cao tần `5v → GND` |
| `C33` | `47uF/16V` | `C_1206_3216Metric_Pad1.33x1.80mm_HandSolder` | Tụ bulk `5v → GND` |

## 3. Kết quả kiểm tra 4 cổng (Antigravity)
- **ERC** ([erc_21_verify.json](file:///d:/Project_Kicad/sound_sensor/.tmp/p1/check_plan/erc_21_verify.json), exit `0`):
  - `/mcu/`: `0`, `/ui_board/`: `0`, **`/power/`: `0`** (giảm từ `1 → 0` nhờ `#FLG21` trên `5v`!), `/codec/`: `3E/0W` (cũ của `U2`, `U5.VDD` sạch lỗi).
  - `/`: thêm đúng `1` cảnh báo dự kiến (`lib_symbol_issues` trên `U5` vì thư viện mặc định KiCad 9 không có `LM4871M`).
- **Netlist** ([net_21_verify.net](file:///d:/Project_Kicad/sound_sensor/.tmp/p1/check_plan/net_21_verify.net), [_audit_21.py](file:///d:/Project_Kicad/sound_sensor/.tmp/p1/check_plan/_audit_21.py)):
  - **`131` linh kiện active**, **`0` trùng ref**, **`0` thiếu footprint**, **`J8, C23, C24, R23, R24` đã loại khỏi active netlist**.
  - **`13/13` kiểm tra pin-by-pin PASS (`AUDIT_FAILED = 0`)**, `J14` không nối `GND`.
- **Định dạng:** `codec.kicad_sch` (`CRLF=8274, LF_ONLY=0`), `sound_sensor.kicad_sch` (`CRLF=52808, LF_ONLY=0`).

## 4. Lưu ý kỹ thuật khi ra PCB & dùng thực tế
- **Cảnh báo an toàn BTL:** Cả `T (VO2)` và `S/R2 (VO1)` trên `J14` đều ở mức **`~2.5V DC`**. **Chỉ cắm loa thụ động 2 dây** — không cắm thiết bị có chung mass (soundcard, loa vi tính có nguồn riêng).
- **Tên net `5v` trên PCB:** KiCad gộp tên net `/power/5v` thành **`/codec/5v`** (cùng các chân); khi bấm F8 Update PCB nhớ kiểm tra lại các track/zone `5v` cũ.
- **Công suất gói SOIC-8:** `LM4871M` (không pad tản nhiệt bụng) nên chạy loa **`8 Ω` (~1 W liên tục)** là mát và ổn định nhất; nên đối chiếu bảng tản nhiệt trong datasheet TI trước khi chạy loa `4 Ω` hết công suất.
