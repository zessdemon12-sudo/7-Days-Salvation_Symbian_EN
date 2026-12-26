#!/usr/bin/env python3
import struct
import sys
import os

spk_path = "extracted/system/apps/SevenDays/res.spk"
print(f"Inspecting {spk_path}...")
size = os.path.getsize(spk_path)
print(f"File size: {size:,} bytes")

with open(spk_path, "rb") as f:
    header = f.read(512)

print("\nFirst 64 bytes (hex):")
print(header[:64].hex())

print("\nFirst 256 bytes ASCII representation:")
ascii_view = "".join(chr(b) if 32 <= b < 127 else "." for b in header[:256])
print(ascii_view)

# Check integer fields at the beginning
ints = struct.unpack("<16I", header[:64])
print(f"\nFirst 16 32-bit ints (little endian): {ints}")
print(f"In hex: {[hex(x) for x in ints]}")

# Also check end of file (some archives have their TOC/directory at EOF)
with open(spk_path, "rb") as f:
    f.seek(max(0, size - 512))
    tail = f.read(512)

print("\nLast 64 bytes (hex):")
print(tail[-64:].hex())
tail_ascii = "".join(chr(b) if 32 <= b < 127 else "." for b in tail[-256:])
print("\nLast 256 bytes ASCII:")
print(tail_ascii)
