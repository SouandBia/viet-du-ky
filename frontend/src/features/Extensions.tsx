import { lazy, Suspense, useState } from 'react'
import { send, remove, read } from '../api/client'
import { useMutation, useResource } from '../app/hooks'
import { ErrorMessage, Status, xu } from '../components/Status'
import { LayoutEditor } from '../game/LayoutEditor'
import type { Avatar, Scene, World } from '../types/game'

const Game = lazy(() => import('../game/WorkshopGame').then(({ WorkshopGame }) => ({ default: WorkshopGame })))
type Draft = { id: string; status: string }
type DraftDetail = Draft & { scene: Scene }

export function Drafts() {
  const drafts = useResource<Draft[]>('/ai-scenes')
  const plots = useResource<World>('/world')
  const [detail, setDetail] = useState<DraftDetail>()
  const action = useMutation(drafts.reload)
  return <section className="stack">
    <h1>Không gian từ ảnh</h1>
    <form className="panel stack" onSubmit={(event) => {
      event.preventDefault()
      const file = new FormData(event.currentTarget).get('file')
      if (file instanceof File) void action.run(async () => setDetail(await send<DraftDetail>('/ai-scenes?consent=true', file, { 'Content-Type': file.type })))
    }}>
      <p>Ảnh PNG hoặc JPEG tối đa 2 MB. Chế độ demo tạo bố cục mẫu có thể chỉnh sửa. Ảnh dùng riêng và tự xóa sau 24 giờ.</p>
      <label>Ảnh cửa hàng<input name="file" type="file" accept="image/png,image/jpeg" required /></label>
      <label className="checkbox"><input type="checkbox" required />Tôi có quyền sử dụng ảnh và đồng ý xử lý ảnh.</label>
      <button className="primary" disabled={action.busy}>Tạo bố cục demo</button>
    </form>
    <ErrorMessage error={action.error} />
    {drafts.data ? <div className="row">
      {drafts.data.map(({ id, status }, i) => <button key={id} onClick={() => void action.run(async () => setDetail(await read<DraftDetail>('/ai-scenes/' + id)))}>Bố cục {i + 1} · {draftStatus[status] ?? status}</button>)}
    </div> : <Status error={drafts.error} retry={drafts.reload} />}
    {detail && <>
      <p>Trạng thái {draftStatus[detail.status]}</p>
      {['draft', 'rejected'].includes(detail.status) && <LayoutEditor key={detail.id + ':' + detail.scene.version} scene={detail.scene}
        endpoint={'/ai-scenes/' + detail.id} onSave={(scene) => setDetail({ ...detail, status: 'draft', scene })} />}
      <div className="row">
        {detail.status === 'draft' && <button disabled={action.busy} onClick={() => void action.run(async () => {
          await send('/ai-scenes/' + detail.id + '/submit'); setDetail({ ...detail, status: 'submitted' })
        })}>Gửi kiểm duyệt</button>}
        <button disabled={action.busy} onClick={() => void action.run(async () => { await remove('/ai-scenes/' + detail.id); setDetail(undefined) })}>Xóa bản nháp</button>
      </div>
      {detail.status === 'approved' && plots.data && <form className="panel row" onSubmit={(event) => {
        event.preventDefault()
        const property = new FormData(event.currentTarget).get('property')
        void action.run(async () => {
          const target = await read<Scene>('/scenes/' + property)
          await send('/ai-scenes/' + detail.id + '/apply', { property_id: property, version: target.version })
          setDetail(undefined)
        })
      }}>
        <label>Mặt bằng<select name="property" required>{plots.data.properties.features.filter(({ properties }) => properties.mine)
          .map(({ properties }) => <option key={properties.id} value={properties.id}>{properties.label}</option>)}</select></label>
        <button disabled={action.busy}>Áp dụng bố cục đã duyệt</button>
      </form>}
    </>}
  </section>
}

const draftStatus: Record<string, string> = { draft: 'Bản nháp', submitted: 'Chờ duyệt', rejected: 'Yêu cầu chỉnh sửa', approved: 'Đã duyệt' }
type Listing = { player_id: string; name: string; human_visits: number }
type Fair = { title: string; starts_on: string; ends_on: string; joined: boolean; entries: Listing[] }
type Brand = { id: string; brand: string; state: string; verified: boolean }
type Friend = { id: string; display_name: string; accepted: boolean; requested_by_me: boolean }

