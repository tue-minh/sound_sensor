# Changelog — Plan 15: Thay `R30/R31/R32` bằng trở băng 4 `RN1` (`Device:R_Pack04`, `1.5k`)

## 1) Tóm tắt thay đổi (`/live-bus-orchestrator`, channel `sound_sensor`)
- **P1 (`claude` live TUI):** hoàn thành **`P15-T1`** trong `1m13s` qua script `.tmp/p1/patch_plan15.py` (dùng symbol trích sẵn `.tmp/p1/r_pack04_sym.txt`, không đọc file `Device.kicad_sym` khổng lồ).
- **Nội dung thay đổi:** gỡ 3 điện trở rời `R30, R31, R32` (`0603`), 6 dây cũ và 3 nhãn `3v3_sys` riêng; đặt **1 trở băng 4 `RN1` (`Device:R_Pack04`, `1.5k`, `Resistor_SMD:R_Array_Convex_4x0603`)** tại `(152.4, 33.02, 270)` nối gọn về 3 LED `D2, D3, D4` (`LED_0603_1608Metric_Pad1.05x0.95mm_HandSolder`) trên `PC13, PC14, PC15` (active-low, `~0.87 mA/LED`, tổng `~2.6 mA < 3 mA` Backup Domain).
- **P2 (`cmdc` live TUI):** chưa phản hồi kịp trong `90s` cho `P15-T2` nên Orchestrator ghi trực tiếp changelog này theo quy tắc bước 4 của `/live-bus-orchestrator`.

## 2) File đã sửa & bảng pinout `RN1` đã xác minh
- **File schematic duy nhất đã sửa:** `sound_sensor/mcu.kicad_sch` (`CRLF=13035`, `LF_only=0`; backup tại `.tmp/p1/mcu_pre_15.kicad_sch`).
- **`RN1`** (`Device:R_Pack04`, `Value = "1.5k"`, `Footprint = "Resistor_SMD:R_Array_Convex_4x0603"`):
  - `RN1.1` → `Net-(D2-A)` (`D2.2`, `LED_PC13` — `D2.1` → `/mcu/PC13` / `IC1.2`)
  - `RN1.2` → `Net-(D3-A)` (`D3.2`, `LED_PC14` — `D3.1` → `/mcu/PC14` / `IC1.3`)
  - `RN1.3` → `Net-(D4-A)` (`D4.2`, `LED_PC15` — `D4.1` → `/mcu/PC15` / `IC1.4`)
  - `RN1.4`, `RN1.5` → `no_connect` (bỏ trống phần tử thứ 4)
  - `RN1.6`, `RN1.7`, `RN1.8` → `/mcu/3v3_sys` (bus dọc `x = 160.02`, junction `(160.02, 30.48)`, `hierarchical_label "3v3_sys"`)

## 3) Lệnh kiểm tra & kết quả thực tế
- `D:\Kicad\bin\kicad-cli.exe sch erc --severity-all --format json` (`erc_15_verify.json`, exit `0`): **`/mcu/` đạt `0` error, `0` warning, `0` `off_grid`**. (5 lỗi `power_pin_not_driven` tồn đọng cũ nằm ngoài `/mcu/`).
- `D:\Kicad\bin\kicad-cli.exe sch export netlist --format kicadsexpr` (`net_15_verify.net`, exit `0`): **`86` linh kiện** (`88 - 3 + 1`), **`0` duplicate refs**, **`0` missing footprints**, `R30/R31/R32` đã gỡ sạch.

## 4) Bước tiếp theo
- Mở KiCad, kiểm tra trực quan cụm `D2..D4` + `RN1` trong `mcu.kicad_sch`.
- Chạy **Update PCB from Schematic**, đặt `D2..D4` và `RN1` sát cạnh trái `IC1` (`Pin 2–4`: `PC13..PC15`).
