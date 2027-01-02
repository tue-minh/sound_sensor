# Báo cáo thực hiện Plan 22: Khởi tạo thư mục `firmware/` & bộ tài liệu kỹ thuật STM32F411CCU6TR

- **Kế hoạch gốc:** `.tmp/22_firmware_docs_setup.md`
- **Channel:** `sound_sensor`
- **Ngày hoàn tất:** 2027-01-02

## 1. Phân công P1 / P2 & Thay đổi chính

| Vai trò | Terminal | Task | File phụ trách |
| :--- | :--- | :--- | :--- |
| **P1** | `claude` | `T1` | `firmware/01_hardware_pinmap_cubemx.md`, `firmware/02_codec_audio_amp.md` |
| **P2** | `cmdc` | `T2` | `firmware/README.md`, `firmware/03_ui_board_oled_mcp23008.md`, `firmware/04_dsp_architecture_bringup.md` |
| **Orchestrator** | Antigravity | Cross-verify & polish | Đối chiếu chéo 4-gate, bổ sung 2 ghi chú chéo (0.56 W HPL clipping trong `README.md` dòng 163; bẫy circular full-duplex HAL V1.24.1 trong `04_dsp_architecture_bringup.md` dòng 147), lập changelog này |

## 2. Danh sách file đã tạo

1. **`firmware/README.md`** (~18.4 KB, 239 dòng) — Tổng quan hệ thống 2 board vật lý (Board 1 MCU + codec + ampli vs Board 2 UI daughterboard, phân biệt rõ với "Mạch 2 điều khiển van" tương lai trong `README.md` gốc), sơ đồ Mermaid, bảng tra cứu nhanh (MCU, clock `25 MHz -> 96 MHz / USB 48 MHz`, I2C `0x18 / 0x20 / 0x3C`, connector, nguồn), 13 cảnh báo quan trọng (bao gồm giới hạn ~0.56 W do HPL clipping), mục lục link tương đối, và cấu trúc thư mục STM32CubeIDE gợi ý (`Core/`, `Drivers/`, `App/`).
2. **`firmware/01_hardware_pinmap_cubemx.md`** (17,259 B, 370 dòng) — Pinmap đầy đủ `IC1 (STM32F411CCU6TR)` chân 1..49, bảng connector (`J1, J2, J5, J7, J9..J14`), bảng LED `PC13..PC15` kèm cảnh báo đảo tên Value `D2`/`D4`, Clock Tree (`SYSCLK = 96 MHz`, `USB = 48 MHz`, `PLLI2S`), checklist cấu hình CubeMX (Serial Wire tắt SWO giải phóng `PB3`, tắt `VBUS sensing` vì `PA9`, lưu ý `R5 = 1.5k`, `I2S2` Full-Duplex, `I2C1`, `I2C2`, `USART1`, DMA streams), sơ đồ nguồn & cảnh báo SWD-only mất nguồn `5v/3v3_analog/IOVDD/U2/U5`.
3. **`firmware/02_codec_audio_amp.md`** (21,562 B, 523 dòng) — Driver `U2 (TLV320AIC3204IRHBR, I2C1 0x18)` + `U5 (LM4871M)` + `J7 (MIC_IN)` + `J14 (SPEAKER_AMP_BTL)`: sơ đồ đường tín hiệu Mermaid, chuỗi reset `PB1`, bảng thanh ghi & code C init Page 0/1 (kiểm chứng theo TI SLAA557/SLOS602E, common mode `0.75 V` bắt buộc khi `AVDD < 1.8 V`, route chỉ `HPL`, tắt `HPR`), lưu ý swap half-word 24-bit & bẫy circular full-duplex HAL V1.24.1 (mục 6.2), gain staging & giới hạn công suất ~0.56 W HPL clipping / nhiệt SOIC-8 (~1 W max ampli).
4. **`firmware/03_ui_board_oled_mcp23008.md`** (28,841 B, 585 dòng) — Driver Board 2 qua `I2C2 (PB3/PB10, 400 kHz, R43/R44 = 4.7k trên Board 2)`: sơ đồ kết nối `J11 <-> J21`, bảng thanh ghi & bit `GP0..GP7` của `U20 (MCP23008, 0x20, IODIR=0xBF, GP6 reset 10ms/10ms)`, giải mã 2 encoder `EC11` (`SW20 EC11_FREQ`, `SW21 EC11_AMP`, RC 10k/100nF `τ≈1ms`, polling 2 ms + state machine C), init `SSD1306 (0x3C, BS1=UI_3V3, D1=D2=UI_SDA, R30=390k, 0x8D 0x14, tụ ≥16V)` + chiến lược cập nhật theo page 10–15 FPS, và bảng debug `TP20..TP25`.
5. **`firmware/04_dsp_architecture_bringup.md`** (~32.3 KB, 570 dòng) — Kiến trúc DSP & bring-up: `I2S2` Full-Duplex DMA circular double-buffer (đã bổ sung lưu ý/link mục 6.2 của doc 02 về bẫy callback circular HAL V1.24.1), DDS sine generator (LUT 256 + phase accumulator 32-bit), `CMSIS-DSP` FFT (`arm_rfft_fast_f32`, cửa sổ Hann, nội suy parabol, SNR/clipping), khung sweep & hiệu chuẩn lực (`TBD`), giao thức frame `0xAA 0x55` + `CRC16-CCITT-FALSE` khớp `README.md` gốc cho USB CDC / USART1, và checklist bring-up 8 bước.

