# Plan 22: Khởi tạo thư mục `firmware/` & bộ tài liệu kỹ thuật cho STM32F411CCU6TR

## 1. Mục tiêu
Tạo thư mục `firmware/` chứa 5 tài liệu kỹ thuật tiếng Việt (giữ nguyên thuật ngữ thanh ghi/ngoại vi tiếng Anh) dựa trên netlist đã xác minh mới nhất (`.tmp/p1/check_plan/net_21_verify.net`, 131 linh kiện active), làm nguồn tham chiếu duy nhất và chính xác tuyệt đối để sau này lập trình firmware STM32CubeIDE/HAL cho hệ thống cảm biến lực âm thanh (2 mạch ghép nối).

## 2. Quy tắc & Ràng buộc
- **Zero Hallucination:** Chỉ dùng thông số/chân/giá trị linh kiện đã xác minh ở Mục 3 bên dưới (hoặc kiểm chứng lại từ `.tmp/p1/check_plan/net_21_verify.net`). Đánh dấu rõ `TBD` / `Cần xác nhận` nếu giá trị phụ thuộc đo thực nghiệm (dải tần cộng hưởng, lực-tần số, v.v.).
- **Phạm vi tuyệt đối:** Chỉ tạo/sửa đúng các file trong `Allowed Files` của từng task. **KHÔNG** chạm bất kỳ file KiCad nào (`.kicad_sch`, `.kicad_pcb`, `.kicad_pro`, `.kicad_prl`), `README.md` gốc, hay các file `.tmp/` cũ.
- **Git safety:** Không chạy `git commit`, `git push`, `git reset --hard`, `git clean -fd`.
- **Phong cách:** Markdown tiếng Việt rõ ràng, mạch lạc, có bảng tra cứu, sơ đồ Mermaid (khi phù hợp), snippet cấu hình CubeMX/HAL/I2C register thực dụng. UTF-8 sạch.

## 3. Sự thật phần cứng đã xác minh (Ground Truth từ `.tmp/p1/check_plan/net_21_verify.net`)

### 3.1. MCU (`IC1`, sheet `/mcu/`)
- **Chip:** `STM32F411CCU6TR` (`stm32:QFN50P700X700X65-49N-D`, QFN-48 + EP pin 49 GND), Cortex-M4F tối đa 100 MHz, 256 KB Flash, 128 KB RAM.
- **Thạch anh HSE:** `Y1 = 25MHz` (`Crystal_SMD_2016-4Pin`) nối `PH0-OSC_IN (IC1.5)` & `PH0-OSC_OUT (IC1.6)` với `C3=C4=20pF`. **KHÔNG có thạch anh LSE 32.768 kHz** (vì `PC14/PC15` dùng cho LED).
- **Đề xuất Clock Tree (CubeMX):**
  - `SYSCLK = 96 MHz`: `HSE = 25 MHz`, `PLLM = 25` (`1 MHz`), `PLLN = 384` (`VCO = 384 MHz`), `PLLP = 4` (`96 MHz`), `PLLQ = 8` (`USB = 48.000 MHz` chính xác).
  - `PLLI2S` cho `fs ≈ 48 kHz` + `MCLK = 256×fs`: `PLLI2SM = 25`, `PLLI2SN = 258`, `PLLI2SR = 3` → `I2SCLK = 86.000 MHz` (`I2SDIV = 3, ODD = 1` → `fs ≈ 47.991 kHz`, sai số `-0.0186%`), hoặc cho Codec tự chạy PLL nội từ MCLK.
- **LED trạng thái (`/mcu/`, ACTIVE-LOW qua trở băng `RN1 = 4×1.5k` kéo lên `3v3_sys`, dòng ~0.87 mA/LED, tốc độ GPIO `GPIO_SPEED_FREQ_LOW` ≤2 MHz):**
  - `PC13 (IC1.2)` → `D4.K` (**LƯU Ý CẢNH BÁO:** Value trên schematic của `D4` đang ghi `LED_PC15` — bị đảo tên Value với `D2`!)
  - `PC14 (IC1.3)` → `D3.K` (Value `LED_PC14`)
  - `PC15 (IC1.4)` → `D2.K` (**LƯU Ý CẢNH BÁO:** Value trên schematic của `D2` đang ghi `LED_PC13` — bị đảo tên Value với `D4`!)
  - `RN1.1 → D2.A`, `RN1.2 → D3.A`, `RN1.3 → D4.A`, `RN1.6/7/8 → 3v3_sys`, `RN1.4/5` NC.
