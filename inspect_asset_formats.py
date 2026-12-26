#!/usr/bin/env python3
import os
import struct
import glob

res_dir = "extracted/system/apps/SevenDays/res_extracted"

print("--- Inspecting Asset File Formats ---")

# 1. Inspect .sst (Story / Scripts)
sst_files = sorted(glob.glob(f"{res_dir}/**/*.sst", recursive=True))
print(f"\nFound {len(sst_files)} .sst files.")
if sst_files:
    sample_sst = sst_files[0]
    print(f"Sample SST: {sample_sst}")
    with open(sample_sst, "rb") as f:
        data = f.read(256)
    print("  Header (hex):", data[:32].hex())
    # Try decoding text
    for enc in ["utf-8", "gbk", "latin-1", "utf-16le"]:
        try:
            decoded = "".join(chr(b) if 32 <= b < 127 else "." for b in data[:128])
            print(f"  ASCII preview: {decoded}")
            break
        except Exception:
            pass

# 2. Inspect .sau (Audio)
sau_files = sorted(glob.glob(f"{res_dir}/audio/*.sau"))
print(f"\nFound {len(sau_files)} .sau audio files.")
if sau_files:
    sample_sau = sau_files[0]
    print(f"Sample SAU: {sample_sau} (size: {os.path.getsize(sample_sau)} bytes)")
    with open(sample_sau, "rb") as f:
        data = f.read(64)
    print("  Header (hex):", data[:32].hex())
    print("  First 16 bytes:", [b for b in data[:16]])
    # Check if there is magic like RIFF, AMR, OGG, etc.
    if data.startswith(b"RIFF"):
        print("  Format: RIFF / WAV")
    elif data.startswith(b"#!AMR"):
        print("  Format: AMR")
    elif data.startswith(b"OggS"):
        print("  Format: OGG Vorbis")
    else:
        print("  Format: Custom / Raw PCM / ADPCM / Dingoo audio header")

# 3. Inspect .stx (Textures)
stx_files = sorted(glob.glob(f"{res_dir}/**/*.stx", recursive=True))
print(f"\nFound {len(stx_files)} .stx texture files.")
if stx_files:
    sample_stx = stx_files[0]
    print(f"Sample STX: {sample_stx} (size: {os.path.getsize(sample_stx)} bytes)")
    with open(sample_stx, "rb") as f:
        data = f.read(64)
    print("  Header (hex):", data[:32].hex())
    if len(data) >= 16:
        ints = struct.unpack("<4I", data[:16])
        print(f"  First 4 ints: {ints} ({[hex(x) for x in ints]})")

# 4. Inspect .soj (3D Objects)
soj_files = sorted(glob.glob(f"{res_dir}/**/*.soj", recursive=True))
print(f"\nFound {len(soj_files)} .soj 3D object files.")
if soj_files:
    sample_soj = soj_files[0]
    print(f"Sample SOJ: {sample_soj} (size: {os.path.getsize(sample_soj)} bytes)")
    with open(sample_soj, "rb") as f:
        data = f.read(64)
    print("  Header (hex):", data[:32].hex())
    if len(data) >= 16:
        ints = struct.unpack("<4I", data[:16])
        print(f"  First 4 ints: {ints} ({[hex(x) for x in ints]})")

# 5. Inspect .sdt (Data tables)
sdt_files = sorted(glob.glob(f"{res_dir}/**/*.sdt", recursive=True))
print(f"\nFound {len(sdt_files)} .sdt data table files.")
for sdt in sdt_files[:5]:
    print(f"  {os.path.basename(sdt)}: {os.path.getsize(sdt)} bytes")

# 6. Inspect Symbian3rd.exe
exe_path = "extracted/sys/bin/Symbian3rd.exe"
print(f"\nInspecting {exe_path}...")
with open(exe_path, "rb") as f:
    exe_hdr = f.read(128)
# E32 header starts with UID1, UID2, UID3, UIDCRC, Signature 'EPOC'
uids = struct.unpack("<4I", exe_hdr[:16])
magic = exe_hdr[16:20]
print(f"  UIDs: {[hex(u) for u in uids]}")
print(f"  Magic: {magic} (Expected b'EPOC')")
if magic == b"EPOC":
    cpu = struct.unpack("<H", exe_hdr[20:22])[0]
    cpu_map = {0x1000: "X86", 0x2000: "ARMv4", 0x2001: "ARMv5T", 0x2002: "ARMv6"}
    print(f"  CPU Target: {cpu_map.get(cpu, hex(cpu))}")
