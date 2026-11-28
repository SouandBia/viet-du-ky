# PostgreSQL và PostGIS
```mermaid
erDiagram
  players ||--o{ sessions : has
  players ||--|| wallet : owns
  wallet ||--o{ ledger : records
  locations ||--o{ properties : contains
  locations ||--o{ protected_areas : classifies
  players ||--o{ leases : holds
  properties ||--o{ leases : history
  players ||--o{ inventory_lots : stores
  inventory_lots ||--o{ inventory_movements : tracks
  players ||--o{ batches : crafts
  players ||--o| shops : registers
  ticks ||--o{ npc_visits : generates
  npc_visits ||--o| sales : settles
```

Alembic 0001–0012 tạo schema theo phase. Runtime quyền DML, migration role quản lý DDL. PostGIS lưu geometry Point/Polygon với SRID 4326 và GIST trên hai lớp polygon. Unique index riêng chặn đồng sở hữu lô và cấp nhiều starter. Các đơn vị phục vụ kho là integer, xu là bigint. Ledger có trigger append-only và khóa nguồn/reference theo người chơi. Claim lô sản xuất, settle sale và thanh toán mock đều ghi debit/credit trong cùng transaction.

Rương dùng `treasure_chests`, `treasure_chest_rewards` và `treasure_chest_claims`. Hai khóa duy nhất chống trùng khách và chống dùng lại một vị trí thưởng. `treasure_visits` gắn lượt ghé với chu kỳ/mặt bằng. Ledger lưu bút toán dương. Xem [TREASURE_CHESTS.md](TREASURE_CHESTS.md).

Thu hồi lease dùng `ended_at`, không xóa lịch sử. Kho và layout lưu theo người chơi, tenant mới không thấy layout của tenant cũ. Timestamp UTC trong DB, hiển thị Asia/Ho_Chi_Minh. UTC epoch dùng cho slot mô phỏng.
