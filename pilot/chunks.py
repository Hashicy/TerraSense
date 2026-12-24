import zipfile,io,subprocess,pathlib,sys
root=pathlib.Path('data/raw')
root.mkdir(parents=True,exist_ok=True)
size=53695489854
def get(a,b):
    data=subprocess.check_output(['curl','-fsSL','--retry','3','--retry-all-errors','--max-time','900','--range',f'{a}-{b-1}','--max-filesize',str(b-a),'https://zenodo.org/records/5735646/files/PASTIS-R.zip'])
    assert len(data)==b-a
    return data
class Remote(io.BytesIO):
    def seek(self,n,w=0):
        self.p=[0,getattr(self,'p',0),size][w]+n
        return self.p
    def tell(self):return self.p
    def read(self,n=-1):
        a=self.p
        b=size if n<0 else min(size,a+n)
        if not self.start<=a<=b<=self.start+len(self.buf):
            self.start=a
            self.buf=get(a,b)
        self.p=b
        return self.buf[a-self.start:b-self.start]
r=Remote()
p=root.parent/'directory.bin'
if not p.exists():p.write_bytes(get(size-2600000,size))
r.buf=p.read_bytes()
r.start=size-len(r.buf)
z=zipfile.ZipFile(r)
print(z.namelist()[:3],[n for n in z.namelist() if 'metadata' in n or n.endswith('/')] [:20],flush=True)
for f in z.infolist():
    name=pathlib.Path(f.filename).name
    if name=='metadata.geojson' or name in sys.argv[1:]:
        dest=root/name
        if dest.exists():continue
        r.start=f.header_offset
        end=min(size,r.start+f.compress_size+512)
        r.buf=b"".join(get(k,min(end,k+3000000)) for k in range(r.start,end,3000000))
        dest.write_bytes(z.read(f))
        print(name,flush=True)
