# NDVI полігонів (Sentinel-2)

`ndvi_sentinel2.py` бере знімки Sentinel-2 L2A (10 м) з відкритого сховища AWS (`sentinel-cogs`),
відкидає хмари за шаром SCL і рахує медіану NDVI у квадраті 3×3 пікселі навколо точки поля.

```bash
pip install rasterio mgrs pyproj
echo '{"Новоіванівське|2025":[48.88211,35.97156,2025]}' > sites.json
python3 tools/ndvi_sentinel2.py sites.json   # результат дописується в ndvi.json
```

Ключ — `Назва полігона|рік`, як у застосунку. Дані з `ndvi.json` вбудовуються в `mobile-app/index.html` (константа `NDVI`).
Рахуйте тільки для точних координат поля: центр села дає NDVI садиб, а не посіву.
