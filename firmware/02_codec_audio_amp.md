# 02. Codec `TLV320AIC3204` và ampli `LM4871M`

Hướng dẫn driver cho chuỗi âm thanh: `J7` (mic) → `U2` (codec) → `IC1` (MCU) → `U2` → `U5` (ampli) → `J14` (loa). Xem thêm: [README](README.md), [01. Pinmap và CubeMX](01_hardware_pinmap_cubemx.md), [04. DSP và bring-up](04_dsp_architecture_bringup.md).

**Nguồn dữ liệu**

| Loại thông tin | Nguồn |
|---|---|
| Kết nối, giá trị linh kiện | Netlist `.tmp/p1/check_plan/net_21_verify.net` |
| Thanh ghi codec | TI SLAA557 (Application Reference Guide) |
| Giới hạn điện của codec | TI SLOS602E (datasheet TLV320AIC3204) |
| Ampli | TI SNAS002F (datasheet LM4871) |
| Hành vi HAL | Mã nguồn STM32Cube FW_F4 V1.24.1 |

Chuỗi init ghép từ các ví dụ của TI và sửa theo mạch này. Các đoạn C biên dịch sạch với `arm-none-eabi-gcc -Wall -Wextra` và HAL V1.24.1, nhưng **chưa chạy trên mạch thật**.

## 1. An toàn trước khi cắm loa

> **TUYỆT ĐỐI KHÔNG nối chân nào của `J14` vào `GND`.**
> `J14` là ngõ ra cầu BTL. Cả `VO1` và `VO2` đều nằm ở khoảng 2.5 V DC.

- Chỉ dùng **loa thụ động**. Không cắm vào tai nghe, loa có ampli, line-in hay jack có vỏ nối đất.
- **Không kẹp mass của oscilloscope vào `J14`.** Dùng hai kênh rồi lấy hiệu, hoặc dùng đầu đo vi sai.
- Dùng loa **8 Ω**. Không dùng loa 4 Ω với gói SOIC-8 này (mục 8).
- Chân `SHUTDOWN` của `U5` bị `R52` kéo xuống `GND`, nên ampli **luôn bật khi có 5 V**. MCU không tắt được ampli. Mute duy nhất là ở codec.
- Đặt DAC ở **-20 dB**, MicPGA ở **0 dB** cho lần chạy đầu.

## 2. Đường tín hiệu

```mermaid
flowchart LR
    J7["J7 MIC_IN"] -->|"MIC_L, C19 2.2uF"| IN1L["IN1_L"]
    J7 -->|"MIC_R, C20 2.2uF"| IN1R["IN1_R"]
    MB["MICBIAS"] -->|"R17 220R, C21 10uF, R14/R15 2.2k"| J7
    subgraph U2["U2 TLV320AIC3204 (I2C 0x18)"]
        IN1L --> PGA["MicPGA L/R"]
        IN1R --> PGA
        PGA --> ADC["ADC L/R"]
        DAC["DAC Left"] --> HPL["HPL driver"]
        HPR["HPR: TẮT"]
    end
    ADC -->|"DOUT, PB14"| MCU["IC1 I2S2 + DMA"]
    MCU -->|"DIN, PB15"| DAC
    HPL -->|"HPL_OUT, C30 1uF, R50 20k"| U5["U5 LM4871M, BTL 2x"]
    U5 -->|"VO2, T"| J14["J14 loa 8 ohm"]
    U5 -->|"VO1, S/R2"| J14
```

| Chức năng | Kết nối |
|---|---|
| Mic trái | `J7.T` → `C19 = 2.2 uF` → `IN1_L (U2.13)` |
| Mic phải | `J7.R1` → `C20 = 2.2 uF` → `IN1_R (U2.14)` |
| Bias mic | `MICBIAS (U2.19)` → `R17 = 220R` → `C21 = 10 uF` → `R15 = 2.2k` (L), `R14 = 2.2k` (R) |
| Ngõ ra loa | `HPL (U2.25)` → `C30 = 1 uF` → `R50 = 20k` → `U5.4 (-IN)`, hồi tiếp `R51 = 20k` |
| `HPR (U2.27)` | Không nối tới linh kiện nào đang dùng → **giữ powered down** |
| `LOL`, `LOR`, `IN2_x`, `IN3_x` | Không nối |
| Đường tai nghe cũ (`J8, C23, C24, R23, R24`) | DNP |