export function Community({ avatar }: { avatar: Avatar }) {
  const listings = useResource<Listing[]>('/community')
  const fair = useResource<Fair>('/community/fair')
  const brands = useResource<Brand[]>('/brands')
  const friends = useResource<Friend[]>('/community/friends')
  const [visiting, setVisiting] = useState<{ name: string; scene: Scene }>()
  const [notice, setNotice] = useState('')
  const [venue, setVenue] = useState(false)
  const change = useMutation(() => { listings.reload(); brands.reload(); friends.reload(); fair.reload() })
  return <section className="stack">
    <h1>Cộng đồng</h1>
    <ErrorMessage error={change.error} />
    {notice && <p role="status">{notice}</p>}
    <div className="panel stack">
      <h2>Khám phá cửa hàng ảo</h2>
      <div className="row">
        <button disabled={change.busy} onClick={() => void change.run(async () => { await send('/community/share'); setNotice('Đã gửi cửa hàng cho quản trị viên.') })}>Gửi cửa hàng xét duyệt</button>
        <button disabled={change.busy} onClick={() => void change.run(async () => { await remove('/community/share'); setNotice('Đã ẩn cửa hàng của bạn.') })}>Ẩn cửa hàng của tôi</button>
      </div>
      {!listings.data ? <Status error={listings.error} retry={listings.reload} /> : !listings.data.length ? <p>Chưa có cửa hàng được duyệt.</p> : listings.data.map((listing) => <div className="plot" key={listing.player_id}>
        <strong>{listing.name}</strong><small>{listing.human_visits} lượt người chơi gần đây</small>
        <div className="row">
          <button disabled={change.busy} onClick={() => void change.run(async () => setVisiting(await send('/community/visit/' + listing.player_id)))}>Tham quan</button>
          <button disabled={change.busy} onClick={() => void change.run(() => send('/community/friends/' + listing.player_id))}>Kết bạn</button>
        </div>
        <form className="row" onSubmit={(event) => {
          event.preventDefault()
          const reason = new FormData(event.currentTarget).get('reason')
          void change.run(async () => { await send('/community/reports/' + listing.player_id, { reason }); setNotice('Đã gửi báo cáo.') })
        }}><input name="reason" aria-label={'Lý do báo cáo ' + listing.name} minLength={8} maxLength={250} required /><button disabled={change.busy}>Báo cáo</button></form>
      </div>)}
    </div>
    {visiting && <div className="panel stack"><h2>{visiting.name}</h2><button onClick={() => setVisiting(undefined)}>Rời cửa hàng</button>
      <Suspense fallback={<Status />}><Game scene={visiting.scene} avatar={avatar} onInteract={() => undefined} /></Suspense></div>}
    <div className="panel stack">
      <h2>{fair.data?.title ?? 'Hội chợ'}</h2>
      {!fair.data ? <Status error={fair.error} retry={fair.reload} /> : <>
        <p>Tuần {fair.data.starts_on.split('-').reverse().join('/')} đến {fair.data.ends_on.split('-').reverse().join('/')}. Cửa hàng được duyệt có thể đăng ký.</p>
        <button className="fit" disabled={change.busy} onClick={() => void change.run(() =>
          fair.data?.joined ? remove('/community/fair/join') : send('/community/fair/join'))}>
          {fair.data.joined ? 'Rút khỏi hội chợ' : 'Đăng ký hội chợ'}
        </button>
        {fair.data.entries.length === 0 ? <p>Chưa có gian hàng.</p> : <ol>{fair.data.entries.map((entry) =>
          <li key={entry.player_id}>{entry.name} · {entry.human_visits} lượt người chơi</li>)}</ol>}
      </>}
    </div>
    <div className="panel stack"><h2>Bạn bè</h2>
      {!friends.data ? <Status error={friends.error} retry={friends.reload} /> :
        friends.data.length === 0 ? <p>Chưa có bạn bè hay lời mời.</p> : friends.data.map((friend) => <div className="row" key={friend.id}>
          <span>{friend.display_name}</span>
          <span>{friend.accepted ? 'Bạn bè' : friend.requested_by_me ? 'Đã gửi lời mời' : 'Lời mời mới'}</span>
          {!friend.accepted && !friend.requested_by_me && <button disabled={change.busy} onClick={() => void change.run(() => send('/community/friends/' + friend.id))}>Chấp nhận</button>}
          <button disabled={change.busy} onClick={() => void change.run(() => remove('/community/friends/' + friend.id))}>Gỡ</button>
        </div>)}
    </div>
    <form className="panel stack" onSubmit={(event) => {
      event.preventDefault()
      const data = new FormData(event.currentTarget)
      const position = venue ? { venue: { lng: Number(data.get('lng')), lat: Number(data.get('lat')), publish_address: data.has('publish_address') } } : {}
      void change.run(() => send('/brands', { brand: data.get('brand'), address: data.get('address'), proof: data.get('proof'), consent: true, ...position }))
    }}>
      <h2>Yêu cầu xác minh cơ sở kinh doanh</h2>
      <p>Nội dung bằng chứng chỉ hiện trong hàng chờ của quản trị viên.</p>
      <label className="checkbox"><input type="checkbox" checked={venue} onChange={(event) => setVenue(event.target.checked)} />Hồ sơ địa điểm kinh doanh thực tế</label>
      <label>Thương hiệu<input name="brand" required minLength={2} maxLength={80} /></label>
      <label>Địa chỉ cơ sở<input name="address" required minLength={6} maxLength={160} /></label>
      <label>Căn cứ đại diện<input name="proof" required minLength={12} maxLength={1000} /></label>
      {venue && <div className="stack">
        <div className="form-grid">
          <label>Kinh độ<input name="lng" type="number" min={102} max={118} step="any" required /></label>
          <label>Vĩ độ<input name="lat" type="number" min={8} max={24} step="any" required /></label>
        </div>
        <label className="checkbox"><input type="checkbox" name="publish_address" />Đồng ý hiển thị địa chỉ cơ sở và tọa độ sau khi duyệt</label>
      </div>}
      <label className="checkbox"><input type="checkbox" required />Tôi có quyền gửi thông tin này.</label>
      <button disabled={change.busy}>Gửi yêu cầu</button>
      {brands.data?.map((brand) => <div key={brand.id} className="row">{brand.brand} · {brand.verified ? 'Đã xác minh địa điểm' : brand.state}
        {brand.state !== 'withdrawn' && <button type="button" disabled={change.busy} onClick={() => void change.run(() => remove('/brands/' + brand.id))}>Rút yêu cầu</button>}</div>)}
    </form>
  </section>
}

