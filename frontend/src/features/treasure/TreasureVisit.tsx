import { lazy, Suspense, useCallback, useEffect, useRef, useState } from 'react'
import { Link, useParams } from 'react-router-dom'
import { explain, read, send } from '../../api/client'
import { Status } from '../../components/Status'
import type { Avatar } from '../../types/game'
import { TreasureChest } from './TreasureChest'
import type { ChestResult, ChestStatus, ChestVisit } from './types'

const Game = lazy(() => import('../../game/WorkshopGame').then(({ WorkshopGame }) => ({ default: WorkshopGame })))

export default function TreasureVisit({ avatar, onWallet }: { avatar: Avatar; onWallet: () => void }) {
  const { shopId } = useParams()
  return shopId && <ShopVisit key={shopId} id={shopId} avatar={avatar} onWallet={onWallet} />
}

function ShopVisit({ id, avatar, onWallet }: { id: string; avatar: Avatar; onWallet: () => void }) {
  const path = '/treasure/shops/' + encodeURIComponent(id)
  const [visit, setVisit] = useState<ChestVisit>()
  const [seconds, setSeconds] = useState(0)
  const [opening, setOpening] = useState(false)
  const [error, setError] = useState('')
  const key = useRef<{ chest: string; id: string } | undefined>(undefined)
  const load = useCallback(async () => {
    setError('')
    try { setVisit(await send<ChestVisit>(path + '/visit')) }
    catch (err) { setError(explain(err)) }
  }, [path])

  useEffect(() => { void load() }, [load])
  const chest = visit?.chest
  const resetsAt = chest?.resets_at
  const serverTime = chest?.server_time
  useEffect(() => {
    if (!resetsAt || !serverTime) return
    const expiration = performance.now() + Date.parse(resetsAt) - Date.parse(serverTime)
    const update = () => setSeconds(Math.max(0, Math.ceil((expiration - performance.now()) / 1000)))
    update()
    const interval = window.setInterval(update, 1000)
    return () => window.clearInterval(interval)
  }, [resetsAt, serverTime])

  async function open(current: ChestStatus) {
    if (opening) return
    if (key.current?.chest !== current.id) key.current = { chest: current.id, id: crypto.randomUUID() }
    setOpening(true)
    setError('')
    try {
      const outcome = await send<ChestResult>(path + '/open', { chest_id: current.id }, { 'Idempotency-Key': key.current.id })
      setVisit((previous) => previous && previous.chest.id === outcome.chest_id
        ? { ...previous, chest: { ...previous.chest, claimed: true, reward: outcome.amount, remaining_claims: outcome.remaining_claims } } : previous)
      onWallet()
    } catch (err) {
      setError(explain(err))
      try {
        const latest = await read<ChestStatus>(path)
        setVisit((previous) => previous && { ...previous, chest: latest })
        if (latest.claimed) onWallet()
      } catch { /* giữ thông báo của thao tác mở */ }
    } finally { setOpening(false) }
  }

  return <section className="stack">
    <div className="section-header"><h1>{visit?.name ?? 'Ghé cửa hàng'}</h1><Link className="button" to={visit ? '/?location=' + encodeURIComponent(visit.chest.location_id) : '/'}>Về bản đồ</Link></div>
    {!visit || !chest ? <Status error={error} retry={() => void load()} /> : <>
      {chest.verified_business && <section className="panel stack" aria-label="Thông tin cơ sở kinh doanh">
        <h2>{chest.verified_business.name}</h2>
        <p>Cơ sở đã xác minh</p>
        {chest.verified_business.address && <p>{chest.verified_business.address}</p>}
        {chest.verified_business.lat !== null && <small>Tọa độ {chest.verified_business.lat}, {chest.verified_business.lng}</small>}
      </section>}
      <div className="map-grid">
        <div className="panel scene-panel"><Suspense fallback={<Status />}><Game scene={visit.scene} avatar={avatar} onInteract={() => undefined} /></Suspense></div>
        <TreasureChest chest={chest} seconds={seconds} opening={opening} error={error} onOpen={() => void open(chest)} onVisit={() => void load()} />
      </div>
    </>}
  </section>
}