- **Reset & Boot:**
  - `NRST (IC1.7)`: `R8=10k` pull-up, `C10=100nF`, nút nhấn `SW1 (RESET)` kéo xuống `GND` (active-LOW).
  - `BOOT0 (IC1.44)`: `R6=100k` pull-down, `C2=100nF`, header 1.27mm `J2` (`1=BOOT0, 2=3v3_sys`) — chập bằng nhíp rồi bấm `SW1` để vào USB DFU.
  - `PB2/BOOT1 (IC1.20)`: `R9=10k` pull-down xuống `GND`.

### 3.2. Nguồn (`/power/` & `/codec/`)
- `J1` (USB-C 16P): cấp `/codec/5v` (tên net sau khi gộp ở Plan 21, trước đó là `/power/5v`), `R1=R2=5.1k` trên `CC1/CC2`, LED báo nguồn 5V `D1` qua `R29=550R`.
- `U3 (AMS1117-3.3)`: `5v → /power/3v3_ldo` → mạch Ideal Diode ORing (`Q5 SI2301`, `Q1/Q3 SS8550`) đối xứng với `J5.2 (/mcu/3v3_swd)` (`Q6 SI2301`, `Q2/Q4 SS8550`) → `/mcu/3v3_sys` (cấp MCU + Board 2 qua `J11.3`).
- `U4 (LP5907MFX-3.3)`: `5v → /codec/3v3_analog` → cấp `U2` (`LDOIN/HPVDD`, `LDO_SELECT`, `R13`) + qua `FB1 (600R@100MHz) → /codec/IOVDD` (`U2.6`, `R11/R12` pull-up `I2C1`).
- **CẢNH BÁO BRING-UP QUAN TRỌNG:** Khi chỉ cấp nguồn từ mạch nạp SWD (`J5.2`), chỉ có `/mcu/3v3_sys` (MCU + Board 2) được cấp điện. Toàn bộ `5v`, `3v3_analog`, `IOVDD`, `U2 (TLV320AIC3204)` và `U5 (LM4871M)` **MẤT NGUỒN** cho tới khi cắm USB-C 5V!

### 3.3. USB OTG FS (`J1`, `/`)
- `PA11 (IC1.32)` → `R4 (22R)` → `D-` (`J1.A7/B7`)
- `PA12 (IC1.33)` → `R3 (22R)` → `D+` (`J1.A6/B6`) + trở kéo ngoài `R5 (1.5k)` lên `3v3_sys`.
- **Lưu ý Firmware bắt buộc:**
  1. **Tắt `VBUS sensing`** trong CubeMX (`USB_OTG_FS` → `VBUS sensing = Disable`), vì `PA9` đang dùng cho `USART1_TX` trên `J10`.
  2. `R5 = 1.5k` kéo `D+` lên cố định khi cấp nguồn (ảnh hưởng soft-disconnect; có thể tháo `R5` nếu muốn dùng pull-up nội của `STM32F411` để host re-enumerate bằng phần mềm).

### 3.4. Codec `U2 (TLV320AIC3204IRHBR)` & Ampli `U5 (LM4871M)` (`/codec/`)
- **Giao tiếp điều khiển `I2C1`:**
  - `PB6 (IC1.42)` = `I2C1_SCL (AF04)` → `U2.9 (SCL/~SS)`, pull-up `R12 = 4.7k` lên `IOVDD`.
  - `PB7 (IC1.43)` = `I2C1_SDA (AF04)` → `U2.10 (SDA/MOSI)`, pull-up `R11 = 4.7k` lên `IOVDD`.
  - `U2.12 (SPI_SELECT)` kéo xuống `GND` qua `R16 = 10k` → **Địa chỉ I2C 7-bit: `0x18`** (HAL 8-bit: `0x30` ghi / `0x31` đọc).
- **Reset phần cứng Codec:**
  - `PB1 (IC1.19)` → `U2.31 (~RESET)`, pull-up `R13 = 10k` lên `3v3_analog` (active-LOW; giữ thấp ≥1 ms rồi kéo cao, đợi ≥10 ms trước khi gửi I2C).
- **Giao tiếp âm thanh `I2S2` Full-Duplex** (tất cả qua trở dập phản xạ `27R` `R18–R22`):
  - `PA6 (IC1.16)` = `I2S2_MCK (AF06)` → `R20 (27R)` → `U2.1 (MCLK)`
  - `PB13 (IC1.26)` = `I2S2_CK (AF05)` → `R21 (27R)` → `U2.2 (BCLK)`
  - `PB12 (IC1.25)` = `I2S2_WS (AF05)` → `R22 (27R)` → `U2.3 (WCLK)`
  - `PB15 (IC1.28)` = `I2S2_SD (AF05)` → `R19 (27R)` → `U2.4 (DIN/MFP1)` (MCU TX → Codec DAC)
  - `PB14 (IC1.27)` = `I2S2ext_SD (AF06)` → `R18 (27R)` → `U2.5 (DOUT/MFP2)` (Codec ADC → MCU RX)
