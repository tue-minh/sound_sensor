# 01. Pinmap phần cứng, Clock Tree và cấu hình CubeMX (Board 1)

Tài liệu tra cứu cho firmware của `IC1 = STM32F411CCU6TR` trên Board 1. Xem thêm: [README](README.md), [02. Codec và ampli](02_codec_audio_amp.md), [03. UI board](03_ui_board_oled_mcp23008.md), [04. DSP và bring-up](04_dsp_architecture_bringup.md).

**Nguồn dữ liệu**

| Loại thông tin | Nguồn |
|---|---|
| Chân, net, giá trị linh kiện | Netlist `.tmp/p1/check_plan/net_21_verify.net` (131 linh kiện active) |
| Alternate Function, giới hạn GPIO | ST datasheet STM32F411xC/xE |
| Clock, DMA, VBUS sensing, I2S | ST RM0383 Rev 4 |
| Hành vi HAL | Mã nguồn STM32Cube FW_F4 V1.24.1 |

Mục ghi **Khuyến nghị** là lựa chọn thiết kế firmware, chưa chạy thử trên mạch thật.

## 1. Năm điều phải nhớ trước khi viết code

1. **`SYS → Debug = Serial Wire`**, không bật SWO. `PB3` là `I2C2_SDA` của Board 2.
2. **Tắt VBUS sensing** của `USB_OTG_FS`. `PA9` là `USART1_TX`, không nối VBUS.
3. **Chỉ cấp nguồn qua SWD thì codec và ampli không có điện.** Cần cắm USB-C 5 V mới dùng được phần âm thanh (mục 7).
4. **LED `D2` và `D4` bị đảo Value trên schematic.** Lập trình theo tên chân `PC13/PC15`, không theo Value (mục 4).
5. **Không có thạch anh LSE.** `PC14/PC15` dùng cho LED, nên không bật LSE.

## 2. Thông số MCU

| Mục | Giá trị |
|---|---|
| Chip | `STM32F411CCU6TR`, Cortex-M4F, tối đa 100 MHz |
| Bộ nhớ | 256 KB Flash, 128 KB RAM |
| Vỏ | QFN-48 + EP (pad 49 = `GND`) |
| HSE | `Y1 = 25 MHz`, `C3 = C4 = 20 pF` |
| LSE | Không có |
| Nguồn | `VDD`, `VDDA/VREF+`, `VBAT` đều nối `3v3_sys` |

## 3. Pinmap đầy đủ `IC1` (pin 1..49)

