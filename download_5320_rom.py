#!/usr/bin/env python3
import urllib.request
import struct
import zlib
import os

url = 'https://archive.org/download/symbian-os-roms_202010/Symbian%20OS%20ROMs.zip'
out_dir = os.path.abspath('eka2l1/data/5320')
os.makedirs(out_dir, exist_ok=True)

files_to_download = [
    ('SYM.ROM', 75, 35667074, 69947392),
    ('SYM.RPKG', 35667196, 61525209, 121092775)
]

for name, local_offset, comp_size, uncomp_size in files_to_download:
    dest_path = os.path.join(out_dir, name)
    if os.path.exists(dest_path) and os.path.getsize(dest_path) == uncomp_size:
        print(f"{name} already downloaded and matches uncompressed size.")
        continue

    print(f"Reading local header for {name} at offset {local_offset}...")
    req = urllib.request.Request(url, headers={'Range': f'bytes={local_offset}-{local_offset + 100}'})
    with urllib.request.urlopen(req) as resp:
        hdr = resp.read()
    
    assert hdr[:4] == b'PK\x03\x04', f"Bad signature: {hdr[:4]}"
    fname_len = struct.unpack('<H', hdr[26:28])[0]
    extra_len = struct.unpack('<H', hdr[28:30])[0]
    data_start = local_offset + 30 + fname_len + extra_len
    data_end = data_start + comp_size - 1

    print(f"Downloading and decompressing {name} ({comp_size} bytes compressed -> {uncomp_size} bytes)...")
    req = urllib.request.Request(url, headers={'Range': f'bytes={data_start}-{data_end}'})
    
    decompressor = zlib.decompressobj(-zlib.MAX_WBITS)
    with urllib.request.urlopen(req) as resp:
        with open(dest_path, 'wb') as f:
            downloaded = 0
            while True:
                chunk = resp.read(65536)
                if not chunk:
                    break
                decompressed = decompressor.decompress(chunk)
                f.write(decompressed)
                downloaded += len(chunk)
                if downloaded % (5 * 1024 * 1024) < 65536:
                    print(f"  {name}: {downloaded // (1024*1024)} MB / {comp_size // (1024*1024)} MB")
            f.write(decompressor.flush())
    
    print(f"Done extracting {name}. Output size: {os.path.getsize(dest_path)} bytes.")