- **Nguồn & LDO nội của `U2`:**
  - `LDO_SELECT (U2.30) = 3v3_analog`, `LDOIN/HPVDD (U2.26) = 3v3_analog`, `AVDD (U2.24)` có `C17=100nF, C18=10uF`, `DVDD (U2.29)` có `C15=100nF, C16=10uF`, `REF (U2.18)` có `C22=10uF`.
  - **BẮT BUỘC** bật LDO nội (AVDD/DVDD) theo đúng trình tự thanh ghi Page 1 Reg 1 (`0x08` disable weak AVDD connection) và Reg 2 (`0x01` enable analog blocks & LDO).
- **Đầu vào Mic `J7 (MIC_IN, PJ-320D)`:**
  - Stereo electret: `T = MIC_L → C19 (2.2uF) → IN1_L (U2.13)`, `R1 = MIC_R → C20 (2.2uF) → IN1_R (U2.14)`, `R2/S = GND`.
  - Bias: `MICBIAS (U2.19) → R17 (220R) → C21 (10uF lọc) → R14/R15 (2.2k) → MIC_R / MIC_L`.
- **Đầu ra Loa (mới — Plan 21):**
  - Chỉ dùng **`HPL (U2.25)`** → `HPL_OUT` → `U5 (LM4871M, SOIC-8)` Class AB BTL:
    - `C30 = 1uF/16V`, `R50 = R51 = 20k` → độ lợi `A_V = 2× = +6 dB` (đảo pha ở `VO1`, không đảo ở `VO2`).
    - `C31 = 1uF/16V` ở `BYPASS/+IN (U5.2/3)`, `R52 = 10k` pull-down ở `SHUTDOWN (U5.1)` (luôn bật ampli), nguồn `5v` có `C32=100nF/16V`, `C33=47uF/16V`.
    - Ngõ ra `J14 (SPEAKER_AMP_BTL, PJ-320D)`: `T = VO2 (SPK_BTL_P)`, `S/R2 = VO1 (SPK_BTL_N)`, **`R1 = NC`**, **KHÔNG ĐƯỢC NỐI `GND`** (cả 2 chân ở ~2.5V DC).
  - **`HPR (U2.27)` KHÔNG DÙNG → giữ tắt (powered DOWN)** trong firmware.
  - Đường tai nghe cũ (`J8, C23, C24, R23, R24`) đã đánh dấu `X` (DNP/no BOM/off board).
- **Nhiệt & Gain Staging:**
  - `LM4871M` gói SOIC-8 không có exposed pad → phù hợp nhất loa **8 Ω (~1 W liên tục)**.
  - Điều chỉnh biên độ/mute qua thanh ghi `TLV320AIC3204`: `DAC Vol (-63.5..+24 dB)`, `HPL Driver Gain (-6..+29 dB)`, `MicPGA (0..+47.5 dB)`, `R_in = 10k/20k/40k`. Khuyến nghị khởi động ở **`DAC = -20 dB`, `MicPGA = 0 dB`** để tránh clipping/vỡ loa khi bring-up.

### 3.5. Các Connector trên Board 1 (`/mcu/`, đều là JST-SH 4-pin 1.00mm trừ J1/J2/J7/J14)
- `J5 (SWD)`: `1=GND, 2=3v3_swd, 3=PA13(SWDIO), 4=PA14(SWCLK)` (không có chân `NRST`).
- `J11 (I2C2_EXT)` ↔ Board 2 `J21 (B1_I2C2_EXT)`: `1=PB3 (I2C2_SDA, AF09)`, `2=PB10 (I2C2_SCL, AF04)`, `3=3v3_sys`, `4=GND`.
  - **CẢNH BÁO BẮT BUỘC:** Trong CubeMX phải đặt `SYS → Debug = Serial Wire` (SWD-only, **TẮT SWO**) để giải phóng `PB3` cho `I2C2_SDA`!
