# 03 — Board 2 (`ui_board`): MCP23008 + EC11 + SSD1306 I2C qua `I2C2`

> **Nguồn tham chiếu:** netlist `.tmp/p1/check_plan/net_21_verify.net` (Plan 21) và `.tmp/22_firmware_docs_setup.md`.
> `TBD` = chưa chốt / phụ thuộc đo thực nghiệm. Các giá trị đã xác minh (pin, net, địa chỉ, giá trị linh kiện) **không được thay đổi tùy ý**.
>
> Liên kết: [README.md](./README.md) · [01_hardware_pinmap_cubemx.md](./01_hardware_pinmap_cubemx.md) · [02_codec_audio_amp.md](./02_codec_audio_amp.md) · [04_dsp_architecture_bringup.md](./04_dsp_architecture_bringup.md)

## Mục lục

1. [Tổng quan và kết nối vật lý](#1-tổng-quan-và-kết-nối-vật-lý)
2. [Cấu hình I2C2 trên STM32F411](#2-cấu-hình-i2c2-trên-stm32f411)
3. [U20 MCP23008 (0x20)](#3-u20-mcp23008-0x20)
4. [Encoder EC11 (SW20, SW21)](#4-encoder-ec11-sw20-sw21)
5. [J20 SSD1306 128x64 (0x3C)](#5-j20-ssd1306-128x64-0x3c)
6. [Test point TP20 - TP25 và chẩn đoán](#6-test-point-tp20---tp25-và-chẩn-đoán)
7. [Liên kết và bước tiếp theo](#7-liên-kết-và-bước-tiếp-theo)

---

## 1. Tổng quan và kết nối vật lý

Toàn bộ Board 2 (`ui_board`) được cấp nguồn và giao tiếp qua **duy nhất một cáp JST-SH 4-pin**:
`J11 (I2C2_EXT)` trên Board 1 ↔ `J21 (B1_I2C2_EXT)` trên Board 2. Các net `UI_3V3` / `UI_GND` là local net trong sheet `ui_board` — **cách ly hoàn toàn** với Board 1 ngoài cáp này.

| `J11` (Board 1) | Chân MCU | `J21` (Board 2) | Net Board 2 | Ghi chú |
|---|---|---|---|---|
| `1` | `PB3` (`I2C2_SDA`, `AF09`) | `1` | `UI_SDA` | Kéo lên `R44 = 4.7 kΩ` → `UI_3V3` (trên Board 2) |
| `2` | `PB10` (`I2C2_SCL`, `AF04`) | `2` | `UI_SCL` | Kéo lên `R43 = 4.7 kΩ` → `UI_3V3` (trên Board 2) |
| `3` | `3v3_sys` | `3` | `UI_3V3` | Nguồn cho Board 2 |
| `4` | `GND` | `4` | `UI_GND` | — |
| `MP` | `GND` | `MP` | `UI_GND` | Mount pin |

- Bus **I2C2**, tốc độ mục tiêu **400 kHz (Fast Mode)**.
- Trên bus có 2 thiết bị: `U20 MCP23008-xSO` (**0x20**) và `J20 SSD1306` (**0x3C**).
- **Lưu ý bắt buộc trong CubeMX:** `SYS → Debug = Serial Wire` và **TẮT SWO**, nếu không `PB3` bị chiếm bởi `SWO` → `I2C2_SDA` không hoạt động.
- Pull-up I2C2 nằm **trên Board 2** (`R43`, `R44`). Nếu chưa cắm cáp `J21`, bus `PB3/PB10` không có pull-up → `HAL_I2C_IsDeviceReady` sẽ fail.

```mermaid
flowchart LR
    subgraph BOARD1["Board 1"]
        MCU["IC1 STM32F411CCU6TR<br/>PB3 = I2C2_SDA (AF09)<br/>PB10 = I2C2_SCL (AF04)"]
        J11["J11 I2C2_EXT<br/>1=SDA, 2=SCL, 3=3v3_sys, 4=GND"]
    end

    subgraph BOARD2["Board 2 — ui_board"]
        J21["J21 B1_I2C2_EXT<br/>1=UI_SDA, 2=UI_SCL, 3=UI_3V3,<br/>4=UI_GND, MP=UI_GND"]
        PU["R43 4.7k (UI_SCL)<br/>R44 4.7k (UI_SDA)<br/>→ UI_3V3"]
        U20["U20 MCP23008-xSO<br/>addr 0x20"]
        J20["J20 OLED SSD1306 128x64<br/>addr 0x3C"]
        SW20["SW20 EC11_FREQ<br/>RC 10k / 100nF"]
        SW21["SW21 EC11_AMP<br/>RC 10k / 100nF"]
        TP["TP20..TP25<br/>Test points"]
    end

    MCU <-->|"1 cáp JST-SH 4P"| J11
    J11 <--> J21
    J21 --- UI_SDA_NET(("UI_SDA"))
    J21 --- UI_SCL_NET(("UI_SCL"))
    UI_SCL_NET --- PU
    UI_SDA_NET --- PU
    UI_SCL_NET --- U20
    UI_SDA_NET --- U20
    UI_SCL_NET --- J20
    UI_SDA_NET --- J20
    U20 -->|"GP0/GP1/GP2"| SW20
    U20 -->|"GP3/GP4/GP5"| SW21
    U20 -->|"GP6 = OLED_RST"| J20
    TP -.->|"UI_SDA / UI_SCL / OLED_RST"| J20
    TP -.->|"UI_GND / UI_3V3"| J21
```

---

## 2. Cấu hình I2C2 trên STM32F411

### 2.1. CubeMX

| Mục | Giá trị |
|---|---|
| Peripheral | `I2C2` |
| Mode | `I2C` (Standard/Fast) |
| Speed Mode | **Fast Mode**, `400000 Hz` |
| GPIO | `PB3` = `I2C2_SDA` (AF9), `PB10` = `I2C2_SCL` (AF4); Open-Drain; Speed `Very High`; **không bật pull-up nội** (pull-up ngoài 4.7 kΩ trên Board 2) |
| Clock | `I2C2` trên APB1 — CubeMX tự tính `TIMINGR` (không hard-code trong tài liệu này) |
| SYS Debug | **Serial Wire (SWD-only, SWO OFF)** — bắt buộc để giải phóng `PB3` |
| DMA (tùy chọn) | Nếu muốn OLED không chặn CPU: `I2C2_TX` (DMA1, stream theo CubeMX), độ ưu tiên `High` |

### 2.2. Khởi tạo HAL (skeleton)

```c
/* App/bus/i2c_bus.c */
#include "main.h"

extern I2C_HandleTypeDef hi2c2;

/* Gọi sau MX_I2C2_Init() (do CubeMX sinh trong Core/Src/main.c) */
int32_t i2c2_init(void)
{
    /* CubeMX đã cấu hình timing Fast Mode 400 kHz và GPIO AF.
       Nếu cấu hình tay: dùng HAL_I2C_Init với hi2c2.Init.ClockSpeed = 400000. */
    return (hi2c2.State == HAL_I2C_STATE_READY) ? 0 : -1;
}

/* Quét toàn bus I2C2 — kỳ vọng thấy 0x20 (MCP23008) và 0x3C (SSD1306) */
void i2c2_scan(void)
{
    for (uint16_t addr = 0x08u; addr < 0x78u; addr++) {
        if (HAL_I2C_IsDeviceReady(&hi2c2, (uint16_t)(addr << 1), 2u, 10u) == HAL_OK) {
            /* printf("[I2C2] found 0x%02X\r\n", (unsigned)addr); */
        }
    }
}
```

- Thời gian phát hiện tối đa: 112 địa chỉ × 3 lần thử × 10 ms timeout (worst case) → chạy một lần lúc bring-up, không chạy trong vòng lặp chính.
- `HAL_I2C_IsDeviceReady` dùng địa chỉ **8-bit** (`addr << 1`).

---

## 3. U20 MCP23008 (`0x20`)

### 3.1. Đấu chân

| Pin | Tên | Net / kết nối | Ghi chú |
|---|---|---|---|
| 1 | `SCL` | `UI_SCL` | + `R43 = 4.7 kΩ` lên `UI_3V3` |
| 2 | `SDA` | `UI_SDA` | + `R44 = 4.7 kΩ` lên `UI_3V3` |
| 3 | `A2` | `UI_GND` | Địa chỉ 7-bit `0x20` (`A2=A1=A0=0`) |
| 4 | `A1` | `UI_GND` | |
| 5 | `A0` | `UI_GND` | |
| 6 | `~RESET` | `Net-(U20-~{RESET})` | Kéo lên `R46 = 10 kΩ` → `UI_3V3` |
| 7 | `NC` | **hidden no_connect** | Không nối dây, không đặt flag trong schematic |
| 8 | `INT` | `no_connect` | **Không dùng interrupt → polling** |
| 9 | `VSS` | `UI_GND` | |
| 10 | `GP0` | `ENC1_A` | `SW20.A` sau RC |
| 11 | `GP1` | `ENC1_B` | `SW20.B` sau RC |
| 12 | `GP2` | `ENC1_SW` | `SW20.S1` sau RC |
| 13 | `GP3` | `ENC2_A` | `SW21.A` sau RC |
| 14 | `GP4` | `ENC2_B` | `SW21.B` sau RC |
| 15 | `GP5` | `ENC2_SW` | `SW21.S1` sau RC |
| 16 | `GP6` | `OLED_RST` | Ra điều khiển `RES#` của `J20.14`; `R45 = 10 kΩ` pull-up + `C54 = 100 nF` xuống `UI_GND` |
| 17 | `GP7` | `no_connect` | Không dùng |
| 18 | `VDD` | `UI_3V3` | Decoupling `C53 = 100 nF` → `UI_GND` |

### 3.2. Bảng bit `GP0..GP7`

| Bit | Pin | Net | Chức năng | Hướng (`IODIR`) | Mức tác động |
|---|---|---|---|---|---|
| 0 | 10 | `ENC1_A` | Quadrature A của `SW20` | Input (`1`) | Active-LOW (đóng về `UI_GND`) |
| 1 | 11 | `ENC1_B` | Quadrature B của `SW20` | Input (`1`) | Active-LOW |
| 2 | 12 | `ENC1_SW` | Nút nhấn (`S1`) của `SW20` | Input (`1`) | Active-LOW (nhấn = `0`) |
| 3 | 13 | `ENC2_A` | Quadrature A của `SW21` | Input (`1`) | Active-LOW |
| 4 | 14 | `ENC2_B` | Quadrature B của `SW21` | Input (`1`) | Active-LOW |
| 5 | 15 | `ENC2_SW` | Nút nhấn (`S1`) của `SW21` | Input (`1`) | Active-LOW |
| 6 | 16 | `OLED_RST` | Reset OLED `RES#` | **Output (`0`)** | `0` = reset OLED, `1` = thả (nhờ `R45` kéo lên) |
| 7 | 17 | — | Không dùng | Input (`1`) | — |

**`IODIR = 0xBF`** ⇔ `0b1011_1111`: bit 7 = 1 (input), bit 6 = 0 (output), bit 5..0 = 1 (input).
Hướng mặc định sau khi reset của MCP23008 là `0xFF` (tất cả input) → **phải ghi `IODIR = 0xBF`** trước khi dùng `GP6`.

### 3.3. Bản đồ thanh ghi MCP23008 (theo datasheet Microchip MCP23008)

| Địa chỉ | Tên | Chức năng | Giá trị dùng trong dự án |
|---|---|---|---|
| `0x00` | `IODIR` | Hướng chân: 1 = input, 0 = output | **`0xBF`** |
| `0x01` | `IPOL` | Đảo cực tính input (1 = đảo) | `0x00` (xử lý active-LOW trong phần mềm) |
| `0x02` | `GPINTEN` | Enable interrupt-on-change | `0x00` (không dùng) |
| `0x03` | `DEFVAL` | Giá trị so sánh mặc định cho interrupt | `0x00` (không dùng) |
| `0x04` | `INTCON` | Điều khiển điều kiện interrupt | `0x00` (không dùng) |
| `0x05` | `IOCON` | Cấu hình chung | mặc định `0x00` |
| `0x06` | `GPPU` | Pull-up nội (1 = bật) | `0x00` (đã có pull-up ngoài 10 kΩ) |
| `0x07` | `INTF` | Cờ interrupt | đọc không dùng |
| `0x08` | `INTCAP` | Giá trị bắt tại interrupt | đọc không dùng |
| `0x09` | `GPIO` | Mức logic của port (đọc/ghi) | Đọc trạng thái encoder mỗi 2 ms |
| `0x0A` | `OLAT` | Chốt output | Ghi `0x00`/`0x40` để tạo xung `GP6` |

- Ghi/đọc `GP6`: dùng `OLAT` (ghi `0x40` = bit 6 = 1, ghi `0x00` = bit 6 = 0). Chỉ nên thay đổi bit 6; các bit khác là input nên giá trị latch không ảnh hưởng.
- Đọc input: `GPIO` (`0x09`); các bit 0..5 ở mức thấp khi công tắc tương ứng đóng về `UI_GND`.

### 3.4. Mã nguồn mẫu (HAL)

```c
/* App/ui/mcp23008.h */
#define MCP23008_ADDR_7BIT  0x20u
#define MCP23008_ADDR_8BIT  (MCP23008_ADDR_7BIT << 1)   /* 0x40: write, 0x41: read */

#define MCP23008_REG_IODIR  0x00u
#define MCP23008_REG_IPOL   0x01u
#define MCP23008_REG_GPPU   0x06u
#define MCP23008_REG_GPIO   0x09u
#define MCP23008_REG_OLAT   0x0Au

int32_t  mcp23008_init(void);
int32_t  mcp23008_write_reg(uint8_t reg, uint8_t val);
int32_t  mcp23008_read_reg(uint8_t reg, uint8_t *val);
void     mcp23008_oled_reset_pulse_10ms(void);
```

```c
/* App/ui/mcp23008.c */
#include "main.h"
#include "ui/mcp23008.h"

extern I2C_HandleTypeDef hi2c2;

int32_t mcp23008_write_reg(uint8_t reg, uint8_t val)
{
    uint8_t b[2] = { reg, val };
    return (HAL_I2C_Master_Transmit(&hi2c2, MCP23008_ADDR_8BIT, b, 2u, 10u) == HAL_OK) ? 0 : -1;
}

int32_t mcp23008_read_reg(uint8_t reg, uint8_t *val)
{
    if (HAL_I2C_Master_Transmit(&hi2c2, MCP23008_ADDR_8BIT, &reg, 1u, 10u) != HAL_OK) {
        return -1;
    }
    if (HAL_I2C_Master_Receive(&hi2c2, MCP23008_ADDR_8BIT | 1u, val, 1u, 10u) != HAL_OK) {
        return -1;
    }
    return 0;
}

int32_t mcp23008_init(void)
{
    if (mcp23008_write_reg(MCP23008_REG_IODIR, 0xBFu) != 0) return -1; /* GP6 out, GP0..5 + GP7 in */
    if (mcp23008_write_reg(MCP23008_REG_IPOL,  0x00u) != 0) return -1; /* xử lý active-LOW bằng SW */
    if (mcp23008_write_reg(MCP23008_REG_GPPU,  0x00u) != 0) return -1; /* đã có pull-up ngoài 10k */
    if (mcp23008_write_reg(MCP23008_REG_OLAT,  0x40u) != 0) return -1; /* GP6 = 1: OLED thoát reset */
    return 0;
}

/* Trình tự reset OLED: GP6 = 0 giữ 10 ms -> GP6 = 1 đợi 10 ms rồi mới init OLED */
void mcp23008_oled_reset_pulse_10ms(void)
{
    (void)mcp23008_write_reg(MCP23008_REG_OLAT, 0x00u);  /* GP6 = 0 */
    HAL_Delay(10);
    (void)mcp23008_write_reg(MCP23008_REG_OLAT, 0x40u);  /* GP6 = 1 */
    HAL_Delay(10);
}
```

Thứ tự khởi động khuyến nghị: `i2c2_init()` → `mcp23008_init()` → `mcp23008_oled_reset_pulse_10ms()` → `ssd1306_init()`.

---

## 4. Encoder EC11 (`SW20`, `SW21`)

### 4.1. Phần cứng

| Encoder | Value trong schematic | Kênh | Trở kéo lên 10 kΩ | Trở nối tiếp 10 kΩ | Tụ lọc 100 nF | Net sau lọc | Chân MCP23008 |
|---|---|---|---|---|---|---|---|
| `SW20` | `EC11_FREQ` | A | `R31` | `R32` | `C46` | `ENC1_A` | `GP0` (pin 10) |
| `SW20` | `EC11_FREQ` | B | `R33` | `R34` | `C47` | `ENC1_B` | `GP1` (pin 11) |
| `SW20` | `EC11_FREQ` | S1 (nút) | `R35` | `R36` | `C48` | `ENC1_SW` | `GP2` (pin 12) |
| `SW21` | `EC11_AMP` | A | `R37` | `R38` | `C49` | `ENC2_A` | `GP3` (pin 13) |
| `SW21` | `EC11_AMP` | B | `R39` | `R40` | `C50` | `ENC2_B` | `GP4` (pin 14) |
| `SW21` | `EC11_AMP` | S1 (nút) | `R41` | `R42` | `C51` | `ENC2_SW` | `GP5` (pin 15) |

- Chân `C` và `S2` của cả 2 encoder nối trực tiếp `UI_GND`.
- Mỗi kênh: **pull-up 10 kΩ** lên `UI_3V3` + **series 10 kΩ** vào công tắc + **100 nF** xuống `UI_GND`.
- Hằng số thời gian lọc RC ≈ `10 kΩ × 100 nF = 1 ms` (lúc nhả; khi đóng công tắc còn ~`5 kΩ × 100 nF = 0.5 ms` do pull-up song song). Đủ chống dội tiếp điểm và cho phép lấy mẫu `2 ms`.
- Tác động **active-LOW**: công tắc đóng → chân về `UI_GND` → bit đọc được = `0`.

### 4.2. Quy tắc giải mã

- Lấy mẫu `GPIO` **mỗi 2 ms** (500 Hz) → mỗi lần đọc 1 byte `GPIO` cho cả 2 encoder. Tốc độ quay tay thấp hơn rất nhiều so với 500 Hz nên mỗi trạng thái quadrature được lấy mẫu nhiều lần.
- Mỗi encoder giữ trạng thái trước `(A,B)` 2 bit; dùng bảng tra 16 mục (Gray sequence) để cộng/trừ một bộ đếm quadrature.
- Một chu kỳ quadrature đầy đủ (4 bước) tương ứng **`EC11_EDGES_PER_DETENT`** bước; giá trị này **`TBD`** tùy biến thể EC11 thực tế (thường 4 bước/nấc — xác nhận khi quay thử 1 vòng).
- Nút nhấn `S1`: chống dội mềm bằng 2 mẫu liên tiếp (`≈ 4 ms`).

Bảng tra (index = `prev[1:0] << 2 | curr[1:0]`, thứ tự bit `AB`):

| prev \ curr | `00` | `01` | `10` | `11` |
|---|---|---|---|---|
| `00` | 0 | +1 | −1 | 0 |
| `01` | −1 | 0 | 0 | +1 |
| `10` | +1 | 0 | 0 | −1 |
| `11` | 0 | −1 | +1 | 0 |

Chuỗi hợp lệ theo một chiều: `00 → 01 → 11 → 10 → 00` (cộng +4 mỗi chu kỳ); chiều ngược lại trừ −4. Nếu chiều tăng bị ngược với ý muốn, đảo dấu hoặc hoán đổi A/B.

### 4.3. Mã nguồn mẫu

```c
/* App/ui/ec11.h */
#define EC11_EDGES_PER_DETENT 4  /* TBD: xác nhận theo biến thể EC11 thực tế */

typedef struct {
    uint8_t ab_prev;          /* (A<<1)|B của lần lấy mẫu trước */
    int32_t quad_acc;         /* tổng bước quadrature (1/4 nấc) */
    int32_t detent;           /* số nấc hiện tại */
    int32_t detent_delta;     /* số nấc thay đổi kể từ lần đọc cuối */
    uint8_t sw_stable;        /* 1 = nhả, 0 = nhấn */
    uint8_t sw_cnt;
    uint8_t sw_pressed_evt;   /* cờ sự kiện: vừa nhấn */
    uint8_t sw_released_evt;  /* cờ sự kiện: vừa nhả */
} ec11_t;

void ec11_update(ec11_t *e, uint8_t a_raw, uint8_t b_raw, uint8_t sw_pressed);
```

```c
/* App/ui/ec11.c */
#include "ui/ec11.h"

static const int8_t quad_lut[16] = {
    /* prev=00 */  0,  1, -1,  0,
    /* prev=01 */ -1,  0,  0,  1,
    /* prev=10 */  1,  0,  0, -1,
    /* prev=11 */  0, -1,  1,  0
};

void ec11_update(ec11_t *e, uint8_t a_raw, uint8_t b_raw, uint8_t sw_pressed)
{
    uint8_t st = (uint8_t)(((a_raw & 1u) << 1) | (b_raw & 1u));
    e->quad_acc += quad_lut[(uint8_t)((e->ab_prev << 2) | st)];
    e->ab_prev = st;

    int32_t d = e->quad_acc / EC11_EDGES_PER_DETENT;
    e->detent_delta += d - e->detent;
    e->detent = d;

    /* Nút nhấn: ổn định 2 mẫu liên tiếp (≈ 4 ms tại chu kỳ 2 ms) */
    if (sw_pressed == e->sw_stable) {
        e->sw_cnt = 0;
    } else if (++e->sw_cnt >= 2u) {
        e->sw_cnt = 0;
        e->sw_stable = sw_pressed;
        if (sw_pressed) {
            e->sw_pressed_evt = 1;
        } else {
            e->sw_released_evt = 1;
        }
    }
}
```

```c
/* App/ui/ui_task.c — gọi từ tick 2 ms (TIM/SysTick flag, không gọi trong ISR nếu I2C blocking) */
#include "main.h"
#include "ui/mcp23008.h"
#include "ui/ec11.h"

static ec11_t enc_freq;   /* SW20 EC11_FREQ -> điều chỉnh tần số phát */
static ec11_t enc_amp;    /* SW21 EC11_AMP  -> điều chỉnh biên độ phát */

void ui_ec11_poll_2ms(void)
{
    uint8_t raw = 0xFFu;
    if (mcp23008_read_reg(MCP23008_REG_GPIO, &raw) != 0) {
        return; /* lỗi bus: giữ nguyên trạng thái, thử lại lần sau */
    }
    /* active-LOW: mức thấp = công tắc đóng */
    ec11_update(&enc_freq, (uint8_t)((raw >> 0) & 1u), (uint8_t)((raw >> 1) & 1u),
                (uint8_t)((((raw >> 2) & 1u) == 0u) ? 1u : 0u));
    ec11_update(&enc_amp,  (uint8_t)((raw >> 3) & 1u), (uint8_t)((raw >> 4) & 1u),
                (uint8_t)((((raw >> 5) & 1u) == 0u) ? 1u : 0u));
}

/* Tiêu thụ sự kiện trong vòng lặp chính (không xử lý trong poll) */
void ui_take_encoder_events(int32_t *freq_delta, int32_t *amp_delta,
                            uint8_t *freq_click, uint8_t *amp_click)
{
    *freq_delta = enc_freq.detent_delta;
    *amp_delta  = enc_amp.detent_delta;
    enc_freq.detent_delta = 0;
    enc_amp.detent_delta  = 0;

    *freq_click = enc_freq.sw_pressed_evt;
    *amp_click  = enc_amp.sw_pressed_evt;
    enc_freq.sw_pressed_evt = 0;
    enc_amp.sw_pressed_evt  = 0;
    enc_freq.sw_released_evt = 0;
    enc_amp.sw_released_evt  = 0;
}
```

**Lưu ý:**
- I2C đọc `GPIO` tốn ~0.1–0.2 ms tại 400 kHz → nên gọi `ui_ec11_poll_2ms()` từ vòng lặp chính với cờ `tick_2ms`, **không** gọi trực tiếp trong ISR.
- `SW20` (`EC11_FREQ`) dùng để chỉnh tần số phát của DDS; `SW21` (`EC11_AMP`) chỉnh biên độ — bước nhảy cụ thể `TBD` theo UI.
- Nếu sau 1 vòng xoay thấy số nấc bị gấp đôi/gấp bốn, đổi `EC11_EDGES_PER_DETENT` theo biến thể encoder thực tế.

---

## 5. J20 SSD1306 128x64 (`0x3C`)

### 5.1. Phần cứng (đã xác minh)

- Module/OLED pad hàn 30-pin, footprint `Display:OLED-128O064D`, chế độ **I2C**:
  - `BS1 (pin 11) = UI_3V3` — **bắt buộc kéo cao để chọn I2C**.
  - `BS0 = BS2 = CS# = SA0 = UI_GND` → bus mode I2C, địa chỉ 7-bit **`0x3C`** (8-bit `0x78` ghi / `0x79` đọc).
  - `D0 (pin 18) = UI_SCL`; **`D1 (pin 19) = D2 (pin 20) = UI_SDA`** — bắt buộc nối chung `D1` và `D2` thì OLED mới phát ACK.
  - `RES# (pin 14) = OLED_RST` ← `U20.GP6` (có `R45 = 10 kΩ` pull-up + `C54 = 100 nF` xuống `UI_GND`).
  - `pin 7 = NC` (no_connect).
  - `IREF (pin 26) = OLED_IREF` → `R30 = 390 kΩ` → `UI_GND`.
  - `VCOMH (pin 27) = OLED_VCOMH` → `C44 = 4.7 µF/16V` → `UI_GND`.
  - `VCC (pin 28) = OLED_VCC` → `C45 = 4.7 µF/16V` → `UI_GND`; đo tại `TP24`, kỳ vọng **~7.2–7.5 V** khi charge pump bật.
  - `VBAT (pin 6)`, `VDD (pin 9)` = `UI_3V3`; lọc bởi `C42 = C43 = 1 µF/16V` và `C52 = 10 µF/16V`.
  - `C2N/C2P (pin 2/3)` → `C40 = 1 µF/16V`; `C1P/C1N (pin 4/5)` → `C41 = 1 µF/16V` (tụ bơm điện tích, chịu ≥ 16 V).
  - Các chân GND: `1, 8, 10, 12, 13, 15, 16, 17, 21, 22, 23, 24, 25, 29, 30` → `UI_GND` (gồm `GND/VSS`, nhóm `BS0/BS2/CS#/SA0`, `RW/RD`, `D3–D7`, `VLSS`, `GND`).

### 5.2. Giao thức I2C SSD1306

- Địa chỉ 7-bit `0x3C` → HAL 8-bit `0x78`.
- Byte điều khiển (Control byte) đứng đầu mỗi transaction:
  - `0x00` — chuỗi **lệnh** (Co = 0, D/C# = 0).
  - `0x40` — chuỗi **dữ liệu** (Co = 0, D/C# = 1).
- Trình tự chuẩn: kéo `RES#` thấp 10 ms → thả cao 10 ms → gửi chuỗi lệnh init → ghi framebuffer.

### 5.3. Chuỗi khởi tạo (bắt buộc có charge pump)

```c
/* App/ui/oled_ssd1306.c */
#include "main.h"
#include <string.h>
#include "ui/oled_ssd1306.h"

extern I2C_HandleTypeDef hi2c2;

#define OLED_ADDR_8BIT   0x78u   /* 0x3C << 1 */
#define OLED_WIDTH       128u
#define OLED_PAGES       8u      /* 64 dòng / 8 = 8 page */

/* Các giá trị theo datasheet SSD1306 / chuẩn module 128x64.
   Contrast (0x81) và vài tham số có thể tinh chỉnh: TBD theo module thực tế. */
static const uint8_t oled_init_seq[] = {
    0xAEu,        /* display OFF */
    0xD5u, 0x80u, /* clock divide ratio / oscillator frequency */
    0xA8u, 0x3Fu, /* multiplex ratio: 64 dòng */
    0xD3u, 0x00u, /* display offset = 0 */
    0x40u,        /* display start line = 0 */
    0x8Du, 0x14u, /* CHARGE PUMP: BẬT (bắt buộc, nếu không VCC không bơm ~7.5V) */
    0x20u, 0x00u, /* memory addressing mode = horizontal */
    0xA1u,        /* segment remap: cột 127 -> SEG0 */
    0xC8u,        /* COM output scan direction remapped */
    0xDAu, 0x12u, /* COM pins hardware configuration (128x64) */
    0x81u, 0x7Fu, /* contrast (TBD: tinh chỉnh) */
    0xD9u, 0xF1u, /* pre-charge period */
    0xDBu, 0x40u, /* VCOMH deselect level */
    0xA4u,        /* entire display ON: resume theo RAM */
    0xA6u,        /* normal display (không đảo màu) */
    0x2Eu,        /* deactivate scroll */
    0xAFu,        /* display ON */
};

static int32_t oled_tx(uint8_t control, const uint8_t *data, uint16_t len)
{
    /* Buffer tối đa: 1 control byte + 32 byte dữ liệu (đủ để chia nhỏ khối lệnh) */
    uint8_t buf[1u + 32u];
    while (len > 0u) {
        uint16_t n = (len > 32u) ? 32u : len;
        buf[0] = control;
        memcpy(&buf[1], data, n);
        if (HAL_I2C_Master_Transmit(&hi2c2, OLED_ADDR_8BIT, buf, (uint16_t)(n + 1u), 20u) != HAL_OK) {
            return -1;
        }
        data += n;
        len = (uint16_t)(len - n);
    }
    return 0;
}

int32_t ssd1306_send_init(void)
{
    return oled_tx(0x00u, oled_init_seq, (uint16_t)sizeof(oled_init_seq));
}
```

> **Bắt buộc:** cặp lệnh `0x8D, 0x14` phải có trong chuỗi init, nếu thiếu `OLED_VCC` (TP24) sẽ không đạt ~7.2–7.5 V và màn hình không sáng.

### 5.4. Framebuffer và chiến lược cập nhật page-by-page

- Framebuffer: `uint8_t oled_fb[8][128]` (1024 byte, mỗi bit là 1 pixel đơn sắc — 128×64 / 8).
- Chế độ địa chỉ **horizontal** (`0x20, 0x00`): đặt cửa sổ cột 0..127 và page 0..7 một lần đầu mỗi frame bằng lệnh:
  `0x21, 0x00, 0x7F, 0x22, 0x00, 0x07` (set column range, set page range).
  Sau đó ghi 128 byte mỗi page; con trỏ nội của SSD1306 **tự sang page kế tiếp** nên có thể xen kẽ thao tác với thiết bị khác (MCP23008) giữa các page.
- Ghi 1 page = transaction dữ liệu `0x40` + 128 byte = 129 byte.
- **Ngân sách thời gian tại 400 kHz** (9 bit/byte, kể cả ACK):
  - 1 page ≈ `129 × 9 / 400 000 ≈ 2.9 ms`.
  - 8 page (1 frame đầy đủ) ≈ `23.2 ms` + lệnh đặt cửa sổ (~0.2 ms) ≈ **23.4 ms**.
  - 1 lần đọc encoder (`MCP23008`): ghi 1 byte địa chỉ thanh ghi + đọc 1 byte ≈ `4 × 9 / 400 000 ≈ 0.09 ms` (chưa kể overhead HAL).
- Với mục tiêu **10–15 FPS**: chu kỳ frame 66.7–100 ms. Trong 66.7 ms chỉ dùng ~23.4 ms bus cho OLED, thời gian còn lại đủ cho polling encoder 2 ms/lần (~33 lần). Nhờ chia frame thành 8 lần ghi page, mỗi lần ghi chỉ chặn bus ~2.9 ms → độ trễ đọc encoder tối đa ~3 ms (đạt yêu cầu UI).

```c
/* App/ui/oled_ssd1306.c (tiếp) */
static uint8_t  oled_fb[OLED_PAGES][OLED_WIDTH];
static uint8_t  oled_frame_active;
static uint8_t  oled_page_next;
static uint32_t oled_frame_start_ms;

static const uint8_t oled_set_window[] = { 0x21u, 0x00u, 0x7Fu, 0x22u, 0x00u, 0x07u };

static int32_t oled_write_page(uint8_t page)
{
    uint8_t buf[1u + OLED_WIDTH];
    buf[0] = 0x40u;                 /* control byte: data stream */
    memcpy(&buf[1], oled_fb[page], OLED_WIDTH);
    if (HAL_I2C_Master_Transmit(&hi2c2, OLED_ADDR_8BIT, buf, (uint16_t)sizeof(buf), 30u) != HAL_OK) {
        return -1;
    }
    return 0;
}

void ssd1306_render_task_2ms(uint32_t now_ms)
{
    /* Gọi nhịp 2 ms, SAU khi đã poll encoder (ui_ec11_poll_2ms). */
    const uint32_t frame_period_ms = 66u;  /* 66 ms ~ 15 FPS; 100 ms ~ 10 FPS (TBD) */

    if (oled_frame_active) {
        if (oled_write_page(oled_page_next) != 0) {
            oled_frame_active = 0;         /* lỗi bus: hủy frame, thử lại ở nhịp sau */
            return;
        }
        if (++oled_page_next >= OLED_PAGES) {
            oled_frame_active = 0;
            oled_frame_start_ms = now_ms;
        }
        return;
    }

    if ((uint32_t)(now_ms - oled_frame_start_ms) >= frame_period_ms) {
        oled_frame_start_ms = now_ms;
        if (oled_tx(0x00u, oled_set_window, (uint16_t)sizeof(oled_set_window)) == 0) {
            oled_page_next = 0;
            oled_frame_active = 1;
        }
    }
}

/* Truy cập framebuffer cho lớp UI (vẽ text/số/icon): */
uint8_t *ssd1306_framebuffer(void)
{
    return &oled_fb[0][0];
}
```

- Hàm vẽ (chữ, số, thanh biên độ, trạng thái) chỉ sửa `oled_fb`; việc truyền ra OLED do `ssd1306_render_task_2ms()` đảm nhiệm.
- Có thể nâng FPS bằng cách giảm `frame_period_ms` hoặc dùng `HAL_I2C_Master_Transmit_DMA` cho từng page; `TBD` theo yêu cầu UI thực tế.

---

## 6. Test point TP20 - TP25 và chẩn đoán

### 6.1. Bảng test point (đã xác minh qua netlist)

| TP | Value | Net | Vị trí đo | Kỳ vọng / cách dùng |
|---|---|---|---|---|
| `TP20` | `TP_GND` | `UI_GND` | Mass tham chiếu | Kẹp que đen đồng hồ / GND logic analyzer |
| `TP21` | `TP_3V3` | `UI_3V3` | Nguồn Board 2 | `TP21 − TP20 = 3.3 V ±5%` khi hệ thống cấp nguồn |
| `TP22` | `TP_SDA` | `UI_SDA` | Dữ liệu I2C2 | Idle 3.3 V; logic analyzer decode khung gửi tới `0x20` và `0x3C` |
| `TP23` | `TP_SCL` | `UI_SCL` | Clock I2C2 | Idle 3.3 V; burst clock 400 kHz khi truyền |
| `TP24` | `TP_OLED_VCC` | `OLED_VCC` | Charge pump ra của OLED (`J20.28/C45`) | **~7.2–7.5 V** sau khi đã gửi `0x8D, 0x14`; ~0 V nếu charge pump tắt/lỗi. **Không kết nối vào ngõ logic 3.3 V** |
| `TP25` | `TP_OLED_RST` | `OLED_RST` | Reset OLED (`J20.14` ← `U20.GP6`) | Cao ~3.3 V sau init (nhờ `R45` 10k); xung thấp 10 ms trong `oled_reset_pulse` |

### 6.2. Quy trình chẩn đoán bằng đồng hồ vạn năng / logic analyzer

1. **Đo nguồn trước khi bật bus:** `TP21 − TP20` phải ≈ 3.3 V. Nếu không, kiểm tra cáp `J11 ↔ J21` (đúng chiều 1-1), nguồn `3v3_sys` trên Board 1 (`J5`/`J1`).
2. **Kiểm tra reset OLED:** scope kênh `TP25` — sau khi gọi `mcp23008_oled_reset_pulse_10ms()` phải thấy xung thấp ~10 ms rồi lên ~3.3 V; nếu kẹt thấp: kiểm tra `U20` chưa init (chưa ghi `IODIR = 0xBF` / `OLAT`), hoặc bus I2C2 lỗi.
3. **Kiểm tra I2C2:** logic analyzer trên `TP23` (SCL) và `TP22` (SDA), decode địa chỉ:
   - `0x20` (MCP23008) xuất hiện mỗi 2 ms (đọc `GPIO`) — nếu không thấy: MCP chưa ACK (nguồn, `~RESET` pin 6, bus).
   - `0x3C` (SSD1306) xuất hiện khi đã chạy init/ghi frame — nếu không thấy: kiểm tra `BS1` (pin 11) = `UI_3V3`, `RES#` (TP25), `D1/D2` chung `UI_SDA`.
4. **Kiểm tra charge pump:** sau khi gửi chuỗi init có `0x8D, 0x14`, đo `TP24 − TP20` ≈ 7.2–7.5 V. Nếu ~0 V: kiểm tra lại chuỗi init và tụ `C40/C41` (1 µF/16V), `C44/C45` (4.7 µF/16V).
5. **Kiểm tra encoder:** đọc `MCP23008` thanh ghi `GPIO (0x09)` khi xoay `SW20/SW21` — các bit 0..5 phải nhảy; nếu kẹt: kiểm tra `IODIR = 0xBF`, mạch RC (pull-up 10 kΩ, series 10 kΩ, tụ 100 nF) và tiếp điểm encoder; nếu giá trị bit không đổi cả khi nhấn `S1`: kiểm tra `C48/C51` và đường `S1`.
6. **Kiểm tra bus khi có xung đột:** nếu `TP22/TP23` kẹt thấp, ngắt cáp `J21` để xác định lỗi phía Board 2 hay phía MCU; kiểm tra `PB3` có đúng `AF9` và SWO đã tắt chưa.

### 6.3. Bảng lỗi nhanh

| Triệu chứng | Kiểm tra ưu tiên |
|---|---|
| Không thấy thiết bị nào trên I2C2 | Cáp `J11↔J21`; `TP21 = 3.3 V`; `SYS Debug = Serial Wire` (SWO OFF); pull-up `R43/R44` trên Board 2 |
| Có `0x3C` nhưng không có `0x20` | `U20.~RESET (pin 6)` / `R46 = 10 kΩ`; `A0..A2` nối `UI_GND`; `U20.18 VDD` + `C53` |
| Có `0x20` nhưng không có `0x3C` | `BS1 (pin 11) = UI_3V3`; `D1(19)` chung `D2(20)` = `UI_SDA`; `RES#` (TP25) cao; `0x8D 0x14` đã gửi; `TP24 ~7.5 V` |
| Màn sáng nhưng sai/không có hình | Thứ tự page/column, chế độ addressing (`0x20, 0x00`), nội dung framebuffer, contrast `0x81` |
| Encoder nhảy sai chiều / gấp đôi | Đảo A/B hoặc dấu LUT; `EC11_EDGES_PER_DETENT` (`TBD`) |
| Nút nhấn báo sai | `IPOL = 0x00` (active-LOW thô), chống dội 2 mẫu, kiểm tra `R35/R36/C48` (SW20) hoặc `R41/R42/C51` (SW21) |

---

## 7. Liên kết và bước tiếp theo

- Trình tự bring-up tổng thể: xem mục 7 của [04_dsp_architecture_bringup.md](./04_dsp_architecture_bringup.md) — bước "I2C1/I2C2 scan" đến bước "MCP23008/OLED/EC11" dùng chính các kiểm tra trong tài liệu này.
- Cấu hình chân, clock, CubeMX: [01_hardware_pinmap_cubemx.md](./01_hardware_pinmap_cubemx.md).
- Codec và ampli (I2C1 `0x18`, `I2S2`, `J14`): [02_codec_audio_amp.md](./02_codec_audio_amp.md).
- Tổng quan hệ thống và cảnh báo: [README.md](./README.md).
- Nguồn phần cứng: `.tmp/p1/check_plan/net_21_verify.net` (net `UI_3V3`, `UI_GND`, `UI_SCL`, `UI_SDA`, `ENC1_A/B/SW`, `ENC2_A/B/SW`, `OLED_RST`, `OLED_VCC`, `OLED_VCOMH`, `OLED_IREF`, `OLED_C1P/C1N`, `OLED_C2P/C2N`).
