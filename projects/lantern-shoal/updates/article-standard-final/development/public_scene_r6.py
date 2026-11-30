"""Remove native Blender workstation path fields from distributable scenes."""
import getpass, io, json, os, re, socket, sys, zipfile
from pathlib import Path
import zstandard
def unpack(data):
    if data.startswith(b'\x28\xb5\x2f\xfd'):
        with zstandard.ZstdDecompressor().stream_reader(data) as reader:
            return reader.read(),True
    return data,False
def clean(data):
    raw,compressed=unpack(data)
    pattern=rb'[A-Za-z]:[/\\]Users[/\\][^\x00\r\n]+'
    def redact(match):
        field=match.group()
        return b'//scene.blend'.ljust(len(field),b'\x00')
    updated,count=re.subn(pattern,redact,raw,flags=re.I)
    # Blender can shorten a cached path without clearing the char-array tail:
    # a relative directory, NUL, then an orphaned home-directory suffix. These
    # bytes are outside the live C string; zero them without moving any data.
    owner=re.escape(getpass.getuser().encode())
    orphan=rb'(?<=\x00)'+owner+rb'[/\\](?:Downloads|AppData|Documents|Desktop|OneDrive)[/\\][^\x00\r\n]+'
    updated,tails=re.subn(orphan,lambda m:b'\x00'*len(m.group()),updated,flags=re.I)
    count+=tails
    assert len(updated)==len(raw)
    return (zstandard.ZstdCompressor(level=3).compress(updated) if compressed and count else updated if count else data),count
def clean_jpeg(blob):
    # Remove camera metadata and Blender's path comment losslessly. Preserve ICC and pixel data.
    if not blob.startswith(b'\xff\xd8'):return blob
    out=bytearray(blob[:2]);i=2
    while i<len(blob):
        assert blob[i]==255
        code=blob[i+1]
        if code in (0xda,0xd9):out.extend(blob[i:]);break
        count=int.from_bytes(blob[i+2:i+4],'big');end=i+2+count
        assert count>=2 and end<=len(blob)
        if code not in (0xfe,0xe1,0xed):out.extend(blob[i:end])
        i=end
    return bytes(out)
def verify(archive):
    flags=[b'c:\\users\\',b'c:/users/',b'chatgpt.com/space/page_',b'ghp_',b'github_pat_']
    for private in [getpass.getuser(),socket.gethostname()]:
        if len(private)>3:flags.append(private.casefold().encode())
    with zipfile.ZipFile(archive) as z:
        for name in z.namelist():
            blob=z.read(name);blob=unpack(blob)[0] if name.endswith('.blend') else blob
            if name.endswith('.py'): # This audit tool itself contains generic search signatures.
                tests=[f for f in flags if f not in [b'c:\\users\\',b'c:/users/',b'chatgpt.com/space/page_',b'ghp_',b'github_pat_']]
            else:tests=flags
            assert all(f not in blob.lower() for f in tests),name
    return len(z.namelist())
