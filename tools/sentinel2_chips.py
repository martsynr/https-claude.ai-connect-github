# Знімки поля з космосу: справжні кольори (TCI) і NDVI, по одному найчистішому на місяць
import os,sys,json,re,base64,io
os.environ.update(GDAL_DISABLE_READDIR_ON_OPEN='EMPTY_DIR',AWS_NO_SIGN_REQUEST='YES',CURL_CA_BUNDLE='/root/.ccr/ca-bundle.crt',GDAL_HTTP_MAX_RETRY='4',GDAL_HTTP_RETRY_DELAY='2')
import numpy as np,rasterio,mgrs
from rasterio.windows import Window
from pyproj import Transformer
from PIL import Image
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from ndvi_sentinel2 import scenes,B
HALF=100  # 100 пікселів по 10 м = 1 км у кожен бік
def win(url,lat,lon,half):
    with rasterio.open('/vsicurl/'+url) as ds:
        x,y=Transformer.from_crs(4326,ds.crs,always_xy=True).transform(lon,lat);r,c=ds.index(x,y)
        return ds.read(window=Window(c-half,r-half,2*half,2*half))
def chips(lat,lon,yr):
    sc=scenes(mgrs.MGRS().toMGRS(lat,lon,MGRSPrecision=0),yr);best={}
    for d,p in sc.items():
        mo=int(d[4:6])
        if mo<4 or mo>9:continue
        try:s=win(B+p+'SCL.tif',lat,lon,HALF//2)[0]
        except Exception as e:print('err',d,e);continue
        clear=np.isin(s,[4,5,6,7]).mean()
        if clear>0.97 and (mo not in best or clear>best[mo][0]):best[mo]=(clear,d,p)
    out=[]
    for mo,(cl,d,p) in sorted(best.items()):
        t=win(B+p+'TCI.tif',lat,lon,HALF)[:3].transpose(1,2,0).astype(float)
        t=np.clip(255*(t/255)**0.8*1.15,0,255).astype(np.uint8)
        r=win(B+p+'B04.tif',lat,lon,HALF)[0].astype(float);n=win(B+p+'B08.tif',lat,lon,HALF)[0].astype(float)
        nd=np.where(r+n>0,(n-r)/(r+n+1e-9),0)
        stops=np.array([[0.0,(166,128,92)],[0.2,(214,196,150)],[0.4,(181,214,140)],[0.6,(95,166,81)],[0.8,(24,82,36)]],dtype=object)
        xs=[s[0] for s in stops];cols=np.array([s[1] for s in stops],float)
        v=np.clip(nd,0,0.8);rgb=np.stack([np.interp(v,xs,cols[:,k]) for k in range(3)],-1).astype(np.uint8)
        def b64(a):
            b=io.BytesIO();Image.fromarray(a).save(b,'JPEG',quality=78,optimize=True);return base64.b64encode(b.getvalue()).decode()
        out.append({'d':d,'rgb':b64(t),'ndvi':b64(rgb),'m':round(float(np.median(nd[HALF-1:HALF+2,HALF-1:HALF+2])),2)})
        print(d,cl,len(out[-1]['rgb']),len(out[-1]['ndvi']),flush=True)
    return out
if __name__=='__main__':
    lat,lon,yr,key=float(sys.argv[1]),float(sys.argv[2]),int(sys.argv[3]),sys.argv[4]
    res=chips(lat,lon,yr);json.dump({key:res},open('chips.json','w'),ensure_ascii=False)
    for c in res:
        open(f"chip_{c['d']}_rgb.jpg",'wb').write(base64.b64decode(c['rgb']));open(f"chip_{c['d']}_ndvi.jpg",'wb').write(base64.b64decode(c['ndvi']))
