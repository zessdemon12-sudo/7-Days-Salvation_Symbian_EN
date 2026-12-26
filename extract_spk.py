#!/usr/bin/env python3
import struct
import os
import sys

def main():
    spk_path = "extracted/system/apps/SevenDays/res.spk"
    dest_dir = "extracted/system/apps/SevenDays/res_extracted"
    os.makedirs(dest_dir, exist_ok=True)
    
    file_size = os.path.getsize(spk_path)
    print(f"Opening {spk_path} ({file_size:,} bytes)...")
    
    with open(spk_path, "rb") as f:
        num_files = struct.unpack("<H", f.read(2))[0]
        entries = []
        for _ in range(num_files):
            raw = f.read(68)
            name = raw[:64].split(b"\x00")[0].decode("ascii", "replace")
            offset = struct.unpack("<I", raw[64:68])[0]
            entries.append((name, offset))
        
        print(f"Extracting {len(entries)} assets to {dest_dir}...")
        for i in range(len(entries)):
            name, offset = entries[i]
            if i < len(entries) - 1:
                size = entries[i+1][1] - offset
            else:
                size = file_size - offset
            
            clean_name = name.lstrip(".\\/").replace("\\", "/")
            out_path = os.path.join(dest_dir, clean_name)
            os.makedirs(os.path.dirname(out_path), exist_ok=True)
            
            f.seek(offset)
            data = f.read(size)
            assert len(data) == size, f"Truncated read on {name}"
            
            with open(out_path, "wb") as out_f:
                out_f.write(data)
            
            if (i + 1) % 500 == 0 or (i + 1) == len(entries):
                print(f"  Extracted {i + 1}/{len(entries)} files...")

    print("All assets successfully extracted from res.spk!")

if __name__ == "__main__":
    main()
