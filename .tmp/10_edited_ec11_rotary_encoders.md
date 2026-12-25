# Changelog 10: Nối chân & gán footprint EC11 cho `SW2` và `SW3`

## 1. Tóm tắt thay đổi
- **Thực thi:**
  - `command-code` Level 1 (`reflection/beam-contributor:free`): hoàn tất Git Pre-Flight (`main`, `0 ahead / 0 behind`).
  - `command-code` Level 2 (`deepseek/deepseek-v4.1-flash --effort high`): thất bại 2 lần (max-turns 25 và treo > 5 phút) nhưng thu thập chính xác tọa độ/hướng xoay `power:GND` (`rot 270` quay sang trái) và danh sách `#PWR090..#PWR093`.
  - **Orchestrator (người dùng phê duyệt thực hiện trực tiếp):** chạy script `.tmp/p1/apply_10.py` trên `sound_sensor/mcu.kicad_sch` (giữ nguyên CRLF, UUID cũ, backup tại `.tmp/p1/mcu_pre_10.kicad_sch`), gán footprint `Rotary_Encoder:RotaryEncoder_Alps_EC11E-Switch_Vertical_H20mm` và nối đủ 10 chân của `SW2`, `SW3` về `IC1` (`STM32F411CCU6TR`) qua Hardware Timer Encoder Mode.

## 2. Danh sách file & kết nối đã sửa/xác minh
- **File schematic duy nhất đã sửa:** `sound_sensor/mcu.kicad_sch`
- **Footprint đã gán:** `SW2`, `SW3` → `Rotary_Encoder:RotaryEncoder_Alps_EC11E-Switch_Vertical_H20mm` (pads `A, B, C, MP, S1, S2`).
- **Ký hiệu nguồn bổ sung:** `#PWR090` (`SW2.C`, `rot 270`), `#PWR091` (`SW2.S2`, `rot 0`), `#PWR092` (`SW3.C`, `rot 270`), `#PWR093` (`SW3.S2`, `rot 0`).
- **Bảng ánh xạ chân Hardware Timer Encoder:**

| Encoder | Chân | Net | Chân `IC1` (`STM32F411CCU6TR`) | Header breakout | Chức năng gợi ý |
| :--- | :--- | :--- | :--- | :--- | :--- |
| **`SW2`** | `A` | `/mcu/PA0` | `IC1.10` (`PA0`) | `J3.7` | `TIM2_CH1` / `TIM5_CH1` (Encoder 1, 32-bit) |
| **`SW2`** | `B` | `/mcu/PA1` | `IC1.11` (`PA1`) | `J3.9` | `TIM2_CH2` / `TIM5_CH2` |
| **`SW2`** | `C` | `GND` | — | — | Chân chung encoder |
| **`SW2`** | `S1` | `/mcu/PA2` | `IC1.12` (`PA2`) | `J3.11` | `GPIO_Input` / `EXTI2` (nút nhấn EC11 #1) |
| **`SW2`** | `S2` | `GND` | — | — | Chân chung công tắc |
| **`SW3`** | `A` | `/mcu/PB4` | `IC1.40` (`PB4`) | `J4.4` | `TIM3_CH1` (Encoder 2, 16-bit) |
| **`SW3`** | `B` | `/mcu/PB5` | `IC1.41` (`PB5`) | `J4.6` | `TIM3_CH2` |
| **`SW3`** | `C` | `GND` | — | — | Chân chung encoder |
| **`SW3`** | `S1` | `/mcu/PB3` | `IC1.39` (`PB3`) | `J4.2` | `GPIO_Input` / `EXTI3` (nút nhấn EC11 #2) |
| **`SW3`** | `S2` | `GND` | — | — | Chân chung công tắc |

## 3. Lệnh kiểm tra & kết quả thực tế
- `D:\Kicad\bin\kicad-cli.exe sch erc --severity-all --format json --output .tmp/p1/check_plan/erc_10.json sound_sensor/sound_sensor.kicad_sch` (exit `0`):
  - **Tổng ERC Errors:** **`0`** trên cả 4 sheet (`/`, `/mcu/`, `/codec/`, `/power/`).
  - **`footprint_link_issues`:** **`0`**.
  - Warnings tồn đọng cũ: `/` (`lib_symbol_issues: 16`, `lib_symbol_mismatch: 1`), `/mcu/` (`multiple_net_names: 1` — `VDD` và `3v3_sys` tại `TP3`); `/codec/` và `/power/` đạt `0` warning ngoài grid.
- `D:\Kicad\bin\kicad-cli.exe sch export netlist --format kicadsexpr --output .tmp/p1/check_plan/net_10.net sound_sensor/sound_sensor.kicad_sch` (exit `0`):
  - **`79` linh kiện**, **`0` trùng Reference**, **`0` thiếu Footprint**, **`0` net trôi (single-pin)**.
  - Đã kiểm tra pin-by-pin đủ 10/10 chân của `SW2` và `SW3`.

## 4. Lưu ý firmware & bước tiếp theo
- Bật **`GPIO_PULLUP`** nội bộ cho cả 6 chân `PA0, PA1, PA2, PB3, PB4, PB5` (do chân chung `C` và `S2` kéo `GND`, mạch chưa gắn trở kéo ngoài).
- Cấu hình **`TIM2` (hoặc `TIM5`)** và **`TIM3`** ở chế độ **Encoder Mode TI1 and TI2**, đặt **Input Filter** (`IC1Filter`/`IC2Filter` = `0x06–0x0A`) để chống dội tiếp điểm cơ khí EC11 ngay trong phần cứng.
- Lưu ý trên `PB3/PB4`: mặc định sau reset là chân JTAG (`JTDO`/`NJTRST`), nhớ cấu hình `SWD` only (tắt JTAG) trong CubeMX để dùng ổn định `SW3` (`TIM3_CH1` & nút nhấn).
- Gợi ý sử dụng trực tiếp với codec âm thanh: `SW2` chỉnh tần số sóng sine (`SPEAKER_OUT J4`), `SW3` chỉnh biên độ/gain (`SPEAKER_OUT` / `MIC_IN`).
