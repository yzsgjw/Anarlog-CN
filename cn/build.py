"""Build a Windows ZIP from an extracted, verified upstream NSIS package."""
import gzip, io, json, re, shutil, struct, sys, zlib
from pathlib import Path


def check(ok, message):
    if not ok:
        raise ValueError(message)


def catalog(data):
    for m in re.finditer(b'\x1f\x8b\x08\x00', data):
        decoder = zlib.decompressobj(31)
        block = data[m.start():m.start()+4000000]
        try:
            raw = decoder.decompress(block, 16000000)
        except zlib.error:
            continue
        if decoder.eof and raw.startswith(b'ANLG'):
            return m.start(), len(block)-len(decoder.unused_data), raw
    raise ValueError('Unknown catalog format')


def translate(data, translations):
    pos, size, raw = catalog(data)
    f = io.BytesIO(raw)
    def read(fmt):
        return struct.unpack(fmt, f.read(struct.calcsize(fmt)))
    def text():
        return f.read(read('<I')[0]).decode()
    version, count, languages = read('<4xIII')
    check(version == 1 and 0 < count < 100000 and languages < 1000, 'Unsupported catalog')
    keys = [text() for _ in range(count)]
    prefix = raw[:f.tell()]
    catalogs = {}
    for _ in range(languages):
        length, entries = read('<HI')
        code = f.read(length).decode('ascii')
        catalogs[code] = {read('<I')[0]: text() for _ in range(entries)}
    check(f.tell() == len(raw) and len(catalogs) == languages, 'Invalid catalog')
    zh = catalogs['zh']
    missing = [key for i,key in enumerate(keys) if not zh.get(i) and not translations.get(key)]
    check(not missing, f'Missing translations: {missing}')
    changed = False
    for i,key in enumerate(keys):
        if not zh.get(i):
            zh[i] = translations[key]
            changed = True
        check(sorted(re.findall(r'\{\w+\}', key)) == sorted(re.findall(r'\{\w+\}', zh[i])), key)
    check(all(x in keys for x in ['General','Language','Settings']), 'Unexpected application')
    def encode():
        result = bytearray(prefix)
        for code, entries in catalogs.items():
            result.extend(struct.pack('<HI',len(code),len(entries))+code.encode())
            for i,value in sorted(entries.items()):
                b = value.encode()
                result.extend(struct.pack('<II',i,len(b))+b)
        return result
    status = '官方主程序未改动'
    if changed:
        status = '非官方修改，主程序无数字签名'
        compressed = gzip.compress(encode(), mtime=0)
        if len(compressed) > size:
            catalogs['ru'] = {}
            status += '；俄语界面回退为英文'
            compressed = gzip.compress(encode(), mtime=0)
        check(len(compressed) <= size, 'Not enough catalog space')
        data[pos:pos+size] = compressed.ljust(size,b'\0')
        pe = struct.unpack_from('<I',data,60)[0]
        check(data[pe:pe+6] == b'PE\0\0d\x86', 'Not Windows x64')
        cert = pe+24+112+32
        offset, length = struct.unpack_from('<II',data,cert)
        check(offset+length == len(data) and offset > pos+size, 'Unexpected PE layout')
        del data[offset:]
        data[cert:cert+8] = bytes(8)
        data[pe+88:pe+92] = bytes(4)
        check(zlib.decompress(data[pos:pos+size],31) == encode(), 'Readback failed')
    return {key:zh[i] for i,key in enumerate(keys)}, status


if __name__ == '__main__':
    src, dest = map(Path,sys.argv[1:])
    check(not dest.exists(), 'Output already exists')
    data = bytearray((src/'anarlog.exe').read_bytes())
    zh, status = translate(data,json.loads(Path(__file__).with_name('zh.json').read_text('utf8')))
    dest.mkdir(parents=True)
    for item in src.iterdir():
        if item.name in ('anarlog.exe','uninstall.exe.nsis','$PLUGINSDIR'):
            continue
        if item.is_dir():
            shutil.copytree(item,dest/item.name)
        else:
            shutil.copy2(item,dest/item.name)
    shutil.copy2('LICENSE',dest/'LICENSE.txt')
    (dest/'anarlog.exe').write_bytes(data)
    (dest/'zh.json').write_text(json.dumps(zh,ensure_ascii=False,indent=2),'utf8')
    print(f'{len(zh)} 条简体中文资源。{status}。')
