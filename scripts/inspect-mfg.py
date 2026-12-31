#!/usr/bin/env python3
# inspect-mfg.py — show the structure of an AT&T gateway mfg.dat (read-only).
# Does NOT decrypt the private key; use rssor/extract_bgw_certs for that.
# Usage: python3 inspect-mfg.py /path/to/mfg.dat
import struct, sys

TYPES = {2: "Client Cert", 3: "CA Cert", 4: "Private Key (encrypted)"}

def main(path):
    data = open(path, "rb").read()
    blob = data[-0x4000:]  # calibration data is the last 16 KiB
    magic1, magic2, size, count = struct.unpack_from(">IIII", blob)
    print(f"file: {path}  ({len(data)} bytes)")
    print(f"magic: {magic1:#010x} {magic2:#010x}  size={size}  items={count}")
    if (magic1, magic2) != (0x0E0C0A08, 0x02040607):
        print("!! unexpected magic — not a recognized mfg.dat layout"); return
    contents = 0x14 + count * 0x10
    for i in range(count):
        start, isize, kind, flags = struct.unpack_from(">IIII", blob, 0x14 + i * 0x10)
        enc = " [AES-encrypted]" if flags & 1 else ""
        print(f"  item{i}: {TYPES.get(kind, '?'):<22} start={start:<5} size={isize:<5} flags={flags}{enc}")
    print("\nDecrypt with: rssor/extract_bgw_certs  (BGW210-700 key also decrypts the NVG589)")

if __name__ == "__main__":
    if len(sys.argv) != 2:
        sys.exit("usage: inspect-mfg.py /path/to/mfg.dat")
    main(sys.argv[1])
