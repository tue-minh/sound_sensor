# Edit Log 01: Dàn ý thiết kế hệ thống cảm biến lực dùng âm thanh (`README.md`)

## 1. Tóm tắt thay đổi
- Thực thi bằng **`claude-code` Level 1 (`--model sonnet --effort high`)** — `session_id`: `b5178b21-9f3d-448a-8964-191d3b93b6c3`.
- Không sử dụng `command-code` / `cmdc`.
- Đã cập nhật toàn bộ dàn ý kỹ thuật 8 mục bằng tiếng Việt vào `README.md` theo kế hoạch khóa phạm vi `.tmp/01_sound_sensor_readme_outline.md`, tuân thủ Luồng A, phạm vi bỏ qua OC ở giai đoạn 1, đánh dấu rõ `TBD` / `Cần xác nhận` / `Tham khảo` cho mọi thông số chưa đo đạc.

## 2. Danh sách file đã sửa
- `README.md` (+374 / -1 dòng):
  1. Tổng quan & nguyên lý cảm biến lực dùng âm thanh (lưu ý nguyên lý quét tần số cộng hưởng).
  2. Kiến trúc hệ thống & Luồng A (sơ đồ khối Mermaid `flowchart LR`, bảng 7 chặng tín hiệu, bảng phân tích 3 phương án A/B/C ghép USB Soundcard).
  3. Đề xuất linh kiện cốt lõi (so sánh `STM32G474RET6` vs `STM32F407VET6`, Function Generator DAC nội vs DDS `AD9833`, LCD TFT SPI `ILI9341`/`ST7789` vs OLED `I2C`/`SPI`, checklist Mic & USB Soundcard đã có sẵn).
  4. Thiết kế phần cứng Mạch 1 (`STM32 #1`).
  5. Thiết kế phần cứng Mạch 2 (`STM32 #2`, dự phòng header OC không lắp).
  6. Kiến trúc giao tiếp đa chuẩn (USB FS bắt buộc, CAN/FDCAN, RS485, UART, SPI, LCD SPI/I2C) + cấu trúc frame có `CRC16`.
  7. Kiến trúc Firmware cho 2 STM32 (DDS LUT, FFT CMSIS-DSP, USB CDC, nhận lệnh đa kênh nhưng 1 nguồn có quyền tại 1 thời điểm, fail-safe).
  8. Lộ trình triển khai GĐ1→GĐ5 kèm tiêu chí nghiệm thu và checklist 12 mục `TBD` trước khi vẽ schematic.

## 3. Lệnh kiểm tra & kết quả thực tế
- `git status --porcelain`:
  - ` M README.md`
  - `?? .tmp/`
- `git diff --stat`:
  - `README.md | 375 +++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++-`
  - `1 file changed, 374 insertions(+), 1 deletion(-)`
- Kết quả **4-Gate Verification**:
  - **Scope:** ĐẠT (chỉ sửa duy nhất `README.md`, không commit/push/reset/clean).
  - **Accuracy:** ĐẠT (khớp toàn bộ yêu cầu người dùng, không bịa thông số chưa xác nhận).
  - **Quality:** ĐẠT (Markdown phẳng, súc tích, sơ đồ Mermaid `flowchart LR` hợp lệ).
  - **Checklist:** ĐẠT (đủ 8 mục kỹ thuật).

## 4. Lưu ý / đề xuất / bước tiếp theo
Cần chốt 3 rủi ro kỹ thuật mà `claude-code` đã phát hiện trước khi bắt đầu vẽ schematic:
1. **Cách ghép USB Soundcard:** USB Soundcard cần **USB Host** để hoạt động. `STM32G474RET6` chỉ có USB Device; `STM32F407VET6` có USB Host. Cần chốt phương án A (qua PC + loopback), B (`STM32F407` làm USB Host Audio), hoặc C dự phòng (`DAC -> Amplifier -> Loa`).
2. **Quét tần số thay vì phát 1 tần số cố định:** Nếu khoang silicon đáp ứng tuyến tính, sóng phản xạ của một sine cố định vẫn giữ nguyên tần số (chỉ đổi biên độ/pha); đại lượng dịch chuyển theo lực là **tần số cộng hưởng** → nên khảo sát bằng quét tần số ở GĐ1.
3. **Loại van điện từ:** Xác nhận van có ngõ vào điện áp (tích hợp driver) hay chỉ là cuộn coil (cần tầng công suất PWM/điều khiển dòng + diode dập xung).
- **Bước tiếp theo đề xuất:** Bắt đầu **GĐ1** bằng PC + USB Soundcard + Amplifier + Mic hiện có để đo đáp ứng âm học theo lực, hoàn thành checklist 12 mục `TBD` trong Mục 8.2 của `README.md`, sau đó mới chốt mã STM32 và vẽ schematic.
- Nên mở preview `README.md` trong trình xem Markdown (VS Code/GitHub) để kiểm tra hiển thị trực quan sơ đồ Mermaid.
