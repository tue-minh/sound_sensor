# Changelog: Thêm LED báo trạng thái MCU (active-low)

## Tóm tắt thay đổi

Thực thi bằng cmdc (Level 2, deepseek/deepseek-v4.1-flash, --effort high), script `.tmp/p1/patch_plan13.py`. Thêm mạch LED báo trạng thái MCU kiểu active-low (`3v3_sys -> R30 1k -> D2 A->K -> PC13`) vào vùng trống `x=130..160`, `y=25.4` của `sound_sensor/mcu.kicad_sch`. Chọn chân PC13 (IC1.2) vì góc QFN-48 này thoáng nhất (PC14/PC15 bên cạnh đều trống, cực dễ thoát dây PCB) và dòng LED ~1.3mA an toàn dưới giới hạn 3mA của Backup Domain.

## File & linh kiện đã thêm

- Chỉ sửa `sound_sensor/mcu.kicad_sch` (CRLF=12317, LF_only=0).
- D2: `Device:LED`, Value `LED_STATUS`, Footprint `LED_SMD:LED_0603_1608Metric`. Pin 1 (K) -> `/mcu/PC13` với IC1.2; Pin 2 (A) -> `Net-(D2-A)`.
- R30: `Device:R`, Value `1k`, Footprint `Resistor_SMD:R_0603_1608Metric`. Pin 1 -> `Net-(D2-A)`; Pin 2 -> `/mcu/3v3_sys`.
- Linh kiện lấy từ `Device.kicad_sym` (Device:LED, Device:R).

## Kết quả kiểm chứng (kicad-cli 9.0.9)

- `erc_13_verify.json`: `/mcu/` 0 lỗi, 0 cảnh báo non-grid, 0 off-grid; 5 lỗi `power_pin_not_driven` pre-existing ngoài `/mcu/`.
- `net_13_verify.net`: 84 linh kiện, 0 duplicate refs, 0 missing footprints.

## Lưu ý Firmware & PCB

- PC13 active-low: xuất mức 0 để sáng LED, mức 1 để tắt LED.
- Không dùng tốc độ cao/tải lớn trên PC13.
- Mở KiCad cập nhật PCB để kéo D2 và R30 sát góc Pin 2 IC1.