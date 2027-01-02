# Firmware — Cảm biến lực âm thanh (STM32F411CCU6TR, 2 board vật lý)

> **Nguồn tham chiếu phần cứng:** netlist đã xác minh `.tmp/p1/check_plan/net_21_verify.net` (131 linh kiện active)
> và kế hoạch `.tmp/22_firmware_docs_setup.md`.
> **Quy ước:** `TBD` / `Cần xác nhận` = giá trị chưa chốt hoặc phụ thuộc đo thực nghiệm; `Tham khảo` = giá trị điển hình theo tài liệu hãng, cần đối chiếu datasheet khi triển khai.

## Mục lục

1. [Tổng quan hệ thống](#1-tổng-quan-hệ-thống)
2. [Phân biệt với "Mạch 2 điều khiển van" trong README gốc](#2-phân-biệt-với-mạch-2-điều-khiển-van-trong-readme-gốc)
3. [Bảng tóm tắt nhanh](#3-bảng-tóm-tắt-nhanh)
4. [Cảnh báo bắt buộc khi bring-up](#4-cảnh-báo-bắt-buộc-khi-bring-up)
5. [Mục lục tài liệu chi tiết](#5-mục-lục-tài-liệu-chi-tiết)
6. [Cấu trúc thư mục STM32CubeIDE đề xuất](#6-cấu-trúc-thư-mục-stm32cubeide-đề-xuất)
7. [Quy ước lập trình & kiểm chứng](#7-quy-ước-lập-trình--kiểm-chứng)

---

## 1. Tổng quan hệ thống

Phần cứng hiện tại của dự án gồm **2 board vật lý** nối với nhau bằng **duy nhất 1 cáp JST-SH 4-pin** (`J11` trên Board 1 ↔ `J21` trên Board 2):

| Board | Vai trò | Linh kiện chính |
|---|---|---|
| **Board 1** (board mẹ) | MCU + audio codec + ampli loa + nguồn + USB | `IC1` `STM32F411CCU6TR`, `U2` `TLV320AIC3204IRHBR`, `U5` `LM4871M` (BTL class-AB), `U3` `AMS1117-3.3`, `U4` `LP5907MFX-3.3`, `J1` USB-C 16P, `J7` `MIC_IN`, `J14` `SPEAKER_AMP_BTL`, `J5` SWD, `J10` UART, `J11` `I2C2_EXT` |
| **Board 2** (`ui_board`, board giao diện) | OLED + mở rộng GPIO I2C + 2 encoder quay 2 nút nhấn + test point | `J20` OLED 0.96" `SSD1306` 128×64 (30-pin solder pad), `U20` `MCP23008-xSO` (SOIC-18W), `SW20` `EC11_FREQ`, `SW21` `EC11_AMP`, `J21` `B1_I2C2_EXT`, `TP20..TP25` |

**Board 2 KHÔNG có vi điều khiển.** Mọi tương tác với Board 2 đi qua bus **I2C2** của `IC1`:
`PB3` (`I2C2_SDA`, AF09) và `PB10` (`I2C2_SCL`, AF04), tốc độ **400 kHz Fast Mode**.
Trên bus này có 2 địa chỉ I2C 7-bit: **`0x20`** (`MCP23008`) và **`0x3C`** (`SSD1306`).
Hai điện trở kéo lên `R43` (SCL) = `R44` (SDA) = **4.7 kΩ** nằm **trên Board 2**, kéo lên `UI_3V3`.

```mermaid
flowchart LR
    subgraph B1["Board 1 - MCU + Audio"]
        MCU["IC1 STM32F411CCU6TR<br/>Cortex-M4F 100 MHz max<br/>256 KB Flash / 128 KB RAM"]
        CODEC["U2 TLV320AIC3204<br/>I2C1 0x18<br/>I2S2 Full-Duplex"]
        AMP["U5 LM4871M<br/>BTL class-AB"]
        USB["J1 USB-C<br/>5V + USB FS Device (PA11/PA12)"]
        SWD["J5 SWD<br/>PA13 / PA14"]
        UART["J10 USART1<br/>PA9 TX / PA10 RX"]
        MIC["J7 MIC_IN"]
        SPK["J14 SPEAKER_AMP_BTL"]
        PWR["U3 AMS1117-3.3 + U4 LP5907<br/>5v -> 3v3_ldo / 3v3_analog -> IOVDD"]
    end

    subgraph B2["Board 2 - UI daughterboard (khong co MCU)"]
        MCP["U20 MCP23008<br/>I2C 0x20"]
        OLED["J20 SSD1306 128x64<br/>I2C 0x3C"]
        ENC["SW20 EC11_FREQ + SW21 EC11_AMP<br/>RC 10k/100nF"]
        TP["TP20..TP25<br/>Test points"]
    end

    USB --> PWR
    USB <-->|"USB FS"| MCU
    SWD --- MCU
    UART --- MCU
    MIC --> CODEC
    MCU <-->|"I2C1 PB6/PB7"| CODEC
    MCU <-->|"I2S2 PB12/13/14/15 + PA6"| CODEC
    CODEC -->|"HPL only"| AMP
    AMP --> SPK
    MCU <-->|"I2C2 PB3/PB10 (J11)"| CABLE["1 cap JST-SH 4P<br/>J11 <-> J21"]
    CABLE --> MCP
    CABLE --> OLED
    MCP --- ENC
    MCP -->|"GP6 = OLED_RST"| OLED
    TP -.-> MCP
    TP -.-> OLED
```

Luồng tín hiệu âm thanh (phục vụ cảm biến lực): `IC1` tạo sin số (DDS) → `I2S2_SD` → `U2` DAC → `HPL` → `U5` LM4871M BTL → loa 8 Ω (qua `J14`) → khoang silicon → micro (qua `J7`) → `U2` ADC → `I2S2ext_SD` → `IC1` thu mẫu/FFT → hiển thị OLED + gửi PC qua USB CDC.

---

## 2. Phân biệt với "Mạch 2 điều khiển van" trong README gốc

Trong [README.md](../README.md) ở thư mục gốc, "**Mạch 2**" là **board điều khiển van tương lai** (STM32 #2, CAN/RS485, DAC + op-amp → van điện từ tuyến tính) — **chưa được vẽ và chưa tồn tại vật lý**.

Trong bộ tài liệu `firmware/` này:

| Thuật ngữ | Ý nghĩa |
|---|---|
| **Board 1** | Board mẹ hiện tại: `STM32F411CCU6TR` + codec + ampli + nguồn + USB |
| **Board 2** | Board giao diện (`ui_board`) hiện tại: OLED + `MCP23008` + 2× `EC11` + test point, **không có MCU** |
| **Mạch 2 (tương lai)** | Board điều khiển van trong README gốc — chưa có; chỉ dành cho `MsgType 0x04` (lệnh điều khiển van, dự phòng) |

Vì vậy các tài liệu trong thư mục này chỉ mô tả **một MCU duy nhất (`IC1`)** điều khiển đồng thời audio (Board 1) và UI qua I2C2 (Board 2).

---

## 3. Bảng tóm tắt nhanh

### 3.1. MCU & Clock

| Hạng mục | Giá trị đã xác minh | Ghi chú |
|---|---|---|
| MCU | `STM32F411CCU6TR`, QFN-48 + exposed pad (pin 49 = `GND`) | Cortex-M4F, tối đa 100 MHz, 256 KB Flash, 128 KB RAM |
| HSE | `Y1 = 25 MHz`, `C3 = C4 = 20 pF` | `PH0-OSC_IN (IC1.5)` / `PH0-OSC_OUT (IC1.6)` |
| LSE 32.768 kHz | **Không có** | `PC14/PC15` đã dùng cho LED |
| SYSCLK | **96 MHz** | `HSE 25 MHz`, `PLLM=25`, `PLLN=384`, `PLLP=4`, `PLLQ=8` |
| USB clock | **48.000 MHz** | `PLLQ = 8` (đúng cho USB OTG FS) |
| PLLI2S (cho I2S2) | `PLLI2SM=25`, `PLLI2SN=258`, `PLLI2SR=3` → `86.000 MHz`; `I2SDIV=3`, `ODD=1` | `fs ≈ 47.991 kHz` (sai số `-0.0186%`), `MCLK = 256×fs`; **hoặc** để codec tự chạy PLL nội từ `MCLK` |
| LED trạng thái | `PC13`, `PC14`, `PC15` — **active-LOW** qua trở băng `RN1 = 4×1.5 kΩ` kéo lên `3v3_sys` | Dòng ~0.87 mA/LED, cấu hình `GPIO_SPEED_FREQ_LOW` (≤ 2 MHz) |
| BOOT0 | `IC1.44`, `R6 = 100 kΩ` pull-down, `C2 = 100 nF`, header `J2` (`1=BOOT0, 2=3v3_sys`) | Chập `J2` bằng nhíp rồi bấm `SW1` để vào USB DFU |
| NRST | `IC1.7`, `R8 = 10 kΩ` pull-up, `C10 = 100 nF`, `SW1` kéo xuống `GND` | Active-LOW |

### 3.2. Địa chỉ I2C

| Bus | Chân MCU | Thiết bị | Địa chỉ 7-bit | Địa chỉ HAL 8-bit | Pull-up |
|---|---|---|---|---|---|
| **I2C1** | `PB6` SCL / `PB7` SDA (`AF04`) | `U2` `TLV320AIC3204` | **`0x18`** (`SPI_SELECT` kéo xuống GND qua `R16 = 10 kΩ`) | ghi `0x30` / đọc `0x31` | `R11 = R12 = 4.7 kΩ` lên `IOVDD` |
| **I2C2** | `PB3` SDA (`AF09`) / `PB10` SCL (`AF04`) | `U20` `MCP23008-xSO` | **`0x20`** (`A0=A1=A2=UI_GND`) | ghi `0x40` / đọc `0x41` | `R43` (SCL) = `R44` (SDA) = **4.7 kΩ**, nằm trên Board 2, kéo lên `UI_3V3` |
| **I2C2** | (như trên) | `J20` OLED `SSD1306` | **`0x3C`** (`BS1 = UI_3V3`, `SA0 = UI_GND`) | ghi `0x78` / đọc `0x79` | (dùng chung pull-up I2C2 của Board 2) |

### 3.3. Connector

| Connector | Vị trí | Chân | Ghi chú |
|---|---|---|---|
| `J1` | Board 1 | USB-C 16P | `5v`, `CC1/CC2` qua `R1 = R2 = 5.1 kΩ`, `D-` qua `R4 = 22 Ω`, `D+` qua `R3 = 22 Ω` + `R5 = 1.5 kΩ` kéo lên `3v3_sys`; LED 5V `D1` + `R29 = 550 Ω` |
| `J2` | Board 1 | 1.27 mm: `1=BOOT0`, `2=3v3_sys` | BOOT jumper / USB DFU |
| `J5` | Board 1 | JST-SH 4P (SWD): `1=GND`, `2=3v3_swd`, `3=PA13 (SWDIO)`, `4=PA14 (SWCLK)` | **Không có chân `NRST`** |
| `J7` | Board 1 | `MIC_IN` PJ-320D | `T = MIC_L → C19 (2.2 µF) → IN1_L (U2.13)`; `R1 = MIC_R → C20 (2.2 µF) → IN1_R (U2.14)`; `R2/S = GND`; bias `MICBIAS → R17 220 Ω → C21 10 µF → R14/R15 2.2 kΩ` |
| `J9` | Board 1 | `LCD_SPI_1` (dự phòng): `1=PA7 (SPI1_MOSI)`, `2=PB0`, `3=3v3_sys`, `4=GND` | Chưa dùng trong firmware giai đoạn này |
| `J10` | Board 1 | `COMM_UART`: `1=GND`, `2=3v3_sys`, `3=PA9 (USART1_TX)`, `4=PA10 (USART1_RX)` | Debug UART |
| `J11` | Board 1 | `I2C2_EXT`: `1=PB3 (I2C2_SDA)`, `2=PB10 (I2C2_SCL)`, `3=3v3_sys`, `4=GND` | Nối thẳng 1-1 tới `J21` |
| `J12` | Board 1 | `GPIO_TIM` (dự phòng): `1=GND`, `2=3v3_sys`, `3=PA0 (TIM2_CH1/ADC1_IN0)`, `4=PA1 (TIM2_CH2/ADC1_IN1)` | Chưa dùng |
| `J13` | Board 1 | `LCD_SPI_2` (dự phòng): `1=PA3`, `2=PA4 (SPI1_NSS)`, `3=PA5 (SPI1_SCK)`, `4=GND` | Chưa dùng |
| `J14` | Board 1 | `SPEAKER_AMP_BTL` PJ-320D | `T = VO2 (SPK_BTL_P)`, `S/R2 = VO1 (SPK_BTL_N)`, **`R1 = NC`** — **TUYỆT ĐỐI KHÔNG nối `GND`** |
| `J20` | Board 2 | OLED-128O064D, 30-pin solder pad (`Display:OLED-128O064D`) | I2C `0x3C`; `BS1 = UI_3V3`; `D0 (pin 18) = UI_SCL`; `D1 (pin 19) = D2 (pin 20) = UI_SDA`; `RES# (pin 14) = OLED_RST`; `R30 = 390 kΩ` trên `IREF (pin 26)` |
| `J21` | Board 2 | `B1_I2C2_EXT` JST-SH 4P: `1=UI_SDA`, `2=UI_SCL`, `3=UI_3V3`, `4=UI_GND`, `MP = UI_GND` | Nối 1-1 với `J11` |

Chân MCU còn trống: `PA2, PA8, PA15, PB4, PB5, PB8, PB9`.

### 3.4. Nguồn

| Rail | Nguồn | Cấp cho | Ghi chú |
|---|---|---|---|
| `5v` (`/codec/5v` sau khi gộp ở Plan 21) | `J1` USB-C VBUS | `U3` AMS1117-3.3, `U4` LP5907MFX-3.3, `U5` LM4871M (`C32 = 100 nF/16V`, `C33 = 47 µF/16V`) | LED báo nguồn `D1` qua `R29 = 550 Ω` |
| `3v3_ldo` (`/power/3v3_ldo`) | `U3` AMS1117-3.3 từ `5v` | Mạch ORing ideal diode (`Q5 SI2301`, `Q1/Q3 SS8550`) | — |
| `3v3_swd` (`/mcu/3v3_swd`) | `J5.2` | Mạch ORing ideal diode (`Q6 SI2301`, `Q2/Q4 SS8550`) | Dùng khi cấp nguồn từ mạch nạp SWD |
| `3v3_sys` (`/mcu/3v3_sys`) | Ngõ ra ORing `3v3_ldo` / `3v3_swd` | `IC1` (`VBAT, VDD_1..3, VDDA/VREF+`), `J10.2`, `J11.3` (→ `UI_3V3` qua `J21.3`), `J12.2`, `J2.2`, `J9.3` | Board 2 chỉ được cấp từ rail này |
| `3v3_analog` (`/codec/3v3_analog`) | `U4` LP5907MFX-3.3 từ `5v` | `U2` (`LDOIN/HPVDD`, `LDO_SELECT`, `R13 = 10 kΩ` pull-up `~RESET`) | — |
| `IOVDD` (`/codec/IOVDD`) | `3v3_analog` qua `FB1` (`600 Ω @ 100 MHz`) | `U2.6`, pull-up `R11/R12 = 4.7 kΩ` cho I2C1 | — |
| `UI_3V3` / `UI_GND` | Local net trên `ui_board`; chỉ nối ra ngoài qua `J21.3` / `J21.4+MP` | Toàn bộ `ui_board` | Cách ly hoàn toàn với Board 1 ngoài 1 cáp `J11 ↔ J21` |

### 3.5. Cảnh báo quan trọng (tóm tắt)

| # | Cảnh báo | Chi tiết |
|---|---|---|
| 1 | **`D2` / `D4` bị đảo tên Value** | `PC13 (IC1.2) → D4.K` nhưng Value của `D4` ghi `LED_PC15`; `PC15 (IC1.4) → D2.K` nhưng Value của `D2` ghi `LED_PC13`. Firmware phải dùng đúng chân MCU (`PC13/PC14/PC15`), **không** dựa vào tên Value LED. |
| 2 | **`PB3` chỉ dùng được khi SWD-only** | Trong CubeMX phải đặt `SYS → Debug = Serial Wire` (**TẮT SWO**) để giải phóng `PB3` cho `I2C2_SDA (AF09)`. |
| 3 | **Tắt `VBUS sensing`** | `USB_OTG_FS → VBUS sensing = Disable`, vì `PA9` đang dùng cho `USART1_TX` trên `J10`. |
| 4 | **`R5 = 1.5 kΩ` kéo `D+` cố định** | Ảnh hưởng soft-disconnect; có thể tháo `R5` nếu muốn dùng pull-up nội của STM32F411 để host re-enumerate bằng phần mềm. |
| 5 | **Cấp nguồn chỉ từ SWD (`J5.2`) thì codec/ampli mất nguồn** | Chỉ có `3v3_sys` (MCU + Board 2) hoạt động; `5v`, `3v3_analog`, `IOVDD`, `U2 (TLV320AIC3204)` và `U5 (LM4871M)` chưa có điện cho tới khi cắm USB-C 5V. |
| 6 | **`J14` là ngõ ra BTL — không bao giờ nối `GND`** | `T = VO2`, `S/R2 = VO1`, cả hai chân ở ~2.5 V DC; `R1 = NC`. Nối đất bất kỳ chân nào sẽ chập ngõ ra. |
| 7 | **Chỉ dùng `HPL`, `HPR` để tắt** | `HPL (U2.25) → U5`; `HPR (U2.27)` không dùng → giữ powered-down trong firmware. |
| 8 | **Không có thạch anh LSE 32.768 kHz** | `PC14/PC15` là LED; RTC nếu cần phải dùng LSI hoặc `TBD`. |
| 9 | **Reset codec `PB1` active-LOW** | Giữ thấp ≥ 1 ms rồi kéo cao, đợi ≥ 10 ms trước khi gửi I2C. Bắt buộc bật LDO nội của `U2` (Page 1 Reg 1 `0x08`, Reg 2 `0x01`) theo tài liệu 02. |
| 10 | **MCP23008 chỉ polling** | `INT (pin 8)`, `GP7 (pin 17)`, `NC (pin 7)` để trống/no_connect; khởi tạo `IODIR = 0xBF` (GP6 output, GP0..GP5 input). |
| 11 | **SSD1306 bắt buộc gửi charge pump `0x8D, 0x14`** | Nếu thiếu, `VCC` nội không bơm (~7.2–7.5 V) → màn không sáng. Tụ `C40/C41 = 1 µF/16V`, `C44/C45 = 4.7 µF/16V` đều chịu ≥ 16 V. `D1 (pin 19)` và `D2 (pin 20)` bắt buộc nối chung `UI_SDA` để OLED ACK. |
| 12 | **Pull-up I2C2 nằm trên Board 2** | Không cắm cáp `J11 ↔ J21` thì `PB3/PB10` không có pull-up (bus nổi) → quét I2C2 thất bại. Khi cắm phải đúng thứ tự 1-1 (`J11.1 = SDA ↔ J21.1 = UI_SDA`, `J11.2 = SCL ↔ J21.2 = UI_SCL`, `J11.3 = 3v3_sys ↔ J21.3 = UI_3V3`, `J11.4 = GND ↔ J21.4 = UI_GND`). |
| 13 | **Nhiệt & công suất ampli** | `LM4871M` gói SOIC-8 không có exposed pad → giới hạn trên ampli phù hợp nhất loa **8 Ω (~1 W liên tục)**. Với mạch hiện tại (`R51 = 20 kΩ`, HPL CM 1.5 V), trần lý thuyết bị **HPL clipping giới hạn ở khoảng 0.56 W** (muốn gần 1 W cần đổi phần cứng `R51 ≈ 27 kΩ`, xem [02_codec_audio_amp.md](./02_codec_audio_amp.md)). Khởi động ở `DAC = -20 dB`, `MicPGA = 0 dB` để tránh clipping/vỡ loa. |

---

## 4. Cảnh báo bắt buộc khi bring-up

- **Luôn cắm USB-C 5V** khi cần kiểm tra codec/ampli; nguồn SWD đơn lẻ không cấp cho `/codec/5v`, `3v3_analog`, `IOVDD`.
- **Không chạm/nối `GND` vào `J14`** (BTL). Dùng loa 8 Ω hoặc điện trở tải 8 Ω nối giữa `T` và `S/R2`.
- **Đặt `SYS → Debug = Serial Wire`, tắt SWO** trước khi sinh code (giải phóng `PB3`).
- **Tắt `VBUS sensing`** trong CubeMX (vì `PA9 = USART1_TX`).
- **Kiểm tra `TP21 – TP20 = 3.3 V` trên Board 2** trước khi quét I2C2; `TP24 – TP20 ≈ 7.2–7.5 V` sau khi bật charge pump OLED.
- Nếu nạp bằng SWD mà không cắm USB-C, chỉ LED + OLED + encoder (Board 2) hoạt động; I2C1/codec sẽ **không ACK**.

---

## 5. Mục lục tài liệu chi tiết

| # | Tài liệu | Nội dung chính |
|---|---|---|
| 01 | [01_hardware_pinmap_cubemx.md](./01_hardware_pinmap_cubemx.md) | Bảng pinmap đầy đủ `IC1` (pin 1..49), connector, LED + cảnh báo đảo tên `D2/D4`, Clock Tree, checklist cấu hình CubeMX (SWD-only, VBUS sensing off, I2S2 Full-Duplex, I2C1/I2C2, USART1, DMA), sơ đồ nguồn |
| 02 | [02_codec_audio_amp.md](./02_codec_audio_amp.md) | Driver `U2 TLV320AIC3204` + `U5 LM4871M` + `J7 MIC_IN` + `J14 SPEAKER_AMP_BTL`: địa chỉ `0x18`, trình tự reset/init thanh ghi Page 0/1, route `IN1_L/R`, `MICBIAS`, `HPL`-only, gain staging & an toàn nhiệt |
| 03 | [03_ui_board_oled_mcp23008.md](./03_ui_board_oled_mcp23008.md) | Board 2 qua I2C2 (`PB3/PB10`, 400 kHz), `MCP23008` `0x20`, 2 encoder `EC11`, `SSD1306` `0x3C`, test point `TP20..TP25` |
| 04 | [04_dsp_architecture_bringup.md](./04_dsp_architecture_bringup.md) | Kiến trúc I2S2 Full-Duplex DMA double-buffer, DDS sine generator, CMSIS-DSP FFT + tìm đỉnh, quét tần số & hiệu chuẩn (`TBD`), giao thức USB CDC / `USART1` (`0xAA 0x55` … CRC16), checklist bring-up từng bước |

---

## 6. Cấu trúc thư mục STM32CubeIDE đề xuất

Đây là **gợi ý tổ chức** cho project CubeIDE (chưa tạo trong repo; tên thư mục có thể điều chỉnh):

```text
sound_sensor/
├── README.md                         # Tài liệu gốc dự án (không sửa)
├── firmware/                         # Bộ tài liệu này
│   ├── README.md
│   ├── 01_hardware_pinmap_cubemx.md
│   ├── 02_codec_audio_amp.md
│   ├── 03_ui_board_oled_mcp23008.md
│   └── 04_dsp_architecture_bringup.md
└── fw_cubeide/                       # Project STM32CubeIDE (đề xuất)
    ├── .project / .cproject / *.ioc
    ├── Core/
    │   ├── Inc/   (main.h, stm32f4xx_hal_conf.h, stm32f4xx_it.h)
    │   └── Src/   (main.c, stm32f4xx_it.c, system_stm32f4xx.c, usbd_cdc_if.c ...)
    ├── Drivers/
    │   ├── CMSIS/
    │   └── STM32F4xx_HAL_Driver/
    ├── Middlewares/
    │   ├── ST/STM32_USB_Device_Library/
    │   └── Third_Party/CMSIS_DSP/    # arm_rfft_fast_f32, arm_cfft_f32, ...
    ├── USB_DEVICE/
    │   ├── App/    (usbd_cdc_if.c, usbd_desc.c)
    │   └── Target/ (usbd_conf.c)
    └── App/                          # Mã ứng dụng tự viết (tách khỏi CubeMX)
        ├── board/    (pinmap.h, board_init.c, power.c, led.c)
        ├── bus/      (i2c_bus.c, i2c_scan.c)
        ├── ui/       (mcp23008.c, oled_ssd1306.c, ec11.c, ui_task.c)
        ├── audio/    (i2s2_dma.c, dds.c, codec_tlv320.c)
        ├── dsp/      (fft_analyze.c, sweep.c, calibration.c)
        └── comm/     (proto_frame.c, crc16.c, cdc_transport.c, uart_dbg.c)
```

- `Core/` chỉ chứa mã sinh bởi CubeMX + `main.c` mỏng gọi `App_Init()` / `App_MainLoop()`.
- `App/` chứa toàn bộ logic để dễ tái sinh code CubeMX mà không mất mã nguồn.
- `Drivers/` + `Middlewares/` sinh tự động; bật FPU (Cortex-M4F) và CMSIS-DSP cho FFT.
- Dung lượng mục tiêu: vừa **256 KB Flash / 128 KB RAM** của `STM32F411CCU6TR` (chú ý bộ đệm FFT và framebuffer OLED).

---

## 7. Quy ước lập trình & kiểm chứng

1. **Không sửa file KiCad** khi làm firmware. Mọi thay đổi phần cứng nếu có phải quay lại quy trình schematic/ERC/netlist.
2. **Định danh phần cứng** lấy từ netlist/net name của bo: `IC1`, `U2`, `U5`, `U20`, `J20`, `J21`, `SW20`, `SW21`, `TP20..TP25`.
3. **`TBD`** dùng cho mọi giá trị chưa đo/kiểm chứng: dải tần quét, bước tần, tần số → lực, ngưỡng SNR, FPS cụ thể, baud UART, layout payload đề xuất, sector lưu hiệu chuẩn.
4. **Giá trị đã xác minh** không được thay đổi tùy ý: Clock Tree 96/48 MHz, `PLLI2S` 86 MHz (`fs ≈ 47.991 kHz`), các địa chỉ `0x18 / 0x20 / 0x3C`, `IODIR = 0xBF`, `0x8D 0x14`, LED active-LOW qua `RN1`, các chân MCU trong bảng 3.1–3.3.
5. **Kiểm chứng chéo:** mỗi driver/khối khi hoàn thành phải đối chiếu lại với `net_21_verify.net` (net name, chân, chiều tín hiệu) và checklist bring-up trong tài liệu `04`.
6. **Tài liệu tham chiếu chéo:** mọi bảng/giá trị trong `firmware/` được liên kết với 4 tài liệu `01..04_*.md` và README gốc để tránh trùng lặp thông tin.