## 3. Giao tiếp điều khiển

- `I2C1`, địa chỉ 7-bit **`0x18`** (HAL: `0x30` ghi, `0x31` đọc). Tối đa 400 kHz.
- `SPI_SELECT` ở mức thấp qua `R16 = 10k` nên codec chạy chế độ I2C.
- Thanh ghi chia theo **page**. Ghi số page vào Register 0 trước khi truy cập. Ký hiệu `P1_R10` nghĩa là Page 1, Register 10 (thập phân).

```c
#include "stm32f4xx_hal.h"
#include <stdbool.h>
#include <stdint.h>

#define AIC3204_ADDR   (0x18u << 1)
#define AIC3204_TMO    10u            /* ms */

extern I2C_HandleTypeDef hi2c1;

typedef struct { uint8_t reg; uint8_t val; } aic_reg_t;

static HAL_StatusTypeDef aic_wr(uint8_t reg, uint8_t val)
{
    return HAL_I2C_Mem_Write(&hi2c1, AIC3204_ADDR, reg, I2C_MEMADD_SIZE_8BIT,
                             &val, 1, AIC3204_TMO);
}

static HAL_StatusTypeDef aic_rd(uint8_t reg, uint8_t *val)
{
    return HAL_I2C_Mem_Read(&hi2c1, AIC3204_ADDR, reg, I2C_MEMADD_SIZE_8BIT,
                            val, 1, AIC3204_TMO);
}

static HAL_StatusTypeDef aic_page(uint8_t page) { return aic_wr(0x00, page); }

static HAL_StatusTypeDef aic_table(const aic_reg_t *t, uint32_t n)
{
    for (uint32_t i = 0; i < n; i++) {
        HAL_StatusTypeDef st = aic_wr(t[i].reg, t[i].val);
        if (st != HAL_OK) { return st; }
    }
    return HAL_OK;
}

/* Chờ (reg & mask) == mask trên page hiện tại. */
static HAL_StatusTypeDef aic_wait(uint8_t reg, uint8_t mask, uint32_t timeout_ms)
{
    uint32_t t0 = HAL_GetTick();
    uint8_t v = 0;
    for (;;) {
        HAL_StatusTypeDef st = aic_rd(reg, &v);
        if (st != HAL_OK) { return st; }
        if ((v & mask) == mask) { return HAL_OK; }
        if (HAL_GetTick() - t0 > timeout_ms) { return HAL_TIMEOUT; }
        HAL_Delay(1);
    }
}
```

## 4. Các quyết định cấu hình

### 4.1. Common mode phải là 0.75 V

Mạch dùng LDO nội để tạo `AVDD`. LDO này chỉ cho 1.67, 1.72 hoặc 1.77 V, đều **dưới 1.8 V**. SLAA557 mục 3.5 yêu cầu common mode 0.75 V khi `AVDD` dưới 1.8 V. Giá trị mặc định 0.9 V không hợp lệ cho mạch này.

| Hệ quả | CM = 0.9 V (mặc định) | **CM = 0.75 V (dùng ở đây)** |
|---|---|---|
| Full-scale nội | 0.5 Vrms | **0.375 Vrms** |
| `MICBIAS` ở Mode 2 | 2.5 V | **2.075 V** |
| Gain để DAC 0 dBFS cho đúng full-scale nội | 0 dB | **-2 dB** |

### 4.2. Tầng ra HPL lấy nguồn từ LDOIN

`P1_R10 = 0x63` gồm bốn lựa chọn:

| Bit | Giá trị | Ý nghĩa |
|---|---|---|
| D6 | 1 | Common mode toàn chip 0.75 V |
| D5-D4 | 10 | Common mode ngõ ra HPL 1.5 V |
| D1 | 1 | HPL lấy nguồn từ `LDOIN` (3.3 V) |
| D0 | 1 | Dải `LDOIN` 1.8..3.6 V |

Nhờ vậy HPL có biên độ tối đa lý thuyết khoảng 1.5 Vpeak thay vì 0.75 Vpeak. Chọn 1.5 V thay vì 1.65 V để chừa biên khi `LDOIN` thấp hơn 3.3 V.

### 4.3. Clock: không cần PLL của codec

`MCLK = 256 × fs = 12.2857 MHz`, đúng tỉ lệ để chia thẳng:

```text
DAC: MCLK / (NDAC 1 × MDAC 2 × DOSR 128) = MCLK / 256 = fs
ADC: MCLK / (NADC 1 × MADC 2 × AOSR 128) = MCLK / 256 = fs
```

Nếu sau này cần dùng PLL của codec, ví dụ để dùng processing block nặng hơn:

| Thanh ghi | Giá trị | Ý nghĩa |
|---|---|---|
| `P0_R4` | `0x03` | `PLL_CLKIN = MCLK`, `CODEC_CLKIN = PLL`, dải thấp |
| `P0_R6`, `R7`, `R8` | `0x07`, `0x00`, `0x00` | J = 7, D = 0 → PLL = 86.0 MHz |
| `P0_R5` | `0x91` | Bật PLL, P = 1, R = 1. Chờ 10 ms |
| `P0_R11`, `R12` | `0x82`, `0x87` | NDAC = 2, MDAC = 7 |
| `P0_R18`, `R19` | `0x87`, `0x82` | NADC = 7, MADC = 2 |

86.0 MHz nằm trong dải cho phép 80..118 MHz khi `AVDD` từ 1.65 V.

### 4.4. Định dạng I2S

Codec là slave. STM32 phát `MCLK`, `BCLK`, `WCLK`.

| Cấu hình | `P0_R27` | STM32 `DataFormat` | `BCLK` |
|---|---|---|---|
| **24-bit (khuyến nghị)** | `0x20` | `I2S_DATAFORMAT_24B` | 64 × fs |
| 16-bit | `0x00` | `I2S_DATAFORMAT_16B` hoặc `_16B_EXTENDED` | 32 × fs hoặc 64 × fs |

## 5. Reset và trình tự init

### 5.1. Điều kiện trước khi reset

1. Có USB-C 5 V, tức là `3v3_analog` và `IOVDD` đã lên. Xem `codec_power_present()` trong tài liệu 01.
2. `I2S2` DMA đang chạy với buffer TX toàn số 0, để codec nhận `MCLK`.

### 5.2. Hardware reset qua `PB1`

| Bước | Thời gian dùng | Yêu cầu của TI |
|---|---|---|
| `PB1 = LOW` | 1 ms | ≥ 10 ns, khi `IOVDD` và `DVDD` đã có điện |
| `PB1 = HIGH`, chờ | 10 ms | ≥ 1 ms trước khi bật block nào |

`R13` kéo `RESET` lên `3v3_analog`. Nếu MCU chưa điều khiển `PB1` thì codec tự thoát reset khi có nguồn, nên vẫn phải tạo xung reset sau khi nguồn ổn định.

### 5.3. Bảng thanh ghi

**A. Nguồn và reference**

| Thanh ghi | Hex | Giá trị | Ý nghĩa |
|---|---|---|---|
| `P0_R1` | `0x01` | `0x01` | Software reset, chờ ≥ 1 ms |
| `P1_R1` | `0x01` | `0x08` | Ngắt nối yếu `AVDD`-`DVDD`. Phải làm **trước** khi bật AVDD LDO |
| `P1_R2` | `0x02` | `0x01` | Bật AVDD LDO (1.72 V) và bật analog block (D3 = 0) |
| `P1_R10` | `0x0A` | `0x63` | Common mode và nguồn HPL (mục 4.2) |
| `P1_R71` | `0x47` | `0x32` | Thời gian bật analog input 6.4 ms |
| `P1_R123` | `0x7B` | `0x01` | Reference lên trong 40 ms |