## 3. Kiểm tra nghiệm thu (4-Gate Verification)

- **Gate 1 — Scope:** `git status --porcelain` xác nhận chỉ có đúng 5 file mới trong `firmware/` (không file KiCad `.kicad_sch`/`.kicad_pcb`/`.kicad_pro` hay `README.md` gốc nào bị agent chỉnh sửa; file `.commandcode/taste/taste.md` là bộ nhớ tự động của `cmdc`). `EXTRA_FILES: []`.
- **Gate 2 — Accuracy:** Script Python kiểm tra 25/25 hằng số ground-truth từ `.tmp/p1/check_plan/net_21_verify.net` đều **PASS** (`STM32F411CCU6TR`, `25 MHz`, `96 MHz`, `48 MHz`, `0x18`, `0x20`, `0x3C`, `PB3`, `PB10`, `PB6/PB7`, `PA6`, `PB12..15`, `PB1`, cảnh báo đảo Value `D2`/`D4`, tắt `VBUS sensing`, `R5=1.5k`, `HPL`-only / tắt `HPR`, `J14` BTL không GND, `0x8D 0x14`, `IODIR=0xBF`, `D1=D2=UI_SDA`, `R30=390k`, `0xAA 0x55`, `TP20..TP25`). `claude` cũng xác nhận biên dịch C snippet không warning với `arm-none-eabi-gcc -Wall -Wextra` và HAL V1.24.1.
- **Gate 3 — Quality:** Tài liệu tiếng Việt rõ ràng, thuật ngữ ngoại vi/thanh ghi tiếng Anh chính xác, có bảng tra cứu, sơ đồ Mermaid, snippet C thực dụng, liên kết tương đối hợp lệ (`ALL_RELATIVE_LINKS_OK: True`).
- **Gate 4 — Encoding:** Cả 5 file đều UTF-8 sạch (`BOM=False`, `U+FFFD=0`).

## 4. Điểm vượt trội & Lưu ý cần biết trước khi code firmware

1. **Common mode codec = `0.75 V` (`P1_R10 = 0x63`):** Vì dùng LDO nội của `TLV320AIC3204` (`AVDD ≤ 1.77 V < 1.8 V`), TI SLAA557 bắt buộc chọn CM = `0.75 V` (full-scale ADC/DAC = `0.375 Vrms`, `MICBIAS = 2.075 V`).
2. **Công suất thực tế loa 8 Ω ≈ `0.56 W`:** Với `R51 = 20 kΩ` hiện tại, HPL clipping giới hạn công suất trước trần ~1 W của `LM4871M`. Chỉ cần đổi `R51 ≈ 27 kΩ` nếu đo thực tế thấy thiếu âm lượng.
3. **Bẫy callback circular `I2S2` full-duplex (HAL V1.24.1):** Gắn callback trực tiếp lên RX DMA thay vì `HAL_I2SEx_TxRxCpltCallback()` (xem `02_codec_audio_amp.md` mục 6.2).
4. **Cấp nguồn chỉ bằng SWD (`J5.2`):** Giữ `PB1` LOW và chưa khởi động `I2S2`/`I2C1` để tránh bơm dòng vào codec đang mất nguồn.
5. **Bước tiếp theo:** Khởi tạo project STM32CubeIDE theo `01_hardware_pinmap_cubemx.md` và chạy bring-up tuần tự 8 bước theo `04_dsp_architecture_bringup.md` (chưa chạy trên phần cứng thật).
