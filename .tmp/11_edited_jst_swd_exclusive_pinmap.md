# Changelog — Plan 11: J5 SWD JST-SH 4-pin & tái ánh xạ J11/J12 (ngoại vi độc lập 100%)

## 1) Tóm tắt thay đổi (`cmdc` Level 1 `reflection/beam-contributor:free`, script `.tmp/p1/patch_plan11.py`)
- Đổi `J5 (SWD)` sang `Conn_01x04_MountingPin` footprint `JST_SH_SM04B-SRSS-TB_1x04-1MP_P1.00mm_Horizontal`, thêm `#PWR102` GND cho chân `MP`.
- Đổi `J11` từ `I2C1_EXT (PB9/PB8)` sang `I2C2_EXT (PB3 I2C2_SDA / PB10 I2C2_SCL)`.
- Đổi `J12 (GPIO_TIM)` từ `PA15/PB10/PC13` sang `PA0/PA1/PA2 (TIM2/TIM5/ADC1)`.
- Giữ nguyên DNP `SW2/SW3/J3/J4` và 8 net I2C1/I2S2/RESET của codec `U2`.

## 2) Danh sách file & bảng phân bổ ngoại vi độc lập 100% (chỉ sửa `sound_sensor/mcu.kicad_sch`, `CRLF=11623`, `LF_only=0`)
- `U2` (`I2C1` `PB6/PB7`, `I2S2` `PA6/PB12..PB15`, `PB1 RESET`)
- `J1` (`USB` `PA11/PA12`), `J2` (`BOOT0`)
- `J5` (`SWD` JST-SH 4P: `1:3v3_swd`, `2:SWD_CLK PA14`, `3:SWD_IO PA13`, `4:GND`, `MP→GND`)
- `J9` (`LCD_SPI` JST-SH 7P: `1:3v3_sys`, `2:GND`, `3:PA5`, `4:PA7`, `5:PA4`, `6:PA3`, `7:PB0`, `MP→GND`)
- `J10` (`COMM_UART` JST-SH 5P: `1:3v3_sys`, `2:GND`, `3:PA9`, `4:PA10`, `5:PA8`, `MP→GND`)
- `J11` (`I2C2_EXT` JST-SH 4P: `1:GND`, `2:3v3_sys`, `3:PB3 SDA`, `4:PB10 SCL`, `MP→GND`)
- `J12` (`GPIO_TIM` JST-SH 5P: `1:3v3_sys`, `2:GND`, `3:PA0`, `4:PA1`, `5:PA2`, `MP→GND`)

## 3) Lệnh kiểm tra & kết quả thực tế
- `D:\Kicad\bin\kicad-cli.exe sch erc --severity-all --format json` (`erc_11.json`): `/mcu/` `0` error, `0` non-grid warning; `5` lỗi `power_pin_not_driven` tồn đọng cũ ngoài `/mcu/` (`/`, `/codec/`, `/power/`).
- `D:\Kicad\bin\kicad-cli.exe sch export netlist --format kicadsexpr` (`net_11.net`): `81` linh kiện, `0` duplicate refs, `0` missing footprints, `6` single-pin nets ở `IC1` (`PA15/PB4/PB5/PB8/PB9/PC13`) do nối trong schematic với các linh kiện DNP `SW2/SW3/J3/J4`.

## 4) Lưu ý & bước tiếp theo
- Thêm 2 trở pull-up `4.7k` cho `I2C2` (`PB3/PB10`) nếu thiết bị ngoài không có sẵn.
- Cấu hình CubeMX **SWD-only** để giải phóng `PB3` khỏi `JTDO`.
- Bổ sung `PWR_FLAG` nếu muốn dọn 5 lỗi `power_pin_not_driven` ngoài `/mcu/`.