`DVDD` LDO được bật bằng phần cứng vì `LDO_SELECT (U2.30)` nối `3v3_analog`, không cần ghi thanh ghi.

**B. Clock, I2S, processing block**

| Thanh ghi | Hex | Giá trị | Ý nghĩa |
|---|---|---|---|
| `P0_R4` | `0x04` | `0x00` | `CODEC_CLKIN = MCLK` |
| `P0_R11` | `0x0B` | `0x81` | NDAC = 1, bật |
| `P0_R12` | `0x0C` | `0x82` | MDAC = 2, bật |
| `P0_R13`, `R14` | `0x0D`, `0x0E` | `0x00`, `0x80` | DOSR = 128. Ghi R14 ngay sau R13 |
| `P0_R18` | `0x12` | `0x81` | NADC = 1, bật |
| `P0_R19` | `0x13` | `0x82` | MADC = 2, bật |
| `P0_R20` | `0x14` | `0x80` | AOSR = 128 |
| `P0_R27` | `0x1B` | `0x20` | I2S, 24-bit, codec là slave |
| `P0_R60` | `0x3C` | `0x01` | DAC dùng `PRB_P1` |
| `P0_R61` | `0x3D` | `0x01` | ADC dùng `PRB_R1` |

**C. Đường thu**

| Thanh ghi | Hex | Giá trị | Ý nghĩa |
|---|---|---|---|
| `P1_R51` | `0x33` | `0x68` | Bật `MICBIAS`, 2.075 V, lấy từ `LDOIN` |
| `P1_R52` | `0x34` | `0x40` | `IN1_L` → Left MicPGA (+), 10k |
| `P1_R54` | `0x36` | `0x40` | CM → Left MicPGA (-), 10k |
| `P1_R55` | `0x37` | `0x40` | `IN1_R` → Right MicPGA (+), 10k |
| `P1_R57` | `0x39` | `0x40` | CM → Right MicPGA (-), 10k |
| `P1_R59`, `R60` | `0x3B`, `0x3C` | `0x00` | MicPGA L/R bật, 0 dB |
| `P1_R61` | `0x3D` | `0x00` | ADC PowerTune `PTM_R4` |

**D. Đường phát (chỉ HPL)**

| Thanh ghi | Hex | Giá trị | Ý nghĩa |
|---|---|---|---|
| `P1_R3` | `0x03` | `0x00` | Left DAC Class-AB, `PTM_P3/P4` |
| `P1_R12` | `0x0C` | `0x08` | Left DAC → HPL |
| `P1_R13` | `0x0D` | `0x00` | Không route gì vào HPR |
| `P1_R20` | `0x14` | `0x25` | Bật HPL từ từ để giảm tiếng "pop" |
| `P1_R17` | `0x11` | `0x40` | HPR mute |
| `P1_R16` | `0x10` | `0x00` | HPL unmute, 0 dB |
| `P1_R9` | `0x09` | **`0x20`** | **Chỉ bật HPL.** HPR, LOL, LOR tắt |
| `P0_R65` | `0x41` | `0xD8` | Left DAC volume = -20 dB |
| `P0_R64` | `0x40` | `0x0C` | Hai kênh DAC mute |
| `P0_R63` | `0x3F` | `0x90` | Chỉ bật Left DAC, lấy slot Left |

**E. Bật ADC**

| Thanh ghi | Hex | Giá trị | Ý nghĩa |
|---|---|---|---|
| `P0_R83`, `R84` | `0x53`, `0x54` | `0x00` | ADC volume 0 dB |
| `P0_R81` | `0x51` | `0xC0` | Bật ADC L và R |
| `P0_R82` | `0x52` | `0x00` | Unmute ADC L và R |

