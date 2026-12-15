import struct
data = open(r'C:\uefi_port\dtb_0.dtb', 'rb').read()
off_struct, off_strings = struct.unpack('>II', data[8:16])
def get_str(o): return data[off_strings+o:data.find(b'\x00', off_strings+o)].decode('ascii','ignore')
pos, path = off_struct, []
keys = ('memory','gic','ufshci','serial','disp','fb','panel','lcm','chosen')
while pos < len(data):
    t = struct.unpack('>I', data[pos:pos+4])[0]; pos += 4
    if t == 1:
        e = data.find(b'\x00', pos); path.append(data[pos:e].decode('ascii','ignore')); pos = (e+4)&~3
    elif t == 2: path.pop()
    elif t == 3:
        plen, noff = struct.unpack('>II', data[pos:pos+8]); val = data[pos+8:pos+8+plen]; pos = (pos+8+plen+3)&~3
        pn, cur = get_str(noff), '/'.join(path)
        if (cur=='' and pn in ('model','compatible')) or (any(k in cur.lower() for k in keys) and pn in ('model','compatible','reg','bootargs')):
            if plen <= 128:
                out = val.replace(b'\x00', b' ').decode('ascii','ignore').strip() if pn in ('model','compatible','bootargs') else [hex(struct.unpack('>I', val[i:i+4])[0]) for i in range(0, len(val), 4)]
                print(f'{cur} | {pn}: {out}')
    elif t == 9: break
