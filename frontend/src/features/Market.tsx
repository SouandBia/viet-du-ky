import { useState } from 'react'
import { send } from '../api/client'
import { useMutation, useResource } from '../app/hooks'
import { ErrorMessage, percent, xu } from '../components/Status'

type MarketInfo = { enabled: boolean; raw_price: number; market: { reference_price: number; demand: number; signal: { weather: string; source: string } } | null }
export function Market({ onWallet }: { onWallet: () => void }) {
  const remote = useResource<MarketInfo>('/market')
  const [result, setResult] = useState<number>()
  const change = useMutation(onWallet)
  if (!remote.data?.enabled) return null
  const market = remote.data.market
  return <section className="panel stack">
    <h2>Thị trường Hải Ninh</h2>
    <p>{xu(remote.data.raw_price)} mỗi củ khoai · {market ? 'Giá tham chiếu ' + xu(market.reference_price) + ' · Cầu ' + percent(market.demand) + ' · ' + (market.signal.weather === 'sun' ? 'Nắng' : 'Mưa') + ' (demo)' : 'Đang đợi lượt cập nhật đầu tiên'}</p>
    <form className="row" onSubmit={(event) => {
      event.preventDefault()
      const amount = Number(new FormData(event.currentTarget).get('amount'))
      void change.run(async () => setResult((await send<{ today_xu: number }>('/market/campaigns', { amount })).today_xu))
    }}>
      <label>Ngân sách chiến dịch (xu)<input name="amount" type="number" min={1} max={30} defaultValue={5} required /></label>
      <button disabled={change.busy}>Mua cơ hội tiếp cận</button>
    </form>
    {result !== undefined && <p role="status">Đã chi {xu(result)} trong hôm nay. Giới hạn 30 xu/ngày.</p>}
    <ErrorMessage error={change.error} />
  </section>
}
