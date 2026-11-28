import { useState } from 'react'
import { send } from '../api/client'
import { useMutation, useResource } from '../app/hooks'
import { ErrorMessage, Status } from '../components/Status'
import type { Batch, Career as CareerState, Stock } from '../types/game'
import type { Tile } from '../game/WorkshopGame'

export function Lesson({ scene, tile, onWallet }: { scene: string; tile: Tile; onWallet: () => void }) {
  const career = useResource<CareerState>('/career')
  const change = useMutation(() => { career.reload(); onWallet() })
  if (!career.data) return <Status error={career.error} retry={career.reload} />
  const { step, lessons, unlocked, xp } = career.data
  if (unlocked) return <div className="panel"><h2>Đã mở khóa khoai gieo</h2><p>Nghệ nhân tập sự · {xp} XP</p></div>
  const lesson = lessons[step]
  return <section className="panel stack">
    <p className="eyebrow">Học nghề · {step + 1}/{lessons.length}</p>
    <h2>{lesson.title}</h2><p>{lesson.lesson}</p>
    <p className="muted">Nội dung thử nghiệm</p>
    <div className="row">
      {lesson.choices.map((choice, index) => <button key={choice} disabled={change.busy} onClick={() => void change.run(() =>
        send('/career/lesson', { scene_id: scene, ...tile, step: step + 1, choice: index }))}>{choice}</button>)}
    </div>
    <ErrorMessage error={change.error} />
  </section>
}

function MiniGame({ batch, onDone }: { batch: Batch; onDone: () => void }) {
  const [heat, setHeat] = useState(40)
  const [minutes, setMinutes] = useState(5)
  const [score, setScore] = useState<number>()
  const change = useMutation()
  return <form className="panel stack" onSubmit={(event) => {
    event.preventDefault()
    void change.run(async () => {
      const result = await send<{ quality: number }>('/production/' + batch.id + '/finish', { heat, minutes })
      setScore(result.quality)
    })
  }}>
    <h2>Canh giàn phơi</h2>
    <p>Điều chỉnh nhiệt và thời gian về gần mục tiêu <strong>{batch.heat}°C · {batch.minutes} phút mô phỏng</strong>.</p>
    <label>Nhiệt độ · {heat}°C<input aria-label="Nhiệt độ" type="range" min={25} max={90} value={heat} onChange={(e) => setHeat(e.target.valueAsNumber)} /></label>
    <label>Thời gian · {minutes} phút<input aria-label="Thời gian" type="range" min={1} max={20} value={minutes} onChange={(e) => setMinutes(e.target.valueAsNumber)} /></label>
    {score === undefined
      ? <button className="primary" disabled={change.busy}>Thu hoạch mẻ</button>
      : <><p role="status">Đã đóng gói một phần khoai gieo · Chất lượng {score}/100</p>
        <button type="button" onClick={onDone}>Quay về kho</button></>}
    <ErrorMessage error={change.error} />
  </form>
}

export function Production({ onWallet }: { onWallet: () => void }) {
  const career = useResource<CareerState>('/career')
  const inventory = useResource<Stock[]>('/inventory')
  const [quantity, setQuantity] = useState(2)
  const change = useMutation(() => { career.reload(); inventory.reload(); onWallet() })
  if (!career.data || !inventory.data) return <Status error={career.error ?? inventory.error} retry={() => { career.reload(); inventory.reload() }} />
  const count = (kind: string) => inventory.data?.find((item) => item.kind === kind)?.quantity ?? 0
  return <section className="stack">
    <div className="panel stack">
      <h2>Kho và sản xuất</h2>
      <p><strong>{count('sweet_potato')}</strong> củ khoai nguyên liệu · <strong data-testid="product-stock">{count('khoai_gieo')}</strong> phần khoai gieo</p>
      <p>Tiến độ nghề {career.data.step}/8 · {career.data.xp} XP</p>
      <form className="row" onSubmit={(event) => { event.preventDefault(); void change.run(() => send('/inventory/materials', { quantity })) }}>
        <label>Số củ<input type="number" min={1} max={30} step={1} required value={quantity} onChange={(event) => setQuantity(event.target.valueAsNumber)} /></label>
        <button disabled={change.busy}>Mua khoai</button>
        {count('sweet_potato') === 0 && count('khoai_gieo') === 0 && !career.data.batch &&
          <button type="button" disabled={change.busy} onClick={() => void change.run(() => send('/inventory/recover'))}>Xin khoai hỗ trợ</button>}
      </form>
      {!career.data.unlocked && <p>Học đủ tám bước tại xưởng Hải Ninh để mở công thức.</p>}
      {career.data.unlocked && !career.data.batch && <button className="primary" disabled={change.busy} onClick={() => void change.run(() => send('/production'))}>Bắt đầu mẻ · 2 củ</button>}
      <ErrorMessage error={change.error} />
    </div>
    {career.data.batch && <MiniGame key={career.data.batch.id} batch={career.data.batch} onDone={() => { career.reload(); inventory.reload() }} />}
  </section>
}
