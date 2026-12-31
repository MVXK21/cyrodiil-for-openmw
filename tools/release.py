"""The mark inside the finished files that tells whether they are the official result of a release or something else.
The steps always write UNOFFICIAL; only build.py replaces it, after it has compared the result with data/versions.json."""
import json,hashlib
import config
VERSION=json.load(open(config.DATA+'/versions.json',encoding='utf8'))['release']
UNOFFICIAL=('UNOFFICIAL, not the same as release %s'%VERSION).encode()
OFFICIAL=('Official result of release %s'%VERSION).encode().ljust(len(UNOFFICIAL))
TITLE=b'Cyrodiil: Starry Heart of Nirn. ';FILES=('CyrodiilWorld.esm','CyrodiilNPCs.omwaddon');assert len(OFFICIAL)==len(UNOFFICIAL)
def _head(f):
    b=f.read(4096);n=b.count(OFFICIAL)+b.count(UNOFFICIAL)
    if n!=1:raise SystemExit('no release mark in '+f.name)
    return b
def sha(fn):
    "What the hash of the file would be with the official mark."
    with open(fn,'rb') as f:
        h=hashlib.sha1(_head(f).replace(UNOFFICIAL,OFFICIAL))
        while b:=f.read(1<<22):h.update(b)
    return h.hexdigest()
def mark(fn,official):
    with open(fn,'r+b') as f:
        a,b=(UNOFFICIAL,OFFICIAL) if official else (OFFICIAL,UNOFFICIAL);h=_head(f).replace(a,b);f.seek(0);f.write(h)
