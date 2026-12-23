"""Where did OpenMW crash? python tests/dump.py FILE.dmp ..."""
import struct,sys
for f in sys.argv[1:]:
    b=open(f,'rb').read();n,rva=struct.unpack_from('<II',b,8);S={}
    for i in range(n):t,s,r=struct.unpack_from('<III',b,rva+12*i);S[t]=r
    r=S[4];mods=[]
    for i in range(struct.unpack_from('<I',b,r)[0]):
        o=r+4+108*i;base,size=struct.unpack_from('<QI',b,o);nm=struct.unpack_from('<I',b,o+20)[0];l=struct.unpack_from('<I',b,nm)[0];mods.append((base,size,b[nm+4:nm+4+l].decode('utf-16le').split('\\')[-1]))
    w=lambda a:next(('%s+0x%x'%(m[2],a-m[0]) for m in mods if m[0]<=a<m[0]+m[1]),None)
    r=S[6];tid=struct.unpack_from('<I',b,r)[0];code,_,_,addr=struct.unpack_from('<IIQQ',b,r+8);k=struct.unpack_from('<I',b,r+32)[0];cr=struct.unpack_from('<I',b,r+164)[0];sp=struct.unpack_from('<Q',b,cr+0x98)[0]
    print(f,hex(code),w(addr),[hex(x) for x in struct.unpack_from('<%dQ'%min(k,3),b,r+40)]);q=S[5]
    for i in range(struct.unpack_from('<I',b,q)[0]):
        a,sz,rv=struct.unpack_from('<QII',b,q+4+16*i)
        if a<=sp<a+sz:
            L=[w(struct.unpack_from('<Q',b,o)[0]) for o in range(rv+sp-a,rv+sz-8,8)];print('  ',[x for x in L if x and not x.startswith(('ntdll','KERN'))][:16])
