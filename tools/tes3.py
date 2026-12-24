"""Minimal TES3 plugin reader/writer."""
import struct
import config
# Spelled as their authors do. The files on disk may be spelled otherwise, so only these names go into the mod.
NAMES=('Morrowind.esm','Tribunal.esm','Bloodmoon.esm','Tamriel_Data.esm','Cyr_Main.ESM')
FILES=[config.need(d,n) for d,n in zip((config.MORROWIND,)*3+(config.TAMRIEL,config.CYRMAIN),NAMES)]
def z(b):return b.split(b'\0')[0].decode('cp1252')
def load(fn,want=None):
    d=open(fn,'rb').read();p=0
    while p<len(d):
        t=d[p:p+4].decode();n,_,fl=struct.unpack_from('<III',d,p+4);p+=16;e=p+n
        if want is None or t in want:
            s=[];q=p
            while q<e:
                m=struct.unpack_from('<I',d,q+4)[0];s.append((d[q:q+4].decode('latin1'),d[q+8:q+8+m]));q+=8+m
            yield t,s
        p=e
def sub(t,b):return t.encode()+struct.pack('<I',len(b))+b
def rec(t,s):
    b=b''.join(sub(a,c) for a,c in s);return t.encode()+struct.pack('<III',len(b),0,0)+b
