"""python tests/stolen.py SAVE: what OpenMW has noted as stolen, and from whom (the record STLN of a save)"""
import struct,sys
b=open(sys.argv[1],'rb').read();p=0
while p+16<=len(b):
    t=b[p:p+4];n=struct.unpack_from('<I',b,p+4)[0];q=p+16;e=q+n
    if t==b'STLN':
        while q<e:a=b[q:q+4];m=struct.unpack_from('<I',b,q+4)[0];print(a.decode(),b[q+8:q+8+m]);q+=8+m
    p=e
