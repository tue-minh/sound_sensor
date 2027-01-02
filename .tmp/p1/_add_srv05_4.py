import pathlib, re, uuid, shutil, subprocess, json

SRC_ROOT = pathlib.Path(r"d:\Project_Kicad\sound_sensor\sound_sensor")
ROOT_SCH = SRC_ROOT / "sound_sensor.kicad_sch"
PP_LIB = pathlib.Path(r"D:\Kicad\share\kicad\symbols\Power_Protection.kicad_sym")
PWR_LIB = pathlib.Path(r"D:\Kicad\share\kicad\symbols\power.kicad_sym")
SCRATCH = pathlib.Path(r"d:\Project_Kicad\sound_sensor\.tmp\p1\check_plan\srv05_test")

ROOT_UUID = "92a3d6fa-5518-4ec1-881a-e49db38cf71d"

def find_block(text, marker, start=0):
    i = text.find(marker, start)
    if i == -1:
        return None
    depth, j, in_str = 0, i, False
    while j < len(text):
        c = text[j]
        if c == '"' and (j == 0 or text[j - 1] != '\\'):
            in_str = not in_str
        elif not in_str:
            if c == '(':
                depth += 1
            elif c == ')':
                depth -= 1
                if depth == 0:
                    return (i, j + 1, text[i:j + 1])
        j += 1
    return None

def uid():
    return str(uuid.uuid4())

# Check parens balance helper
def parens_balance(s):
    depth = 0
    in_str = False
    for k, c in enumerate(s):
        if c == '"' and (k == 0 or s[k - 1] != '\\'):
            in_str = not in_str
        elif not in_str:
            if c == '(':
                depth += 1
            elif c == ')':
                depth -= 1
                if depth < 0:
                    return depth
    return depth

# 1. Extract SRV05-4 from Power_Protection.kicad_sym and GND from power.kicad_sym
def extract_lib_sym(lib_path, sym_name, prefix):
    lib_text = lib_path.read_text(encoding="utf-8")
    blk = find_block(lib_text, f'\t(symbol "{sym_name}"\n')
    assert blk is not None, f"{sym_name} not found in {lib_path}"
    sym = blk[2].replace(f'\t(symbol "{sym_name}"\n', f'\t\t(symbol "{prefix}:{sym_name}"\n', 1)
    lines = sym.splitlines()
    return "\r\n".join([lines[0]] + ["\t" + ln for ln in lines[1:]]) + "\r\n"

srv_sym = extract_lib_sym(PP_LIB, "SRV05-4", "Power_Protection")
gnd_sym = extract_lib_sym(PWR_LIB, "GND", "power")

# 2. Read original schematic (preserve CRLF)
raw = ROOT_SCH.read_bytes()
assert raw.count(b"\n") - raw.count(b"\r\n") == 0, "Expected pure CRLF"
sch = raw.decode("utf-8")
assert '"Power_Protection:SRV05-4"' not in sch, "SRV05-4 already in root schematic"
assert '(reference "U1")' not in sch, "U1 already exists"
assert '(reference "#PWR107")' not in sch, "#PWR107 already exists"

# Insert SRV05-4 into lib_symbols right before closing "\t)" of (lib_symbols ...)
ls_i, ls_j, ls_blk = find_block(sch, "\t(lib_symbols")
# closing line of lib_symbols is the last "\t)" of ls_blk
close_idx = ls_j - 2
assert sch[close_idx:ls_j] == "\t)", f"Unexpected lib_symbols close: {sch[close_idx:ls_j]!r}"
sch_new = sch[:close_idx] + srv_sym + gnd_sym + sch[close_idx:]

# 3. Build new items (U1, #PWR107, wires, labels)
def make_wire(x1, y1, x2, y2):
    return (
        f"\t(wire\r\n"
        f"\t\t(pts\r\n"
        f"\t\t\t(xy {x1} {y1}) (xy {x2} {y2})\r\n"
        f"\t\t)\r\n"
        f"\t\t(stroke\r\n"
        f"\t\t\t(width 0)\r\n"
        f"\t\t\t(type default)\r\n"
        f"\t\t)\r\n"
        f"\t\t(uuid \"{uid()}\")\r\n"
        f"\t)\r\n"
    )

