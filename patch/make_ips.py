"""Build an IPS patch (GPM.EXE v1.01, English) that fixes the 256-colour start-up check and
the palette stack overflow under otvdm.  Reads the ORIGINAL exe, writes only the .ips file.
Usage: python make_ips.py <original GPM.EXE> <output.ips>
"""
import hashlib, struct, sys

ORIG_SHA256 = "7cb19c22a8f5e68601300a5824d0048189680b890fdfd2c06291a85483f7d697"
# (file offset, expected old bytes, new bytes, note)
PATCHES = [
    # seg 2 file base 0x7420; start-up: GetDeviceCaps(RASTERCAPS) & RC_PALETTE -> "requires 256 colour mode"
    (0x7420 + 0x004B, bytes([0x74, 0x03]), bytes([0x90, 0x90]),
     "seg2:004B  je +3 -> nop nop : never show the 256-colour dialog"),
    # seg 5 file base 0x33E60; SetPalette(): if (GetSystemPaletteUse()==SYSPAL_NOSTATIC) {clean path} else {NUMCOLORS path}
    (0x33E60 + 0xCAB7, bytes([0x74, 0x03]), bytes([0xEB, 0x03]),
     "seg5:CAB7  je +3 -> jmp +3 : always take the NOSTATIC path (avoids NUMCOLORS/2 stack overrun)"),
]

def main(src, out):
    d = open(src, "rb").read()
    h = hashlib.sha256(d).hexdigest()
    if h != ORIG_SHA256:
        sys.exit("Input is not the original GPM.EXE v1.01 (sha256 %s)" % h)
    ips = bytearray(b"PATCH")
    for off, old, new, note in PATCHES:
        assert d[off:off + len(old)] == old, note
        assert len(old) == len(new)
        ips += struct.pack(">I", off)[1:] + struct.pack(">H", len(new)) + new
    ips += b"EOF"
    open(out, "wb").write(ips)
    print("wrote", out, len(ips), "bytes")

if __name__ == "__main__":
    if len(sys.argv) != 3:
        sys.exit(__doc__)
    main(sys.argv[1], sys.argv[2])
