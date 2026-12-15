import struct, subprocess

fd_path = "/home/ArmTV/uefi_build/edk2/Build/InfinixGT20Pro/RELEASE_GCC/FV/INFINIX_GT20PRO_EFI.fd"
fd = bytearray(open(fd_path, "rb").read())

# Find PE/COFF MZ header inside FD for PeilessSec
mz_off = fd.find(b"MZ")
pe_off = mz_off + struct.unpack_from("<I", fd, mz_off + 0x3C)[0]
entry_rva = struct.unpack_from("<I", fd, pe_off + 0x28)[0]
entry_off = mz_off + entry_rva
print(f"Native PeilessSec MZ={hex(mz_off)}, EntryPoint={hex(entry_off)}")

# Build 128-byte ARM64 stub: disable WDT 0x1C007000 + branch directly to PeilessSec EntryPoint
stub = struct.pack("<8I",
    0xD28E0009, # movz x9, #0x7000
    0xF2A38009, # movk x9, #0x1c00, lsl #16
    0x52832E2A, # movz w10, #0x1971
    0xB900092A, # str w10, [x9, #0x08]
    0x52A4400A, # movz w10, #0x2200, lsl #16
    0xB900012A, # str w10, [x9, #0x00]
    0xD5033F9F, # dsb sy
    0x14000000 | (((128 - 7*4) + entry_off) // 4) # b to PeilessSec EntryPoint
).ljust(128, b"\x00")

raw = bytearray(64) + stub + fd
hdr64 = struct.pack("<IIQQQQQQ4sI", 0x14000010, 0, 0x00080000, len(raw), 0x0000000A, 0, 0, 0, b"ARM\x64", 0)
raw[:64] = hdr64

stock = open("/mnt/c/uefi_port/boot.img", "rb").read()
boot_hdr = bytearray(stock[:4096])
struct.pack_into("<II", boot_hdr, 8, len(raw), 0)

out = bytes(boot_hdr) + bytes(raw).ljust((len(raw)+4095)&~4095, b"\x00")
open("/mnt/c/uefi_port/uefi-gt20pro.img", "wb").write(out)
print(f"Built Native PeilessSec + 0xFE140000 Display -> C:\\uefi_port\\uefi-gt20pro.img ({len(out)} bytes)")