| Pin | Tên | Net | Chức năng firmware | AF | Nối tới |
|---:|---|---|---|---|---|
| 1 | VBAT | `3v3_sys` | Nguồn | - | - |
| 2 | PC13 | `PC13` | LED, active-LOW | GPIO | `D4.K` |
| 3 | PC14 | `PC14` | LED, active-LOW | GPIO | `D3.K` |
| 4 | PC15 | `PC15` | LED, active-LOW | GPIO | `D2.K` |
| 5 | PH0 | `OCS_IN` | `RCC_OSC_IN` | - | `Y1`, `C4` |
| 6 | PH1 | `OCS_OUT` | `RCC_OSC_OUT` | - | `Y1`, `C3` |
| 7 | NRST | `RESET` | Reset, active-LOW | - | `SW1`, `R8 = 10k` pull-up, `C10 = 100 nF` |
| 8 | VSSA/VREF- | `GND` | Nguồn | - | - |
| 9 | VDDA/VREF+ | `3v3_sys` | Nguồn analog, VREF của ADC | - | - |
| 10 | PA0 | `PA0` | Dự phòng: `TIM2_CH1` / `ADC1_IN0` | AF01 / Analog | `J12.3` |
| 11 | PA1 | `PA1` | Dự phòng: `TIM2_CH2` / `ADC1_IN1` | AF01 / Analog | `J12.4` |
| 12 | PA2 | `PA2` | Chưa dùng | - | Không nối |
| 13 | PA3 | `PA3` | Dự phòng GPIO (LCD) | GPIO | `J13.1` |
| 14 | PA4 | `PA4` | Dự phòng: `SPI1_NSS` hoặc GPIO CS | AF05 / GPIO | `J13.2` |
| 15 | PA5 | `PA5` | Dự phòng: `SPI1_SCK` | AF05 | `J13.3` |
| 16 | PA6 | `u1_mclk` | `I2S2_MCK` | **AF06** | `R20 = 27R` → `U2.1 (MCLK)` |
| 17 | PA7 | `PA7` | Dự phòng: `SPI1_MOSI` | AF05 | `J9.1` |
| 18 | PB0 | `PB0` | Dự phòng GPIO (LCD) | GPIO | `J9.2` |
| 19 | PB1 | `u1_reset` | Reset codec, active-LOW | GPIO out | `U2.31`, `R13 = 10k` lên `3v3_analog` |
| 20 | PB2 | `BOOT1` | `BOOT1`, giữ mức thấp | - | `R9 = 10k` xuống `GND` |
| 21 | PB10 | `PB10` | `I2C2_SCL` | **AF04** | `J11.2` |
| 22 | VCAP_1 | - | Tụ regulator lõi | - | `C1 = 2.2 uF` |
| 23 | VSS | `GND` | Nguồn | - | - |
| 24 | VDD | `3v3_sys` | Nguồn | - | - |
| 25 | PB12 | `u1_wclk` | `I2S2_WS` | **AF05** | `R22 = 27R` → `U2.3 (WCLK)` |
| 26 | PB13 | `u1_bclk` | `I2S2_CK` | **AF05** | `R21 = 27R` → `U2.2 (BCLK)` |
| 27 | PB14 | `u1_dout` | `I2S2ext_SD` (MCU nhận) | **AF06** | `R18 = 27R` ← `U2.5 (DOUT)` |
| 28 | PB15 | `u1_din` | `I2S2_SD` (MCU phát) | **AF05** | `R19 = 27R` → `U2.4 (DIN)` |
| 29 | PA8 | `PA8` | Chưa dùng | - | Không nối |
| 30 | PA9 | `PA9` | `USART1_TX` | AF07 | `J10.3` |
| 31 | PA10 | `PA10` | `USART1_RX` | AF07 | `J10.4` |
| 32 | PA11 | `PA11_D-` | `USB_OTG_FS_DM` | AF10 | `R4 = 22R` → USB D- |
| 33 | PA12 | `PA12_D+` | `USB_OTG_FS_DP` | AF10 | `R3 = 22R` → USB D+, `R5 = 1.5k` lên `3v3_sys` |
| 34 | PA13 | `SWD_IO` | `SWDIO` | AF00 | `J5.3` |
| 35 | VSS | `GND` | Nguồn | - | - |
| 36 | VDD | `3v3_sys` | Nguồn | - | - |
| 37 | PA14 | `SWD_CLK` | `SWCLK` | AF00 | `J5.4` |
| 38 | PA15 | `PA15` | Chưa dùng | - | Không nối |
| 39 | PB3 | `PB3` | `I2C2_SDA` | **AF09** | `J11.1` |
| 40 | PB4 | `PB4` | Chưa dùng | - | Không nối |
| 41 | PB5 | `PB5` | Chưa dùng | - | Không nối |
| 42 | PB6 | `u1_scl/ss` | `I2C1_SCL` | AF04 | `U2.9`, `R12 = 4.7k` lên `IOVDD` |
| 43 | PB7 | `u1_sda/mosi` | `I2C1_SDA` | AF04 | `U2.10`, `R11 = 4.7k` lên `IOVDD` |
| 44 | BOOT0 | `BOOT0` | Chọn chế độ boot | - | `J2.1`, `R6 = 100k` xuống `GND`, `C2 = 100 nF` |
| 45 | PB8 | `PB8` | Chưa dùng | - | Không nối |
| 46 | PB9 | `PB9` | Chưa dùng | - | Không nối |
| 47 | VSS | `GND` | Nguồn | - | - |
| 48 | VDD | `3v3_sys` | Nguồn | - | - |
| 49 | EP | `GND` | Pad tản nhiệt | - | - |

Hai cặp dễ cấu hình nhầm AF:

- `I2C2`: `PB10` dùng **AF04** nhưng `PB3` dùng **AF09**.
- `I2S2`: `PB12/PB13/PB15` dùng **AF05**, còn `PA6` và `PB14` dùng **AF06**.

Chân tự do: `PA2, PA8, PA15, PB4, PB5, PB8, PB9`. **Khuyến nghị** đặt ở chế độ Analog.

## 4. LED trạng thái

LED **active-LOW**: ghi `GPIO_PIN_RESET` là sáng, `GPIO_PIN_SET` là tắt. Anode nối qua trở băng `RN1 = 4 × 1.5k` lên `3v3_sys`.