type PaymentsState = { catalog: { sku: string; amount_vnd: number; credit_xu: number }; orders: { id: string; state: string; credit_xu: number }[] }
export function Payments({ onWallet }: { onWallet: () => void }) {
  const data = useResource<PaymentsState>('/payments')
  const change = useMutation(() => { data.reload(); onWallet() })
  if (!data.data) return <Status error={data.error} retry={data.reload} />
  return <section className="panel stack">
    <h1>Gói xu demo</h1>
    <p>Gói thử nghiệm {xu(data.data.catalog.credit_xu)} · trị giá {data.data.catalog.amount_vnd.toLocaleString('vi-VN')} VNĐ mô phỏng. Quản trị viên xác nhận đơn demo.</p>
    <form className="row" onSubmit={(event) => { event.preventDefault(); void change.run(() => send('/payments/orders', { sku: 'demo-pack', demo_consent: true })) }}>
      <label className="checkbox"><input type="checkbox" required />Tôi đồng ý tạo đơn thử nghiệm.</label>
      <button disabled={change.busy}>Tạo đơn demo</button>
      <button type="button" onClick={() => { data.reload(); onWallet() }}>Làm mới</button>
    </form>
    <ErrorMessage error={change.error} />
    {data.data.orders.map((order) => <div key={order.id} className="row">{xu(order.credit_xu)} · {{ pending: 'Chờ xác nhận', credited: 'Đã cộng xu', cancelled: 'Đã hủy' }[order.state]}
      {order.state === 'pending' && <button disabled={change.busy} onClick={() => void change.run(() => send('/payments/orders/' + order.id + '/cancel'))}>Hủy đơn</button>}
    </div>)}
  </section>
}
