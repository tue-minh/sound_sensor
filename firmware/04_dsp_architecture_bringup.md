# 04 — Kiến trúc DSP & Checklist bring-up (STM32F411CCU6TR)

> **Nguồn tham chiếu:** netlist `.tmp/p1/check_plan/net_21_verify.net` (Plan 21) và `.tmp/22_firmware_docs_setup.md`.
> `TBD` = chưa chốt / phụ thuộc đo thực nghiệm. Các giá trị đã xác minh không được thay đổi tùy ý.
>
> Liên kết: [README.md](./README.md) · [01_hardware_pinmap_cubemx.md](./01_hardware_pinmap_cubemx.md) · [02_codec_audio_amp.md](./02_codec_audio_amp.md) · [03_ui_board_oled_mcp23008.md](./03_ui_board_oled_mcp23008.md)

## Mục lục

1. [Kiến trúc firmware tổng thể](#1-kiến-trúc-firmware-tổng-thể)
2. [I2S2 Full-Duplex DMA double-buffer](#2-i2s2-full-duplex-dma-double-buffer)
3. [DDS sine generator](#3-dds-sine-generator)
4. [Thu mẫu và phân tích FFT (CMSIS-DSP)](#4-thu-mẫu-và-phân-tích-fft-cmsis-dsp)
5. [Quét tần số (sweep) và hiệu chuẩn tần số → lực](#5-quét-tần-số-sweep-và-hiệu-chuẩn-tần-số--lực)
6. [Giao thức debug USB CDC / USART1](#6-giao-thức-debug-usb-cdc--usart1)
7. [Checklist bring-up từng bước](#7-checklist-bring-up-từng-bước)

---

## 1. Kiến trúc firmware tổng thể

Một MCU duy nhất (`IC1 STM32F411CCU6TR`, Cortex-M4F có FPU, 256 KB Flash / 128 KB RAM) đảm nhận toàn bộ:

- Phát sin số qua `I2S2` → `U2 TLV320AIC3204` DAC → `HPL` → `U5 LM4871M` BTL → `J14` (loa 8 Ω).
- Thu tín hiệu phản xạ từ `J7 MIC_IN` → `U2` ADC → `I2S2ext` → MCU.
- DSP: FFT, tìm đỉnh cộng hưởng, quét tần số, hiệu chuẩn tần số → lực (`TBD`).
- UI: OLED `SSD1306` + 2× `EC11` qua `I2C2` (Board 2 — [tài liệu 03](./03_ui_board_oled_mcp23008.md)).
- Truyền thông PC: USB CDC (`PA11/PA12`) và `USART1` debug (`PA9/PA10`, `J10`).

Nguyên tắc: **ISR/callback ngắn gọn, không blocking**; mọi xử lý nặng (FFT, vẽ OLED, gửi packet) chạy trong vòng lặp chính theo cờ sự kiện (`volatile` flag/ring buffer).

```mermaid
flowchart TD
    subgraph FW["IC1 firmware"]
        MAIN["main loop + scheduler<br/>(tick 2 ms)"]
        UIM["ui_task<br/>EC11 poll 2 ms + OLED page"]
        AUD["audio DMA<br/>TX refill / RX drain"]
        DDS["DDS sine generator<br/>(LUT + phase accumulator)"]
        FFT["fft_analyze<br/>Hann + rfft + peak"]
        SWP["sweep + calibration<br/>(f_res -> luc)"]
        COM["comm<br/>USB CDC / USART1 frame"]
    end

    DDS -->|"I2S2_SD PB15 -> R19 -> U2.4 DIN"| CODEC["U2 TLV320AIC3204 (0x18)"]
    CODEC -->|"HPL (U2.25) only<br/>HPR off"| AMP["U5 LM4871M BTL<br/>Av = 2 (+6 dB)"]
    AMP --> SPK["J14 SPEAKER_AMP_BTL<br/>T=VO2, S/R2=VO1, 8 ohm"]
    MIC["J7 MIC_IN<br/>MICBIAS + R14/R15 2.2k"] --> CODEC
    CODEC -->|"I2S2ext_SD PB14 -> R18"| AUD
    AUD --> FFT
    FFT --> SWP
    SWP --> DDS
    SWP --> UIM
    SWP --> COM
    COM <--> MAIN
    UIM -->|"I2C2: MCP23008 0x20"| MCP["U20 MCP23008"]
    UIM -->|"I2C2: SSD1306 0x3C"| OLED["J20 OLED 128x64"]
    MCP --> ENC["SW20 EC11_FREQ / SW21 EC11_AMP"]
    UIM -->|"I2C1: codec init (xem tài liệu 02)"| CODEC
```

- **`audio_task`**: refill nửa TX buffer bằng DDS, drain nửa RX buffer vào ring buffer phân tích. Chạy trong callback DMA (half/full) hoặc hàng đợi sự kiện.
- **`fft_analyze`**: chạy khi đủ `N` mẫu (theo yêu cầu của chế độ đo/sweep), không chạy mỗi mẫu.
- **`ui_task`**: polling encoder mỗi 2 ms, ghi OLED từng page như mô tả ở [tài liệu 03](./03_ui_board_oled_mcp23008.md).
- **`comm`**: parser khung `0xAA 0x55` … CRC16, trả lời ACK/NACK, đóng gói kết quả đo.

---

## 2. I2S2 Full-Duplex DMA double-buffer

### 2.1. Chân và clock (đã xác minh)

| Tín hiệu | Chân MCU | Trở 27 Ω | Chân codec `U2` | Chiều |
|---|---|---|---|---|
| `I2S2_MCK` (`AF06`) | `PA6 (IC1.16)` | `R20` | `1 MCLK` | MCU → codec |
| `I2S2_CK` (`AF05`) | `PB13 (IC1.26)` | `R21` | `2 BCLK` | MCU → codec |
| `I2S2_WS` (`AF05`) | `PB12 (IC1.25)` | `R22` | `3 WCLK` | MCU → codec |
| `I2S2_SD` (`AF05`) | `PB15 (IC1.28)` | `R19` | `4 DIN/MFP1` | MCU TX → codec DAC |
| `I2S2ext_SD` (`AF06`) | `PB14 (IC1.27)` | `R18` | `5 DOUT/MFP2` | codec ADC → MCU RX |

- `I2S2` là **master** (tạo `CK/WS/MCK`), nhánh thu dùng `I2S2ext` ở chế độ đồng bộ (slave RX, dùng chung `CK/WS`).
- Clock: `PLLI2S` `M=25, N=258, R=3` → `I2SCLK = 86.000 MHz`; `I2SDIV=3`, `ODD=1` → `fs ≈ 47.991 kHz` (sai số `-0.0186%`), `MCLK = 256 × fs`. (Hoặc để codec tự chạy PLL nội từ `MCLK` — xem [tài liệu 02](./02_codec_audio_amp.md).)
- Định dạng dữ liệu (16-bit hay 24-bit, I2S Phillips, CPOL Low) phải **khớp tuyệt đối** giữa cấu hình `I2S2` và thanh ghi audio interface của codec — chi tiết trong [02_codec_audio_amp.md](./02_codec_audio_amp.md). Giá trị chọn cuối cùng: `TBD` (khuyến nghị 16-bit hoặc 24-bit theo cấu hình codec trong tài liệu 02).

### 2.2. Double-buffer (ping-pong)

- Mỗi hướng (TX và RX) dùng một buffer chia **2 nửa** (mỗi nửa là 1 khối DMA circular; ripple half-transfer và transfer-complete):
  - Nửa A đang được DMA truyền trong khi CPU xử lý/refill nửa B.
  - Khi DMA chuyển sang nửa B, CPU xử lý nửa A.
- Kích thước mỗi nửa `M` frame stereo. Độ trễ khối = `M / fs`:
  - `M = 256` frame → `256 / 47 991 ≈ 5.3 ms`
  - `M = 512` frame → `≈ 10.7 ms`
  - Chọn `M`: `TBD` theo độ trễ cho phép và thời gian CPU xử lý.
- Bộ nhớ mỗi hướng: `2 × M × 2 kênh × 2 byte`; ví dụ `M = 512` → 4 KB cho TX và 4 KB cho RX.

```mermaid
flowchart LR
    subgraph TX["TX buffer (int16 stereo)"]
        T0["Half A<br/>M frame"] --- T1["Half B<br/>M frame"]
    end
    subgraph RX["RX buffer (int16 stereo)"]
        R0["Half A<br/>M frame"] --- R1["Half B<br/>M frame"]
    end
    DMA["DMA circular<br/>I2S2_TX / I2S2ext_RX"]
    DMA -->|"HT (half-transfer)"| C0["Callback:<br/>refill TX half A,<br/>drain RX half A"]
    DMA -->|"TC (transfer-complete)"| C1["Callback:<br/>refill TX half B,<br/>drain RX half B"]
```

```c
/* App/audio/i2s2_dma.c */
#include "main.h"
#include "arm_math.h"
#include "audio/dds.h"

#define I2S_FS_HZ          47991.0f  /* theo PLLI2S 86 MHz, I2SDIV=3, ODD=1; TBD: đo lại */
#define AUDIO_HALF_FRAMES  512u      /* M frame stereo / nửa buffer; TBD */
#define AUDIO_CHANNELS     2u

/* DMA circular chạy trên cặp buffer này (half = [0], half = [1]) */
static int16_t tx_half[2][AUDIO_HALF_FRAMES * AUDIO_CHANNELS];
static int16_t rx_half[2][AUDIO_HALF_FRAMES * AUDIO_CHANNELS];

static volatile uint32_t rx_frames_pending[2];   /* số frame có sẵn mỗi nửa */

static void audio_refill_tx(int16_t *dst)
{
    for (uint32_t i = 0; i < AUDIO_HALF_FRAMES; i++) {
        int16_t s = dds_next();
        dst[2u * i + 0u] = s;   /* L */
        dst[2u * i + 1u] = s;   /* R: cùng tín hiệu; có thể dùng mono — TBD */
    }
}

/* Gọi từ callback DMA half/full transfer (map vào HAL callbacks của instance I2S2/I2S2ext) */
void audio_dma_half_cb(void)   /* HT: nửa A vừa xong bên TX, nửa A bắt đầu bên RX */
{
    audio_refill_tx(tx_half[0]);
    rx_frames_pending[0] = AUDIO_HALF_FRAMES;
}

void audio_dma_full_cb(void)   /* TC: nửa B vừa xong bên TX, nửa B bắt đầu bên RX */
{
    audio_refill_tx(tx_half[1]);
    rx_frames_pending[1] = AUDIO_HALF_FRAMES;
}
```

> **Lưu ý HAL F4 (bẫy circular full-duplex):** Theo xác minh trên HAL V1.24.1 (`stm32f4xx_hal_i2s_ex.c`), ở chế độ Circular `HAL_I2SEx_TxRxCpltCallback()` **không được gọi** (half callback bị gọi hai lần). Hãy gắn callback `XferHalfCpltCallback` / `XferCpltCallback` trực tiếp lên **RX DMA** theo hướng dẫn chi tiết tại [02_codec_audio_amp.md (mục 6.2)](./02_codec_audio_amp.md#62-bẫy-callback-ở-chế-độ-circular). Tên API có thể khác tùy phiên bản HAL (`TBD`), nhưng logic luôn gồm một callback **half-transfer** và một callback **transfer-complete**: trong mỗi callback refill nửa TX và đánh dấu nửa RX cần drain.

- Trong callback **không** chạy FFT, không gọi I2C, không `HAL_Delay`.
- Nếu dùng `HAL_I2SEx_TransmitReceive_DMA(...)` / cấu hình 2 handle (`hi2s2` master TX, `hi2s2ext` slave RX), kiểm tra thứ tự khởi động DMA trong tài liệu HAL/CubeMX của dự án.
- Mất mẫu (overrun) chỉ được phép phát hiện và báo cờ, không tự ý tắt DMA trong callback.

---

## 3. DDS sine generator

- Sinh mẫu số tại `fs ≈ 47.991 kHz` bằng **phase accumulator 32-bit + LUT sin**.
- Bộ nhớ LUT: `DDS_LUT_BITS = 8` (256 mục, `int16_t`, đủ cho bring-up; có thể tăng lên 512/1024 nếu độ méo hài bậc cao không đạt — `TBD`).
- Tần số phát: `phase_inc = round(f_out × 2^32 / fs)`. Độ phân giải tần số lý thuyết `fs / 2^32 ≈ 1.1 × 10^-5 Hz`.
- Biên độ: nhân mẫu LUT với hệ số `amp_q15` (`0..32768`), mặc định bring-up **≤ 0.5 full-scale** (chừa headroom chống clipping).

```c
/* App/audio/dds.h */
void     dds_init(void);
void     dds_set_freq(float f_hz);
void     dds_set_amp_q15(int32_t amp_q15);   /* 0..32768 (1.0 = 32768) */
int16_t  dds_next(void);                     /* gọi trong refill TX */

/* App/audio/dds.c */
#include "audio/dds.h"
#include <math.h>

#define DDS_FS_HZ       47991.0f        /* TBD: đo lại bằng scope/analyzer */
#define DDS_LUT_BITS    8u
#define DDS_LUT_SIZE    (1u << DDS_LUT_BITS)

static int16_t  dds_lut[DDS_LUT_SIZE];
static uint32_t dds_phase;              /* 32-bit phase accumulator */
static uint32_t dds_phase_inc;          /* bước pha mỗi mẫu */
static int32_t  dds_amp_q15 = 16384;    /* mặc định 0.5 FS */

void dds_init(void)
{
    for (uint32_t i = 0; i < DDS_LUT_SIZE; i++) {
        float s = sinf(2.0f * 3.14159265358979f * (float)i / (float)DDS_LUT_SIZE);
        dds_lut[i] = (int16_t)lrintf(32767.0f * s);
    }
    dds_phase = 0u;
    dds_set_freq(1000.0f);
}

void dds_set_freq(float f_hz)
{
    /* ví dụ fs = 48000 Hz danh định, f = 1000 Hz -> 89 478 485 */
    double inc = (double)f_hz * 4294967296.0 / (double)DDS_FS_HZ;
    dds_phase_inc = (uint32_t)(inc + 0.5);
}

void dds_set_amp_q15(int32_t amp_q15)
{
    if (amp_q15 < 0)     amp_q15 = 0;
    if (amp_q15 > 32768) amp_q15 = 32768;
    dds_amp_q15 = amp_q15;
}

int16_t dds_next(void)
{
    uint32_t idx = dds_phase >> (32u - DDS_LUT_BITS);
    dds_phase += dds_phase_inc;
    int32_t v = ((int32_t)dds_lut[idx] * dds_amp_q15) >> 15;
    return (int16_t)v;
}
```

- Lưu ý tràn `dds_phase`: cộng `uint32_t` tự nhiên mod `2^32` — không cần xử lý thủ công.
- Không cần nội suy LUT cho bring-up; nếu phổ có gai/spur quá mức cho phép thì thêm nội suy tuyến tính giữa 2 mục LUT (`TBD`).
- Biên độ tổng thể còn chỉnh được bằng thanh ghi codec: **`DAC Volume` (−63.5…+24 dB)** và **`HPL Driver Gain` (−6…+29 dB)**. Khuyến nghị khởi động `DAC = -20 dB`, `MicPGA = 0 dB` để an toàn loa (xem [tài liệu 02](./02_codec_audio_amp.md)).

---

## 4. Thu mẫu và phân tích FFT (CMSIS-DSP)

### 4.1. Chuỗi xử lý

```text
I2S2ext RX (ADC codec, fs ≈ 47.991 kHz)
  -> ring buffer int16 (mono, lấy 1 kênh của cặp stereo — TBD chọn kênh)
  -> lấy N mẫu liên tiếp (N = 4096, TBD: 1024..4096)
  -> chuẩn hóa float + áp cửa sổ Hann
  -> arm_rfft_fast_f32 (CMSIS-DSP, FPU)
  -> magnitude phổ 1 phía (bin 1..N/2)
  -> tìm bin cực đại + nội suy parabol (log-magnitude)
  -> f_peak, biên độ, SNR, cờ clipping
```

- Với `N = 4096`, `fs ≈ 47.991 kHz`: `Δf = fs / N ≈ 11.72 Hz` (ví dụ tham khảo trong README gốc ghi ≈ 11.7 Hz).
- Cửa sổ **Hann** giảm rò rỉ phổ; nội suy parabol trên log-magnitude giảm sai số tần số đỉnh xuống dưới 1 bin.
- Bộ nhớ phục vụ 1 frame FFT `N = 4096`: buffer float `N` (16 KB) + ``rfft` out `N` (16 KB) + Hann table `N` (16 KB) + ring buffer int16 (vài KB) — nằm gọn trong 128 KB RAM; giá trị `N`/kích thước ring chốt `TBD`.

### 4.2. Mã nguồn mẫu

```c
/* App/dsp/fft_analyze.h */
#define FFT_N            4096u              /* TBD: 1024..4096 tùy độ phân giải */
#define FFT_FS_HZ        47991.0f           /* TBD: đo lại clock thực tế */

typedef struct {
    float f_peak_hz;     /* tần số đỉnh (nội suy parabol) */
    float amp_peak;      /* biên độ đỉnh ước tính (đơn vị mẫu, cần hiệu chuẩn) */
    float snr_db;        /* tỷ số tín hiệu/nhiễu (đề xuất, TBD) */
    uint8_t clipping;    /* 1 nếu phát hiện mẫu chạm ngưỡng full-scale */
} fft_result_t;

void fft_analyze_init(void);
void fft_analyze_run(const int16_t *rx, uint32_t n, fft_result_t *out);

/* App/dsp/fft_analyze.c */
#include "arm_math.h"
#include "dsp/fft_analyze.h"
#include <math.h>

static arm_rfft_fast_instance_f32 s_fft;
static float32_t s_buf[FFT_N];
static float32_t s_out[FFT_N];
static float32_t s_hann[FFT_N];
static float32_t s_mag[FFT_N / 2u + 1u];

void fft_analyze_init(void)
{
    arm_rfft_fast_init_f32(&s_fft, FFT_N);
    for (uint32_t i = 0; i < FFT_N; i++) {
        /* Hann: 0.5 * (1 - cos(2*pi*i/(N-1))) */
        s_hann[i] = 0.5f - 0.5f * arm_cos_f32(6.283185307f * (float)i / (float)(FFT_N - 1u));
    }
}

void fft_analyze_run(const int16_t *rx, uint32_t n, fft_result_t *out)
{
    if (n != FFT_N) { return; }

    /* 1) clipping + cửa sổ Hann */
    uint32_t clip_cnt = 0;
    for (uint32_t i = 0; i < FFT_N; i++) {
        int32_t x = rx[i];
        int32_t ax = (x < 0) ? -x : x;
        if (ax >= 32000) { clip_cnt++; }      /* ~0.98 * 32767 */
        s_buf[i] = (float32_t)x * s_hann[i];
    }
    out->clipping = (clip_cnt > 0u) ? 1u : 0u;

    /* 2) rfft (real FFT, N điểm) */
    arm_rfft_fast_f32(&s_fft, s_buf, s_out, 0);

    /* 3) magnitude 1 phía.
          LƯU Ý layout output của arm_rfft_fast_f32 (CMSIS-DSP):
          s_out[0] = DC, s_out[1] = Nyquist, cặp phức bin k = s_out[2k], s_out[2k+1]
          (k = 1..N/2-1). Kiểm tra lại theo phiên bản CMSIS-DSP trong project (TBD) bằng test tone. */
    s_mag[0] = fabsf(s_out[0]);
    for (uint32_t k = 1; k < (FFT_N / 2u); k++) {
        float re = s_out[2u * k];
        float im = s_out[2u * k + 1u];
        s_mag[k] = sqrtf(re * re + im * im);
    }
    s_mag[FFT_N / 2u] = fabsf(s_out[1]);

    /* 4) tìm đỉnh bỏ qua DC (bin 0) */
    uint32_t kmax = 1u;
    float mmax = s_mag[1];
    for (uint32_t k = 2u; k < FFT_N / 2u; k++) {
        if (s_mag[k] > mmax) { mmax = s_mag[k]; kmax = k; }
    }

    /* 5) nội suy parabol trên log-magnitude (dùng 3 bin quanh đỉnh) */
    float f_peak = (float)kmax * (FFT_FS_HZ / (float)FFT_N);
    float amp_est = 0.0f;
    if (kmax > 1u && kmax < (FFT_N / 2u - 1u)) {
        float l1 = logf(s_mag[kmax - 1u] + 1e-12f);
        float l2 = logf(s_mag[kmax]        + 1e-12f);
        float l3 = logf(s_mag[kmax + 1u]   + 1e-12f);
        float den = l1 - 2.0f * l2 + l3;
        float delta = (fabsf(den) > 1e-12f) ? 0.5f * (l1 - l3) / den : 0.0f;
        f_peak = ((float)kmax + delta) * (FFT_FS_HZ / (float)FFT_N);
        /* biên độ đỉnh: single-sided, coherent gain Hann = 0.5 -> A ≈ 4*|X|/N (cần hiệu chuẩn lại) */
        amp_est = 4.0f * mmax / (float)FFT_N;
    }

    /* 6) SNR thô (đề xuất, TBD): năng lượng vùng đỉnh so với trung bình các bin còn lại */
    float p_sig = 0.0f;
    for (int32_t k = (int32_t)kmax - 2; k <= (int32_t)kmax + 2; k++) {
        if (k > 0 && k < (int32_t)(FFT_N / 2u)) {
            p_sig += s_mag[k] * s_mag[k];
        }
    }
    float p_noise = 0.0f;
    uint32_t n_noise = 0u;
    for (uint32_t k = 2u; k < FFT_N / 2u; k++) {
        if ((k + 2u < kmax) || (k > kmax + 2u)) {
            p_noise += s_mag[k] * s_mag[k];
            n_noise++;
        }
    }
    if (n_noise > 0u) { p_noise /= (float)n_noise; }
    float snr = (p_noise > 1e-20f) ? (10.0f * log10f(p_sig / p_noise)) : 0.0f;

    out->f_peak_hz = f_peak;
    out->amp_peak  = amp_est;   /* hiệu chuẩn bằng tín hiệu chuẩn biết trước — TBD */
    out->snr_db    = snr;
}
```

- **Hiệu chuẩn biên độ:** hệ số `4/N` chỉ đúng cho Hann + sin đơn tần nằm chính giữa bin; cần hiệu chuẩn bằng tín hiệu biết trước (hoặc vòng loopback) rồi lưu hệ số `TBD`.
- **Clipping:** ngoài `clip_cnt` theo mẫu, nên báo cờ nếu biên độ vùng đỉnh chạm trần số học; hiển thị cảnh báo trên OLED/PC.
- **Ring buffer RX:** viết đơn giản `ring_seq` (bộ đếm mẫu, `uint32_t`) + mảng vòng `int16_t`; chỉ copy ra `FFT_N` mẫu khi hàm `fft_analyze_run()` được kích hoạt.

---

## 5. Quét tần số (sweep) và hiệu chuẩn tần số → lực

### 5.1. Thuật toán quét

1. Đặt DDS tần số bắt đầu `f_start` → sau thời gian ổn định `t_settle` → thu `N` mẫu → `fft_analyze_run()` → lưu `(f_đặt, f_peak, amp_peak, snr, clipping)`.
2. Tăng tần số theo bước `df` → lặp đến `f_stop`.
3. Tìm điểm có `amp_peak` lớn nhất (bỏ qua các điểm clipping/SNR thấp) → tần số cộng hưởng thô `f_res`.
4. Làm mịn/parabol quanh đỉnh (hoặc quét lại mịn quanh `f_res` nếu cần độ chính xác) → `f_res` cuối.
5. Chế độ bám đỉnh (sau bring-up): giữ dao động nhỏ quanh `f_res`, cập nhật theo lực — `TBD` (chưa làm ở giai đoạn đầu).

| Tham số | Giá trị | Trạng thái |
|---|---|---|
| `f_start` / `f_stop` (dải quét) | — | **`TBD`** (đo thực nghiệm GĐ1) |
| Bước quét `df` (thô / mịn) | — | **`TBD`** |
| `t_settle` mỗi bước | — | **`TBD`** |
| `N` điểm FFT | 1024…4096 | `TBD` — đề xuất 4096 (Δf ≈ 11.72 Hz) |
| Thời gian 1 lần đo (`N / fs`) | `N = 4096` → ≈ 85.3 ms | tính theo `fs ≈ 47.991 kHz` |

Ví dụ: với `N = 4096`, mỗi điểm đo tốn ~85.3 ms chỉ cho thời gian thu; tổng thời gian quét `K` bước ≈ `K × (t_settle + 85.3 ms + thời gian FFT/vẽ OLED)` → chọn `K` và `t_settle` để phù hợp UI (`TBD`).

### 5.2. Bảng hiệu chuẩn tần số → lực (`TBD`)

Bảng dưới đây là **mẫu** để điền kết quả đo thực nghiệm; mọi giá trị đều `TBD` cho tới khi đo.

| Lực tác động `F` (N) | `f_res` đo được (Hz) | `amp_peak` | `SNR` (dB) | Clipping | Ghi chú / ngày đo |
|---|---|---|---|---|---|
| 0 (không tải) | `TBD` | `TBD` | `TBD` | 0 | — |
| `TBD` | `TBD` | `TBD` | `TBD` | — | — |
| `TBD` | `TBD` | `TBD` | `TBD` | — | — |

- Nội suy lực: `F = interp_tuyen_tinh(f_res)` trên các đoạn giữa các điểm hiệu chuẩn; ngoài khoảng đo → báo lỗi `OUT_OF_RANGE` (`TBD` ngưỡng).
- Lưu bảng vào Flash: vị trí/sector cụ thể `TBD` theo layout linker (STM32F411CCU6TR: 256 KB Flash / 128 KB RAM).
- Quan hệ `f_res ↔ lực` kỳ vọng giảm khi lực tăng (khoang/silicon biến dạng) — **phải xác nhận bằng đo**, không giả định dấu hay độ dốc.

---

## 6. Giao thức debug USB CDC / USART1

### 6.1. Khung dữ liệu (khớp `README.md` gốc, mục 6.2)

| Trường | Kích thước | Mô tả |
|---|---|---|
| Header | 2 byte | `0xAA 0x55` |
| Length | 1 byte | Số byte của Payload (`0..255`) |
| MsgType | 1 byte | Loại bản tin (bảng dưới) |
| Payload | `Length` byte | Dữ liệu, **little-endian** |
| CRC16 | 2 byte | **CRC-16/CCITT-FALSE** (poly `0x1021`, init `0xFFFF`, không reflect, xorout `0x0000`), tính từ `Length` đến hết `Payload` |

- Thứ tự byte của CRC16 (LE/BE) chưa được quy định trong `README.md` gốc → **`TBD`**, thống nhất với bộ parser trên PC khi viết; khuyến nghị little-endian cho nhất quán với Payload.
- Kích thước khung tối đa: `2 + 1 + 1 + 255 + 2 = 261` byte → cần buffer ≥ 261 byte trong parser (`TBD` kích thước thực tế theo bộ nhớ).

| MsgType | Ý nghĩa |
|---|---|
| `0x01` | Heartbeat / trạng thái |
| `0x02` | Cấu hình tần số, biên độ |
| `0x03` | Kết quả đo (tần số đỉnh, biên độ, chất lượng) |
| `0x04` | Lệnh điều khiển van (**dự phòng cho "Mạch 2" tương lai** trong README gốc — không phải Board 2 UI hiện tại) |
| `0x05` | ACK / NACK |
| `0x06` | Mã lỗi |

> **Đề xuất payload (TBD — chốt khi viết code):** layout payload chưa được quy định trong README gốc.
> Ví dụ gợi ý cho `0x02`: `uint32_t freq_mHz` (little-endian) + `uint16_t amp_q15`; cho `0x03`: `uint32_t f_peak_mHz` + `uint16_t amp_peak` + `uint16_t snr_q8` + `uint8_t flags` (bit0 = clipping). Chốt layout trước khi viết parser PC.

### 6.2. Mã CRC và đóng/mở khung mẫu

```c
/* App/comm/crc16.c */
#include <stdint.h>

uint16_t crc16_ccitt_false(const uint8_t *data, uint32_t len)
{
    uint16_t crc = 0xFFFFu;
    for (uint32_t i = 0; i < len; i++) {
        crc ^= (uint16_t)((uint16_t)data[i] << 8);
        for (int b = 0; b < 8; b++) {
            crc = (crc & 0x8000u) ? (uint16_t)((crc << 1) ^ 0x1021u) : (uint16_t)(crc << 1);
        }
    }
    return crc;
}
```

```c
/* App/comm/proto_frame.c */
#include <stdint.h>
#include <string.h>

#define PROTO_HDR0     0xAAu
#define PROTO_HDR1     0x55u
#define PROTO_MAX_PL   255u
#define PROTO_MAX_FRAME (2u + 1u + 1u + PROTO_MAX_PL + 2u)  /* 261 byte */

uint16_t crc16_ccitt_false(const uint8_t *data, uint32_t len);

/* Trả về độ dài frame (byte) nếu hợp lệ, 0 nếu tham số sai */
uint32_t proto_pack(uint8_t *out, uint8_t msg_type, const uint8_t *payload, uint8_t len)
{
    uint32_t n = 0u;
    out[n++] = PROTO_HDR0;
    out[n++] = PROTO_HDR1;
    out[n++] = len;
    out[n++] = msg_type;
    if (len > 0u) {
        memcpy(&out[n], payload, len);
        n += len;
    }
    /* CRC tính từ Length (byte 2) đến hết Payload (n-1) */
    uint16_t crc = crc16_ccitt_false(&out[2], (uint32_t)(n - 2u));
    out[n++] = (uint8_t)(crc & 0xFFu);        /* TBD: thứ tự byte CRC */
    out[n++] = (uint8_t)(crc >> 8);
    return n;
}
```

- Parser nên là máy trạng thái: chờ `0xAA` → `0x55` → `Length` → `MsgType` → nhận đủ `Length` byte payload → nhận 2 byte CRC → so sánh CRC16 → dispatch.
- Khi CRC sai/khung lỗi: gửi `0x05` (NACK) hoặc `0x06` (mã lỗi) có `TBD` đơn vị mã lỗi; không reset toàn bộ kết nối.

### 6.3. USB CDC (`J1`)

- `PA11 (IC1.32)` = `USB_OTG_FS_DM` → `R4 = 22 Ω` → `D-`.
- `PA12 (IC1.33)` = `USB_OTG_FS_DP` → `R3 = 22 Ω` → `D+`; có `R5 = 1.5 kΩ` kéo `D+` lên `3v3_sys` cố định.
- **Bắt buộc trong CubeMX:** `USB_OTG_FS → VBUS sensing = Disable` (vì `PA9` đang là `USART1_TX` trên `J10`).
- Clock USB chính xác: `PLLQ = 8` với HSE `25 MHz` → `48.000 MHz`.
- `R5 = 1.5 kΩ` cố định: ảnh hưởng soft-disconnect — nếu cần host re-enumerate bằng phần mềm thì phải tháo `R5` để dùng pull-up nội (`TBD` phương án cuối).

### 6.4. USART1 debug (`J10`)

- `PA9` `USART1_TX` → `J10.3`; `PA10` `USART1_RX` → `J10.4`; `J10.1 = GND`, `J10.2 = 3v3_sys`.
- Baud: `TBD` trong dải tham khảo 115200–921600 của README gốc (khuyến nghị 115200 cho bring-up).
- Dùng **cùng một bộ khung** ở mục 6.1 cho log/lệnh trên USART1 (hoặc chỉ log text khi bring-up — `TBD`).

---

## 7. Checklist bring-up từng bước

Thứ tự thực hiện được thiết kế để **không gây hỏng linh kiện** (đặc biệt `J14` BTL và `LM4871M` SOIC-8). Đánh dấu `[ ]` khi đạt tiêu chí.

### Bước 1 — Nguồn (chưa nạp firmware)

- [ ] Đo trở kháng các rail chính (`5v`, `3v3_ldo`, `3v3_sys`, `3v3_analog`, `IOVDD`) so với `GND` trước khi cắm nguồn — không chập.
- [ ] Cấp USB-C 5 V vào `J1`: kiểm tra `5v ≈ 5 V`; LED nguồn `D1` (qua `R29 = 550 Ω`) sáng.
- [ ] Đo `3v3_ldo ≈ 3.3 V` (`U3 AMS1117-3.3`), `3v3_analog ≈ 3.3 V` (`U4 LP5907MFX-3.3`), `IOVDD ≈ 3.3 V` (sau `FB1 600 Ω @ 100 MHz`).
- [ ] Đo `3v3_sys ≈ 3.3 V` (ngõ ra mạch ORing `Q5/Q1/Q3` và `Q6/Q2/Q4`).
- [ ] Cắm cáp `J11 ↔ J21`: đo `TP21 − TP20 (UI_3V3) ≈ 3.3 V` — xác nhận Board 2 có nguồn cách ly đúng.
- [ ] Ghi chú: nếu **chỉ cấp nguồn từ `J5.2` (SWD)**, chỉ `3v3_sys` (MCU + Board 2) có điện; `5v`, `3v3_analog`, `IOVDD`, `U2` (codec) và `U5` (ampli) **chưa có nguồn** → luôn cấp USB-C 5 V khi cần test codec/ampli.

### Bước 2 — SWD + LED

- [ ] Kết nối mạch nạp vào `J5`: `1=GND`, `2=3v3_swd`, `3=PA13 (SWDIO)`, `4=PA14 (SWCLK)`. Lưu ý `J5` **không có `NRST`**.
- [ ] Cấu hình CubeMX: `SYS → Debug = Serial Wire` (**tắt SWO**), `HSE = Crystal/Ceramic Resonator`, Clock Tree `SYSCLK = 96 MHz` / `USB = 48 MHz` (`PLLM=25, PLLN=384, PLLP=4, PLLQ=8`).
- [ ] Nạp firmware blinky: `PC13`, `PC14`, `PC15` là LED **active-LOW** (kéo thấp = sáng, qua `RN1 = 4×1.5 kΩ` lên `3v3_sys`, dòng ~0.87 mA, `GPIO_SPEED_FREQ_LOW`).
- [ ] **Cảnh báo tên Value:** `PC13 → D4.K` nhưng Value `D4` ghi `LED_PC15`; `PC15 → D2.K` nhưng Value `D2` ghi `LED_PC13` — dựa vào **chân MCU**, không dựa vào Value.
- [ ] Ghi chú: `NRST (IC1.7)` có `R8 = 10 kΩ` pull-up + `C10 = 100 nF` + `SW1`; `BOOT0 (IC1.44)` có `R6 = 100 kΩ` pull-down + `J2` (`1=BOOT0, 2=3v3_sys`) → chập `J2` rồi bấm `SW1` để vào USB DFU.

### Bước 3 — Quét I2C1 / I2C2

- [ ] Cấu hình `I2C1` (`PB6/PB7`, `AF04`): `400 kHz` (hoặc 100 kHz khi test), pull-up `R11/R12 = 4.7 kΩ` lên `IOVDD`.
- [ ] Quét `I2C1`: thấy **`0x18`** (`U2 TLV320AIC3204`, 8-bit `0x30/0x31`). Lưu ý `U2` cần có `3v3_analog` + `IOVDD` (tức phải cắm USB-C 5 V) và `PB1` reset đúng (xem Bước 5).
- [ ] Cấu hình `I2C2` (`PB3/PB10`, `AF09/AF04`), `400 kHz`; **xác nhận `Serial Wire`, SWO OFF** để `PB3` không bị chiếm.
- [ ] Cắm cáp `J11 ↔ J21`; quét `I2C2`: thấy **`0x20`** (`U20 MCP23008`) và **`0x3C`** (`J20 SSD1306`). Nếu không thấy: kiểm tra `TP21 = 3.3 V`, pull-up `R43/R44` trên Board 2, thứ tự chân cáp 1-1 (xem [tài liệu 03](./03_ui_board_oled_mcp23008.md) mục 6).
- [ ] In kết quả scan ra `USART1` (`J10`, `PA9/PA10`) hoặc USB CDC.

### Bước 4 — MCP23008 / OLED / EC11 (Board 2)

- [ ] `U20 MCP23008`: ghi `IODIR = 0xBF`, `IPOL = 0x00`, `GPPU = 0x00`, `OLAT = 0x40` (xem [tài liệu 03](./03_ui_board_oled_mcp23008.md) mục 3.4).
- [ ] Reset OLED: `GP6 (OLAT)` = `0` giữ **10 ms** → `1` đợi **10 ms**; đo `TP25 (OLED_RST)` thấy xung thấp ~10 ms rồi cao ~3.3 V.
- [ ] `J20 SSD1306` `0x3C`: gửi chuỗi init **có `0x8D, 0x14`** (charge pump); đo `TP24 − TP20 (OLED_VCC)` ≈ **7.2–7.5 V**; hiển thị test pattern + text.
- [ ] Encoder `SW20/SW21`: polling `GPIO (0x09)` mỗi 2 ms; xoay thấy bit `0..5` nhảy; phần mềm giải mã Gray cho `±1` nấc/detent (`EC11_EDGES_PER_DETENT` `TBD`); nhấn `S1` thấy sự kiện nhấn/nhả.
- [ ] Logic analyzer trên `TP22/TP23` (400 kHz): decode đủ `0x20` (poll) và `0x3C` (init/data); OLED cập nhật page-by-page 10–15 FPS mà encoder vẫn phản hồi (độ trễ ≤ ~3 ms).

### Bước 5 — `TLV320AIC3204` (codec) loopback

- [ ] Reset codec: `PB1 (IC1.19)` kéo thấp ≥ 1 ms → thả cao → đợi ≥ 10 ms trước khi gửi I2C.
- [ ] Init codec qua `I2C1 0x18` theo đúng trình tự Page 0 / Page 1 trong [02_codec_audio_amp.md](./02_codec_audio_amp.md): **bắt buộc** bật LDO nội (Page 1 Reg 1 `0x08`, Reg 2 `0x01`), clock/interface, route `IN1_L/R`, `MICBIAS`, **chỉ `HPL`**, **tắt `HPR`**.
- [ ] `I2S2` Full-Duplex DMA: cấu hình `PLLI2S` `M=25/N=258/R=3` → `86 MHz`, `I2SDIV=3 ODD=1` → `fs ≈ 47.991 kHz`; đo `BCLK`, `WCLK`, `MCLK` trên scope (tần số khớp `fs` và `256×fs`).
- [ ] Loopback/kiểm tra: DDS phát sin 1 kHz biên độ thấp (`dds_amp_q15 ≤ 16384`), `DAC Volume = -20 dB`, `MicPGA = 0 dB`. Đo tín hiệu trên đường `HPL_OUT` (trước `C30`) hoặc tại `J14` **qua tải 8 Ω** (xem Bước 6) bằng scope: sin sạch, không méo.
- [ ] Thu thử `MIC_IN` (`J7`): cấp `MICBIAS`, `IN1_L/R` qua `C19/C20 = 2.2 µF`; đọc mẫu `I2S2ext_SD` thấy dữ liệu không phải toàn 0/`0xFFFF`, không bị tràn.
- [ ] Xác nhận `HPR (U2.27)` không phát (powered down) và đường tai nghe cũ `J8/C23/C24/R23/R24` đã DNP/không lắp.

### Bước 6 — `LM4871M` + loa 8 Ω (mức nhỏ)

- [ ] Nối **loa 8 Ω hoặc điện trở tải 8 Ω** giữa `J14.T` (`VO2` = `SPK_BTL_P`) và `J14.S/R2` (`VO1` = `SPK_BTL_N`). `J14.R1 = NC`. **TUYỆT ĐỐI KHÔNG nối `GND` vào bất kỳ chân nào của `J14`** (BTL, cả hai chân ~2.5 V DC).
- [ ] Kiểm tra phần cứng ampli: `C30 = 1 µF/16V`, `R50 = R51 = 20 kΩ` → `A_V = 2` (`+6 dB`); `C31 = 1 µF/16V` ở `BYPASS/+IN`; `R52 = 10 kΩ` pull-down `SHUTDOWN` (ampli luôn bật); nguồn `5v` có `C32 = 100 nF/16V`, `C33 = 47 µF/16V`.
- [ ] Bắt đầu với `DAC = -20 dB`, `HPL Driver Gain` thấp, `dds_amp_q15 ≈ 8192–16384`; tăng dần biên độ, quan sát scope trên tải: dạng sin đối xứng quanh ~2.5 V, không chạm rail 0/5 V.
- [ ] Theo dõi nhiệt `U5` (SOIC-8 không có exposed pad): ổn định ở tải 8 Ω (~1 W liên tục là giới hạn khuyến nghị). Ngừng ngay nếu nóng bất thường hoặc nghe tiếng vỡ.
- [ ] Kiểm tra fail-safe: khi mất clock I2S/DAC im lặng, loa không có tiếng nổ lớn (`TBD`/quan sát thực tế).

### Bước 7 — FFT / quét tần số

- [ ] Thu `N = 4096` mẫu (TBD chốt), chạy `arm_rfft_fast_f32`, xác nhận output layout (bin DC/Nyquist/cặp phức) đúng bằng test tone 1 kHz.
- [ ] Kiểm tra `f_peak` khớp tần số DDS trong sai số cho phép (`TBD`); thử cửa sổ Hann + nội suy parabol.
- [ ] Kiểm tra biên độ ước tính tỉ lệ tuyến tính với `dds_amp_q15` (hiệu chuẩn hệ số biên độ — `TBD`); kiểm tra cờ clipping khi tăng biên độ tới giới hạn.
- [ ] Chạy quét thô `f_start..f_stop` (`TBD`), vẽ/lưu kết quả, xác định đỉnh cộng hưởng ban đầu không tải.
- [ ] Đo với các mức lực tác động (`TBD`) để lập bảng `f_res → lực` và điền vào mục 5.2; lưu bảng hiệu chuẩn vào Flash (`TBD`).

### Bước 8 — USB CDC (và USART1)

- [ ] CubeMX: `USB_OTG_FS` device (CDC), **VBUS sensing = Disable**; `PLLQ = 8` → USB `48.000 MHz`; `PA11 D-` qua `R4 = 22 Ω`, `PA12 D+` qua `R3 = 22 Ω` (+ `R5 = 1.5 kΩ` lên `3v3_sys`).
- [ ] Cắm `J1` vào PC: thiết bị USB CDC enumerate, mở cổng COM ảo.
- [ ] Gửi/nhận khung `0xAA 0x55 + Length + MsgType + Payload + CRC16` (CRC-16/CCITT-FALSE, tính từ `Length` đến hết `Payload`); thử cả khung đúng và sai CRC (phải NACK/`0x06`).
- [ ] Thử các `MsgType` `0x01` heartbeat, `0x02` cấu hình tần số/biên độ, `0x03` kết quả đo (khi đã có FFT/sweep), `0x05` ACK/NACK.
- [ ] Kiểm tra log `USART1` trên `J10` (`PA9/PA10`, `1=GND, 2=3v3_sys, 3=TX, 4=RX`).
- [ ] Ghi chú: `MsgType 0x04` (lệnh điều khiển van) chỉ dành cho "Mạch 2" tương lai — không liên quan Board 2 UI hiện tại.

---

## Liên kết & nguồn đối chiếu

- [README.md](./README.md) — tổng quan 2 board vật lý, bảng tóm tắt, cảnh báo.
- [01_hardware_pinmap_cubemx.md](./01_hardware_pinmap_cubemx.md) — pinmap đầy đủ `IC1`, connector, Clock Tree, CubeMX.
- [02_codec_audio_amp.md](./02_codec_audio_amp.md) — chuỗi init `TLV320AIC3204`, `LM4871M`, `J7`, `J14`.
- [03_ui_board_oled_mcp23008.md](./03_ui_board_oled_mcp23008.md) — `I2C2`, `MCP23008`, `EC11`, `SSD1306`, test point.
- Netlist xác minh: `.tmp/p1/check_plan/net_21_verify.net` (131 linh kiện active).
- Kế hoạch gốc: `.tmp/22_firmware_docs_setup.md`; giao thức tham chiếu `README.md` gốc mục 6.2.