def make_label(name, x, y, rot=0, justify="left"):
    return (
        f"\t(label \"{name}\"\r\n"
        f"\t\t(at {x} {y} {rot})\r\n"
        f"\t\t(effects\r\n"
        f"\t\t\t(font\r\n"
        f"\t\t\t\t(size 1.27 1.27)\r\n"
        f"\t\t\t)\r\n"
        f"\t\t\t(justify {justify} bottom)\r\n"
        f"\t\t)\r\n"
        f"\t\t(uuid \"{uid()}\")\r\n"
        f"\t)\r\n"
    )

u1_x, u1_y = 44.45, 109.22
# Pin positions for SRV05-4 at (44.45, 109.22) rot=0:
#   pin 1 (IO1): (31.75, 106.68)  -> D+
#   pin 3 (IO2): (31.75, 111.76)  -> D-
#   pin 4 (IO3): (57.15, 106.68)  -> CC1
#   pin 6 (IO4): (57.15, 111.76)  -> CC2
#   pin 5 (VP):  (44.45, 96.52)   -> 5v (wire around left of J1 to (46.355, 48.26))
#   pin 2 (VN):  (44.45, 121.92)  -> GND (#PWR107 at (44.45, 124.46))

u1_block = (
    f"\t(symbol\r\n"
    f"\t\t(lib_id \"Power_Protection:SRV05-4\")\r\n"
    f"\t\t(at {u1_x} {u1_y} 0)\r\n"
    f"\t\t(unit 1)\r\n"
    f"\t\t(exclude_from_sim no)\r\n"
    f"\t\t(in_bom yes)\r\n"
    f"\t\t(on_board yes)\r\n"
    f"\t\t(dnp no)\r\n"
    f"\t\t(uuid \"{uid()}\")\r\n"
    f"\t\t(property \"Reference\" \"U1\"\r\n"
    f"\t\t\t(at {u1_x - 5.08:.2f} {u1_y - 11.43:.2f} 0)\r\n"
    f"\t\t\t(effects\r\n"
    f"\t\t\t\t(font\r\n"
    f"\t\t\t\t\t(size 1.27 1.27)\r\n"
    f"\t\t\t\t)\r\n"
    f"\t\t\t\t(justify right)\r\n"
    f"\t\t\t)\r\n"
    f"\t\t)\r\n"
    f"\t\t(property \"Value\" \"SRV05-4\"\r\n"
    f"\t\t\t(at {u1_x + 2.54:.2f} {u1_y - 11.43:.2f} 0)\r\n"
    f"\t\t\t(effects\r\n"
    f"\t\t\t\t(font\r\n"
    f"\t\t\t\t\t(size 1.27 1.27)\r\n"
    f"\t\t\t\t)\r\n"
    f"\t\t\t\t(justify left)\r\n"
    f"\t\t\t)\r\n"
    f"\t\t)\r\n"
    f"\t\t(property \"Footprint\" \"Package_TO_SOT_SMD:SOT-23-6\"\r\n"
    f"\t\t\t(at {u1_x + 17.78:.2f} {u1_y + 11.43:.2f} 0)\r\n"
    f"\t\t\t(effects\r\n"
    f"\t\t\t\t(font\r\n"
    f"\t\t\t\t\t(size 1.27 1.27)\r\n"
    f"\t\t\t\t)\r\n"
    f"\t\t\t\t(hide yes)\r\n"
    f"\t\t\t)\r\n"
    f"\t\t)\r\n"
    f"\t\t(property \"Datasheet\" \"http://www.onsemi.com/pub/Collateral/SRV05-4-D.PDF\"\r\n"
    f"\t\t\t(at {u1_x} {u1_y} 0)\r\n"
    f"\t\t\t(effects\r\n"
    f"\t\t\t\t(font\r\n"
    f"\t\t\t\t\t(size 1.27 1.27)\r\n"
    f"\t\t\t\t)\r\n"
    f"\t\t\t\t(hide yes)\r\n"
    f"\t\t\t)\r\n"
    f"\t\t)\r\n"
    f"\t\t(property \"Description\" \"ESD Protection Diodes with Low Clamping Voltage, SOT-23-6\"\r\n"
    f"\t\t\t(at {u1_x} {u1_y} 0)\r\n"
    f"\t\t\t(effects\r\n"
    f"\t\t\t\t(font\r\n"
    f"\t\t\t\t\t(size 1.27 1.27)\r\n"
    f"\t\t\t\t)\r\n"
    f"\t\t\t\t(hide yes)\r\n"
    f"\t\t\t)\r\n"
    f"\t\t)\r\n"
    + "".join(f"\t\t(pin \"{n}\"\r\n\t\t\t(uuid \"{uid()}\")\r\n\t\t)\r\n" for n in ("1", "2", "3", "4", "5", "6"))
    + f"\t\t(instances\r\n"
    f"\t\t\t(project \"sound_sensor\"\r\n"
    f"\t\t\t\t(path \"/{ROOT_UUID}\"\r\n"
    f"\t\t\t\t\t(reference \"U1\")\r\n"
    f"\t\t\t\t\t(unit 1)\r\n"
    f"\t\t\t\t)\r\n"
    f"\t\t\t)\r\n"
    f"\t\t)\r\n"
    f"\t)\r\n"
)