### 5.4. Code init

```c
#define N_REG(t)  (sizeof(t) / sizeof((t)[0]))
#define TRY(x)    do { HAL_StatusTypeDef s_ = (x); if (s_ != HAL_OK) return s_; } while (0)

static const aic_reg_t k_power_p1[] = {
    {0x01, 0x08}, {0x02, 0x01}, {0x0A, 0x63}, {0x47, 0x32}, {0x7B, 0x01},
};
static const aic_reg_t k_clock_p0[] = {
    {0x04, 0x00}, {0x0B, 0x81}, {0x0C, 0x82}, {0x0D, 0x00}, {0x0E, 0x80},
    {0x12, 0x81}, {0x13, 0x82}, {0x14, 0x80}, {0x1B, 0x20}, {0x3C, 0x01},
    {0x3D, 0x01},
};
static const aic_reg_t k_analog_p1[] = {
    /* thu */
    {0x33, 0x68}, {0x34, 0x40}, {0x36, 0x40}, {0x37, 0x40}, {0x39, 0x40},
    {0x3B, 0x00}, {0x3C, 0x00}, {0x3D, 0x00},
    /* phát: chỉ HPL */
    {0x03, 0x00}, {0x0C, 0x08}, {0x0D, 0x00}, {0x14, 0x25}, {0x11, 0x40},
    {0x10, 0x00}, {0x09, 0x20},
};
static const aic_reg_t k_channels_p0[] = {
    {0x41, 0xD8}, {0x40, 0x0C}, {0x3F, 0x90},
    {0x53, 0x00}, {0x54, 0x00}, {0x51, 0xC0}, {0x52, 0x00},
};

/* Điều kiện: IOVDD đã có điện và I2S2 đang phát MCLK.
 * Kết thúc: ADC chạy, DAC ở -20 dB và đang mute. */
HAL_StatusTypeDef aic3204_init(void)
{
    HAL_GPIO_WritePin(GPIOB, GPIO_PIN_1, GPIO_PIN_RESET);
    HAL_Delay(2);
    HAL_GPIO_WritePin(GPIOB, GPIO_PIN_1, GPIO_PIN_SET);
    HAL_Delay(10);

    TRY(aic_page(0));
    TRY(aic_wr(0x01, 0x01));          /* software reset */
    HAL_Delay(10);

    TRY(aic_page(1));
    TRY(aic_table(k_power_p1, N_REG(k_power_p1)));
    HAL_Delay(50);                    /* reference lên trong 40 ms */

    TRY(aic_page(0));
    TRY(aic_table(k_clock_p0, N_REG(k_clock_p0)));

    TRY(aic_page(1));
    TRY(aic_table(k_analog_p1, N_REG(k_analog_p1)));
    TRY(aic_wait(0x3F, 0x80, 3000));  /* P1_R63 D7: HPL đạt gain đã đặt */

    TRY(aic_page(0));
    return aic_table(k_channels_p0, N_REG(k_channels_p0));
}
```

- TI ghi `P1_R20` tính theo tụ ra 47 uF. Mạch này dùng `C30 = 1 uF` với tải 20k, nên thời gian và tiếng "pop" thực tế phải đo lại.
- `U5` bật ngay khi có 5 V, trước khi codec được init. Có thể nghe tiếng "pop" lúc cắm USB và firmware không chặn được.

### 5.5. Mute, unmute, volume

DAC thay đổi volume theo từng nấc 0.5 dB nên không gây tiếng lách tách.

