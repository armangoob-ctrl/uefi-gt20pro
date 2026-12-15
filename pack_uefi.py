import struct

fd = bytearray(open("/home/ArmTV/uefi_build/edk2/Build/InfinixGT20Pro/RELEASE_GCC/FV/INFINIX_GT20PRO_EFI.fd", "rb").read())
dtb = open("/mnt/c/uefi_port/clean_uefi.dtb", "rb").read()

dtb_rel_from_adr = (128 - 6*4) + len(fd)
immhi = ((dtb_rel_from_adr >> 2) & 0x7FFFF) << 5
immlo = (dtb_rel_from_adr & 0x3) << 29
adr_x0 = 0x10000000 | immhi | immlo

stub = struct.pack("<11I",
    0xD28E0009, # movz x9, #0x7000
    0xF2A38009, # movk x9, #0x1c00, lsl #16
    0x52832E2A, # movz w10, #0x1971
    0xB900092A, # str w10, [x9, #0x08]
    0x52A4400A, # movz w10, #0x2200, lsl #16
    0xB900012A, # str w10, [x9, #0x00]
    0xD5033F9F, # dsb sy
    adr_x0,     # adr x0, clean_uefi.dtb
    0xD2800001, # mov x1, #0
    0xD2800002, # mov x2, #0
    0x14000000 | (((128 - 10*4) + 0x747c) // 4) # b to EDK2 entry
)

stub_padded = stub.ljust(128, b"\x00")
raw = bytearray(64) + stub_padded + fd + dtb
hdr64 = struct.pack("<IIQQQQQQ4sI", 0x14000010, 0, 0x00080000, len(raw), 0x0000000A, 0, 0, 0, b"ARM\x64", 0)
raw[:64] = hdr64

stock = open("/mnt/c/uefi_port/boot.img", "rb").read()
boot_hdr = bytearray(stock[:4096])
struct.pack_into("<II", boot_hdr, 8, len(raw), 0)

out = bytes(boot_hdr) + bytes(raw).ljust((len(raw)+4095)&~4095, b"\x00")
open("/mnt/c/uefi_port/uefi-gt20pro.img", "wb").write(out)
print(f"Packed native EDK2 + 0xFE140000 Display -> C:\\uefi_port\\uefi-gt20pro.img ({len(out)} bytes)")
