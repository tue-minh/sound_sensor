# Plan 08: Kết nối STM32F411CCUx (`mcu.kicad_sch`) ↔ TLV320AIC3204IRHBR (`codec.kicad_sch`)

## Objective
Hoàn thiện kết nối phân cấp giữa `U2` (`STM32F411CCUx`, UFQFPN48) trong `sound_sensor/mcu.kicad_sch` và `U1` (`TLV320AIC3204IRHBR`) trong `sound_sensor/codec.kicad_sch` qua root sheet `sound_sensor/sound_sensor.kicad_sch` cho giao thức **I2S2 Full-Duplex + I2C1 + GPIO Reset**, phục vụ thu tín hiệu analog ngẫu nhiên Stereo trên `MIC_IN J3` và phát sóng sine điều chỉnh biên độ trên `SPEAKER_OUT J4`; đồng thời chốt giá trị trở placeholder `R1` (`100-220` → `220R`) trong `codec.kicad_sch`.

## Verified Context
- Workspace: `d:\Project_Kicad\sound_sensor`
- KiCad 9.0.9 CLI: `D:\Kicad\bin\kicad-cli.exe`
- Lock guard: `sound_sensor\~sound_sensor.kicad_sch.lck` **không còn tồn tại**.
- Git pre-flight: branch `main`, `0 ahead / 0 behind` so với `origin/main` (có sẵn thay đổi chưa commit của người dùng — tuyệt đối không hoàn tác/ghi đè/commit).
- **Bảng ánh xạ chân `U2` (`STM32F411CCUx`) ↔ `U1` (`TLV320AIC3204IRHBR`) (xác minh theo datasheet DS10314 UFQFPN48 và netlist hiện tại):**
  - `U2` đặt tại `(55.88, 73.66, 0)` trong `sound_sensor/mcu.kicad_sch` (lưu ý trục Y symbol KiCad ngược trục Y schematic: `sch_y = sym_y - rel_y`).

  | Tín hiệu | Chân `U2` (`STM32F411CCUx`) | Tọa độ pin trên `mcu.kicad_sch` | Alternate Function | Hierarchical Label / Sheet Pin | Chân `U1` (`TLV320AIC3204IRHBR`) |
  | :--- | :--- | :--- | :--- | :--- | :--- |
  | MCLK | `PA6` (Pin 16) | `(73.66, 53.34)` (phải, angle `0`) | `I2S2_MCK` (AF06) | `u1_mclk` | Pin 1 (`MCLK`) qua `R13 27R` |
  | BCLK | `PB13` (Pin 26) | `(38.10, 96.52)` (trái, angle `180`) | `I2S2_CK` (AF05) | `u1_bclk` | Pin 2 (`BCLK`) qua `R14 27R` |
  | WCLK | `PB12` (Pin 25) | `(38.10, 93.98)` (trái, angle `180`) | `I2S2_WS` (AF05) | `u1_wclk` | Pin 3 (`WCLK`) qua `R15 27R` |
  | I2S TX | `PB15` (Pin 28) | `(38.10, 101.60)` (trái, angle `180`) | `I2S2_SD` (AF05) | `u1_din` | Pin 4 (`DIN/MFP1`) qua `R16 27R` |
  | I2S RX | `PB14` (Pin 27) | `(38.10, 99.06)` (trái, angle `180`) | `I2S2ext_SD` (AF06) | `u1_dout` | Pin 5 (`DOUT/MFP2`) qua `R17 27R` |
  | I2C SCL | `PB6` (Pin 42) | `(38.10, 81.28)` (trái, angle `180`) | `I2C1_SCL` (AF04) | `u1_scl{slash}ss` | Pin 9 (`SCL/~{SS}`) (pull-up `R10 4.7k`) |
  | I2C SDA | `PB7` (Pin 43) | `(38.10, 83.82)` (trái, angle `180`) | `I2C1_SDA` (AF04) | `u1_sda{slash}mosi` | Pin 10 (`SDA/MOSI`) (pull-up `R11 4.7k`) |
  | RESET | `PB1` (Pin 19) | `(38.10, 68.58)` (trái, angle `180`) | `GPIO_Output` | `u1_reset` | Pin 31 (`~{RESET}`) (pull-up `R12 10k`) |

- **Các hierarchical labels sẵn có trên `sound_sensor/codec.kicad_sch` (tất cả `shape input`):**
  - `u1_bclk` at `(224.155, 87.63, 0)`
  - `u1_din` at `(224.155, 80.01, 0)`
  - `u1_dout` at `(224.155, 76.2, 0)`
  - `u1_mclk` at `(224.155, 83.82, 0)`
  - `u1_wclk` at `(224.155, 91.44, 0)`
  - `u1_reset` at `(127, 69.85, 180)`
  - `u1_scl{slash}ss` at `(104.14, 77.47, 180)`
  - `u1_sda{slash}mosi` at `(81.28, 80.01, 180)`