| Chân MCU | LED | Value trên schematic | Trở | Ghi chú |
|---|---|---|---|---|
| `PC13` (pin 2) | `D4` | `LED_PC15` | `RN1.3` | **Value sai tên chân** |
| `PC14` (pin 3) | `D3` | `LED_PC14` | `RN1.2` | Đúng |
| `PC15` (pin 4) | `D2` | `LED_PC13` | `RN1.1` | **Value sai tên chân** |

> **CẢNH BÁO:** Value của `D2` và `D4` bị đảo cho nhau. Muốn sáng `D4` phải điều khiển `PC13`. Muốn sáng `D2` phải điều khiển `PC15`.

Giới hạn của `PC13..PC15` theo datasheet: dòng tối đa 3 mA, tốc độ không quá 2 MHz, tải tối đa 30 pF, không dùng làm nguồn cấp dòng. Mạch này dùng chân để hút dòng khoảng 0.87 mA mỗi LED nên phù hợp. Đặt `GPIO_SPEED_FREQ_LOW`.

```c
/* Tên theo chân MCU, KHÔNG theo Value trên schematic. */
#define LED_PC13_PIN   GPIO_PIN_13   /* D4 trên mạch */
#define LED_PC14_PIN   GPIO_PIN_14   /* D3 trên mạch */
#define LED_PC15_PIN   GPIO_PIN_15   /* D2 trên mạch */

static inline void led_set(uint16_t pin, bool on)
{
    HAL_GPIO_WritePin(GPIOC, pin, on ? GPIO_PIN_RESET : GPIO_PIN_SET);
}
```

## 5. Connector

`J5` và `J9..J13` là JST-SH 4 chân 1.00 mm. Chân cơ khí `MP` nối `GND`.

| Ref | Value | 1 | 2 | 3 | 4 |
|---|---|---|---|---|---|
| `J5` | `SWD` | `GND` | `3v3_swd` | `PA13` SWDIO | `PA14` SWCLK |
| `J9` | `LCD_SPI_1` (dự phòng) | `PA7` MOSI | `PB0` | `3v3_sys` | `GND` |
| `J10` | `COMM_UART` | `GND` | `3v3_sys` | `PA9` TX | `PA10` RX |
| `J11` | `I2C2_EXT` → Board 2 `J21` | `PB3` SDA | `PB10` SCL | `3v3_sys` | `GND` |
| `J12` | `GPIO_TIM` (dự phòng) | `GND` | `3v3_sys` | `PA0` | `PA1` |
| `J13` | `LCD_SPI_2` (dự phòng) | `PA3` | `PA4` NSS | `PA5` SCK | `GND` |

> **Thứ tự chân không đồng nhất.** `GND` ở chân 1 trên `J5/J10/J12` nhưng ở chân 4 trên `J9/J11/J13`. Cắm nhầm cáp giữa hai nhóm có thể đảo nguồn.

`J5` không có chân `NRST`. Nếu mất kết nối SWD, giữ nút `SW1`, bấm Connect rồi thả nút.

| Ref | Loại | Kết nối |
|---|---|---|
| `J1` | USB-C 16P | VBUS → `5v`; D+/D- qua `22R`; `CC1/CC2` có `R1/R2 = 5.1k` xuống `GND`; SBU để trống |
| `J2` | Header 1×2, 1.27 mm | `1 = BOOT0`, `2 = 3v3_sys` |
| `J7` | Jack 3.5 mm `MIC_IN` | `T = MIC_L`, `R1 = MIC_R`, `R2/S = GND` |
| `J14` | Jack 3.5 mm `SPEAKER_AMP_BTL` | `T = SPK_BTL_P`, `R2/S = SPK_BTL_N`, `R1 = NC`. **Không bao giờ nối `GND`** |

**Vào USB DFU:** chập `J2.1` với `J2.2`, bấm rồi thả `SW1`, bỏ chập. MCU khởi động từ system bootloader.

## 6. Clock Tree

### 6.1. PLL chính: `SYSCLK = 96 MHz`, `USB = 48 MHz`

| Tham số | Giá trị | Kết quả |
|---|---:|---|
| HSE | 25 MHz | - |
| `PLLM` | 25 | VCO input = 1 MHz |
| `PLLN` | 384 | VCO = 384 MHz |
| `PLLP` | 4 | `SYSCLK` = **96 MHz** |
| `PLLQ` | 8 | `USB` = **48.000 MHz** |
| AHB | /1 | `HCLK` = 96 MHz |
| APB1 | /2 | 48 MHz (timer ×2 = 96 MHz) |
| APB2 | /1 | 96 MHz |
| Flash latency | 3 WS | Yêu cầu khi 90 < HCLK ≤ 100 MHz |
| Regulator | Scale 1 | Yêu cầu khi HCLK > 84 MHz |

