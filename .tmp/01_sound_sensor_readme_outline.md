# Plan 01: Dàn ý thiết kế hệ thống cảm biến lực dùng âm thanh (2 mạch STM32) vào `README.md`

## Objective
Viết dàn ý kỹ thuật đầy đủ, rõ ràng và có cấu trúc bằng tiếng Việt vào `README.md` cho hệ thống cảm biến lực dùng âm thanh gồm 2 mạch STM32 riêng biệt giao tiếp đa chuẩn (Luồng A), bao gồm kiến trúc, lựa chọn linh kiện, phần cứng 2 mạch, giao thức truyền thông, kiến trúc firmware và lộ trình triển khai/kiểm thử.

## Verified Context
- Workspace: `c:\Users\nguye\OneDrive\Desktop\sound_sensor`
- Git branch: `main...origin/main` (working tree clean trước khi sửa).
- File hiện có: `README.md` (hiện chỉ chứa `"# sound_sensor"`).
- Yêu cầu đã được người dùng xác nhận:
  1. **Nguyên lý & Luồng tín hiệu (Luồng A):**
     - **Mạch 1 (STM32 #1):** Function Generator tạo sóng sin (điều chỉnh được tần số và biên độ) → **USB Soundcard** (đã có sẵn) → **Amplifier** → Loa gắn vào khoang kín có silicon.
     - Khi tác động lực lên silicon, hình dạng/đặc tính khoang cộng hưởng thay đổi → sóng sin phản xạ thu được có tần số khác.
     - **Microphone** (đã có sẵn) thu lại tín hiệu âm thanh → Mạch 1 thu mẫu, phân tích tần số/tín hiệu, hiển thị lên màn **LCD**, giao tiếp với **PC qua USB**, và truyền dữ liệu/lệnh sang **Mạch 2**.
     - **Mạch 2 (STM32 #2):** Nhận tín hiệu/lệnh (đầu vào **ADC** và giao tiếp số từ Mạch 1) → xử lý và xuất điện áp qua **DAC** (qua tầng khuếch đại op-amp phù hợp dải điện áp điều khiển van, ví dụ `0–5V` hoặc `0–10V` — TBD) để điều khiển **van điện từ điều khiển bằng điện áp** (proportional/voltage-controlled solenoid valve).
     - **OC (Optocoupler / Open-Collector):** bỏ qua ở giai đoạn hiện tại, ghi chú dự phòng mở rộng trong tương lai.
  2. **Giao tiếp:**
     - **USB** là bắt buộc (giao tiếp PC: cấu hình, giám sát, log dữ liệu).
     - Tối thiểu 2–3 giao thức bổ sung giữa 2 mạch / ngoại vi: đề xuất thiết kế **RS485**, **CAN**, **UART**, **SPI**, kèm giao tiếp màn hình **LCD** (`SPI` hoặc `I2C`).
  3. **Lựa chọn phần cứng:**
     - Cả 2 mạch đều dùng **STM32** (chưa chọn mã cụ thể — cần bảng so sánh và gợi ý rõ ràng, ví dụ **STM32G474RET6** vs **STM32F407VET6**, nhấn mạnh FPU/DSP cho FFT, dual DAC 12-bit, ADC 12-bit tốc độ cao, USB FS, FDCAN/CAN, USART, SPI, I2C).
     - **Mic** và **USB Soundcard** đã có sẵn (ghi chú rõ các thông số cần đo/kiểm tra datasheet trước khi vẽ schematic).
     - **LCD** chưa chọn (đề xuất các phương án như TFT SPI `ILI9341`/`ST7789` hoặc OLED `I2C`/`SPI`).

## Allowed Files (Scope Lock)
- `README.md` (chỉ được phép chỉnh sửa duy nhất file này).

## Constraints
- **Zero Hallucination:** KHÔNG tự bịa thông số đo đạc chưa được xác nhận (dải tần cộng hưởng của khoang silicon, điện áp điều khiển chính xác của van điện từ `0–5V` hay `0–10V`, mã Mic/USB Soundcard cụ thể, khoảng cách đặt 2 mạch). Phải ghi rõ là `TBD` / `Cần xác nhận` hoặc `Ví dụ tham khảo`.
- **Clean Vietnamese Technical Markdown:** Trình bày phẳng, súc tích, dễ đọc, sơ đồ khối Mermaid hợp lệ (đặt nhãn có ký tự đặc biệt trong dấu ngoặc kép `"..."`, không dùng thẻ HTML trong label), bảng so sánh rõ ràng, không viết lan man hay AI-slop.
- **Git Protection:** Không chạy `git commit`, `git push`, `git reset`, hay `git clean`.
- **Executor Rule:** Thực thi chỉ bằng `claude-code` (`claude -p`), tuyệt đối không gọi `command-code` / `cmdc`.

## Atomic Tasks
- [ ] `[claude-code Level 1]` Viết toàn bộ dàn ý kỹ thuật 8 mục vào `README.md`:
  1. **Tổng quan dự án & Nguyên lý cảm biến lực dùng âm thanh** (mục tiêu, mô tả nguyên lý khoang kín + silicon + phản xạ/dịch tần, phạm vi hiện tại & ghi chú bỏ qua OC ở pha 1).
  2. **Kiến trúc hệ thống & Luồng tín hiệu (Luồng A)** (sơ đồ khối Mermaid `flowchart LR` thể hiện rõ PC ↔ Mạch 1 ↔ USB Soundcard ↔ Amplifier ↔ Loa / Khoang silicon / Mic ↔ Mạch 1 ↔ Mạch 2 ↔ Van điện từ; giải thích từng chặng tín hiệu và các bus số USB/RS485/CAN/UART/SPI/LCD).
  3. **Đề xuất linh kiện cốt lõi** (bảng so sánh `STM32G474RET6` vs `STM32F407VET6` kèm khuyến nghị; phương án Function Generator: DAC nội + Timer + DMA vs DDS `AD9833`; bảng đề xuất LCD: TFT SPI `ILI9341`/`ST7789` vs OLED `I2C`/`SPI`; mục kiểm tra thông số **Mic & USB Soundcard đã có sẵn**).
  4. **Thiết kế phần cứng Mạch 1 (STM32 #1)** (khối nguồn & tách `AGND`/`DGND`, khối Function Generator chỉnh tần số/biên độ + tầng đệm/chỉnh biên độ đưa vào USB Soundcard, khối Mic Preamp/Bias/Filter vào ADC, khối LCD & giao diện người dùng nút nhấn/encoder, khối USB FS giao tiếp PC, khối giao tiếp sang Mạch 2 RS485/CAN/UART/SPI + dự phòng connector/jumpers).
  5. **Thiết kế phần cứng Mạch 2 (STM32 #2)** (khối nguồn logic & nguồn công suất riêng cho van, khối ADC input + mạch bảo vệ/chia áp/đệm tín hiệu analog, khối giao tiếp USB + RS485/CAN/UART/SPI, khối DAC + Op-amp khuếch đại/shift mức điện áp điều khiển van điện từ tuyến tính `TBD: 0–5V/0–10V`, ghi chú dự phòng chân/header cho OC ở giai đoạn mở rộng sau).
  6. **Kiến trúc giao tiếp đa chuẩn** (bảng tổng hợp USB bắt buộc, RS485, CAN/FDCAN, UART, SPI, LCD SPI/I2C với vai trò, tốc độ tham khảo, ưu/nhược điểm và lý do bố trí; đề xuất cấu trúc frame dữ liệu gọn có Header, Length, MsgType, Payload, CRC16).
  7. **Kiến trúc Firmware cho 2 STM32** (Mạch 1: `Timer + DMA + DAC` tạo sóng sin DDS bảng tra LUT, `ADC + DMA + CMSIS-DSP FFT` phân tích tần số đỉnh/biên độ/chất lượng tín hiệu, `USB CDC` giao tiếp PC, driver LCD & UI, truyền lệnh/dữ liệu sang Mạch 2; Mạch 2: nhận dữ liệu đa kênh/chọn nguồn lệnh, lọc tín hiệu & đọc ADC, điều khiển vòng hở / PID, xuất DAC điều khiển van, cơ chế an toàn fail-safe/watchdog/timeout).
  8. **Lộ trình triển khai, kiểm thử từng khối & Checklist thông số cần xác nhận trước khi vẽ Schematic** (mốc giai đoạn GĐ1→GĐ5 với tiêu chí nghiệm thu từng khối; bảng checklist `TBD` gồm model USB Soundcard, loại/nguồn Mic, dải tần & biên độ sóng sin, thông số van điện từ, khoảng cách dây nối & yêu cầu cách ly, loại LCD, nguồn cấp).

## Verification Checklist
- `git status --porcelain` chỉ hiển thị `README.md` đã thay đổi (và thư mục `.tmp/` untracked).
- `README.md` đầy đủ cả 8 mục, đúng Luồng A, van điện từ điều khiển điện áp (OC ghi chú để sau), USB bắt buộc + RS485/CAN/UART/SPI + LCD, gợi ý STM32/LCD, ghi chú Mic & USB Soundcard sẵn có.
- Không có thông số kỹ thuật chưa được xác nhận bị viết như sự thật chắc chắn (tất cả đều đánh dấu `TBD` / tham khảo).
- Cú pháp Markdown và Mermaid hợp lệ, không còn lỗi hiển thị.