```c
/* Các hàm dưới đây giả định không có luồng khác đang đổi page codec. */

HAL_StatusTypeDef aic3204_dac_mute(bool mute)
{
    TRY(aic_page(0));
    return aic_wr(0x40, mute ? 0x0C : 0x04);   /* kênh Right luôn mute */
}

/* half_db: số nấc 0.5 dB. -40 là -20 dB. Dải cho phép -127..+48. */
HAL_StatusTypeDef aic3204_dac_volume(int8_t half_db)
{
    if (half_db < -127) { half_db = -127; }
    if (half_db > 48)   { half_db = 48; }
    TRY(aic_page(0));
    return aic_wr(0x41, (uint8_t)half_db);
}

/* half_db: 0..95, tức 0..47.5 dB, cho cả hai kênh. */
HAL_StatusTypeDef aic3204_micpga_gain(uint8_t half_db)
{
    if (half_db > 95) { half_db = 95; }
    TRY(aic_page(1));
    TRY(aic_wr(0x3B, half_db));
    return aic_wr(0x3C, half_db);
}

HAL_StatusTypeDef aic3204_output_off(void)
{
    TRY(aic3204_dac_volume(-127));
    TRY(aic_wait(0x26, 0x10, 500));            /* P0_R38 D4: soft-step xong */
    TRY(aic3204_dac_mute(true));
    TRY(aic_wr(0x3F, 0x10));                   /* tắt Left DAC */
    TRY(aic_page(1));
    return aic_wr(0x09, 0x00);                 /* tắt HPL */
}
```

## 6. I2S2 và DMA với HAL

### 6.1. Thứ tự half-word của mẫu 24-bit

Ở chế độ 24/32-bit, STM32 truyền half-word cao trước. DMA đọc bộ nhớ little-endian theo half-word thì gặp nửa thấp trước. Phải hoán đổi hai nửa:

```c
/* Mẫu signed 24-bit, căn trái trong 32 bit. */
static inline uint32_t i2s_pack(int32_t s24)
{
    uint32_t w = (uint32_t)s24 << 8;
    return (w << 16) | (w >> 16);
}

static inline int32_t i2s_unpack(uint32_t raw)
{
    return (int32_t)((raw << 16) | (raw >> 16)) >> 8;
}
```

Nếu quên bước này, tín hiệu nghe như nhiễu lớn. **Hãy thử với biên độ nhỏ trước.**

### 6.2. Bẫy callback ở chế độ circular

Trong HAL FW_F4 V1.24.1, full-duplex có hai hành vi dễ gây lỗi:

1. `HAL_I2SEx_TxRxCpltCallback()` **chỉ được gọi khi DMA ở chế độ Normal**. Ở chế độ Circular, nửa sau của buffer không được báo.
2. `HAL_I2SEx_TxRxHalfCpltCallback()` được gọi **hai lần**, một lần từ DMA RX và một lần từ DMA TX.

Cách tránh, không phụ thuộc phiên bản HAL: gắn callback trực tiếp vào DMA RX ngay sau khi start.

```c
#define AUDIO_FRAMES  1024u                     /* số frame stereo mỗi nửa buffer */

extern I2S_HandleTypeDef hi2s2;
static uint32_t s_tx[2u * 2u * AUDIO_FRAMES];   /* 2 nửa x 2 kênh */
static uint32_t s_rx[2u * 2u * AUDIO_FRAMES];

/* Định nghĩa ở lớp DSP. Chạy trong ngắt, phải xong trước nửa buffer kế tiếp. */
void audio_process(const uint32_t *rx, uint32_t *tx, uint32_t frames);

static void rx_half(DMA_HandleTypeDef *h)
{
    (void)h;
    audio_process(&s_rx[0], &s_tx[0], AUDIO_FRAMES);
}

static void rx_full(DMA_HandleTypeDef *h)
{
    (void)h;
    audio_process(&s_rx[2u * AUDIO_FRAMES], &s_tx[2u * AUDIO_FRAMES], AUDIO_FRAMES);
}

HAL_StatusTypeDef audio_start(void)
{
    /* s_tx là biến static nên ban đầu toàn 0: codec nhận im lặng.
     * Size tính theo mẫu 24-bit, HAL tự nhân đôi thành half-word. */
    TRY(HAL_I2SEx_TransmitReceive_DMA(&hi2s2, (uint16_t *)s_tx, (uint16_t *)s_rx,
                                      2u * 2u * AUDIO_FRAMES));
    hi2s2.hdmarx->XferHalfCpltCallback = rx_half;
    hi2s2.hdmarx->XferCpltCallback     = rx_full;
    hi2s2.hdmatx->XferHalfCpltCallback = NULL;
    hi2s2.hdmatx->XferCpltCallback     = NULL;
    return HAL_OK;
}
```