Chọn 96 MHz thay vì 100 MHz vì từ VCO này chia được đúng 48 MHz cho USB.

### 6.2. PLLI2S: `fs ≈ 48 kHz`, `MCLK = 256 × fs`

| Tham số | Giá trị | Kết quả |
|---|---:|---|
| `PLLI2SM` | 25 | VCO input = 1 MHz |
| `PLLI2SN` | 258 | VCO = 258 MHz |
| `PLLI2SR` | 3 | `I2SCLK` = 86.000 MHz |
| `I2SDIV`, `ODD` | 3, 1 | Hệ số chia = 2×3 + 1 = 7 |

```text
fs   = I2SCLK / (256 × 7) = 86 000 000 / 1792 = 47 991.07 Hz   (sai số -0.0186 %)
MCLK = 256 × fs = 12.285714 MHz
BCLK =  64 × fs =  3.071429 MHz   (khung 2 × 32 bit)
```

HAL tự tính `I2SDIV` và `ODD` từ `AudioFreq = I2S_AUDIOFREQ_48K`. Dùng `fs` thật trong DSP:

```c
#define AUDIO_FS_HZ   (47991.0714f)   /* dùng cho DDS và trục tần số FFT */
```

Nếu dùng nhầm 48 000 Hz, tần số đọc được lệch khoảng 0.19 Hz tại 1 kHz.

```c
void SystemClock_Config(void)
{
    RCC_OscInitTypeDef osc = {0};
    RCC_ClkInitTypeDef clk = {0};
    RCC_PeriphCLKInitTypeDef per = {0};

    __HAL_RCC_PWR_CLK_ENABLE();
    __HAL_PWR_VOLTAGESCALING_CONFIG(PWR_REGULATOR_VOLTAGE_SCALE1);

    osc.OscillatorType = RCC_OSCILLATORTYPE_HSE;
    osc.HSEState       = RCC_HSE_ON;
    osc.PLL.PLLState   = RCC_PLL_ON;
    osc.PLL.PLLSource  = RCC_PLLSOURCE_HSE;
    osc.PLL.PLLM       = 25;
    osc.PLL.PLLN       = 384;
    osc.PLL.PLLP       = RCC_PLLP_DIV4;
    osc.PLL.PLLQ       = 8;
    if (HAL_RCC_OscConfig(&osc) != HAL_OK) { Error_Handler(); }

    clk.ClockType      = RCC_CLOCKTYPE_HCLK | RCC_CLOCKTYPE_SYSCLK
                       | RCC_CLOCKTYPE_PCLK1 | RCC_CLOCKTYPE_PCLK2;
    clk.SYSCLKSource   = RCC_SYSCLKSOURCE_PLLCLK;
    clk.AHBCLKDivider  = RCC_SYSCLK_DIV1;
    clk.APB1CLKDivider = RCC_HCLK_DIV2;
    clk.APB2CLKDivider = RCC_HCLK_DIV1;
    if (HAL_RCC_ClockConfig(&clk, FLASH_LATENCY_3) != HAL_OK) { Error_Handler(); }

    per.PeriphClockSelection = RCC_PERIPHCLK_I2S;
    per.PLLI2S.PLLI2SM = 25;
    per.PLLI2S.PLLI2SN = 258;
    per.PLLI2S.PLLI2SR = 3;
    if (HAL_RCCEx_PeriphCLKConfig(&per) != HAL_OK) { Error_Handler(); }
}
```

## 7. Nguồn và cảnh báo khi chỉ cấp qua SWD

```mermaid
flowchart LR
    USB["J1 USB-C"] -->|5v| U3["U3 AMS1117-3.3"]
    USB -->|5v| U4["U4 LP5907-3.3"]
    USB -->|5v| U5["U5 LM4871M"]
    U3 -->|3v3_ldo| OR["ORing Q1..Q6"]
    SWD["J5.2 SWD"] -->|3v3_swd| OR
    OR -->|3v3_sys| MCU["IC1 STM32F411, LED, J9..J13"]
    OR -->|3v3_sys qua J11.3| B2["Board 2 UI"]
    U4 -->|3v3_analog| U2["U2 TLV320AIC3204"]
    U4 -->|3v3_analog| FB["FB1"]
    FB -->|IOVDD| IO["U2.6, pull-up I2C1 R11/R12"]
```

