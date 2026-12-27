import struct
DLL=b'MacrossMovies.dll\0'; FN=b'MCIWndCreateA\0'
def movie_hook(va,loadlib,getproc,exists=None):
    """Small piece of program that looks for MacrossMovies.dll beside the game. Returns (bytes, address of 'open', address of 'exists').
    open = call the player, or answer 0 if there is no player; exists = 'is this movie there?', answering no if there is no player."""
    p=lambda x:struct.pack('<I',x&0xffffffff); n=28+12+(15 if exists else 0); s=va+n; o=va+28; x=va+40
    c=b'\x68'+p(s)+b'\xff\x15'+p(loadlib)+b'\x85\xc0\x74\x0c\x68'+p(s+len(DLL))+b'\x50\xff\x15'+p(getproc)+b'\xc3'
    c+=b'\xe8'+p(va-(o+5))+b'\x85\xc0\x74\x02\xff\xe0\xc3'
    if exists: c+=b'\xe8'+p(va-(x+5))+b'\x85\xc0\x74\x05\xe9'+p(exists-(x+14))+b'\xc3'
    assert len(c)==n; return c+DLL+FN,o,x
