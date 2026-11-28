# Bản đồ và dữ liệu GIS
Seed `fixture-v1` minh họa khu Hải Ninh. Polygon, đường viền và vị trí lô do dự án tạo để thử chức năng. Không kèm ranh giới quốc gia, dữ liệu địa chính hay nội dung chi tiết khu nhạy cảm. Hiển thị tọa độ GeoJSON `[longitude, latitude]` và nối scene bằng ID.

Importer đọc tệp GeoJSON cục bộ đã được duyệt. Sau khi xác nhận quyền sử dụng, nguồn, kỳ dữ liệu, chủ quyền/địa giới và phân loại, đặt `OSM_DATA_MODE=reviewed`, rồi chạy trong backend:

```sh
uv run python -m app.modules.world.import_gis /path/to/reviewed.geojson --source "Ten nguon va phien ban" --license "Giay phep" --review "Ma ho so duyet"
```

Schema gồm FeatureCollection với tối đa 500 Feature Polygon WGS84. Properties gồm `id` tiền tố `reviewed-`, `location_id` đã tồn tại, `label`, `layer` (protected/property), `classification` và `rent` nguyên. Unknown dùng pending. Importer kiểm tra ST_IsValid, SRID, vùng starter, giao với lô và vùng bảo vệ. Nó giữ provenance cùng SHA-256 và cho phép chạy lại cùng tập dữ liệu. Kiểm định tính đầy đủ và quyền phát hành diễn ra ngoài importer. Geofabrik, Osmium, osm2pgsql, QGIS là công cụ tiền xử lý tùy chọn. Khi sử dụng dữ liệu OSM đã được duyệt, giữ attribution và điều kiện ODbL trên bản đồ và tài liệu phát hành.