| Nguồn cấp | MCU, LED, Board 2 | `5v` | `3v3_analog`, `IOVDD`, `U2` | `U5` |
|---|:-:|:-:|:-:|:-:|
| USB-C | Có | Có | Có | Có |
| Chỉ SWD (`J5.2`) | Có | **Không** | **Không** | **Không** |

> **CẢNH BÁO BRING-UP:** Chỉ cấp qua SWD thì `I2C1` không có pull-up và codec không trả lời `0x18`. Đây không phải lỗi driver. Hãy cắm USB-C.

Còn một rủi ro điện. Ngõ vào số của codec chỉ chịu tối đa `IOVDD + 0.3 V` (absolute maximum). Khi `IOVDD = 0 V` mà MCU xuất mức cao ra `I2S2` hoặc `PB1`, giới hạn này bị vượt và dòng chạy ngược vào codec. **Khuyến nghị:**

1. Khởi động với `PB1 = LOW` (giữ codec ở reset).
2. Chưa gọi `MX_I2S2_Init()` và `MX_I2C1_Init()` cho tới khi có `IOVDD`.
3. Phát hiện `IOVDD` bằng cách đọc `PB6/PB7` với pull-down nội. Pull-up ngoài 4.7k mạnh hơn nhiều pull-down nội, nên đọc được mức cao khi `IOVDD` có điện.

```c
/* Gọi TRƯỚC MX_I2C1_Init(). Trả về true khi IOVDD của codec đã có điện. */
bool codec_power_present(void)
{
    GPIO_InitTypeDef g = {0};
    __HAL_RCC_GPIOB_CLK_ENABLE();
    g.Pin  = GPIO_PIN_6 | GPIO_PIN_7;
    g.Mode = GPIO_MODE_INPUT;
    g.Pull = GPIO_PULLDOWN;
    HAL_GPIO_Init(GPIOB, &g);
    HAL_Delay(1);
    return HAL_GPIO_ReadPin(GPIOB, GPIO_PIN_6) == GPIO_PIN_SET
        && HAL_GPIO_ReadPin(GPIOB, GPIO_PIN_7) == GPIO_PIN_SET;
}
```

Cách này suy ra từ sơ đồ mạch, cần xác nhận bằng đo thực tế. MCU không có chân nào đo trực tiếp `5v`.

## 8. Checklist cấu hình CubeMX

### 8.1. System Core

- [ ] `SYS → Debug = Serial Wire`. Không chọn `Trace Asynchronous Sw` hay JTAG.
- [ ] `RCC → HSE = Crystal/Ceramic Resonator`, `LSE = Disable`.
- [ ] Clock Tree theo mục 6, `HSE = 25 MHz`.
- [ ] `PC13, PC14, PC15`: Output Push-Pull, mức đầu `High` (tắt LED), No pull, Speed `Low`.
- [ ] `PB1`: Output Push-Pull, mức đầu **`Low`**, No pull, Speed `Low`, label `CODEC_RST_N`.
- [ ] Bảy chân tự do: Analog.

### 8.2. `USB_OTG_FS`

- [ ] Mode `Device_Only`, class CDC.
- [ ] **Không tích `Activate_VBUS`**. Trong code: `hpcd_USB_OTG_FS.Init.vbus_sensing_enable = DISABLE`.
- [ ] Lưu ý `R5 = 1.5k` luôn kéo D+ lên `3v3_sys`. Host thấy thiết bị ngay khi có nguồn, kể cả lúc USB stack chưa chạy. `HAL_PCD_DevDisconnect()` không ngắt được thiết bị khỏi host.
- [ ] Nếu cần re-enumerate bằng phần mềm, tháo `R5` để dùng pull-up nội. Cần xác nhận trên mạch thật.

### 8.3. `I2S2` Full-Duplex Master

| Tham số | Giá trị |
|---|---|
| Mode | Full-Duplex Master, Master Clock Output bật |
| Transmission Mode | Master Transmit (`I2S_MODE_MASTER_TX`) |
| Standard | Philips |
| Data format | 24 bits on 32 bits frame (`I2S_DATAFORMAT_24B`) |
| Audio frequency | 48 kHz |
| Clock source | PLLI2S |
| CPOL | Low |

Kiểm tra lại chân vì CubeMX có thể tự chọn chân khác: `PA6` MCK, `PB12` WS, `PB13` CK, `PB14` ext_SD, `PB15` SD.

