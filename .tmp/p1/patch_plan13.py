import os
import uuid

PRE = r"d:\Project_Kicad\sound_sensor\.tmp\p1\mcu_pre_13.kicad_sch"
OUT = r"d:\Project_Kicad\sound_sensor\sound_sensor\mcu.kicad_sch"
DEVICE_LIB = r"D:\Kicad\share\kicad\symbols\Device.kicad_sym"

INSTANCE_PATH = "/92a3d6fa-5518-4ec1-881a-e49db38cf71d/3d02391a-5394-4175-b0ee-8056b71e5712"
PROJECT = "sound_sensor"


def new_uuid():
    return str(uuid.uuid4())


def paren_delta(line):
    delta = 0
    in_str = False
    esc = False
    for c in line:
        if in_str:
            if esc:
                esc = False
            elif c == "\\":
                esc = True
            elif c == '"':
                in_str = False
        else:
            if c == '"':
                in_str = True
            elif c == "(":
                delta += 1
            elif c == ")":
                delta -= 1
    return delta


def is_balanced(text):
    depth = 0
    in_str = False
    esc = False
    for c in text:
        if in_str:
            if esc:
                esc = False
            elif c == "\\":
                esc = True
            elif c == '"':
                in_str = False
        else:
            if c == '"':
                in_str = True
            elif c == "(":
                depth += 1
            elif c == ")":
                depth -= 1
                if depth < 0:
                    return False
    return depth == 0 and not in_str


def extract_symbol_block(source_lines, symbol_name):
    start = None
    target = '\t(symbol "%s"' % symbol_name
    for i, line in enumerate(source_lines):
        if line == target:
            start = i
            break
    if start is None:
        raise RuntimeError("Symbol %s not found in Device.kicad_sym" % symbol_name)
    depth = 0
    end = None
    for j in range(start, len(source_lines)):
        depth += paren_delta(source_lines[j])
        if depth == 0:
            end = j
            break
    if end is None:
        raise RuntimeError("Unbalanced symbol block %s" % symbol_name)
    return source_lines[start:end + 1]


def embed_symbol(source_lines, symbol_name, lib_name):
    block = extract_symbol_block(source_lines, symbol_name)
    renamed = []
    old_header = '\t(symbol "%s"' % symbol_name
    new_header = '\t(symbol "%s:%s"' % (lib_name, symbol_name)
    for idx, line in enumerate(block):
        if idx == 0:
            if line != old_header:
                raise RuntimeError("Unexpected header: %r" % line)
            line = new_header
        renamed.append("\t" + line)
    return renamed


def render_property(name, value, at_x, at_y, at_angle, hidden=False, justify=None):
    out = [
        '\t\t(property "%s" "%s"' % (name, value),
        "\t\t\t(at %s %s %s)" % (at_x, at_y, at_angle),
        "\t\t\t(effects",
        "\t\t\t\t(font",
        "\t\t\t\t\t(size 1.27 1.27)",
        "\t\t\t\t)",
    ]
    if justify:
        out.append("\t\t\t\t(justify %s)" % justify)
    if hidden:
        out.append("\t\t\t\t(hide yes)")
    out.extend([
        "\t\t\t)",
        "\t\t)",
    ])
    return out


def render_symbol(lib_id, at_x, at_y, at_angle, reference, ref_at, value, val_at,
                  footprint, description, pins):
    lines = [
        "\t(symbol",
        '\t\t(lib_id "%s")' % lib_id,
        "\t\t(at %s %s %s)" % (at_x, at_y, at_angle),
        "\t\t(unit 1)",
        "\t\t(exclude_from_sim no)",
        "\t\t(in_bom yes)",
        "\t\t(on_board yes)",
        "\t\t(dnp no)",
        '\t\t(uuid "%s")' % new_uuid(),
    ]
    lines.extend(render_property("Reference", reference, ref_at[0], ref_at[1], ref_at[2]))
    lines.extend(render_property("Value", value, val_at[0], val_at[1], val_at[2]))
    lines.extend(render_property("Footprint", footprint, at_x, at_y, 0, hidden=True))
    lines.extend(render_property("Datasheet", "~", at_x, at_y, 0, hidden=True))
    lines.extend(render_property("Description", description, at_x, at_y, 0, hidden=True))
    for pin in pins:
        lines.extend([
            '\t\t(pin "%s"' % pin,
            '\t\t\t(uuid "%s")' % new_uuid(),
            "\t\t)",
        ])
    lines.extend([
        "\t\t(instances",
        '\t\t\t(project "%s"' % PROJECT,
        '\t\t\t\t(path "%s"' % INSTANCE_PATH,
        '\t\t\t\t\t(reference "%s")' % reference,
        "\t\t\t\t\t(unit 1)",
        "\t\t\t\t)",
        "\t\t\t)",
        "\t\t)",
        "\t)",
    ])
    return lines


def render_wire(x1, y1, x2, y2):
    return [
        "\t(wire",
        "\t\t(pts",
        "\t\t\t(xy %s %s) (xy %s %s)" % (x1, y1, x2, y2),
        "\t\t)",
        "\t\t(stroke",
        "\t\t\t(width 0)",
        "\t\t\t(type default)",
        "\t\t)",
        '\t\t(uuid "%s")' % new_uuid(),
        "\t)",
    ]


