# Changelog - Unify JST4 + BOOT1.27

**Thuc thi:** cmdc Level 2 deepseek/deepseek-v4.1-flash --effort high, script `.tmp/p1/patch_plan12.py`

## Tom tat thay doi
- Doi J2 (BOOT0) sang PinHeader_1x02_P1.27mm_Vertical (THT 1.27mm nho gon).
- Dong nhat toan bo 6 cong JST-SH ve chung 1 ma: `Connector_JST:JST_SH_SM04B-SRSS-TB_1x04-1MP_P1.00mm_Horizontal` (J5, J9, J10, J11, J12, J13).
- Tach LCD_SPI 7P thanh J9 (LCD_SPI_1) va J13 (LCD_SPI_2, them #PWR103/#PWR104 GND).
- Rut J10 (COMM_UART) va J12 (GPIO_TIM) tu 5P xuong 4P (bo PA8 va PA2).
- Giu nguyen J5 (SWD, pinout 1:GND/2:SWD_CLK/3:SWD_IO/4:3v3_swd) va J11 (I2C2_EXT).

## File sua & pinout
Chi sua `sound_sensor/mcu.kicad_sch` (CRLF=11795, LF_only=0).

| J | Pinout |
|---|--------|
| J2 | 1:BOOT0, 2:3v3_sys |
| J5 | 1:GND, 2:SWD_CLK, 3:SWD_IO, 4:3v3_swd, MP:GND |
| J9 | 1:3v3_sys, 2:GND, 3:PA5, 4:PA7, MP:GND |
| J10 | 1:3v3_sys, 2:GND, 3:PA9, 4:PA10, MP:GND |
| J11 | 1:GND, 2:3v3_sys, 3:PB3, 4:PB10, MP:GND |
| J12 | 1:3v3_sys, 2:GND, 3:PA0, 4:PA1, MP:GND |
| J13 | 1:PA4, 2:PA3, 3:PB0, 4:GND, MP:GND |

## Kiem chung (kicad-cli 9.0.9)
- `erc_12_verify.json`: `/mcu/` 0 error, 0 non-grid warning; 5 loi `power_pin_not_driven` pre-existing ngoai `/mcu/`.
- `net_12_verify.net`: 82 linh kien, 0 duplicate refs, 0 missing footprints, duy nhat 1 ma JST-SH 4P cho ca 6 cong.

## Luu y
- In ro silkscreen thu tu chan J5/J9/J13 (3v3/GND khac nhau giua cac cong).
- Them pull-up 4.7k cho I2C2 (PB3/PB10) neu thiet bi ngoai chua co.
- Bat SWD-only trong CubeMX de dung PB3.
