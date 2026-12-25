# Plan 07: Tạo Skill tổng quát về kỹ năng thiết kế mạch / điện tử / KiCad / PCB (không gắn với bất kỳ IC hay dự án cụ thể nào)

## Objective
Thay thế skill gắn IC/dự án cũ (`.agents/skills/kicad-audio-stm32/`) bằng một Antigravity Skill tổng quát 100% không phụ thuộc dòng chip, mã IC hay tên dự án tại `.agents/skills/kicad-hardware-design/SKILL.md`.

## Verified Context
- Workspace: `d:\Project_Kicad\sound_sensor`
- Chuẩn Antigravity Workspace Skill: `.agents/skills/<skill_name>/SKILL.md` (YAML frontmatter: `name` + `description` ngôi thứ ba).
- Skill cũ cần thay thế/xóa: `.agents/skills/kicad-audio-stm32/` (được tạo ở Plan 06).
- **Ràng buộc tuyệt đối:** KHÔNG nhắc đến bất kỳ tên IC, họ MCU, mã connector hay tên dự án nào (`TLV320AIC3204`, `STM32`, `STM32F411`, `PJ320D`, `OPA1622`, `sound_sensor`, hay số chân cố định của chip cụ thể).

## Allowed Files (Scope Lock)
- **[P1: claude-code]**:
  - Tạo: `d:\Project_Kicad\sound_sensor\.agents\skills\kicad-hardware-design\SKILL.md`
  - Xóa: `d:\Project_Kicad\sound_sensor\.agents\skills\kicad-audio-stm32\`
- **Do NOT touch:** toàn bộ file `.kicad_sch`, `.kicad_pro`, `.kicad_pcb`, `README.md`, `.tmp/01..06_*`, hay `~/.gemini/`.

## Constraints
- Zero hallucination, súc tích, dễ quét, áp dụng được cho mọi dự án KiCad / điện tử / PCB.
- Không `git commit`, `git push`, `git reset --hard`, `git clean -fd`.
- Không nhắc bất kỳ mã IC, họ MCU, mã jack hoặc tên dự án nào trong `SKILL.md`.

## Atomic Tasks
- [ ] **[P1: claude-code | Level 1 (`--model sonnet --effort high`)]**
  1. Tạo `.agents/skills/kicad-hardware-design/SKILL.md` gồm 4 phần chuẩn:
     - YAML frontmatter (`name: kicad-hardware-design`, `description` ngôi thứ ba).
     - `## 1. KiCad Schematic Editing & Verification Workflow` (dò `kicad-cli`, kiểm tra lock `~*.lck`, patch gia tăng in-place, quy tắc S-expression & đối chiếu pad/pin `.kicad_mod`, DNP `on_board yes/no`, chạy ERC/netlist trên **root sheet** + kiểm tra netlist từng chân).
     - `## 2. Power, Decoupling & Mixed-Signal Integrity` (output LDO nội, tụ `VCAP`/`VREF`/`REF`, cách ly nguồn analog/digital bằng ferrite bead + `PWR_FLAG`, chốt mức chân boot/mode/reset, `no_connect`, trở damping `22–33 Ω` cho bus xung nhanh).
     - `## 3. Analog Front-End, Connectors & Clocking Principles` (tính tần số cắt ghép AC $f_c = \frac{1}{2\pi R C} \ll f_{\min}$, phối hợp trở kháng ngõ ra, tụ phân cực + trở xả chống pop cho ngõ ra nguồn đơn, lọc nguồn bias trước khi tách từng kênh độc lập và không nối đường AC thẳng vào tụ lọc nguồn, tương thích đầu nối nhiều cực không chập `Tip`/`Ring`, chọn tần số thạch anh và clock đồng bộ giữa phát và thu).
     - `## 4. Pre-BOM, Pre-PCB & Reuse Checklist` (quét giá trị placeholder/dải, derating điện áp tụ ≥ 2× & công suất trở, lưới `50 mil / 1.27 mm`, đối chiếu kích thước footprint theo datasheet hãng thực tế, hướng dẫn 3 bước tái sử dụng workspace vs global).
  2. Xóa thư mục `.agents/skills/kicad-audio-stm32/`.

## Verification Checklist
- `git status --porcelain` xác nhận chỉ còn `.agents/skills/kicad-hardware-design/SKILL.md` và `.tmp/07_*` (không chạm file `.kicad_*`).
- Regex check `TLV320|STM32|PJ320|OPA1622|sound_sensor` trên `.agents/skills/kicad-hardware-design/SKILL.md` trả về **0 kết quả**.
- YAML frontmatter hợp lệ, UTF-8 sạch, ngắn gọn, chính xác.
