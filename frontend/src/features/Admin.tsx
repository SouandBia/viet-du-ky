import { remove, send } from '../api/client'
import { useMutation, useResource } from '../app/hooks'
import { ErrorMessage, Status, xu } from '../components/Status'
import { TreasureAdmin } from './treasure/TreasureAdmin'

export type Features = { market: boolean; ai_scene: boolean; community: boolean; payment: boolean; treasure: boolean }
type DraftReview = { id: string; version: number; submitted: { objects: { id: string; asset_id: string }[] } }
type ListingQueue = { listings: { player_id: string; updated_at: string; listing: { name: string; layout: { objects: { asset_id: string; id: string }[] } } }[]; reports: { id: string; host: string; reason: string }[] }
type BrandQueue = { id: string; brand: string; address: string; proof: string; lng: number | null; lat: number | null; publish_address: boolean }[]
type Reconciliation = { id: string; state: string; credit_xu: number; posted_xu: number | null; confirmed: boolean }[]

function DraftQueue() {
  const rows = useResource<DraftReview[]>('/ai-scenes/moderation/queue')
  const change = useMutation(rows.reload)
  if (!rows.data) return <Status error={rows.error} retry={rows.reload} />
  return <section className="panel stack"><h2>Bố cục từ ảnh</h2><ErrorMessage error={change.error} />
    {rows.data.length === 0 && <p>Chưa có bố cục chờ duyệt.</p>}
    {rows.data.map((row) => <div key={row.id} className="plot">
      <span>{row.submitted.objects.map((object) => object.asset_id).join(', ')}</span>
      <div className="row">{([true, false] as const).map((approve) => <button key={String(approve)} disabled={change.busy}
        onClick={() => void change.run(() => send('/ai-scenes/moderation/' + row.id, { approve, version: row.version }))}>{approve ? 'Duyệt bố cục' : 'Yêu cầu sửa'}</button>)}</div>
    </div>)}
  </section>
}

function CommunityQueue() {
  const listings = useResource<ListingQueue>('/community/moderation')
  const brands = useResource<BrandQueue>('/brands/moderation')
  const verified = useResource<{ id: string; brand: string; venue_property_id: string }[]>('/brands/moderation/verified')
  const change = useMutation(() => { listings.reload(); brands.reload(); verified.reload() })
  if (!listings.data || !brands.data) return <Status error={listings.error ?? brands.error} retry={() => { listings.reload(); brands.reload() }} />
  return <section className="panel stack">
    <ErrorMessage error={change.error} />
    <h2>Cửa hàng chờ duyệt</h2>
    {!listings.data.listings.length && <p>Chưa có cửa hàng chờ duyệt.</p>}
    {listings.data.listings.map((item) => <div key={item.player_id} className="plot">
      <strong>{item.listing.name}</strong>
      <span>{item.listing.layout.objects.map((object) => object.asset_id).join(', ')}</span>
      <div className="row">{(['approved', 'hidden'] as const).map((state) => <button key={state} disabled={change.busy}
        onClick={() => void change.run(() => send('/community/moderation/' + item.player_id, { state, expected_updated_at: item.updated_at }))}>{state === 'approved' ? 'Duyệt cửa hàng' : 'Ẩn cửa hàng'}</button>)}</div>
    </div>)}
    <h2>Báo cáo</h2>
    {!listings.data.reports.length && <p>Chưa có báo cáo.</p>}
    {listings.data.reports.map((report) => <div key={report.id} className="row">{report.reason}
      <button disabled={change.busy} onClick={() => void change.run(() => send('/community/moderation/' + report.host, { state: 'hidden' }))}>Gỡ cửa hàng và xử lý báo cáo</button></div>)}
    <h2>Xác minh cơ sở kinh doanh</h2>
    {!brands.data.length && <p>Chưa có yêu cầu.</p>}
    {brands.data.map((brand) => <div key={brand.id} className="plot"><strong>{brand.brand}</strong>
      <span>{brand.address}</span><span>{brand.proof}</span>
      {brand.lng !== null && <p>Tọa độ {brand.lat}, {brand.lng} · {brand.publish_address ? 'Đã đồng ý công bố địa chỉ' : 'Địa chỉ riêng tư'}</p>}
      <form className="row" onSubmit={(event) => {
        event.preventDefault()
        const registry = new FormData(event.currentTarget).get('registry')
        void change.run(() => send('/brands/moderation/' + brand.id, { approve: true, ...(registry ? { registry_key: registry } : {}) }))
      }}>
        {brand.lng !== null && <label>Mã định danh địa điểm<input name="registry" maxLength={100} required /></label>}
        <button disabled={change.busy}>{brand.lng !== null ? 'Xác minh địa điểm' : 'Duyệt demo'}</button>
        <button type="button" disabled={change.busy} onClick={() => void change.run(() => send('/brands/moderation/' + brand.id, { approve: false }))}>Từ chối</button>
      </form>
    </div>)}
    <h2>Địa điểm đã xác minh</h2>
    {!verified.data ? <Status error={verified.error} retry={verified.reload} /> : verified.data.length === 0
      ? <p>Chưa có địa điểm đã xác minh.</p>
      : verified.data.map((item) => <div className="row" key={item.id}>
        <span>{item.brand} · {item.venue_property_id}</span>
        <button disabled={change.busy} onClick={() => void change.run(() => remove('/brands/moderation/' + item.id))}>Thu hồi xác minh</button>
      </div>)}
  </section>
}

function PaymentQueue() {
  const rows = useResource<Reconciliation>('/payments/reconciliation')
  const change = useMutation(rows.reload)
  if (!rows.data) return <Status error={rows.error} retry={rows.reload} />
  return <section className="panel stack"><h2>Đối soát thanh toán demo</h2><ErrorMessage error={change.error} />
    {!rows.data.length && <p>Chưa có đơn.</p>}
    {rows.data.map((row) => <div className="row" key={row.id}>
      <span>{row.id.slice(0, 8)} · {row.state} · Đã ghi {xu(row.posted_xu ?? 0)}/{xu(row.credit_xu)}</span>
      {row.state === 'pending' && <button disabled={change.busy} onClick={() => void change.run(() => send('/payments/reconciliation/' + row.id + '/simulate'))}>Xác nhận đơn demo</button>}
      {row.state === 'credited' && (!row.confirmed || row.posted_xu !== row.credit_xu) && <strong role="alert">Cần đối soát</strong>}
    </div>)}
  </section>
}

export function Admin({ mode }: { mode?: Features }) {
  const change = useMutation()
  const tick = useResource<{ latest: { slot: number; potential: number } | null }>('/economy/status')
  return <section className="stack"><h1>Quản trị demo</h1>
    <div className="panel stack"><h2>Mô phỏng</h2>
      <p>{tick.data?.latest ? tick.data.latest.potential + ' khách tiềm năng ở lượt gần nhất' : 'Chưa có dữ liệu lượt mô phỏng.'}</p>
      <button disabled={change.busy} onClick={() => void change.run(async () => { await send('/economy/tick'); tick.reload() })}>Chạy lượt hiện tại</button>
      <ErrorMessage error={change.error} />
    </div>
    {mode?.treasure && <TreasureAdmin />}
    {mode?.ai_scene && <DraftQueue />}{mode?.community && <CommunityQueue />}{mode?.payment && <PaymentQueue />}
  </section>
}
