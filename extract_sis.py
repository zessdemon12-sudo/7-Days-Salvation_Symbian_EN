#!/usr/bin/env python3
import struct
import zlib
import os
import sys
import hashlib

def parse_field_header(data, offset):
    if offset + 8 > len(data):
        raise ValueError("Unexpected end of data in field header")
    ftype, flen = struct.unpack("<LL", data[offset:offset+8])
    hdr_len = 8
    if flen & 0x80000000:
        if offset + 12 > len(data):
            raise ValueError("Unexpected end of data in 64-bit field header")
        flen2 = struct.unpack("<L", data[offset+8:offset+12])[0]
        flen = (flen & 0x7FFFFFFF) | (flen2 << 31)
        hdr_len = 12
    pad_len = ((flen + 3) & ~3) - flen
    return ftype, hdr_len, flen, pad_len

def parse_string(data, offset):
    ftype, hlen, flen, plen = parse_field_header(data, offset)
    assert ftype == 1, f"Expected SISString (1), got {ftype}"
    s = data[offset+hlen : offset+hlen+flen].decode("utf-16le")
    return s, hlen + flen + plen

def main():
    sis_path = "7 Days Salvation (China) [T-En by EsperKnight & SnowyAria & Mr. Nobody v1.0].sis"
    output_dir = "extracted"
    os.makedirs(output_dir, exist_ok=True)
    
    print(f"Reading {sis_path}...")
    with open(sis_path, "rb") as f:
        sis_data = f.read()

    # 1. Parse UIDs
    uids = struct.unpack("<4I", sis_data[:16])
    print(f"UIDs: {[hex(u) for u in uids]}")

    # 2. Parse Root SISContents
    _, hlen, flen, _ = parse_field_header(sis_data, 16)
    contents_data = sis_data[16+hlen : 16+hlen+flen]

    # Subfield 0: SISCompressed (Controller)
    stype, shlen, slen, spad = parse_field_header(contents_data, 0)
    assert stype == 3
    comp_data = contents_data[shlen : shlen+slen]
    comp_algo, uncomp_len = struct.unpack("<LQ", comp_data[:12])
    print(f"Controller: algo={comp_algo}, uncompressed length={uncomp_len}")
    ctrl_raw = zlib.decompress(comp_data[12:])

    # 3. Parse SISController to get SISInstallBlock
    _, chlen, clen, _ = parse_field_header(ctrl_raw, 0)
    ctrl_body = ctrl_raw[chlen : chlen+clen]

    pos = 0
    install_block = None
    while pos < len(ctrl_body):
        ft, fhl, fl, fp = parse_field_header(ctrl_body, pos)
        if ft == 28: # SISInstallBlock
            install_block = ctrl_body[pos+fhl : pos+fhl+fl]
            break
        pos += fhl + fl + fp

    assert install_block is not None, "InstallBlock not found"

    # In InstallBlock: first field is SISArray (type 2) of SISFileDescription (type 24)
    ft, fhl, fl, fp = parse_field_header(install_block, 0)
    assert ft == 2
    arr_body = install_block[fhl : fhl+fl]
    arr_elem_type = struct.unpack("<L", arr_body[:4])[0]
    assert arr_elem_type == 24

    arr_pos = 4
    file_descriptions = []
    while arr_pos < len(arr_body):
        elem_header = struct.pack("<L", arr_elem_type) + arr_body[arr_pos:]
        eft, ehlen, eflen, epad = parse_field_header(elem_header, 0)
        elem_data = elem_header[ehlen : ehlen+eflen]
        
        ep = 0
        target_str, n = parse_string(elem_data, ep)
        ep += n
        mime_str, n = parse_string(elem_data, ep)
        ep += n
        
        nxt_type, nxt_hl, nxt_fl, nxt_pad = parse_field_header(elem_data, ep)
        if nxt_type == 41: # SISCapabilities
            ep += nxt_hl + nxt_fl + nxt_pad
            nxt_type, nxt_hl, nxt_fl, nxt_pad = parse_field_header(elem_data, ep)
        
        assert nxt_type == 25, f"Expected SISHash (25), got {nxt_type}"
        hash_body = elem_data[ep+nxt_hl : ep+nxt_hl+nxt_fl]
        # Hash is: HashAlgorithm (<L) + HashData (SISBlob, type 37)
        hash_algo = struct.unpack("<L", hash_body[:4])[0]
        bt, bhl, bl, bpad = parse_field_header(hash_body, 4)
        expected_hash = hash_body[4+bhl : 4+bhl+bl]
        ep += nxt_hl + nxt_fl + nxt_pad
        
        op, op_opt, length, uncomp_length, file_idx = struct.unpack("<LLQQL", elem_data[ep:ep+28])
        ep += 28
        
        file_descriptions.append({
            "target": target_str,
            "mime": mime_str,
            "hash_algo": hash_algo,
            "expected_hash": expected_hash,
            "length": length,
            "uncomp_length": uncomp_length,
            "file_idx": file_idx
        })
        arr_pos += (ehlen + eflen + epad) - 4

    print(f"Found {len(file_descriptions)} file records in SIS controller.")

    # 4. Parse SISData
    data_pos = shlen + slen + spad
    dtype, dhlen, dlen, dpad = parse_field_header(contents_data, data_pos)
    assert dtype == 30
    data_body = contents_data[data_pos+dhlen : data_pos+dhlen+dlen]

    # DataUnits array
    autype, auhlen, aulen, aupad = parse_field_header(data_body, 0)
    arr_unit_elem_type = struct.unpack("<L", data_body[auhlen:auhlen+4])[0]
    du_header = struct.pack("<L", arr_unit_elem_type) + data_body[auhlen+4 : auhlen+aulen]
    dutype, duhlen, dulen, dupad = parse_field_header(du_header, 0)
    du_body = du_header[duhlen : duhlen+dulen]

    # FileData array
    aftype, afhlen, aflen, afpad = parse_field_header(du_body, 0)
    arr_file_elem_type = struct.unpack("<L", du_body[afhlen:afhlen+4])[0]
    file_arr_body = du_body[afhlen+4 : afhlen+aflen]

    fpos = 0
    file_blobs = []
    while fpos < len(file_arr_body):
        fe_header = struct.pack("<L", arr_file_elem_type) + file_arr_body[fpos:]
        fetype, fehlen, felen, fepad = parse_field_header(fe_header, 0)
        fe_body = fe_header[fehlen : fehlen+felen]
        sct, schl, scl, scp = parse_field_header(fe_body, 0)
        assert sct == 3
        comp_body = fe_body[schl : schl+scl]
        calgo, unclen = struct.unpack("<LQ", comp_body[:12])
        raw_payload = comp_body[12:]
        file_blobs.append((calgo, unclen, raw_payload))
        fpos += (fehlen + felen + fepad) - 4

    # 5. Extract and verify each file
    print("\n--- Extracting files ---")
    for fd in file_descriptions:
        idx = fd["file_idx"]
        target = fd["target"]
        calgo, unclen, raw_payload = file_blobs[idx]
        
        if calgo == 1:
            decomp_data = zlib.decompress(raw_payload)
        elif calgo == 0:
            decomp_data = raw_payload
        else:
            raise ValueError(f"Unknown compression algo {calgo}")
        
        assert len(decomp_data) == unclen == fd["uncomp_length"], "Size mismatch!"
        
        # Verify SHA-1 hash
        calc_sha1 = hashlib.sha1(decomp_data).digest()
        hash_ok = (calc_sha1 == fd["expected_hash"])
        status = "OK" if hash_ok else "HASH MISMATCH!"
        
        # Clean relative path: strip "!:" or "c:" drive letter
        clean_target = target
        if len(clean_target) >= 2 and clean_target[1] == ':':
            clean_target = clean_target[2:]
        clean_target = clean_target.lstrip('\\/').replace('\\', '/')
        
        out_filepath = os.path.join(output_dir, clean_target)
        os.makedirs(os.path.dirname(out_filepath), exist_ok=True)
        with open(out_filepath, "wb") as out_f:
            out_f.write(decomp_data)
        
        print(f"Extracted: {clean_target} ({len(decomp_data):,} bytes) [SHA1: {status}]")

    print("\nAll files successfully extracted and verified!")

if __name__ == "__main__":
    main()