- Với 1024 frame, mỗi nửa buffer dài khoảng 21.3 ms. Hai buffer chiếm 32 KB RAM.
- Mẫu chẵn là kênh Left, mẫu lẻ là Right. Chỉ **Left** ra loa.
- Không chạy FFT trong callback. Chỉ sao chép dữ liệu, rồi xử lý trong main loop hoặc task.

### 6.3. Trình tự khởi động

```c
bool audio_bringup(void)
{
    if (audio_start() != HAL_OK)          { return false; }  /* có MCLK */
    if (aic3204_init() != HAL_OK)         { return false; }
    return aic3204_dac_mute(false) == HAL_OK;                /* ra loa ở -20 dB */
}
```

## 7. Gain staging

### 7.1. Đường phát

```text
V_HPL (Vrms) = 0.375 × 10^((DAC_dB + HPL_dB + 2) / 20)     với tín hiệu sin 0 dBFS
V_loa (Vrms) = 2 × (R51 / R50) × V_HPL = 2 × V_HPL          (+6 dB)
P_loa        = V_loa² / R_loa
```

Số `+2` là do `PTM_P3/P4` ở CM = 0.75 V cần -2 dB để cho đúng 0.375 Vrms.

| DAC (dB) | HPL (dB) | `V_HPL` (Vrms) | `V_loa` (Vrms) | P trên 8 Ω |
|---:|---:|---:|---:|---:|
| **-20** | **0** | 0.047 | 0.094 | **1.1 mW** (khởi động) |
| -10 | 0 | 0.149 | 0.299 | 11 mW |
| -6 | 0 | 0.237 | 0.473 | 28 mW |
| -2 | 0 | 0.375 | 0.750 | 70 mW |
| 0 | 0 | 0.472 | 0.944 | 0.11 W |
| 0 | +3 | 0.667 | 1.334 | 0.22 W |
| 0 | +6 | 0.942 | 1.884 | 0.44 W |
| 0 | +7 | 1.057 | 2.114 | 0.56 W (sát ngưỡng clip HPL) |

Đây là giá trị tính toán, cần đo lại trên mạch.

> **Mạch hiện tại không đạt 1 W trên 8 Ω.** 1 W cần 2.83 Vrms trên loa, tức HPL phải ra 1.41 Vrms (2.0 Vpeak). HPL chỉ có khoảng 1.5 Vpeak ở common mode 1.5 V, nên trần lý thuyết là khoảng 0.56 W. Muốn gần 1 W phải tăng `R51` lên khoảng 27k. Đây là thay đổi phần cứng, chỉ làm nếu đo thấy thiếu âm lượng.

Tăng dần theo thứ tự: DAC từ -20 dB lên 0 dB, sau đó mới tăng HPL từng 1 dB. HPL gain chỉ để đặt mức khi cấu hình, không dùng làm volume động.

Tần số cắt thấp của ngõ vào ampli: `1 / (2π × 20k × 1 uF) ≈ 8 Hz`.

### 7.2. Đường thu

- Full-scale ADC ở CM = 0.75 V là **0.375 Vrms** (khoảng 0.53 Vpeak) khi channel gain = 0 dB.
- Gain hiệu dụng phụ thuộc điện trở ngõ vào:

| `R_in` | Giá trị `P1_R52/54/55/57` | Gain so với `R_in = 10k` | Cắt thấp với 2.2 uF |
|---|---|---:|---:|
| **10k** | `0x40` | 0 dB | 7.2 Hz |
| 20k | `0x80` | -6 dB | 3.6 Hz |
| 40k | `0xC0` | -12 dB | 1.8 Hz |

- Bắt đầu với MicPGA = 0 dB, tăng dần tới khi đỉnh tín hiệu còn cách full-scale 6 đến 12 dB. Giá trị cuối phụ thuộc mic và hộp cộng hưởng: `TBD`.
- Không bật AGC khi đo biên độ, vì AGC làm thay đổi gain giữa các lần đo.

## 8. Nhiệt và công suất của `LM4871M`

| Thông số (VDD = 5 V, TA = 25 °C) | Giá trị |
|---|---|
| Công suất ra 8 Ω, THD 1 % | 1.2 W (typ) |
| Công suất ra 8 Ω, THD+N 10 % | 1.5 W (typ) |
| `θJA` của SOIC-8 | 140 °C/W |
| `TJ` tối đa | 150 °C |

Công suất tỏa nhiệt xấu nhất: `PD_max = 4 × VDD² / (2π² × RL)`.

| Loa | `PD_max` | Tăng nhiệt (× 140 °C/W) | Nhiệt độ môi trường tối đa |
|---|---:|---:|---|
| **8 Ω** | 0.63 W | 89 °C | khoảng 61 °C |
| 4 Ω | 1.27 W | 177 °C | **Không an toàn ở nhiệt độ phòng** |

- Gói SOIC-8 không có exposed pad. Mức 2 W ở 4 Ω trong datasheet chỉ áp dụng cho gói `LM4871LD` có pad tản nhiệt.
- Với mạch này, coi **8 Ω, khoảng 1 W** là giới hạn trên của ampli. Mức thực tế bị HPL giới hạn ở khoảng 0.56 W.
- Với sóng sin liên tục, tỏa nhiệt lớn nhất xảy ra ở mức công suất trung bình, không phải ở mức to nhất. Kiểm tra nhiệt độ `U5` khi chạy sweep dài.

## 9. Chẩn đoán

| Triệu chứng | Kiểm tra |
|---|---|
| Không thấy `0x18` | Đã cắm USB-C chưa? `IOVDD` có 3.3 V? `PB1` đang HIGH? |
| `aic_wait` timeout ở `P1_R63` | `MCLK` có chạy không? Đọc `P1_R2`, bit D0 phải là 1 |
| Codec trả lời nhưng không có tiếng | `P0_R64` đã unmute? `P0_R37` D7 (DAC) và D5 (HPL) phải là 1 |
| Tiếng nhiễu lớn | Quên hoán đổi half-word (mục 6.1), hoặc `P0_R27` không khớp `DataFormat` |
| Chỉ xử lý được nửa buffer | Bẫy callback circular (mục 6.2) |
| ADC toàn số 0 | `P0_R82` còn mute, hoặc DMA RX chọn sai stream/channel |
| Mic không có tín hiệu | Đo `MICBIAS` khoảng 2.075 V, kiểm tra loại mic electret |
| Méo khi tăng volume | HPL clip (quá +7 dB) hoặc ampli quá tải |
| Dòng cao, `U5` nóng khi im lặng | Rút loa ngay, kiểm tra `J14` có chạm `GND` không |

Đọc cờ quá dòng HPL ở `P0_R44` D7. Cờ tự xóa khi đọc.

## 10. Mục cần xác nhận trên mạch thật

| Mục | Trạng thái |
|---|---|
| Điện áp `AVDD` thực tế (danh định 1.72 V) | Cần đo |
| Tiếng "pop" khi cấp nguồn và khi bật HPL | Cần đo |
| MicPGA gain cho mic và hộp cộng hưởng | `TBD` |
| Biên độ phát và dải tần sweep | `TBD`, xem [04](04_dsp_architecture_bringup.md) |
| Nhiệt độ `U5` khi phát liên tục | Cần đo |
