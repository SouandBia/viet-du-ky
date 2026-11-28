import { useState } from 'react'
import { save } from '../api/client'
import { useMutation } from '../app/hooks'
import { ErrorMessage } from '../components/Status'
import type { Scene, SceneObject } from '../types/game'

const assets = { crate: 'Thùng khoai', planter: 'Chậu cây', bench: 'Ghế gỗ', counter: 'Quầy hàng', dryer: 'Giàn phơi' }

export function LayoutEditor({ scene, endpoint = '/scenes/' + scene.id, onSave }: { scene: Scene; endpoint?: string; onSave: (scene: Scene) => void }) {
  const [objects, setObjects] = useState(scene.objects)
  const [asset, setAsset] = useState<keyof typeof assets>('crate')
  const update = useMutation()
  function patch(id: string, values: Partial<SceneObject>) {
    setObjects((items) => items.map((item) => item.id === id ? { ...item, ...values } : item))
  }
  return <section className="panel stack">
    <h2>Bố trí mặt bằng</h2>
    <p>Đặt đồ theo ô x/y. Lối vào ở ô {scene.entrance.join(', ')}.</p>
    <form className="stack" onSubmit={(event) => {
      event.preventDefault()
      void update.run(async () => {
        const layout = await save<Scene>(endpoint, {
          schema_version: 1, version: scene.version,
          objects: objects.map(({ id, asset_id, x, y, rotation }) => ({ id, asset_id, x, y, rotation })),
        })
        onSave(layout)
      })
    }}>
      {objects.map((item) => <div className="edit-row" key={item.id}>
        <strong>{assets[item.asset_id as keyof typeof assets]}</strong>
        <label>X<input type="number" min={1} max={scene.width - 2} value={item.x} onChange={(event) => patch(item.id, { x: event.target.valueAsNumber })} required /></label>
        <label>Y<input type="number" min={1} max={scene.height - 2} value={item.y} onChange={(event) => patch(item.id, { y: event.target.valueAsNumber })} required /></label>
        <button type="button" onClick={() => patch(item.id, { rotation: (item.rotation + 90) % 360 })}>Xoay {item.rotation}°</button>
        <button type="button" onClick={() => setObjects((items) => items.filter(({ id }) => id !== item.id))}>Bỏ</button>
      </div>)}
      <div className="row">
        <select aria-label="Đồ trang trí" value={asset} onChange={(event) => setAsset(event.target.value as keyof typeof assets)}>
          {Object.entries(assets).map(([id, name]) => <option key={id} value={id}>{name}</option>)}
        </select>
        <button type="button" disabled={objects.length >= 30} onClick={() => {
          setObjects([...objects, { id: crypto.randomUUID().slice(0, 12), asset_id: asset, x: 5, y: 5, rotation: 0, width: 1, height: 1, collision: true, interaction: null }])
        }}>Thêm đồ</button>
        <button className="primary" disabled={update.busy}>Lưu bố cục</button>
      </div>
      <ErrorMessage error={update.error} />
    </form>
  </section>
}
