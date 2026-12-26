#!/usr/bin/env python3
import os
import struct
import shutil

rpkg_path = os.path.abspath('eka2l1/data/5320/SYM.RPKG')
rom_path = os.path.abspath('eka2l1/data/5320/SYM.ROM')

# Target paths
base_data = os.path.abspath('eka2l1/data')
z_dir = os.path.join(base_data, 'drives', 'z', 'rm-409')
rom_dir = os.path.join(base_data, 'roms', 'rm-409')
os.makedirs(z_dir, exist_ok=True)
os.makedirs(rom_dir, exist_ok=True)
os.makedirs(os.path.join(base_data, 'drives', 'c'), exist_ok=True)
os.makedirs(os.path.join(base_data, 'drives', 'e'), exist_ok=True)

# Copy ROM
dest_rom = os.path.join(rom_dir, 'SYM.ROM')
if not os.path.exists(dest_rom):
    print("Copying SYM.ROM...")
    shutil.copyfile(rom_path, dest_rom)

# Unpack RPKG
print("Unpacking SYM.RPKG to drives/z/rm-409/...")
with open(rpkg_path, 'rb') as f:
    f.seek(24) # Skip header
    extracted_count = 0
    total_bytes = 0
    
    while True:
        ent_hdr = f.read(24)
        if len(ent_hdr) < 24:
            break
        attrib, time_val, path_len = struct.unpack('<QQQ', ent_hdr)
        path_str = f.read(path_len * 2).decode('utf-16le', errors='ignore')
        data_size = struct.unpack('<Q', f.read(8))[0]
        
        # Remove drive prefix (e.g. Z:\ or z:\)
        clean_rel = path_str
        if clean_rel[1:3] in (':\\', ':/'):
            clean_rel = clean_rel[3:]
        clean_rel = clean_rel.replace('\\', os.sep).lower()
        
        target_file = os.path.join(z_dir, clean_rel)
        parent_dir = os.path.dirname(target_file)
        os.makedirs(parent_dir, exist_ok=True)
        
        # Stream copy to avoid high memory
        left = data_size
        with open(target_file, 'wb') as out_f:
            while left > 0:
                chunk_len = min(left, 65536)
                chunk = f.read(chunk_len)
                if not chunk:
                    break
                out_f.write(chunk)
                left -= len(chunk)
                
        extracted_count += 1
        total_bytes += data_size
        if extracted_count % 500 == 0:
            print(f"  Extracted {extracted_count} files ({total_bytes // (1024*1024)} MB)...")

print(f"Extraction complete! Total files: {extracted_count}, total uncompressed: {total_bytes // (1024*1024)} MB")

# Write devices.yml in base_data
devices_yml_path = os.path.join(base_data, 'devices.yml')
devices_content = """RM-409:
  platver: epoc93fp2
  manufacturer: Nokia
  firmcode: RM-409
  model: Nokia 5320 XpressMusic
  machine-uid: 536926810
  isolated-drives: false
"""
with open(devices_yml_path, 'w') as f:
    f.write(devices_content)

# Also write devices.yml in .local/share/EKA2L1 if needed
share_devices = os.path.join(base_data, '.local', 'share', 'EKA2L1', 'devices.yml')
if os.path.exists(os.path.dirname(share_devices)):
    with open(share_devices, 'w') as f:
        f.write(devices_content)

print("devices.yml created successfully!")
