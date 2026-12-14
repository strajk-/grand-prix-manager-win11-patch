"""Build the IPS patches for GPM.EXE v1.01 (English).  Reads the ORIGINAL exe, writes only .ips files.

  GPM_v101_win11.ips          fixes the 256-colour start-up check and the palette stack overflow under otvdm
  GPM_v101_win11_devmenu.ips  the same, plus DEVELOPMENT=1 (unlocks the hidden "Option 13" developer screens,
                              see docs/debug-menu.md)

Usage: python make_ips.py <original GPM.EXE> <output directory>
"""
import hashlib, os, struct, sys

ORIG_SHA256 = "7cb19c22a8f5e68601300a5824d0048189680b890fdfd2c06291a85483f7d697"
# (file offset, expected old bytes, new bytes, note)
BASE = [
    # seg 2 file base 0x7420; start-up: GetDeviceCaps(RASTERCAPS) & RC_PALETTE -> "requires 256 colour mode"
    (0x7420 + 0x004B, bytes([0x74, 0x03]), bytes([0x90, 0x90]),
     "seg2:004B  je +3 -> nop nop : never show the 256-colour dialog"),
    # seg 5 file base 0x33E60; _CreateIdentityPalette(): if (GetSystemPaletteUse()==SYSPAL_NOSTATIC) {clean} else {NUMCOLORS path}
    (0x33E60 + 0xCAB7, bytes([0x74, 0x03]), bytes([0xEB, 0x03]),
     "seg5:CAB7  je +3 -> jmp +3 : always take the NOSTATIC path (avoids NUMCOLORS/2 stack overrun)"),
]
DEV = [
    # DGROUP (segment 26, file base 0xCE8A0) offset 0x5C = global `DEVELOPMENT` (word), initial value 0
    (0xCE8A0 + 0x005C, bytes([0x00, 0x00]), bytes([0x01, 0x00]),
     "DGROUP:005C DEVELOPMENT 0 -> 1 : enables the hidden Option 13 developer screens"),
]

def ips(d, patches):
    out = bytearray(b"PATCH")
    for off, old, new, note in patches:
        assert d[off:off + len(old)] == old, note
        assert len(old) == len(new) and off != 0x454F46  # 'EOF' offset must never be used
        out += struct.pack(">I", off)[1:] + struct.pack(">H", len(new)) + new
    return bytes(out + b"EOF")

def main(src, outdir):
    d = open(src, "rb").read()
    h = hashlib.sha256(d).hexdigest()
    if h != ORIG_SHA256:
        sys.exit("Input is not the original GPM.EXE v1.01 (sha256 %s)" % h)
    for name, p in (("GPM_v101_win11.ips", BASE), ("GPM_v101_win11_devmenu.ips", BASE + DEV)):
        path = os.path.join(outdir, name)
        open(path, "wb").write(ips(d, p))
        print("wrote", path, os.path.getsize(path), "bytes")

if __name__ == "__main__":
    if len(sys.argv) != 3:
        sys.exit(__doc__)
    main(*sys.argv[1:])
