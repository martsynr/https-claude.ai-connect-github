# NDVI Sentinel-2 L2A (AWS sentinel-cogs) для точки поля за сезон
import os,sys,json,re,urllib.request,statistics
os.environ.update(CPL_VSIL_CURL_ALLOWED_EXTENSIONS='.tif',GDAL_DISABLE_READDIR_ON_OPEN='EMPTY_DIR',AWS_NO_SIGN_REQUEST='YES',CURL_CA_BUNDLE='/root/.ccr/ca-bundle.crt',GDAL_HTTP_MAX_RETRY='4',GDAL_HTTP_RETRY_DELAY='2')
import rasterio,mgrs
from rasterio.windows import Window
from pyproj import Transformer
B='https://sentinel-cogs.s3.us-west-2.amazonaws.com/'
def scenes(tile,yr):
    z,b,sq=tile[:2],tile[2],tile[3:]
    out={}
    for mo in range(3,11):
        x=urllib.request.urlopen(f'{B}?list-type=2&prefix=sentinel-s2-l2a-cogs/{int(z)}/{b}/{sq}/{yr}/{mo}/&delimiter=/',timeout=60).read().decode()
        for p in re.findall(r'<Prefix>([^<]*_L2A/)</Prefix>',x):
            d=re.search(r'_(\d{8})_(\d)_L2A',p);k=d.group(1)
            if k not in out or d.group(2)>out[k][0]:out[k]=(d.group(2),p)
    return {k:v[1] for k,v in sorted(out.items())}
def px(url,lat,lon,half):
    with rasterio.open('/vsicurl/'+url) as ds:
        x,y=Transformer.from_crs(4326,ds.crs,always_xy=True).transform(lon,lat)
        r,c=ds.index(x,y)
        return ds.read(1,window=Window(c-half,r-half,2*half+1,2*half+1)).flatten().tolist()
def site(lat,lon,yr):
    tile=mgrs.MGRS().toMGRS(lat,lon,MGRSPrecision=0);res=[]
    for d,p in scenes(tile,yr).items():
        try:
            scl=px(B+p+'SCL.tif',lat,lon,1)
            if sum(v in (4,5) for v in scl)<len(scl)*0.7:continue   # хмари/тіні/сніг — пропускаємо
            r=px(B+p+'B04.tif',lat,lon,1);n=px(B+p+'B08.tif',lat,lon,1)
            v=[(b-a)/(b+a) for a,b in zip(r,n) if a+b>0]
            if v:res.append([d,round(statistics.median(v),3)]);print(d,res[-1][1],flush=True)
        except Exception as e:print('err',d,e,flush=True)
    return {'tile':tile,'s':res}
if __name__=='__main__':
    sites=json.load(open(sys.argv[1]));out=json.load(open('ndvi.json')) if os.path.exists('ndvi.json') else {}
    for k,(lat,lon,yr) in sites.items():
        if k in out:continue
        print('==',k,flush=True);out[k]=site(lat,lon,yr);json.dump(out,open('ndvi.json','w'),ensure_ascii=False)