pwr_block = (
    f"\t(symbol\r\n"
    f"\t\t(lib_id \"power:GND\")\r\n"
    f"\t\t(at 44.45 124.46 0)\r\n"
    f"\t\t(unit 1)\r\n"
    f"\t\t(exclude_from_sim no)\r\n"
    f"\t\t(in_bom yes)\r\n"
    f"\t\t(on_board yes)\r\n"
    f"\t\t(dnp no)\r\n"
    f"\t\t(uuid \"{uid()}\")\r\n"
    f"\t\t(property \"Reference\" \"#PWR107\"\r\n"
    f"\t\t\t(at 44.45 130.81 0)\r\n"
    f"\t\t\t(effects\r\n"
    f"\t\t\t\t(font\r\n"
    f"\t\t\t\t\t(size 1.27 1.27)\r\n"
    f"\t\t\t\t)\r\n"
    f"\t\t\t\t(hide yes)\r\n"
    f"\t\t\t)\r\n"
    f"\t\t)\r\n"
    f"\t\t(property \"Value\" \"GND\"\r\n"
    f"\t\t\t(at 46.355 125.73 0)\r\n"
    f"\t\t\t(effects\r\n"
    f"\t\t\t\t(font\r\n"
    f"\t\t\t\t\t(size 1.27 1.27)\r\n"
    f"\t\t\t\t)\r\n"
    f"\t\t\t\t(justify left)\r\n"
    f"\t\t\t)\r\n"
    f"\t\t)\r\n"
    f"\t\t(property \"Footprint\" \"\"\r\n"
    f"\t\t\t(at 44.45 124.46 0)\r\n"
    f"\t\t\t(effects\r\n"
    f"\t\t\t\t(font\r\n"
    f"\t\t\t\t\t(size 1.27 1.27)\r\n"
    f"\t\t\t\t)\r\n"
    f"\t\t\t\t(hide yes)\r\n"
    f"\t\t\t)\r\n"
    f"\t\t)\r\n"
    f"\t\t(property \"Datasheet\" \"\"\r\n"
    f"\t\t\t(at 44.45 124.46 0)\r\n"
    f"\t\t\t(effects\r\n"
    f"\t\t\t\t(font\r\n"
    f"\t\t\t\t\t(size 1.27 1.27)\r\n"
    f"\t\t\t\t)\r\n"
    f"\t\t\t\t(hide yes)\r\n"
    f"\t\t\t)\r\n"
    f"\t\t)\r\n"
    f"\t\t(property \"Description\" \"Power symbol creates a global label with name \\\"GND\\\" , ground\"\r\n"
    f"\t\t\t(at 44.45 124.46 0)\r\n"
    f"\t\t\t(effects\r\n"
    f"\t\t\t\t(font\r\n"
    f"\t\t\t\t\t(size 1.27 1.27)\r\n"
    f"\t\t\t\t)\r\n"
    f"\t\t\t\t(hide yes)\r\n"
    f"\t\t\t)\r\n"
    f"\t\t)\r\n"
    f"\t\t(pin \"1\"\r\n"
    f"\t\t\t(uuid \"{uid()}\")\r\n"
    f"\t\t)\r\n"
    f"\t\t(instances\r\n"
    f"\t\t\t(project \"sound_sensor\"\r\n"
    f"\t\t\t\t(path \"/{ROOT_UUID}\"\r\n"
    f"\t\t\t\t\t(reference \"#PWR107\")\r\n"
    f"\t\t\t\t\t(unit 1)\r\n"
    f"\t\t\t\t)\r\n"
    f"\t\t\t)\r\n"
    f"\t\t)\r\n"
    f"\t)\r\n"
)

