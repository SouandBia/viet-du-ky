import { useResource } from '../../app/hooks'
import { Status, when, xu } from '../../components/Status'
import type { ChestHistoryItem } from './types'

export function TreasureHistory() {
  const history = useResource<ChestHistoryItem[]>('/treasure/history')
  return <section className="panel">
    <h2>Lịch sử mở rương</h2>
    {!history.data ? <Status error={history.error} retry={history.reload} /> : history.data.length === 0
      ? <p>Bạn chưa mở rương nào.</p>
      : <ul className="ledger">{history.data.map((item) => <li key={item.chest_id}>
        <span>{item.store_name}<small>{when(item.claimed_at)}</small></span><strong>{xu(item.amount)}</strong>
      </li>)}</ul>}
  </section>
}

