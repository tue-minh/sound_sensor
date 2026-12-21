# sound_sensor: Cảm biến lực dùng âm thanh (2 mạch STM32)

> **Trạng thái:** dàn ý thiết kế, chưa có schematic và chưa có số liệu đo.
> **Quy ước:** `TBD` / `Cần xác nhận` là chưa chốt; `Tham khảo` là giá trị điển hình hoặc theo tài liệu hãng, phải đối chiếu datasheet trước khi dùng.

## Mục lục

1. [Tổng quan và nguyên lý](#1-tổng-quan-và-nguyên-lý)
2. [Kiến trúc hệ thống và luồng tín hiệu](#2-kiến-trúc-hệ-thống-và-luồng-tín-hiệu-luồng-a)
3. [Đề xuất linh kiện cốt lõi](#3-đề-xuất-linh-kiện-cốt-lõi)
4. [Phần cứng Mạch 1](#4-phần-cứng-mạch-1-stm32-1)
5. [Phần cứng Mạch 2](#5-phần-cứng-mạch-2-stm32-2)
6. [Giao tiếp đa chuẩn](#6-kiến-trúc-giao-tiếp-đa-chuẩn)
7. [Firmware](#7-kiến-trúc-firmware)
8. [Lộ trình, kiểm thử và checklist](#8-lộ-trình-triển-khai-kiểm-thử-và-checklist)

---

## 1. Tổng quan và nguyên lý

### Mục tiêu

Đo lực tác động lên lớp silicon thông qua sự thay đổi đáp ứng âm thanh của một khoang kín, sau đó dùng kết quả để điều khiển van điện từ tuyến tính (điều khiển bằng điện áp).

### Nguyên lý

1. Loa phát sóng sin vào khoang kín có silicon.
2. Lực tác động làm silicon biến dạng, thể tích và hình dạng khoang thay đổi.
3. Đặc tính cộng hưởng của khoang thay đổi theo.
4. Microphone thu tín hiệu phản xạ, Mạch 1 phân tích và suy ra lực qua bảng hiệu chuẩn.

**Lưu ý khi đo:** nếu khoang đáp ứng tuyến tính, phát một sóng sin tần số cố định thì tín hiệu thu về vẫn cùng tần số đó, chỉ thay đổi biên độ và pha. Đại lượng dịch chuyển theo lực là **tần số cộng hưởng**. Vì vậy cần **quét tần số** để tìm đỉnh đáp ứng, hoặc bám đỉnh sau lần quét đầu. Mức độ thay đổi theo lực: `TBD`, phải đo thực nghiệm ở GĐ1.

### Phạm vi giai đoạn 1

- Có: phát sin, thu và phân tích âm thanh, LCD, USB tới PC, giao tiếp 2 mạch, điều khiển van bằng điện áp.
- **Bỏ qua: OC (Optocoupler / Open-Collector).** Chỉ chừa header dự phòng trên Mạch 2 để mở rộng sau.

---

## 2. Kiến trúc hệ thống và luồng tín hiệu (Luồng A)

```mermaid
flowchart LR
    PC["PC: cấu hình, giám sát, log"]

    subgraph B1["Mạch 1 (STM32 #1)"]
        GEN["Function Generator (sóng sin)"]
        ACQ["Thu mẫu ADC và phân tích FFT"]
        MCU1["Điều phối, giao diện, truyền thông"]
    end

    LCD["LCD (SPI/I2C)"]
    SC["USB Soundcard (có sẵn)"]
    AMP["Amplifier"]
    SPK["Loa"]
    CAV["Khoang kín có silicon"]
    FORCE["Lực tác động"]
    MIC["Microphone (có sẵn)"]

    subgraph B2["Mạch 2 (STM32 #2)"]
        ADC2["Đầu vào ADC"]
        MCU2["Xử lý lệnh và an toàn"]
        DAC2["DAC và op-amp"]
    end

    VALVE["Van điện từ tuyến tính (điều khiển điện áp)"]

    PC <-->|"USB"| MCU1
    MCU1 -->|"tần số, biên độ"| GEN
    MCU1 -->|"SPI/I2C"| LCD
    GEN -->|"sóng sin (cách ghép: TBD)"| SC
    SC --> AMP
    AMP --> SPK
    SPK -->|"âm thanh"| CAV
    FORCE --> CAV
    CAV -->|"âm thanh phản xạ"| MIC
    MIC -->|"analog qua preamp"| ACQ
    ACQ --> MCU1

    MCU1 <-->|"CAN/FDCAN, RS485, UART, SPI"| MCU2
    MCU1 -->|"tín hiệu analog (TBD)"| ADC2
    ADC2 --> MCU2
    MCU2 --> DAC2
    DAC2 -->|"0-5V hoặc 0-10V (TBD)"| VALVE
    PC <-.->|"USB"| MCU2
```

### Các chặng tín hiệu

| # | Chặng | Loại tín hiệu | Ghi chú |
|---|---|---|---|
| 1 | PC ↔ Mạch 1 | USB | Đặt tần số/biên độ, nhận dữ liệu đo |
| 2 | Mạch 1 → USB Soundcard | Sóng sin | Cách ghép `TBD`, xem cảnh báo bên dưới |
| 3 | USB Soundcard → Amplifier → Loa | Analog âm tần | Mức vào/ra của amplifier: `Cần xác nhận` |
| 4 | Loa → Khoang silicon → Mic | Âm thanh | Lực làm thay đổi đáp ứng khoang |
| 5 | Mic → Mạch 1 | Analog qua preamp | Áp dụng khi Mic là loại analog |
| 6 | Mạch 1 → Mạch 2 | Bus số và/hoặc analog vào ADC | Bus chính chọn theo khoảng cách (`TBD`) |
| 7 | Mạch 2 → Van | Điện áp điều khiển | DAC qua op-amp |

### Cảnh báo: phải chốt cách ghép USB Soundcard trước khi vẽ schematic

USB Soundcard là thiết bị USB, chỉ hoạt động khi có **USB Host**. Đưa analog từ STM32 vào ngõ vào của soundcard chưa đủ để tín hiệu đi ra loa.

| Phương án | Cách làm | Điều kiện / hệ quả |
|---|---|---|
| A | STM32 DAC → suy hao → ngõ Line-in/Mic-in của soundcard → ngõ ra soundcard | Soundcard cần host cấp nguồn (thường là PC) và có đường monitor/loopback vào → ra (`Cần xác nhận`) |
| B | STM32 làm USB Host (USB Audio Class), gửi mẫu sin số vào soundcard | Cần MCU có USB Host; `STM32G474` không có, `STM32F407` có. Firmware phức tạp hơn |
| C (dự phòng, khác Luồng A) | STM32 DAC → Amplifier → Loa, không qua soundcard | Đơn giản nhất; soundcard chỉ dùng khi thử nghiệm với PC |

---

## 3. Đề xuất linh kiện cốt lõi

### 3.1. Vi điều khiển

Số liệu `Tham khảo` theo datasheet ST, cần đối chiếu lại.

| Tiêu chí | STM32G474RET6 | STM32F407VET6 |
|---|---|---|
| Lõi | Cortex-M4F, 170 MHz | Cortex-M4F, 168 MHz |
| FPU / DSP | FPU, lệnh DSP, CORDIC, FMAC | FPU, lệnh DSP |
| Flash / RAM | 512 KB / 128 KB | 512 KB / 192 KB (gồm 64 KB CCM) |
| ADC | 5 bộ 12-bit, tới 4 Msps | 3 bộ 12-bit, tới 2.4 Msps |
| DAC 12-bit | 7 kênh (3 ra chân ngoài, 4 nội) | 2 kênh |
| Op-amp / comparator nội | Có | Không |
| CAN | 3 FDCAN | 2 bxCAN (không có CAN FD) |
| USB | FS, **chỉ Device** | OTG FS và OTG HS, **Host/Device** |
| UART, SPI, I2C | Đủ cho dự án | Đủ cho dự án |
| Đóng gói | LQFP64 | LQFP100 |

**Khuyến nghị:**

- **Mạch 2:** `STM32G474RET6` (DAC, FDCAN, analog tích hợp).
- **Mạch 1, phương án A hoặc C:** `STM32G474RET6`, dùng chung toolchain và code với Mạch 2.
- **Mạch 1, phương án B:** `STM32F407VET6` (một cổng USB Host cho soundcard, một cổng Device cho PC). Khi đó bus CAN giữa 2 mạch dùng Classic CAN.

### 3.2. Function Generator

| Tiêu chí | DAC nội + Timer + DMA | DDS ngoài `AD9833` |
|---|---|---|
| Linh kiện thêm | Lọc tái tạo, đệm | IC DDS, clock, mạch chỉnh biên độ, đệm |
| Chỉnh tần số | Phase accumulator + LUT | Ghi thanh ghi qua SPI |
| Chỉnh biên độ | Scale LUT hoặc suy hao ngoài | Không chỉnh trực tiếp, cần digital pot/VGA |
| Tải CPU | Thấp (DMA), tốn thêm khi cập nhật bộ đệm | Rất thấp |
| Đồng bộ với ADC | Dễ (chung nguồn timer) | Khó hơn (clock riêng) |

**Khuyến nghị:** dùng DAC nội + Timer + DMA. Chuyển sang `AD9833` nếu đo thấy độ méo hoặc độ phân giải tần số không đạt yêu cầu (`TBD`). Với phương án B, sóng sin được tạo dạng mẫu số và gửi qua USB, không dùng DAC.

### 3.3. LCD

| Phương án | Giao tiếp | Ưu điểm | Hạn chế | Phù hợp |
|---|---|---|---|---|
| TFT `ILI9341` | SPI | Màu, thường 240×320, vẽ được phổ FFT | Tốn chân và băng thông, nên dùng DMA | Hiển thị đồ thị |
| TFT `ST7789` | SPI | Màu, module nhỏ gọn, nét | Độ phân giải thay đổi theo module | Hiển thị đồ thị, mạch nhỏ |
| OLED (ví dụ `SSD1306`) | I2C hoặc SPI | Đơn giản, ít dây, tương phản cao | Màn nhỏ, thường đơn sắc | Chỉ hiển thị số liệu |

**Khuyến nghị:** TFT SPI (`ILI9341` hoặc `ST7789`) nếu cần xem phổ; OLED I2C nếu chỉ cần tần số, biên độ và trạng thái. Model: `TBD`.

### 3.4. Checklist Mic và USB Soundcard đã có sẵn

**USB Soundcard**

- [ ] Model, chipset, VID/PID
- [ ] Chuẩn USB Audio Class (1.0 hay 2.0)
- [ ] Các ngõ vào/ra (Mic-in, Line-in, Headphone, Line-out)
- [ ] Sample rate và bit depth hỗ trợ
- [ ] Mức điện áp vào tối đa, mức ra, trở kháng
- [ ] Đáp ứng tần số trong dải dự kiến đo
- [ ] Có monitor/loopback phần cứng không; có AGC hoặc lọc nhiễu tự động không (nên tắt)
- [ ] Dòng tiêu thụ từ USB

**Microphone**

- [ ] Model và loại (electret, MEMS analog, MEMS số, USB)
- [ ] Điện áp bias hoặc nguồn cấp
- [ ] Độ nhạy, đáp ứng tần số, mức âm tối đa (SPL)
- [ ] Đầu nối và sơ đồ chân
- [ ] Kích thước và cách gắn kín vào khoang

---

## 4. Phần cứng Mạch 1 (STM32 #1)

### 4.1. Nguồn và mass

- Nguồn vào: `TBD`. Ổn áp 3.3 V cho MCU; rail 5 V cho ngoại vi nếu cần.
- LDO hoặc ferrite + tụ riêng cho `VDDA`/`VREF+`.
- Tách vùng `AGND` và `DGND`, nối tại một điểm; không cho đường số chạy cắt qua vùng analog.
- Amplifier và loa đi đường nguồn/mass riêng để giảm nhiễu vào preamp.

### 4.2. Function Generator và ngõ ra âm thanh

`DAC → lọc thông thấp → tụ chặn DC → chỉnh biên độ → tầng đệm → USB Soundcard`

- Tần số chỉnh bằng phần mềm; dải quét: `TBD`.
- Biên độ chỉnh thô bằng suy hao (biến trở/digital pot), chỉnh tinh bằng scale LUT.
- Mức ra phải nằm trong giới hạn ngõ vào soundcard (`Cần xác nhận`) để không méo hoặc hỏng.
- Đặt jumper chọn đường: tới soundcard (phương án A) hoặc thẳng tới amplifier (phương án C).
- Phương án B: thêm cổng USB-A Host, nguồn 5 V VBUS có giới hạn dòng, bảo vệ ESD.

### 4.3. Thu Mic vào ADC

`Mic → bias → preamp → lọc anti-aliasing → dịch mức quanh VDDA/2 → ADC`

- Bias chỉ dùng cho mic cần bias (electret); giá trị theo datasheet mic.
- Gain và tần số cắt của lọc: `TBD` theo biên độ thu và dải quét.
- Chừa test point sau preamp; bảo vệ quá áp ở chân ADC.
- Nếu Mic là loại số hoặc USB thì thay khối này (I2S/SAI/PDM hoặc USB Host).

### 4.4. LCD và giao diện người dùng

- LCD qua SPI hoặc I2C.
- Encoder có nút nhấn: chỉnh tần số, biên độ, chọn chế độ.
- Nút Start/Stop, LED trạng thái.

### 4.5. USB tới PC

- USB FS Device (CDC), bảo vệ ESD, cặp D+/D- đi vi sai.
- Nguồn clock USB đạt độ chính xác yêu cầu (thạch anh hoặc HSI48 + CRS trên G474).

### 4.6. Giao tiếp sang Mạch 2

- Connector cho CAN (qua transceiver), RS485 (qua transceiver), UART, SPI.
- Jumper bật/tắt điện trở kết cuối 120 Ω cho CAN và RS485.
- Ngõ analog ra ADC của Mạch 2 (`TBD`), kèm chân GND.
- Header dự phòng và chân SWD để nạp/debug.

---

## 5. Phần cứng Mạch 2 (STM32 #2)

### 5.1. Nguồn

| Miền nguồn | Cấp cho | Ghi chú |
|---|---|---|
| Logic 3.3 V | MCU, transceiver | Lọc riêng cho `VDDA` |
| Analog cho op-amp | Tầng ra điều khiển | Phải cao hơn mức ra tối đa cộng headroom (`TBD`) |
| Công suất van | Van điện từ | Nguồn riêng; điện áp và dòng theo datasheet van (`TBD`), có cầu chì và chống ngược cực |

Đường mass công suất của van tách khỏi mass analog, nối tại điểm chung.

### 5.2. Đầu vào ADC

`Tín hiệu vào → điện trở nối tiếp và kẹp bảo vệ → cầu chia áp → lọc RC → op-amp đệm → ADC`

- Nguồn và dải tín hiệu vào: `TBD`. Tại chân ADC không được vượt `0–VDDA`.

### 5.3. Giao tiếp

- USB FS Device: cấu hình, debug, điều khiển tay.
- CAN/FDCAN, RS485, UART, SPI: đối xứng với Mạch 1.
- Cách ly (digital isolator, transceiver cách ly): `TBD` theo khoảng cách và mức nhiễu.

### 5.4. Đầu ra điều khiển van

`DAC → lọc RC → op-amp không đảo (khuếch đại/dịch mức) → điện trở bảo vệ → ngõ điều khiển van`

| Dải điều khiển van | Gain lý tưởng từ 0–3.3 V | Trạng thái |
|---|---|---|
| 0–5 V | khoảng 1.52 | `TBD` |
| 0–10 V | khoảng 3.03 | `TBD` |

- Chọn gain bằng jumper hoặc thay điện trở; hiệu chỉnh offset/gain bằng phần mềm.
- Pull-down ở ngõ vào op-amp để ngõ ra về mức thấp khi MCU reset.
- Đo ngược điện áp ra về ADC (qua cầu chia) để phát hiện lỗi.
- **Cần xác nhận loại van:** sơ đồ trên chỉ đúng khi van có ngõ vào tín hiệu điện áp (tích hợp driver). Nếu chỉ là cuộn coil thì op-amp không lái được, cần tầng công suất (điều khiển dòng/PWM) và diode dập xung.

### 5.5. Dự phòng mở rộng

- Header cho OC (GPIO, nguồn, GND), **không lắp linh kiện ở giai đoạn 1**.

---

## 6. Kiến trúc giao tiếp đa chuẩn

### 6.1. Tổng hợp

Tốc độ là giá trị `Tham khảo`, phụ thuộc transceiver, dây và khoảng cách.

| Giao tiếp | Vai trò | Tốc độ tham khảo | Ưu điểm | Nhược điểm | Lý do bố trí |
|---|---|---|---|---|---|
| **USB FS** (bắt buộc) | PC ↔ Mạch 1 (và Mạch 2) | 12 Mbit/s (tốc độ bus) | Cắm là dùng với CDC | Cáp ngắn, không phải bus công nghiệp | Cấu hình, giám sát, log |
| **CAN / FDCAN** | Bus chính đề xuất giữa 2 mạch | CAN tới 1 Mbit/s; FD pha dữ liệu vài Mbit/s | Vi sai, có CRC và phân xử phần cứng | Cần transceiver; payload 8 byte (FD: 64 byte) | Tin cậy khi có nhiễu từ van |
| **RS485** | Bus thay thế / dự phòng | Tới khoảng 10 Mbit/s ở cự ly ngắn | Đi xa, đơn giản | Tự định nghĩa giao thức, điều khiển hướng nếu half-duplex | Khoảng cách xa hoặc nối thiết bị khác |
| **UART** | Debug, liên kết ngắn | 115200 đến 921600 baud | Dễ kiểm thử | Một đầu, dễ nhiễu | Bring-up ban đầu |
| **SPI** | Liên kết nhanh cự ly rất ngắn | Vài đến hàng chục MHz | Nhanh, đồng bộ | Nhiều dây, không hợp cáp dài | Khi 2 mạch đặt sát nhau (board-to-board) |
| **SPI / I2C (LCD)** | STM32 → LCD | SPI hàng chục MHz; I2C 100/400 kHz | Phổ biến, sẵn thư viện | I2C chậm cho đồ họa | TFT dùng SPI, OLED dùng I2C/SPI |

### 6.2. Cấu trúc frame đề xuất (USB, RS485, UART, SPI)

| Trường | Kích thước | Mô tả |
|---|---|---|
| Header | 2 byte | `0xAA 0x55` |
| Length | 1 byte | Số byte của Payload |
| MsgType | 1 byte | Loại bản tin |
| Payload | 0–255 byte | Dữ liệu, little-endian |
| CRC16 | 2 byte | CRC-16/CCITT-FALSE, tính từ Length đến hết Payload |

| MsgType | Ý nghĩa |
|---|---|
| `0x01` | Heartbeat / trạng thái |
| `0x02` | Cấu hình tần số, biên độ |
| `0x03` | Kết quả đo (tần số đỉnh, biên độ, chất lượng) |
| `0x04` | Lệnh điều khiển van |
| `0x05` | ACK / NACK |
| `0x06` | Mã lỗi |

Trên CAN: ánh xạ `MsgType` vào ID, chỉ truyền Payload vì CAN đã có CRC phần cứng. Payload lệnh và kết quả nên gói trong 8 byte để tương thích Classic CAN.

---

## 7. Kiến trúc Firmware

### 7.1. Mạch 1

| Module | Nội dung |
|---|---|
| Function Generator | `Timer + DMA + DAC`, DDS dùng bảng tra LUT |
| Thu tín hiệu | `ADC + DMA` circular, xử lý nửa bộ đệm; timer lấy mẫu đồng bộ với DAC |
| Phân tích | `CMSIS-DSP` FFT: cửa sổ Hann, tần số đỉnh (nội suy parabol), biên độ, chất lượng tín hiệu (SNR, clipping) |
| Quét và hiệu chuẩn | Quét tần số, tìm đỉnh cộng hưởng, tra bảng tần số → lực |
| PC | `USB CDC`: nhận lệnh, gửi log |
| UI | Driver LCD, encoder, nút nhấn |
| Liên mạch | Gửi kết quả/lệnh và heartbeat sang Mạch 2 |

- Tần số lấy mẫu `fs` phải lớn hơn 2 lần tần số cao nhất cần đo.
- Độ phân giải FFT: `Δf = fs / N`. Ví dụ tham khảo: `fs` = 48 kHz, `N` = 4096 thì `Δf` ≈ 11.7 Hz. Giá trị thật: `TBD`.
- Phương án B: thay DAC bằng luồng USB Host Audio, khi đó không đồng bộ được bằng timer chung.

### 7.2. Mạch 2

| Module | Nội dung |
|---|---|
| Nhận lệnh | CAN, RS485, UART, SPI, USB; chỉ **một nguồn lệnh** có quyền tại một thời điểm |
| Đầu vào analog | `ADC + DMA`, lọc trung bình trượt hoặc IIR |
| Điều khiển | Vòng hở (bảng quy đổi → DAC) ở giai đoạn đầu; PID khi có tín hiệu phản hồi phù hợp |
| Đầu ra | DAC, giới hạn min/max và tốc độ thay đổi |
| An toàn | Watchdog, timeout truyền thông, kiểm tra CRC và dải giá trị |

**Fail-safe:** khi mất heartbeat quá thời gian `TBD`, lỗi ADC, lỗi nội bộ hoặc reset, đưa ngõ ra về mức an toàn. Mức an toàn (0 V hay giá trị khác) phụ thuộc van và cơ cấu chấp hành: `Cần xác nhận`.

---

## 8. Lộ trình triển khai, kiểm thử và checklist

### 8.1. Lộ trình

| GĐ | Công việc | Tiêu chí nghiệm thu |
|---|---|---|
| **GĐ1** Khảo sát âm học | Kiểm tra Mic, soundcard; dùng PC phát quét tần số qua amplifier và loa, ghi âm qua mic, thử nhiều mức lực | Xác định được dải tần làm việc; thay đổi theo lực phân biệt được và lặp lại được; chốt phương án A/B/C |
| **GĐ2** Phát và thu trên Mạch 1 | Function Generator, đường ra âm thanh, preamp, ADC, FFT | Sin đúng tần số và biên độ đặt trên oscilloscope; sai số tần số đỉnh trong giới hạn `TBD` |
| **GĐ3** Giao diện và PC | LCD, encoder, USB CDC, log dữ liệu | Chỉnh được tần số/biên độ từ núm và PC; log liên tục không mất gói trong thời gian `TBD` |
| **GĐ4** Liên mạch | UART trước, sau đó CAN, RS485, SPI | Từng bus truyền đúng CRC, tỷ lệ lỗi dưới `TBD`; rút cáp thì Mạch 2 vào fail-safe |
| **GĐ5** Van và tích hợp | DAC, op-amp, thử với tải giả rồi van thật; hiệu chuẩn toàn hệ | Điện áp ra tuyến tính, sai số trong `TBD`; đáp ứng từ lực đến van trong thời gian `TBD`; fail-safe đạt |

**Kiểm thử từng khối:** đo nguồn không tải trước khi gắn MCU; kiểm tra ngõ ra DAC/op-amp bằng đồng hồ và oscilloscope trước khi nối van; thử chống nhiễu khi van đóng/cắt.

### 8.2. Checklist cần xác nhận trước khi vẽ schematic

| # | Hạng mục | Cần xác nhận | Trạng thái |
|---|---|---|---|
| 1 | USB Soundcard | Model và thông số ở mục 3.4 | `TBD` |
| 2 | Cách ghép soundcard | Phương án A, B hay C (quyết định MCU Mạch 1) | `TBD` |
| 3 | Microphone | Model, loại, nguồn cấp/bias | `TBD` |
| 4 | Sóng sin | Dải tần quét, bước tần, biên độ | `TBD` |
| 5 | Khoang và silicon | Kích thước, độ cứng silicon, dải lực cần đo, độ phân giải | `TBD` |
| 6 | Amplifier và loa | Model, công suất, trở kháng, mức vào | `TBD` |
| 7 | Van điện từ | Model, dải điều khiển `0–5V`/`0–10V`, trở kháng ngõ vào, nguồn cấp, dòng, có tích hợp driver không | `TBD` |
| 8 | Liên kết 2 mạch | Khoảng cách, loại dây, yêu cầu cách ly, bus chính | `TBD` |
| 9 | Tín hiệu ADC Mạch 2 | Nguồn tín hiệu, dải điện áp | `TBD` |
| 10 | LCD | Model, kích thước, giao tiếp | `TBD` |
| 11 | Nguồn cấp | Điện áp vào, công suất, số nguồn độc lập | `TBD` |
| 12 | Yêu cầu hệ thống | Thời gian đáp ứng, độ chính xác, môi trường làm việc | `TBD` |