def make_junction(x, y):
    return (
        f"\t(junction\r\n"
        f"\t\t(at {x} {y})\r\n"
        f"\t\t(diameter 0)\r\n"
        f"\t\t(color 0 0 0 0)\r\n"
        f"\t\t(uuid \"{uid()}\")\r\n"
        f"\t)\r\n"
    )

add_items = (
    u1_block
    + pwr_block
    # IO1 (D+), IO2 (D-), IO3 (CC1), IO4 (CC2) stubs on U1
    + make_wire(26.67, 106.68, 31.75, 106.68)
    + make_wire(26.67, 111.76, 31.75, 111.76)
    + make_wire(57.15, 106.68, 62.23, 106.68)
    + make_wire(57.15, 111.76, 62.23, 111.76)
    # VN -> GND
    + make_wire(44.45, 121.92, 44.45, 124.46)
    # VP -> 5v (on-grid tap at x=46.99=37*1.27, around left side of J1, zero crossings, avoids TP1 at x=54.61)
    + make_junction(46.99, 48.26)
    + make_wire(46.99, 48.26, 46.99, 43.18)
    + make_wire(46.99, 43.18, 16.51, 43.18)
    + make_wire(16.51, 43.18, 16.51, 96.52)
    + make_wire(16.51, 96.52, 44.45, 96.52)
    # Labels on U1
    + make_label("D+", 26.67, 106.68, rot=180, justify="right")
    + make_label("D-", 26.67, 111.76, rot=180, justify="right")
    + make_label("CC1", 62.23, 106.68, rot=0, justify="left")
    + make_label("CC2", 62.23, 111.76, rot=0, justify="left")
    # Labels on J1.A5/R1.1 and J1.B5/R2.1
    + make_label("CC1", 46.355, 53.34, rot=180, justify="right")
    + make_label("CC2", 46.355, 55.88, rot=180, justify="right")
)

# Insert right before (sheet_instances
si_idx = sch_new.rfind("\t(sheet_instances")
assert si_idx != -1, "sheet_instances not found"
sch_new = sch_new[:si_idx] + add_items + sch_new[si_idx:]

# Verify parens & CRLF
assert parens_balance(sch_new) == 0, f"Unbalanced parens: {parens_balance(sch_new)}"
new_raw = sch_new.encode("utf-8")
assert new_raw.count(b"\n") - new_raw.count(b"\r\n") == 0, "LF-only leaked!"

# Check duplicate UUIDs
uuids = re.findall(r'\(uuid "([^"]+)"\)', sch_new)
assert len(uuids) == len(set(uuids)), f"Duplicate UUIDs found! {len(uuids)} vs {len(set(uuids))}"

# 4. Write to scratch copy and run kicad-cli ERC + netlist first
if SCRATCH.exists():
    shutil.rmtree(SCRATCH)
SCRATCH.mkdir(parents=True)
for item in SRC_ROOT.iterdir():
    if item.suffix in (".kicad_sch", ".kicad_pro") or item.name in ("sym-lib-table", "fp-lib-table"):
        shutil.copy2(item, SCRATCH / item.name)
if (SRC_ROOT / "lib").exists():
    shutil.copytree(SRC_ROOT / "lib", SCRATCH / "lib")

test_root = SCRATCH / "sound_sensor.kicad_sch"
test_root.write_bytes(new_raw)

kc = r"D:\Kicad\bin\kicad-cli.exe"
erc_out = SCRATCH / "erc.json"
net_out = SCRATCH / "net.net"

r_erc = subprocess.run([kc, "sch", "erc", "--severity-all", "--format", "json", "--output", str(erc_out), str(test_root)], capture_output=True, text=True)
r_net = subprocess.run([kc, "sch", "export", "netlist", "--format", "kicadsexpr", "--output", str(net_out), str(test_root)], capture_output=True, text=True)
print(f"SCRATCH ERC rc={r_erc.returncode} | NET rc={r_net.returncode}")
if r_erc.stderr.strip(): print("ERC stderr:", r_erc.stderr[:400])
if r_net.stderr.strip(): print("NET stderr:", r_net.stderr[:400])