def render_label(name, x, y, angle, justify):
    return [
        '\t(label "%s"' % name,
        "\t\t(at %s %s %s)" % (x, y, angle),
        "\t\t(effects",
        "\t\t\t(font",
        "\t\t\t\t(size 1.27 1.27)",
        "\t\t\t)",
        "\t\t\t(justify %s)" % justify,
        "\t\t)",
        '\t\t(uuid "%s")' % new_uuid(),
        "\t)",
    ]


def render_hier_label(name, shape, x, y, angle, justify):
    return [
        '\t(hierarchical_label "%s"' % name,
        "\t\t(shape %s)" % shape,
        "\t\t(at %s %s %s)" % (x, y, angle),
        "\t\t(effects",
        "\t\t\t(font",
        "\t\t\t\t(size 1.27 1.27)",
        "\t\t\t)",
        "\t\t\t(justify %s)" % justify,
        "\t\t)",
        '\t\t(uuid "%s")' % new_uuid(),
        "\t)",
    ]


def main():
    with open(PRE, "rb") as f:
        pre_raw = f.read()
    if pre_raw.count(b"\r\n") != pre_raw.count(b"\n"):
        raise RuntimeError("Pre file is not strict CRLF")
    lines = pre_raw.decode("utf-8").split("\r\n")

    if any('"Device:LED"' in ln or '"Device:R"' in ln for ln in lines):
        raise RuntimeError("Device:LED or Device:R already embedded")
    if any(ln.strip() == '(reference "D2")' for ln in lines):
        raise RuntimeError("D2 already present")
    if any(ln.strip() == '(reference "R30")' for ln in lines):
        raise RuntimeError("R30 already present")

    with open(DEVICE_LIB, "rb") as f:
        dev_lines = f.read().decode("utf-8").splitlines()

    led_embedded = embed_symbol(dev_lines, "LED", "Device")
    r_embedded = embed_symbol(dev_lines, "R", "Device")
    if not any('(symbol "LED_0_1"' in ln for ln in led_embedded):
        raise RuntimeError("LED_0_1 missing")
    if not any('(symbol "LED_1_1"' in ln for ln in led_embedded):
        raise RuntimeError("LED_1_1 missing")
    if not any('(symbol "R_0_1"' in ln for ln in r_embedded):
        raise RuntimeError("R_0_1 missing")
    if not any('(symbol "R_1_1"' in ln for ln in r_embedded):
        raise RuntimeError("R_1_1 missing")

    lib_start = next(i for i, ln in enumerate(lines) if ln == "\t(lib_symbols")
    depth = 0
    lib_end = None
    for j in range(lib_start, len(lines)):
        depth += paren_delta(lines[j])
        if depth == 0:
            lib_end = j
            break
    if lib_end is None:
        raise RuntimeError("lib_symbols not closed")

    first_label = next(i for i, ln in enumerate(lines) if ln.startswith('\t(label "'))
    first_hlabel = next(i for i, ln in enumerate(lines) if ln.startswith("\t(hierarchical_label "))
    first_symbol = next(i for i, ln in enumerate(lines) if ln == "\t(symbol")
    last_close = max(i for i, ln in enumerate(lines) if ln.strip() == ")")

    wires = []
    wires.extend(render_wire("132.08", "25.4", "134.62", "25.4"))
    wires.extend(render_wire("142.24", "25.4", "144.78", "25.4"))
    wires.extend(render_wire("152.4", "25.4", "154.94", "25.4"))

    label = render_label("PC13", "132.08", "25.4", 180, "right bottom")
    hlabel = render_hier_label("3v3_sys", "input", "154.94", "25.4", 0, "left")

    d2 = render_symbol(
        "Device:LED", "138.43", "25.4", 0,
        "D2", ("138.43", "22.86", 0),
        "LED_STATUS", ("138.43", "27.94", 0),
        "LED_SMD:LED_0603_1608Metric",
        "Light emitting diode",
        ["1", "2"],
    )
    r30 = render_symbol(
        "Device:R", "148.59", "25.4", 90,
        "R30", ("148.59", "22.86", 0),
        "1k", ("148.59", "27.94", 0),
        "Resistor_SMD:R_0603_1608Metric",
        "Resistor",
        ["1", "2"],
    )

    insertions = [
        (lib_end, led_embedded + r_embedded),
        (first_label, wires),
        (first_hlabel, label),
        (first_symbol, hlabel),
        (last_close, d2 + r30),
    ]
    insertions.sort(key=lambda item: item[0], reverse=True)
    for idx, block in insertions:
        lines[idx:idx] = block

    out_text = "\r\n".join(lines)
    if not is_balanced(out_text):
        raise RuntimeError("Output schematic parentheses not balanced")

    out_bytes = out_text.encode("utf-8")
    if out_bytes.count(b"\r\n") != out_bytes.count(b"\n"):
        raise RuntimeError("Output is not strict CRLF")

    with open(OUT, "wb") as f:
        f.write(out_bytes)

    print("Wrote", OUT, len(out_bytes), "bytes")
    print("Lines:", len(lines), "CRLF:", out_bytes.count(b"\r\n"))
    print("Embedded Device:LED and Device:R; placed D2 and R30; added 3 wires, PC13 label, 3v3_sys hierarchical label")


if __name__ == "__main__":
    main()
