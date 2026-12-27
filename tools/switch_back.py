import struct,os
SYM={'my_restore': 5009898, 'my_flip': 5009927}   # addresses inside switch_back.bin (made from switch_back.c by make_switch_back.sh)
def add(d,sym=SYM):
    """Adds the 'come back after switching away' code (tools/switch_back.c) as a new section and connects it."""
    code=open(os.path.join(os.path.dirname(os.path.abspath(__file__)),'switch_back.bin'),'rb').read()
    d=bytearray(d); pe=struct.unpack_from('<I',d,0x3c)[0]; n=struct.unpack_from('<H',d,pe+6)[0]; st=pe+24+struct.unpack_from('<H',d,pe+20)[0]; h=st+40*n
    B=0x400000; VA=0xc7000; assert struct.unpack_from('<I',d,pe+80)[0]==VA and not any(d[h:h+40]) and h+40<=0x400
    raw=code+b'\0'*(-len(code)%0x200); off=len(d); assert off%0x200==0; d+=raw
    d[h:h+40]=struct.pack('<8s6I2HI',b'.eng',len(raw),VA,len(raw),off,0,0,0,0,0xe0000060)
    struct.pack_into('<H',d,pe+6,n+1); struct.pack_into('<I',d,pe+80,VA+(len(raw)+0xfff&~0xfff))
    f=lambda a:a-0x401000+0x400
    def jmp(a,to,old): assert d[f(a):f(a)+len(old)]==old,hex(a); d[f(a):f(a)+5]=b'\xe9'+struct.pack('<i',to-(a+5))
    P=struct.pack('<I',0x4bc764); ptr=B+VA+len(code)-4                      # last 4 bytes of the code block: address of my_peek
    c=0
    for i in range(0x400,0x7b000):
        if d[i:i+6] in(b'\xff\x15'+P,b'\xff\x25'+P): d[i+2:i+6]=struct.pack('<I',ptr); c+=1
    jmp(0x4275ed,sym['my_restore'],b'\x55\x8b\xec\x51\xa1'); jmp(0x427636,sym['my_flip'],b'\x55\x8b\xec\x51\x6a')
    o=f(0x426847); assert d[o:o+2]==b'\x75\x09',d[o:o+2].hex(); d[o]=0xeb      # pictures always in normal memory, so Windows cannot throw them away
    assert c==48,c; return d