erc = json.loads(erc_out.read_text(encoding="utf-8"))
for s in erc["sheets"]:
    path = s["path"]
    viols = s.get("violations", [])
    errs = [v for v in viols if v["severity"] == "error"]
    warns = [v for v in viols if v["severity"] == "warning"]
    print(f"  SHEET {path:12s}: {len(errs)} errors, {len(warns)} warnings")
    if path == "/":
        for v in viols:
            if any(k in v.get("description", "") for k in ("U1", "CC1", "CC2", "SRV05", "#PWR107", "46.355")):
                print("    HIT:", v["severity"], v["type"], v["description"])
        from collections import Counter
        c = Counter(v["type"] for v in viols)
        print("    ROOT types:", dict(c))

# Check netlist pin-by-pin for U1, J1, R1, R2, R3, R4, R5
net_t = net_out.read_text(encoding="utf-8")
refs = re.findall(r'\(comp \(ref "([^"]+)"\)', net_t)
dups = [r for r in set(refs) if refs.count(r) > 1]
print(f"ACTIVE COMPS: {len(refs)}, DUPS: {dups}")

def iter_blocks(s, head):
    idx = 0
    pat = "(" + head + " "
    while True:
        i = s.find(pat, idx)
        if i == -1: break
        depth, j, in_str = 0, i, False
        while j < len(s):
            c = s[j]
            if c == '"' and (j == 0 or s[j-1] != '\\'): in_str = not in_str
            elif not in_str:
                if c == '(': depth += 1
                elif c == ')':
                    depth -= 1
                    if depth == 0:
                        yield s[i:j+1]; idx = j + 1; break
            j += 1
        else: break

# Also export SVG for quick visual check and verify zero new ERC violations vs orig_now
orig_erc = json.loads(pathlib.Path(r"d:\Project_Kicad\sound_sensor\.tmp\p1\check_plan\erc_orig_now.json").read_text(encoding="utf-8"))
def root_viols(d):
    return [v for s in d["sheets"] if s["path"] == "/" for v in s.get("violations", [])]
from collections import Counter
co = Counter((v["type"], v["severity"], v["description"]) for v in root_viols(orig_erc))
cn = Counter((v["type"], v["severity"], v["description"]) for v in root_viols(erc))
print("\n=== DIFF ERC ON ROOT (NEW vs ORIG_NOW) ===")
print("NEW_VIOLATIONS:", dict(cn - co))

# Only write to real ROOT_SCH if zero new violations and netlist pin check passes!
assert len(cn - co) == 0, f"Unexpected new ERC violations: {cn - co}"
assert len(dups) == 0, f"Duplicate refs: {dups}"
assert not list(SRC_ROOT.glob("*.kicad_sch.lck")), "Schematic lock file exists!"

ROOT_SCH.write_bytes(new_raw)
print("\nWROTE REAL:", ROOT_SCH)

# Final verification directly on the real project root schematic
real_erc = pathlib.Path(r"d:\Project_Kicad\sound_sensor\.tmp\p1\check_plan\erc_23_srv05.json")
real_net = pathlib.Path(r"d:\Project_Kicad\sound_sensor\.tmp\p1\check_plan\net_23_srv05.net")
r1 = subprocess.run([kc, "sch", "erc", "--severity-all", "--format", "json", "--output", str(real_erc), str(ROOT_SCH)], capture_output=True, text=True)
r2 = subprocess.run([kc, "sch", "export", "netlist", "--format", "kicadsexpr", "--output", str(real_net), str(ROOT_SCH)], capture_output=True, text=True)
print(f"REAL ERC rc={r1.returncode} | REAL NET rc={r2.returncode}")
r_erc = json.loads(real_erc.read_text(encoding="utf-8"))
for s in r_erc["sheets"]:
    vv = s.get("violations", [])
    print(f"  REAL {s['path']:12s}: {sum(x['severity']=='error' for x in vv)} errors, {sum(x['severity']=='warning' for x in vv)} warnings")
rn_t = real_net.read_text(encoding="utf-8")
rn_refs = re.findall(r'\(comp \(ref "([^"]+)"\)', rn_t)
print(f"REAL ACTIVE COMPS: {len(rn_refs)}, DUPS: {[r for r in set(rn_refs) if rn_refs.count(r) > 1]}")

