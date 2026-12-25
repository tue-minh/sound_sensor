# Changelog — Bước 4: Plan .tmp/07_generic_kicad_hardware_skill.md

## Tóm tắt thay đổi & phân bố theo mức độ ưu tiên

### P1 (claude-code, Level 1 --model sonnet --effort high, session 852408c1-6335-4493-8880-16456b6572f9)

- Xóa skill cũ mang tính đặc thù dự án IC: `.agents/skills/kicad-audio-stm32/`.
- Tạo skill generic về điện tử/KiCad/PCB: `.agents/skills/kicad-hardware-design/SKILL.md` (170 dòng, UTF-8 không BOM, pure ASCII) với 4 phần:

  1. **KiCad Schematic Editing and Verification Workflow** — phát hiện `kicad-cli` và thư viện động (PowerShell), guard lock-file (`~*.lck`), chỉnh sửa tại chỗ tăng dần bảo toàn CRLF/UUID/tọa độ, quy tắc S-expression (prefix `lib_symbols`, UUIDv4, instances path, xác minh 1:1 pad/pin `.kicad_mod`), phân biệt DNP (`on_board yes` vs `on_board no`), script PowerShell chạy ERC + netlist trên **root sheet** với tiêu chí pass.
  2. **Power, Decoupling and Mixed-Signal Integrity** — ngõ ra LDO nội bộ, tụ VCAP/VREF/REF theo datasheet, cách ly analog/digital bằng ferrite bead + `PWR_FLAG` + tách đường về, điện trở pull strapping/boot/reset, ký hiệu `no_connect`, điện trở damping 22–33 Ω cho bus xung nhanh.
  3. **Analog Front-End, Connectors and Clocking Principles** — công thức `f_c = 1 / (2 * pi * R * C)` và khớp trở kháng, ngõ ra AC một nguồn (tụ phân cực + điện trở bleed chống pop), sơ đồ ASCII cho bias cảm biến đa kênh độc lập (BIAS → R_filt → C_filt → R_bias mỗi kênh → C_ac → ADC/AFE), tương thích connector đa cực (nối tất cả chân sleeve về GND, không short các chân tín hiệu), chọn crystal và đồng bộ clock TX–RX.
  4. **Pre-BOM, Pre-PCB and Reuse Checklist** — quét regex PowerShell giá trị placeholder/range (100–220), derating điện áp tụ ≥ 2x, tính công suất điện trở/regulator, lưới 50 mil / 1.27 mm, 0 tham chiếu trùng, kiểm tra land pattern theo datasheet thực, hướng dẫn reuse 3 bước.

### P2 (command-code, Level 1 reflection/beam-contributor:free)

- Viết file changelog này (`.tmp/07_edited_generic_kicad_hardware_skill.md`).

## Danh sách file đã tạo / xóa

- **Tạo**: `.agents/skills/kicad-hardware-design/SKILL.md`
- **Xóa**: `.agents/skills/kicad-audio-stm32/`
- **Plans/logs**: `.tmp/07_generic_kicad_hardware_skill.md`, `.tmp/07_edited_generic_kicad_hardware_skill.md`
- **Không động đến**: tất cả `.kicad_sch`, `.kicad_pro`, `.kicad_pcb`, `README.md`, `.tmp/01..06_*`, `~/.gemini/`.

## Lệnh kiểm tra & kết quả thực tế

- `OLD_EXISTS=False`, `SKILLS=kicad-hardware-design`
- `FORBIDDEN_HITS=0` với regex `TLV320|STM32|PJ320|OPA1622|sound_sensor|AIC3204|F411|I2S2|I2S3|IRHBR|MICBIAS|HPVDD|HPL|HPR|LOL|LOR|BOOT0|NRST|VCAP1|PLLI2S|0x18`
- Đã xác minh `kicad-cli.exe` (9.0.9) với các cờ: `--version`, `sch erc --severity-all --format json --exit-code-violations --output`, `sch export netlist --format kicadsexpr --output`
- `git status --porcelain` chỉ cho thấy `.agents/` (đã thay thế skill cũ) và `.tmp/07_*` được thêm vào (các thay đổi workspace KiCad hiện có được bảo toàn).

## Lưu ý / đề xuất / bước tiếp theo

- Copy `.agents/skills/kicad-hardware-design/` vào bất kỳ dự án nào (`<project>\.agents\skills\`) hoặc `C:\Users\ADMIN\.gemini\config\skills\kicad-hardware-design\` để tái sử dụng toàn cục.
- Ghi chú nhỏ: phần 3.3 của `SKILL.md` có thể tùy chọn thêm một câu nhấn mạnh rằng nối trực tiếp đường AC vào `C_filt` sẽ short AC xuống GND (không bắt buộc vì cảnh báo và sơ đồ đã rõ ràng).
