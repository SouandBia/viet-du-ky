import { save } from '../../api/client'
import { useMutation, useResource } from '../../app/hooks'
import { ErrorMessage, Status, xu } from '../../components/Status'

const labels = {
  total_coins: 'Quỹ xu mỗi rương', max_claims: 'Lượt mở mỗi rương', reset_hours: 'Chu kỳ (giờ)',
  max_daily_claims_per_user: 'Lượt mỗi người mỗi ngày', random_min_reward: 'Thưởng ngẫu nhiên tối thiểu',
  random_max_reward: 'Thưởng ngẫu nhiên tối đa', global_daily_coins: 'Trần phát xu mỗi ngày',
  requests_per_minute: 'Yêu cầu mở mỗi người mỗi phút',
}
type Policy = Record<keyof typeof labels, number>
type Metrics = { local_day: string; allocated_coins: number; minted_coins: number; spent_coins: number; openings: number; mint_to_sink_ratio: number | null }

export function TreasureAdmin() {
  const resource = useResource<{ version: number; policy: Policy }>('/treasure/admin/config')
  const stats = useResource<Metrics>('/treasure/admin/metrics')
  const change = useMutation(() => { resource.reload(); stats.reload() })
  if (!resource.data) return <Status error={resource.error} retry={resource.reload} />
  const { version, policy } = resource.data
  return <section className="panel stack">
    <h2>Quản lý rương kho báu</h2>
    <p>Quỹ, giới hạn từng rương và thời gian tái tạo áp dụng từ chu kỳ mới. Giới hạn theo ngày và theo phút áp dụng khi lưu.</p>
    <form key={version} className="stack" onSubmit={(event) => {
      event.preventDefault()
      const fields = new FormData(event.currentTarget)
      void change.run(() => save('/treasure/admin/config', Object.fromEntries([...fields].map(([name, value]) => [name, Number(value)]))))
    }}>
      <div className="form-grid">{Object.entries(labels).map(([key, label]) => <label key={key}>{label}
        <input name={key} type="number" min={key === 'random_min_reward' ? 0 : 1} step={1} required defaultValue={policy[key as keyof Policy]} />
      </label>)}</div>
      <button className="fit" disabled={change.busy}>Lưu cấu hình rương</button>
    </form>
    <ErrorMessage error={change.error} />
    <h3>Lưu thông xu từ rương hôm nay</h3>
    {!stats.data ? <Status error={stats.error} retry={stats.reload} /> : <dl className="metrics">
      <div><dt>Quỹ đã cấp</dt><dd>{xu(stats.data.allocated_coins)}</dd></div>
      <div><dt>Đã phát</dt><dd>{xu(stats.data.minted_coins)}</dd></div>
      <div><dt>Lượt mở</dt><dd>{stats.data.openings}</dd></div>
      <div><dt>Xu hệ thống đã thu</dt><dd>{xu(stats.data.spent_coins)}</dd></div>
      <div><dt>Tỷ lệ phát/thu</dt><dd>{stats.data.mint_to_sink_ratio?.toLocaleString('vi-VN', { style:'percent' }) ?? '—'}</dd></div>
    </dl>}
  </section>
}

