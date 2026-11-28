# Kiến trúc
```mermaid
flowchart LR
  Player --> React
  React --> MapLibre
  React --> Phaser
  React --> FastAPI
  FastAPI --> PostGIS
  Celery --> Redis
  Celery --> PostGIS
  FastAPI --> Redis
```
FastAPI và worker dùng chung domain services. Mỗi mutation dùng transaction PostgreSQL. MapLibre dùng WGS84 và Phaser dùng tọa độ scene. ID liên kết hai không gian. Worker chạy theo tick UTC với khóa và lịch sử PostgreSQL.
