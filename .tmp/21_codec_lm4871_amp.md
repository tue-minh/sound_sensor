# Plan 21: Thêm mạch ampli Class AB `LM4871M` (SOIC-8, BTL) vào `codec.kicad_sch` và đánh X đường loa cũ

## 1. Objective
1. Đánh dấu **X (`(in_bom no) (on_board no) (dnp yes)`)** lên cụm ngõ ra loa/tai nghe cũ trong [codec.kicad_sch](file:///d:/Project_Kicad/sound_sensor/sound_sensor/codec.kicad_sch) (**KHÔNG xóa** để sau có thể back lại): **`J8`, `C23`, `C24`, `R23`, `R24`**.
2. Đưa nguồn **`5v`** từ root sheet [sound_sensor.kicad_sch](file:///d:/Project_Kicad/sound_sensor/sound_sensor/sound_sensor.kicad_sch) sang [codec.kicad_sch](file:///d:/Project_Kicad/sound_sensor/sound_sensor/codec.kicad_sch) (chỉ thêm 1 pin `5v` trên ô sheet `codec` + dây nối vào nhánh `5v` hiện có).
3. Thêm khối khuếch đại âm tần **Class AB cầu BTL `LM4871M` (`U5`, SOIC-8)** lấy tín hiệu sin từ `U2.25 (HPL)` và xuất ra **jack 3.5 mm riêng tách mass (`J14`, `SPEAKER_AMP_BTL`, cùng mã `PJ-320D`)** để đánh loa thụ động 4 Ω / 8 Ω (~2 W @ 5 V).

## 2. Verified Context
- **KiCad version:** `9.0.9`
- **Root sheet UUID:** `92a3d6fa-5518-4ec1-881a-e49db38cf71d`
- **`codec` sheet UUID:** `9f968dbb-035b-4515-9c38-77d77b53f72f` (page `"3"`)
- **Instance path cho linh kiện mới trong `codec.kicad_sch`:**
  `/92a3d6fa-5518-4ec1-881a-e49db38cf71d/9f968dbb-035b-4515-9c38-77d77b53f72f`
- **Max refs hiện có trên toàn dự án (tránh trùng):** `C:54`, `R:46`, `U:4`, `U20`, `J:13`, `J20..21`, `TP:25`, `SW:3`, `SW20..21` → dùng **`U5`**, **`J14`**, **`R50..R52`**, **`C30..C33`**.
- **Lưu ý `Amplifier_Audio.kicad_sym`:** KiCad 9 KHÔNG có sẵn symbol `LM4871` → nhúng symbol tự tạo sạch `Amplifier_Audio:LM4871M` vào `lib_symbols` của `codec.kicad_sch` (sub-symbol không prefix `LM4871M_0_1` và `LM4871M_1_1`, KHÔNG dùng `extends`, đúng thứ tự chân TI `LM4871M` SOIC-8).
- **Root `5v` wire:** `(54.61, 48.26)` → `(61.595, 48.26)` nối vào ô `power` pin `5v`. Ô `codec` nằm ở `(101.6, 23.495)` size `(36.83, 14.605)` (pin `3v3_analog` đang ở `(101.6, 36.195)`). Thêm `(pin "5v" input (at 101.6 31.115 180) ...)` và nối dây gọn sang đường `5v` (lưu ý không chạm `3v3_analog` hay `power` sheet box!).
- **Verified Footprints:**
  - `U5`: `Package_SO:SOIC-8_3.9x4.9mm_P1.27mm`
  - `J14`: `Connector_Audio:Jack_3.5mm_PJ320D_Horizontal` (dùng lại symbol `Connector_Audio:AudioJack4` có sẵn trong `codec.kicad_sch`)
  - `R50, R51, R52`: `Resistor_SMD:R_0603_1608Metric_Pad0.98x0.95mm_HandSolder`
  - `C30, C31, C32`: `Capacitor_SMD:C_0603_1608Metric_Pad1.08x0.95mm_HandSolder`
  - `C33`: `Capacitor_SMD:C_1206_3216Metric_Pad1.33x1.80mm_HandSolder`

## 3. Allowed Files
- **MODIFY:** `d:\Project_Kicad\sound_sensor\sound_sensor\codec.kicad_sch`
- **MODIFY (chỉ thêm 1 pin `5v` + dây nối vào nhánh `5v` có sẵn):** `d:\Project_Kicad\sound_sensor\sound_sensor\sound_sensor.kicad_sch`
- **KHÔNG ĐỘNG TỚI:** `mcu.kicad_sch`, `power.kicad_sch`, `ui_board.kicad_sch`, `sound_sensor.kicad_pcb`.

## 4. Detailed Specification

### 4.1. Đánh X cụm loa cũ (KHÔNG xóa)
Đổi flags thành `(in_bom no) (on_board no) (dnp yes)` cho 5 linh kiện: **`J8`, `C23`, `C24`, `R23`, `R24`**.
- Gắn local label **`HPL_OUT`** lên đoạn dây sẵn có nối từ `U2.25 (HPL)` tới `C23.1` (để cấp tín hiệu sin cho `LM4871M` khi `C23` bị loại khỏi mạch; không đổi kết nối cũ).
- Nếu `codec.kicad_sch` chật khổ `A4`, có thể mở rộng khối mới ở vùng trống phía dưới/bên phải (vd. `y ≈ 155..200` hoặc đổi `(paper "A3")` nếu cần, giữ nguyên mọi tọa độ cũ!).

### 4.2. Nguồn `5v` vào `codec.kicad_sch`
- Root sheet: thêm pin `"5v"` (`input`) ở `(101.6, 31.115, 180)` trên ô sheet `codec`, nối dây vòng sạch sang junction trên đường `5v` (vd. `(54.61, 48.26)` đi lên `(54.61, 31.115)` rồi ngang sang `(101.6, 31.115)` — kiểm tra không cắt dây/chân/sheet box nào!).
- `codec.kicad_sch`: thêm `(hierarchical_label "5v" (shape input) ...)` trong khối ampli mới + kiểm tra xem `power:PWR_FLAG` có cần gắn trên `5v` không (nếu `codec.kicad_sch` chưa có `power:PWR_FLAG` thì thêm từ `.tmp/p1/ui_board_syms.txt` để dập `power_pin_not_driven` trên `U5.VDD` và `U3.VI`!).

### 4.3. Symbol `Amplifier_Audio:LM4871M` (SOIC-8, đúng datasheet TI)
| Pin | Tên | Pintype | Kết nối |
|---|---|---|---|
| `1` | `SHUTDOWN` | `input` | `R52 (10k)` → `GND` (active-HIGH → kéo thấp luôn bật) |
| `2` | `BYPASS` | `passive` | Nối chung pin `3 (+IN)` + `C31 (1uF/16V)` → `GND` |
| `3` | `+IN` | `input` | Nối chung pin `2 (BYPASS)` |
| `4` | `-IN` | `input` | Điểm nối `R50 (20k)` và `R51 (20k)` |
| `5` | `VO1` | `output` | `SPK_BTL_N` → `R51.2` + `J14.S` + `J14.R2` |
| `6` | `VDD` | `power_in` | `5v` + `C32 (100nF/16V)` → `GND` + `C33 (47uF/16V)` → `GND` |
| `7` | `GND` | `power_in` | `GND` |
| `8` | `VO2` | `output` | `SPK_BTL_P` → `J14.T` |

- **Chuỗi đầu vào:** `HPL_OUT` (`U2.25`) → `C30 (1uF/16V)` → `R50 (20k)` → `U5.4 (-IN)`.
- **Hệ số khuếch đại BTL:** `A_V = 2 × (R51 / R50) = 2 × (20k / 20k) = 2× (+6 dB)` (biên độ tinh chỉnh bằng DAC `TLV320AIC3204`).
- **Jack loa `J14` (`SPEAKER_AMP_BTL`, `Connector_Audio:AudioJack4`, `Connector_Audio:Jack_3.5mm_PJ320D_Horizontal`):**
  - `T` → `SPK_BTL_P` (`U5.8 VO2`)
  - `S` & `R2` → `SPK_BTL_N` (`U5.5 VO1`)
  - `R1` → `no_connect`
  - **TUYỆT ĐỐI KHÔNG nối `J14` vào `GND`!**
- **Ghi chú cảnh báo trên schematic:** `(text "LM4871M Class AB BTL (2.5V DC BIAS): PASSIVE SPEAKER ONLY - DO NOT CONNECT TO GND!" ...)`

## 5. Atomic Task
- **T1 `[claude]`:**
  1. Đánh dấu `in_bom no / on_board no / dnp yes` cho `J8, C23, C24, R23, R24` trong `sound_sensor/codec.kicad_sch` (KHÔNG xóa), thêm nhãn `HPL_OUT` tại nhánh `U2.25`.
  2. Thêm `pin "5v"` vào ô `codec` trên `sound_sensor/sound_sensor.kicad_sch` và đi dây sạch tới nhánh `5v` hiện có.
  3. Nhúng symbol `Amplifier_Audio:LM4871M` (và `power:PWR_FLAG` từ `.tmp/p1/ui_board_syms.txt` nếu cần), vẽ khối `U5 (LM4871M) + J14 (SPEAKER_AMP_BTL) + R50..R52 + C30..C33` nối dây sạch theo thanh `5v` / `GND` chung (tọa độ `1.27 mm`, CRLF, paren cân bằng, UUIDv4 mới duy nhất).
  4. Tự kiểm tra bằng `kicad-cli` (trên scratchpad) xác nhận `0` lỗi/cảnh báo ERC mới trên `/codec/` và `/`, netlist đúng từng chân, rồi gửi `DONE`.

## 6. Verification Checklist (Antigravity)
1. `git diff --stat`: chỉ `codec.kicad_sch` và `sound_sensor.kicad_sch` thay đổi cho Plan 21.
2. `kicad-cli sch erc` → `.tmp/p1/check_plan/erc_21_verify.json`: **`0` lỗi/cảnh báo mới** trên `/codec/` và `/` (đặc biệt `U5.VDD` không bị `power_pin_not_driven`).
3. `kicad-cli sch export netlist` → `.tmp/p1/check_plan/net_21_verify.net` + `_audit_21.py`:
   - `0` dup refs, `0` missing footprints
   - `J8, C23, C24, R23, R24` vắng mặt trong active netlist (đã đánh `dnp yes / on_board no / in_bom no`)
   - `U5`, `J14`, `R50..R52`, `C30..C33` đúng chân 100%, `J14` KHÔNG chạm `GND`, `U5.6` vào `/power/5v`.
4. Kiểm tra CRLF (`LF_ONLY=0`) trên `codec.kicad_sch` và `sound_sensor.kicad_sch`.
