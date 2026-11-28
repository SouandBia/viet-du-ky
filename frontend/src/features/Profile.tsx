import { save } from '../api/client'
import { useMutation, useResource } from '../app/hooks'
import { ErrorMessage, Status, when, xu } from '../components/Status'
import type { Ledger, Player } from '../types/game'
import { TreasureHistory } from './treasure/TreasureHistory'

const sources: Record<string, string> = { onboarding: 'Khởi nghiệp', quest: 'Học nghề', lease: 'Thuê đất', lease_renew: 'Gia hạn',
  materials: 'Nguyên liệu', npc_sale: 'Bán cho NPC', staff: 'Nhân viên', marketing: 'Marketing', mock_payment: 'Nạp demo', treasure_chest: 'Rương kho báu' }

export function Profile({ player, onReload }: { player: Player; onReload: () => void }) {
  const change = useMutation(onReload)
  const wallet = useResource<Ledger[]>('/wallet')
  return <section className="stack">
    <div className="section-header"><div><p className="eyebrow">Nhân vật</p><h1>{player.display_name}</h1></div><strong className="wallet">{xu(player.balance)}</strong></div>
    <form className="panel row" onSubmit={(event) => {
      event.preventDefault()
      const form = new FormData(event.currentTarget)
      void change.run(() => save('/me', Object.fromEntries(form)))
    }}>
      <label>Tên nhân vật<input name="display_name" defaultValue={player.display_name} minLength={2} maxLength={48} required /></label>
      <label>Màu áo<select name="avatar" defaultValue={player.avatar}><option value="jade">Xanh ngọc</option><option value="clay">Đỏ đất</option><option value="indigo">Chàm</option></select></label>
      <button disabled={change.busy}>Lưu nhân vật</button><ErrorMessage error={change.error} />
    </form>
    <div className="panel"><h2>Sổ xu</h2>
      {!wallet.data ? <Status error={wallet.error} retry={wallet.reload} /> : !wallet.data.length ? <p>Chưa có giao dịch.</p> :
        <ul className="ledger">{wallet.data.map((item) => <li key={item.source + ':' + item.reference}>
          <span>{sources[item.source] ?? item.source}<small>{when(item.recorded_at)}</small></span>
          <strong>{item.amount > 0 ? '+' : ''}{xu(item.amount)}</strong>
        </li>)}</ul>}
    </div>
    <TreasureHistory />
  </section>
}