- **Các sheet block hiện tại trên `sound_sensor/sound_sensor.kicad_sch` (paper `A5`):**
  - `codec` (`codec.kicad_sch`): at `(102.235, 20.955)` size `(33.655, 16.51)`, cạnh phải `x = 135.89`:
    - `u1_bclk` (22.225), `u1_din` (24.13), `u1_dout` (26.035), `u1_mclk` (27.94), `u1_reset` (29.845), `u1_scl{slash}ss` (31.75), `u1_sda{slash}mosi` (33.655), `u1_wclk` (35.56)
  - `mcu` (`mcu.kicad_sch`): at `(101.6, 45.085)` size `(40.005, 25.4)`, cạnh phải `x = 141.605`:
    - `PA12_D+` (50.8) → có `global_label "PA12"` tại `(141.605, 50.8)`
    - `PA11_D-` (53.34) → có `global_label "PA11"` tại `(141.605, 53.34)`
- **Lỗi placeholder đã xác nhận trong `sound_sensor/codec.kicad_sch`:**
  - Dòng 6488: `R1` có `(property "Value" "100-220"`.
- **Các `label_dangling` trên root sheet hiện tại:**
  - 5 nhãn `u1_dout`, `u1_din`, `u1_mclk`, `u1_bclk`, `u1_wclk` trên `codec.kicad_sch` (KiCad báo `label_dangling` trong context root sheet vì sheet pin trên root `sound_sensor.kicad_sch` chưa được nối đi đâu).
- **Audio analog hiện trạng (GIỮ NGUYÊN, không chạm):**
  - `MIC_IN J3` (Stereo): `J3.T -> /codec/MIC_L -> C23 -> U1.13 (IN1_L)` và `J3.R1 -> /codec/MIC_R -> C9 -> U1.14 (IN1_R)`; `J3.R2, J3.S -> GND`.
  - `SPEAKER_OUT J4`: `U1.25 (HPL) -> C11 (220uF) -> /codec/SPEAKER_L -> J4.T` (bleed `R5 10k`) và `U1.27 (HPR) -> C12 (220uF) -> /codec/SPEAKER_R -> J4.R1` (bleed `R7 10k`).
  - `J4 (MIC_IN_MONO)` đang để DNP (`on_board no`, `in_bom no`) — tuyệt đối không chạm.

## Allowed Files (Scope Lock — Disjoint Partition)
- **[P1: `claude-code`]** (chỉ sửa 2 file này):
  - `sound_sensor/mcu.kicad_sch`
  - `sound_sensor/sound_sensor.kicad_sch`
- **[P2: `command-code`]** (chỉ sửa 1 file này):
  - `sound_sensor/codec.kicad_sch`
- **Không được chạm:** `sound_sensor/power.kicad_sch`, `sound_sensor/sound_sensor.kicad_pro`, `sound_sensor/sound_sensor.kicad_pcb`, `README.md`, `.agents/`, và các file `.tmp/01_*`..`.tmp/07_*`.

