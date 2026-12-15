import struct

data = open(r'C:\uefi_port\vendor_boot.img', 'rb').read()
pos, i = 0, 0
while True:
    pos = data.find(b'\xd0\x0d\xfe\xed', pos)
    if pos == -1:
        break
    size, _, _, _, ver = struct.unpack('>IIIII', data[pos+4:pos+24])
    if ver == 17 and 1024 < size < 10000000:
        open(rf'C:\uefi_port\dtb_{i}.dtb', 'wb').write(data[pos:pos+size])
        print(f'Saved dtb_{i}.dtb ({size} bytes) at {hex(pos)}')
        i += 1
    pos += 4