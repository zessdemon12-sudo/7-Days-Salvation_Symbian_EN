#!/usr/bin/env python3
import struct
import os
from collections import Counter

spk_path = "extracted/system/apps/SevenDays/res.spk"
file_size = os.path.getsize(spk_path)

with open(spk_path, "rb") as f:
    num_files = struct.unpack("<H", f.read(2))[0]
    entries = []
    for i in range(num_files):
        raw = f.read(68)
        name = raw[:64].split(b"\x00")[0].decode("ascii", "replace")
        offset = struct.unpack("<I", raw[64:68])[0]
        entries.append((name, offset))

extensions = Counter()
directories = Counter()
sizes = []
total_bytes = 0

for i in range(len(entries)):
    name, offset = entries[i]
    if i < len(entries) - 1:
        size = entries[i+1][1] - offset
    else:
        size = file_size - offset
    sizes.append((name, size, offset))
    total_bytes += size
    ext = os.path.splitext(name)[1].lower()
    extensions[ext] += 1
    dirpart = os.path.dirname(name).replace("\\", "/")
    directories[dirpart] += 1

print(f"Total entries in res.spk: {len(entries)}")
print(f"Header Table Size: {2 + len(entries) * 68:,} bytes")
print(f"Data Payload Size: {total_bytes:,} bytes")
print(f"Total SPK File Size: {file_size:,} bytes")

print("\n--- Extensions Breakdown ---")
for ext, count in extensions.most_common():
    label = ext if ext else "[no ext]"
    print(f"  {label:<12} : {count:>5} files")

print("\n--- Directories Breakdown (Top 20) ---")
for d, count in directories.most_common(20):
    print(f"  {d:<35} : {count:>5} files")

print("\n--- Largest 10 Files in res.spk ---")
for name, size, offset in sorted(sizes, key=lambda x: x[1], reverse=True)[:10]:
    print(f"  {name:<45} : {size:>10,} bytes (offset: {offset})")