## Constraints
- **Zero hallucination:** chỉ chỉnh sửa dựa trên tọa độ, tên chân, symbol đã xác minh trên đĩa.
- **Minimal in-place KiCad 9.0 S-expression edit:** giữ nguyên UUID, tọa độ cũ, line endings (`CRLF`), cấu trúc `lib_symbols` hiện có. Mọi phần tử mới phải có UUIDv4 duy nhất sinh bằng `uuid.uuid4()` / `[guid]::NewGuid()`.
- **Grid:** đặt wire, `hierarchical_label`, `sheet pin`, `no_connect` trên lưới chuẩn `1.27 mm` (50 mil) khi có thể.
- **Không tạo file `.py` rác** trong repo root hoặc `sound_sensor/`; nếu cần script tạm hãy đặt trong `d:\Project_Kicad\sound_sensor\.tmp\p1\`.
- **Không chạy** `git commit`, `git push`, `git reset --hard`, `git clean -fd`.
- **Không xóa** bất kỳ file `.tmp/` nào.

## Atomic Tasks
- [ ] **[P1: `claude-code` | Level 1 (`--model sonnet --effort high`)]**
  1. Trong `sound_sensor/mcu.kicad_sch`:
     - Gắn 8 `hierarchical_label` (`u1_mclk`, `u1_bclk`, `u1_wclk`, `u1_din`, `u1_dout`, `u1_scl{slash}ss`, `u1_sda{slash}mosi`, `u1_reset`) nối đúng vào 8 chân `PA6, PB13, PB12, PB15, PB14, PB6, PB7, PB1` của `U2` (có thể đi đoạn wire ngang ngắn `2.54 mm` hoặc đặt trực tiếp sát đầu pin miễn không đụng dây/linh kiện xung quanh; với chân bên trái angle `180` và `justify right`, chân bên phải `PA6` angle `0` và `justify left`, khớp định dạng `PA11_D-`/`PA12_D+`).
     - Chọn `shape` của `hierarchical_label` sạch sẽ, khớp với sheet pin trên root sheet (ví dụ `bidirectional` hoặc `input`/`output` đúng hướng tín hiệu: `u1_mclk`, `u1_bclk`, `u1_wclk`, `u1_din`, `u1_reset`, `u1_scl{slash}ss` là `output` hoặc `bidirectional`; `u1_dout` là `input` hoặc `bidirectional`; `u1_sda{slash}mosi` là `bidirectional` — lưu ý `codec.kicad_sch` đang để `shape input` nên `bidirectional` hoặc `output` đều hợp lệ, tốt nhất khớp thực tế và không gây lỗi ERC `pin_to_pin`).
     - Gắn cờ `(no_connect (at x y) (uuid "..."))` lên **tất cả** các chân GPIO còn trống có chủ đích của `U2` (`PC13, PC14, PC15, PA0..PA5, PA7..PA10, PA15, PB0, PB3..PB5, PB8..PB10`) sau khi kiểm tra tọa độ thực từ `lib_symbols` để `/mcu/` đạt **0** `pin_not_connected`.
  2. Trong `sound_sensor/sound_sensor.kicad_sch`:
     - Thêm 8 sheet pin tương ứng (`u1_bclk`, `u1_din`, `u1_dout`, `u1_mclk`, `u1_reset`, `u1_scl{slash}ss`, `u1_sda{slash}mosi`, `u1_wclk`) trên block sheet `mcu` (nên đặt trên cạnh phải `x = 141.605` phía dưới `PA11_D-` tại `y = 55.88..73.66` bước `2.54 mm` hoặc `1.905 mm` — tăng chiều cao `size` của sheet `mcu` nếu cần để không đụng cạnh dưới, kiểm tra không đụng `global_label "PA11"`/`"PA12"`).
     - Đi dây vuông góc gọn gàng, không giao chéo chập mạch (không đặt junction thừa) nối 1-1 từ 8 sheet pin của `mcu` sang đúng 8 sheet pin của `codec` (`x = 135.89, y = 22.225..35.56`). Đảm bảo đường dây đứng chạy ở phía đông của chữ nhãn `PA11`/`PA12` (ví dụ `x >= 158.75`, trong giới hạn giấy `A5` `x <= 200` — hoặc mở rộng paper lên `A4` nếu thật sự cần).
  3. Tự kiểm tra bằng `D:\Kicad\bin\kicad-cli.exe sch erc --severity-all --format json` và `sch export netlist --format kicadsexpr` trên root sheet `sound_sensor/sound_sensor.kicad_sch`.
- [ ] **[P2: `command-code` | Level 2 (`deepseek/deepseek-v4.1-flash --effort high`)]**
  1. Trong `sound_sensor/codec.kicad_sch`:
     - Sửa giá trị linh kiện placeholder của `R1` (quanh dòng 6488): đổi `(property "Value" "100-220"` → `(property "Value" "220R"`. Giữ nguyên mọi trường, tọa độ, UUID và CRLF khác.
     - Kiểm tra (read-only) 8 `hierarchical_label` (`u1_mclk`, `u1_bclk`, `u1_wclk`, `u1_din`, `u1_dout`, `u1_scl{slash}ss`, `u1_sda{slash}mosi`, `u1_reset`) và dây nối tới `R13..R17` chân 2 và `U1.9/10/31` để xác nhận không có dây đứt/lệch chân nào trong `codec.kicad_sch`. Nếu phát hiện lỗi nối thực sự trong `codec.kicad_sch`, báo cáo `PROPOSAL:` hoặc sửa tối thiểu đúng vị trí đó.
     - Chạy kiểm tra nhanh `R1` value và không còn placeholder range dạng `\d+\s*-\s*\d+` trong `codec.kicad_sch`.

## Verification Checklist
- `D:\Kicad\bin\kicad-cli.exe sch erc --severity-all --format json --output "d:\Project_Kicad\sound_sensor\.tmp\p1\check_plan\erc_after.json" "d:\Project_Kicad\sound_sensor\sound_sensor\sound_sensor.kicad_sch"`
- `D:\Kicad\bin\kicad-cli.exe sch export netlist --format kicadsexpr --output "d:\Project_Kicad\sound_sensor\.tmp\p1\check_plan\net_after.net" "d:\Project_Kicad\sound_sensor\sound_sensor\sound_sensor.kicad_sch"`
- Tiêu chí đạt:
  - 0 duplicate reference designators.
  - 0 `pin_not_connected` trên `/` và `/mcu/`.
  - 0 `label_dangling` trên các net `u1_*`.
  - 0 `wire_dangling` và 0 `multiple_net_names`.
  - Netlist pin-by-pin audit xác nhận cả 8 net `U2` ↔ `U1` nối đúng 1-1 (5 đường I2S qua `R13..R17 27R`, I2C qua `R10/R11 4.7k`, RESET qua `R12 10k`), KHÔNG chập nhau, `MIC_IN J3` (Stereo) và `SPEAKER_OUT J4` nguyên vẹn, `R1 = 220R`.
