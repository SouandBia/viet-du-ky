import { ErrorMessage, when, xu } from '../../components/Status'
import type { ChestStatus } from './types'

function duration(seconds: number) {
  const total = Math.max(0, seconds)
  const h = Math.floor(total / 3600)
  const m = Math.floor(total % 3600 / 60)
  const s = total % 60
  return [h, m, s].map((part) => String(part).padStart(2, '0')).join(':')
}

export function TreasureChest({ chest, seconds, opening, error, onOpen, onVisit }: {
  chest: ChestStatus; seconds: number; opening: boolean; error: string
  onOpen: () => void; onVisit: () => void
}) {
  const expired = seconds <= 0
  return <section className="panel stack treasure-panel" aria-label="Rương kho báu">
    <h2>Rương kho báu</h2>
    <div aria-hidden="true" className={`treasure-art${opening ? ' opening' : ''}${chest.claimed ? ' opened' : ''}`}>
      <span className="treasure-lid" /><span className="treasure-lock" />
    </div>
    <p>{chest.remaining_claims} lượt còn lại</p>
    <p>Chu kỳ mới {when(chest.resets_at)} · <time>{duration(seconds)}</time></p>
    {chest.claimed && <p role="status" className="treasure-result">Bạn nhận được {xu(chest.reward ?? 0)}.</p>}
    {chest.own_store ? <p>Hãy ghé cửa hàng khác để mở rương.</p>
      : expired || !chest.visited ? <button disabled={opening} onClick={onVisit}>Ghé lại cửa hàng</button>
        : chest.claimed ? <p>Bạn đã mở rương trong chu kỳ này.</p>
          : chest.remaining_claims === 0 ? <p>Rương đã hết lượt.</p>
            : <button className="primary" disabled={opening} onClick={onOpen}>{opening ? 'Đang mở…' : 'Mở rương miễn phí'}</button>}
    <ErrorMessage error={error} />
  </section>
}

