"""List a remote zip's entries by reading only its central directory (HTTP Range)."""
import struct, sys, urllib.request
url = sys.argv[1]
def rng(a, b):
    r = urllib.request.Request(url, headers={'Range': f'bytes={a}-{b}'})
    return urllib.request.urlopen(r, timeout=60).read()
size = int(urllib.request.urlopen(urllib.request.Request(url, method='HEAD'), timeout=60).headers['Content-Length'])
tail = rng(size - 65536, size - 1)
i = tail.rfind(b'PK\x05\x06')
cd_size, cd_off = struct.unpack('<II', tail[i+12:i+20])
if cd_off == 0xFFFFFFFF:   # zip64
    j = tail.rfind(b'PK\x06\x06')
    cd_size, cd_off = struct.unpack('<QQ', tail[j+40:j+56])
cd = rng(cd_off, cd_off + cd_size - 1)
p = 0
while p < len(cd) and cd[p:p+4] == b'PK\x01\x02':
    csize, usize = struct.unpack('<II', cd[p+20:p+28]); n, e, c = struct.unpack('<HHH', cd[p+28:p+34])
    name = cd[p+46:p+46+n].decode()
    print(usize, csize, name)
    p += 46 + n + e + c