- `J10 (COMM_UART)`: `1=GND, 2=3v3_sys, 3=PA9 (USART1_TX)`, `4=PA10 (USART1_RX)`.
- `J9 (LCD_SPI_1, dự phòng)`: `1=PA7 (SPI1_MOSI)`, `2=PB0`, `3=3v3_sys`, `4=GND`.
- `J13 (LCD_SPI_2, dự phòng)`: `1=PA3`, `2=PA4 (SPI1_NSS)`, `3=PA5 (SPI1_SCK)`, `4=GND`.
- `J12 (GPIO_TIM, dự phòng)`: `1=GND, 2=3v3_sys, 3=PA0 (TIM2_CH1/ADC1_IN0)`, `4=PA1 (TIM2_CH2/ADC1_IN1)`.
- Chân MCU chưa nối (free GPIOs): `PA2, PA8, PA15, PB4, PB5, PB8, PB9`.

### 3.6. Board 2 (`ui_board`, cách ly hoàn toàn, chỉ nối Board 1 qua 1 cáp `J21 ↔ J11`)
- Bus **`I2C2` (400 kHz Fast Mode)**, pull-up `R43 (SCL) = R44 (SDA) = 4.7k` nằm trên Board 2 kéo lên `UI_3V3`.
- **`U20 (MCP23008-xSO)`** (SOIC-18W, 7-bit addr **`0x20`**, HAL 8-bit `0x40`/`0x41`):
  - `A0=A1=A2=UI_GND`, `~RESET (pin 6)` kéo lên `R46=10k`, `NC (7) / INT (8) / GP7 (17)` để trống → dùng **polling**.
  - `GP0=ENC1_A`, `GP1=ENC1_B`, `GP2=ENC1_SW` (`SW20 EC11_FREQ`).
  - `GP3=ENC2_A`, `GP4=ENC2_B`, `GP5=ENC2_SW` (`SW21 EC11_AMP`).
  - Cả 6 ngõ vào đều có trở kéo lên ngoài 10k + mạch lọc RC 10k/100nF (`τ ≈ 1 ms`), tác động mức THẤP (active-LOW).
  - `GP6=OLED_RST` (có `R45=10k` pull-up + `C54=100nF`). Khởi tạo: `IODIR = 0xBF` (GP6 output, còn lại input), kéo `GP6=0` giữ 10 ms → kéo `GP6=1` đợi 10 ms trước khi init OLED.
- **`J20 (OLED 0.96" SSD1306 128×64, pad hàn 30-pin `Display:OLED-128O064D`)`**:
  - Chế độ **I2C 7-bit addr `0x3C`** (`0x78`/`0x79` 8-bit): `BS1=UI_3V3`, `BS0=BS2=CS#=SA0=UI_GND`, **`D1(pin 19)=D2(pin 20)=UI_SDA`**, `D0(pin 18)=UI_SCL`, `RES#(pin 14)=OLED_RST`, `R30=390k` trên `IREF (pin 26)`.
  - Tụ charge pump (`C40/C41=1uF/16V`, `C44/C45=4.7uF/16V` — chịu ≥16V vì VCC nội bơm lên ~7.5V). **BẮT BUỘC** gửi lệnh bật charge pump **`0x8D, 0x14`** trong chuỗi init!
- **Test Points Board 2 (`TestPoint_Pad_D1.5mm`):** `TP20=TP_GND`, `TP21=TP_3V3`, `TP22=TP_SDA`, `TP23=TP_SCL`, `TP24=TP_OLED_VCC`, `TP25=TP_OLED_RST`.

## 4. Phân chia công việc (Disjoint `Allowed Files`)

### `[P1: claude]` — Task `T1`
- **Allowed Files:**
  - `firmware/01_hardware_pinmap_cubemx.md`
  - `firmware/02_codec_audio_amp.md`
- **Nội dung yêu cầu:**
  - `01_hardware_pinmap_cubemx.md`: Bảng pinmap đầy đủ của `IC1 (STM32F411CCU6TR)` (pin 1..49), bảng connector (`J1, J2, J5, J7, J9..J14`), bảng LED `PC13..PC15` kèm cảnh báo đảo tên Value `D2`/`D4`, cấu hình Clock Tree (`SYSCLK=96MHz`, `USB=48MHz`, `PLLI2S`), checklist cấu hình CubeMX chi tiết (Serial Wire tắt SWO để giải phóng `PB3`, tắt `VBUS sensing` vì `PA9`, lưu ý `R5=1.5k` trên `PA12`, `I2S2` Full-Duplex, `I2C1`, `I2C2`, `USART1`, DMA streams khuyến nghị), và sơ đồ nguồn + cảnh báo SWD-only mất nguồn `5v`/`3v3_analog`/`IOVDD`.
  - `02_codec_audio_amp.md`: Hướng dẫn driver chi tiết cho `U2 (TLV320AIC3204IRHBR)` + `U5 (LM4871M)` + `J7 (MIC_IN)` + `J14 (SPEAKER_AMP_BTL)`: sơ đồ đường tín hiệu, địa chỉ I2C `0x18`, trình tự reset & init thanh ghi Page 0 / Page 1 đầy đủ (LDO nội, clock/PLL, audio interface I2S 16/24-bit, route `IN1_L/R` + `MICBIAS`, route **chỉ `HPL`**, tắt `HPR`, mute/unmute), công thức gain staging & an toàn nhiệt `LM4871M` SOIC-8 (8 Ω ~1 W, cảnh báo tuyệt đối không nối `GND` vào `J14`).