### 8.4. I2C và USART

| Ngoại vi | Chân | Tốc độ | Thiết bị | Pull-up |
|---|---|---|---|---|
| `I2C1` | `PB6`, `PB7` | Tối đa 400 kHz | Codec `0x18` | `R11/R12 = 4.7k` lên `IOVDD` |
| `I2C2` | `PB10`, `PB3` | 400 kHz | `MCP23008 0x20`, `SSD1306 0x3C` | `R43/R44 = 4.7k`, **nằm trên Board 2** |
| `USART1` | `PA9`, `PA10` | `TBD` (khuyến nghị 115200 8N1) | `J10` | - |

- Đặt `GPIO_NOPULL` cho cả hai bus I2C.
- Khi chưa cắm Board 2, `I2C2` không có pull-up. HAL sẽ báo `BUSY` hoặc timeout, nên code phải xử lý trường hợp thiếu Board 2.
- HAL dùng địa chỉ đã dịch trái: `0x18 << 1 = 0x30`, `0x20 << 1 = 0x40`, `0x3C << 1 = 0x78`.

### 8.5. DMA khuyến nghị

Ánh xạ lấy từ RM0383 (Table 27, 28). Các stream dưới đây không trùng nhau.

| Chức năng | Request | DMA / Stream / Channel | Mode | Độ rộng | Ưu tiên |
|---|---|---|---|---|---|
| Thu âm | `I2S2_EXT_RX` | DMA1 / **Stream 3** / **Ch 3** | Circular | Half-word | Very High |
| Phát âm | `SPI2_TX` | DMA1 / **Stream 4** / **Ch 0** | Circular | Half-word | Very High |
| OLED | `I2C2_TX` | DMA1 / Stream 7 / Ch 7 | Normal | Byte | Low |
| MCP23008 (tùy chọn) | `I2C2_RX` | DMA1 / Stream 2 / Ch 7 | Normal | Byte | Low |
| Debug TX | `USART1_TX` | DMA2 / Stream 7 / Ch 4 | Normal | Byte | Low |
| Debug RX | `USART1_RX` | DMA2 / Stream 2 / Ch 4 | Circular | Byte | Medium |

- `I2C2_RX` cũng có ở DMA1 Stream 3, nhưng stream này đã dành cho thu âm. Phải chọn Stream 2.
- `I2C1` chỉ dùng để cấu hình codec nên chạy polling là đủ.

### 8.6. Ưu tiên ngắt (khuyến nghị)

| Ngắt | Preemption priority |
|---|---:|
| DMA1 Stream 3 (RX audio) | 1 |
| DMA1 Stream 4 (TX audio) | 1 |
| `OTG_FS` | 5 |
| `USART1` và DMA2 | 6 |
| `I2C2` và DMA1 Stream 2/7 | 7 |
| SysTick | 15 |

Nếu dùng FreeRTOS, ngắt nào gọi API của RTOS phải có số ưu tiên từ `configLIBRARY_MAX_SYSCALL_INTERRUPT_PRIORITY` trở lên.

## 9. Thứ tự khởi tạo khuyến nghị

```mermaid
flowchart TD
    A["HAL_Init, SystemClock_Config"] --> B["GPIO: LED tắt, PB1 = LOW"]
    B --> C["DMA, USART1, USB, I2C2"]
    C --> D{"codec_power_present?"}
    D -->|Không| E["Báo lỗi bằng LED, chạy tiếp UI, thử lại"]
    E --> D
    D -->|Có| F["I2C1, I2S2 init"]
    F --> G["Chạy DMA với buffer TX toàn số 0 để có MCLK"]
    G --> H["Reset và init codec, DAC mute"]
    H --> I["Unmute ở mức nhỏ"]
```

STM32 chỉ xuất `MCLK` khi I2S đang chạy. Vì vậy phải start DMA trước khi cấu hình codec. Chi tiết ở [02. Codec và ampli](02_codec_audio_amp.md).

## 10. Mục cần xác nhận trên mạch thật

| Mục | Trạng thái |
|---|---|
| Ngưỡng phát hiện `IOVDD` qua `PB6/PB7` | Cần xác nhận |
| Tác động của `R5` tới enumerate USB | Cần xác nhận |
| Baudrate `USART1` | `TBD` |
| `I2C2` ổn định ở 400 kHz với chiều dài cáp `J11 ↔ J21` thật | Cần xác nhận |
