import { useEffect } from 'react'
import { Market } from './Market'
import { save, send } from '../api/client'
import { useMutation, useResource } from '../app/hooks'
import { ErrorMessage, Status, percent, xu } from '../components/Status'
import type { Business as BusinessState, World } from '../types/game'

const reasons: Record<string, string> = { budget: 'Vượt ngân sách', stock: 'Hết hàng', capacity: 'Quá tải', wait: 'Chờ lâu', value: 'Chưa phù hợp giá và chất lượng', need_mismatch: 'Khác nhu cầu' }

export function Business({ onWallet }: { onWallet: () => void }) {
  const business = useResource<BusinessState>('/business')
  const world = useResource<World>('/world')
  const change = useMutation(() => { business.reload(); onWallet() })
  const reload = business.reload
  useEffect(() => {
    const handle = window.setInterval(() => { reload(); onWallet() }, 5000)
    return () => window.clearInterval(handle)
  }, [reload, onWallet])
  if (!business.data || !world.data) return <Status error={business.error ?? world.error} retry={() => { business.reload(); world.reload() }} />
  const { shop, metrics } = business.data
  const plots = world.data.properties.features.filter(({ properties }) => properties.mine)
  const cards = [
    ['Khách tiềm năng', metrics.potential], ['Lượt ghé', metrics.visits], ['Đơn hàng', metrics.purchases],
    ['Chuyển đổi', percent(metrics.conversion)], ['Quay lại', percent(metrics.return_rate)], ['Hài lòng', Math.round(metrics.satisfaction) + '/100'],
    ['Doanh thu', xu(metrics.revenue)], ['Giá vốn', xu(metrics.cogs)], ['Lãi gộp', xu(metrics.gross)],
    ['Mua nguyên liệu', xu(metrics.materials)], ['Chi phí vận hành', xu(metrics.operating)], ['Lãi ròng', xu(metrics.net)],
    ['Chi marketing (trong vận hành)', xu(metrics.marketing)], ['Giá trị đơn trung bình', xu(metrics.average_order)],
  ]
  return <section className="stack">
    <div className="section-header"><div><p className="eyebrow">Kinh doanh</p><h1>{shop?.name ?? 'Cửa hàng đầu tiên'}</h1></div><button onClick={() => { reload(); onWallet() }}>Làm mới số liệu</button></div>
    <form className="panel stack" onSubmit={(event) => {
      event.preventDefault()
      const form = new FormData(event.currentTarget)
      void change.run(() => save('/business', { name: form.get('name'), property_id: form.get('property_id'),
        price: Number(form.get('price')), is_open: form.has('is_open') }))
    }}>
      <h2>{shop ? 'Giấy đăng ký mô phỏng' : 'Đăng ký hộ kinh doanh mô phỏng'}</h2>
      {shop && !shop.active_property && <p role="alert">Hợp đồng đã hết hạn. Hãy chọn mặt bằng còn hiệu lực để mở lại.</p>}
      <div className="form-grid">
        <label>Tên cửa hàng<input name="name" required minLength={2} maxLength={48} defaultValue={shop?.name} /></label>
        <label>Mặt bằng<select name="property_id" required defaultValue={shop?.property_id}>{plots.map(({ properties: plot }) => <option key={plot.id} value={plot.id}>{plot.label}</option>)}</select></label>
        <label>Giá khoai gieo (xu)<input name="price" type="number" min={1} max={300} step={1} required defaultValue={shop?.price ?? 12} /></label>
      </div>
      <label className="checkbox"><input name="is_open" type="checkbox" defaultChecked={shop?.is_open ?? true} />Mở cửa đón khách NPC</label>
      <div className="row"><button className="primary" disabled={change.busy || !plots.length}>{shop ? 'Lưu cửa hàng' : 'Đăng ký cửa hàng'}</button>
        {shop && !shop.trained_staff &&
          <button type="button" disabled={change.busy} onClick={() => void change.run(() => send('/business/hire'))}>Thuê nhân viên · 20 xu</button>}
        {shop?.trained_staff && <span>5 khách mỗi lượt mô phỏng</span>}
      </div>
      <ErrorMessage error={change.error} />
    </form>
    <Market onWallet={onWallet} />
    <div className="panel stack">
      <h2>Kết quả kinh doanh</h2>
      <div className="metrics">{cards.map(([label, value]) => <div key={label}><span>{label}</span><strong>{value}</strong></div>)}</div>
      <h3>Lý do khách rời đi</h3>
      {metrics.reasons.length === 0 ? <p>Chưa có lượt từ chối.</p> :
        <ul>{metrics.reasons.map(({ reason, total }) => <li key={reason}>{reasons[reason] ?? reason} · {total}</li>)}</ul>}
    </div>
  </section>
}