### `[P2: cmdc]` — Task `T2`
- **Allowed Files:**
  - `firmware/README.md`
  - `firmware/03_ui_board_oled_mcp23008.md`
  - `firmware/04_dsp_architecture_bringup.md`
- **Nội dung yêu cầu:**
  - `README.md`: Tổng quan hệ thống (kiến trúc 2 board vật lý Board 1 + Board 2, phân biệt rõ với "Mạch 2 điều khiển van" tương lai trong README gốc), bảng tóm tắt nhanh (MCU, Clock, địa chỉ I2C `0x18/0x20/0x3C`, connector, nguồn, cảnh báo quan trọng), mục lục & link tương đối tới `01..04_*.md`, cấu trúc thư mục dự án STM32CubeIDE gợi ý (`Core/`, `Drivers/`, `App/`).
  - `03_ui_board_oled_mcp23008.md`: Tài liệu driver cho Board 2 qua `I2C2` (`PB3/PB10`, 400 kHz): kết nối `J11 ↔ J21`, sơ đồ khối, chi tiết thanh ghi `MCP23008` (`0x20`, `IODIR=0xBF`, `GPIO`, `OLAT`, `GP6` reset sequence, bảng bit `GP0..GP7`), giải mã 2 encoder `EC11` (`SW20 EC11_FREQ`, `SW21 EC11_AMP`) + lọc RC 1 ms + state machine polling mỗi 2 ms, cấu hình `SSD1306` (`0x3C`, chuỗi init đầy đủ kèm `0x8D, 0x14`, ghi từng page 128 byte để không nghẽn bus khi xen kẽ đọc encoder ở 10–15 FPS), bảng Test Point `TP20..TP25` và cách chẩn đoán bằng đồng hồ/logic analyzer.
  - `04_dsp_architecture_bringup.md`: Kiến trúc firmware & DSP cho cảm biến lực âm thanh: luồng `I2S2` Full-Duplex DMA circular double-buffer (half-transfer / transfer-complete), DDS sine generator (LUT + phase accumulator + scale biên độ), xử lý thu thập & `CMSIS-DSP` FFT (`arm_rfft_fast_f32`, Hann window, parabolic interpolation tìm tần số đỉnh, ước tính biên độ/SNR/clipping), thuật toán quét tần số (sweep) & bảng hiệu chuẩn tần số → lực (`TBD`), giao thức USB CDC / USART1 debug (`0xAA 0x55` + Length + MsgType + Payload + CRC16 khớp `README.md` gốc), và checklist bring-up từng bước (nguồn → SWD/LED → `I2C1/I2C2` scan → `MCP23008`/OLED/EC11 → `TLV320AIC3204` loopback → `LM4871M` loa 8 Ω mức nhỏ → FFT/sweep → USB CDC).

## 5. Checklist nghiệm thu (4-Gate Verification)
1. **Scope:** Chỉ tồn tại đúng 5 file mới trong `firmware/` (và `.tmp/22_*`). Không file KiCad hay `README.md` gốc nào bị chỉnh sửa.
2. **Accuracy:** Mọi địa chỉ I2C (`0x18`, `0x20`, `0x3C`), chân MCU (`PA6`, `PA9/10`, `PA11/12`, `PA13/14`, `PB1`, `PB3`, `PB6/7`, `PB10`, `PB12..15`, `PC13..15`), thạch anh `25 MHz`, cảnh báo `D2/D4` đảo tên Value, `HPL`-only, `VBUS sensing Disable`, SWD-only (`PB3`), và cảnh báo SWD-only mất nguồn `5v/3v3_analog/IOVDD` đều khớp 100% với `net_21_verify.net`.
3. **Quality:** Tài liệu rõ ràng, có bảng, sơ đồ Mermaid, snippet C/thanh ghi sạch sẽ, liên kết chéo giữa `README.md` và `01..04_*.md` chính xác.
4. **Files & Encoding:** Đọc kiểm tra file không rỗng, UTF-8 sạch, không lỗi ký tự.
