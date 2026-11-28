import { lazy, Suspense, useState } from 'react'
import { Link, useNavigate, useParams } from 'react-router-dom'
import { useResource } from '../app/hooks'
import { LayoutEditor } from '../game/LayoutEditor'
import type { Interaction, Tile } from '../game/WorkshopGame'
import { Status } from '../components/Status'
import type { Avatar, Scene } from '../types/game'
import { Lesson, Production } from './Career'

const Game = lazy(() => import('../game/WorkshopGame').then(({ WorkshopGame }) => ({ default: WorkshopGame })))

export default function SceneRoute({ avatar, onWallet }: { avatar: Avatar; onWallet: () => void }) {
  const { sceneId = '' } = useParams()
  return <SceneView key={sceneId} id={sceneId} avatar={avatar} onWallet={onWallet} />
}

function SceneView({ id, avatar, onWallet }: { id: string; avatar: Avatar; onWallet: () => void }) {
  const remote = useResource<Scene>('/scenes/' + encodeURIComponent(id))
  const [saved, setSaved] = useState<Scene>()
  const [panel, setPanel] = useState<{ action: Interaction; tile: Tile }>()
  const [editing, setEditing] = useState(false)
  const navigate = useNavigate()
  const scene = saved ?? remote.data
  if (!scene) return <Status error={remote.error} retry={remote.reload} />
  const workshop = id === 'hai-ninh-workshop'
  return <section className="stack">
    <div className="section-header"><div><p className="eyebrow">Không gian tương tác</p><h1>{workshop ? 'Xưởng Hải Ninh' : 'Mặt bằng của bạn'}</h1></div>
      <Link className="button" to="/">Về bản đồ</Link></div>
    <div className="panel scene-panel">
      <Suspense fallback={<Status />}>
        <Game scene={scene} avatar={avatar} onInteract={(action, tile) => {
          if (action === 'shop') navigate('/business')
          else setPanel({ action, tile })
        }} />
      </Suspense>
    </div>
    {panel && <div className="stack" aria-label="Tương tác trong xưởng">
      <button className="fit" onClick={() => setPanel(undefined)}>Đóng tương tác</button>
      {panel.action === 'lesson' ? <Lesson scene={id} tile={panel.tile} onWallet={onWallet} /> : <Production onWallet={onWallet} />}
    </div>}
    {!workshop && <><button className="fit" onClick={() => setEditing(!editing)}>{editing ? 'Ẩn trình bố trí' : 'Sửa bố cục mặt bằng'}</button>
      {editing && <LayoutEditor key={scene.version} scene={scene} onSave={(layout) => { setSaved(layout); setEditing(false) }} />}</>}
  </section>
}
