import { useEffect, useRef, useState } from 'react'
import { Link, useNavigate, useSearchParams } from 'react-router-dom'
import maplibregl, { type StyleSpecification } from 'maplibre-gl'
import 'maplibre-gl/dist/maplibre-gl.css'
import { send } from '../api/client'
import { useMutation, useResource } from '../app/hooks'
import { ErrorMessage, Status, when, xu } from '../components/Status'
import type { World } from '../types/game'
import type { ChestShop } from '../features/treasure/types'

const style: StyleSpecification = {
  version: 8,
  sources: {},
  layers: [{ id: 'paper', type: 'background', paint: { 'background-color': '#d3dfc4' } }],
}

export function WorldMap({ onWallet, treasureEnabled }: { onWallet: () => void; treasureEnabled: boolean }) {
  const world = useResource<World>('/world')
  const navigate = useNavigate()
  const [searchParams] = useSearchParams()
  const [location, setLocation] = useState(() => searchParams.get('location') ?? undefined)
  const [page, setPage] = useState<{ location: string; cursors: string[] }>()
  const cursors = page?.location === location ? (page?.cursors ?? []) : []
  const cursor = cursors[cursors.length - 1]
  const stores = useResource<ChestShop[]>(treasureEnabled && location
    ? '/treasure/shops?available_only=false&location_id=' + encodeURIComponent(location) + (cursor ? '&after=' + cursor : '')
    : null)
  const visibleStores = stores.data
  const [mapError, setMapError] = useState(false)
  const [search, setSearch] = useState('')
  const display = useRef<HTMLDivElement>(null)
  const map = useRef<maplibregl.Map | null>(null)
  const change = useMutation(() => { world.reload(); onWallet() })
  const worldData = world.data
  const selected = worldData?.locations.features.find((point) => point.properties.id === location)
  useEffect(() => {
    if (!worldData || !display.current) return
    let instance: maplibregl.Map
    try {
      instance = new maplibregl.Map({ container: display.current, style, center: [106.72, 17.31], zoom: 5, attributionControl: false })
    } catch { setMapError(true); return }
    map.current = instance
    instance.addControl(new maplibregl.NavigationControl({ showCompass: false }), 'top-right')
    instance.on('load', () => {
      instance.addSource('properties', { type: 'geojson', data: worldData.properties })
      instance.addSource('protected', { type: 'geojson', data: worldData.protected })
      instance.addLayer({ id: 'plots', type: 'fill', source: 'properties', paint: {
        'fill-color': ['case', ['get', 'mine'], '#00785b', ['get', 'eligible'], '#95672e', '#5d665c'],
        'fill-opacity': 0.75, 'fill-outline-color': '#243831',
      } })
      instance.addLayer({ id: 'restricted', type: 'fill', source: 'protected', paint: {
        'fill-color': '#b24a31', 'fill-opacity': 0.7, 'fill-outline-color': '#863220',
      } })
    })
    const markers = worldData.locations.features.map(({ properties, geometry }) => {
      const pin = document.createElement('button')
      pin.className = 'pin'
      pin.textContent = properties.name
      pin.addEventListener('click', () => setLocation(properties.id))
      return new maplibregl.Marker({ element: pin }).setLngLat(geometry.coordinates as [number, number]).addTo(instance)
    })
    return () => { markers.forEach((marker) => marker.remove()); instance.remove(); map.current = null }
  }, [worldData])
  useEffect(() => {
    if (selected) map.current?.jumpTo({ center: selected.geometry.coordinates as [number, number], zoom: 11.5 })
    else map.current?.jumpTo({ center: [106.72, 17.31], zoom: 5 })
  }, [selected])
  useEffect(() => {
    const scene = map.current
    if (!scene || !location || !visibleStores) return
    const markers = visibleStores.map((store) => {
      const pin = document.createElement('button')
      pin.className = 'pin treasure-pin'
      pin.textContent = store.name
      pin.setAttribute('aria-label', 'Ghé ' + store.name)
      pin.addEventListener('click', () => navigate('/treasure/' + store.shop_id))
      return new maplibregl.Marker({ element: pin }).setLngLat([store.lng, store.lat]).addTo(scene)
    })
    return () => markers.forEach((marker) => marker.remove())
  }, [visibleStores, location, worldData, navigate])
  if (!worldData) return <Status error={world.error} retry={world.reload} />
  const normalize = (value: string) => value.normalize('NFD').replace(/\p{Diacritic}/gu, '').toLowerCase()
  const locations = worldData.locations.features.filter(({ properties }) =>
    normalize(properties.name).includes(normalize(search)))
  return <section>
    <div className="section-header"><div><p className="eyebrow">Bản đồ khám phá</p>
      <h1>{selected ? selected.properties.name : 'Chọn điểm đến'}</h1></div>
      {selected && <button onClick={() => setLocation(undefined)}>Về bản đồ quốc gia</button>}
    </div>
    <div className="map-grid">
      <div className="panel map-panel">
        <div ref={display} className="map" aria-label="Bản đồ Việt Du Ký" />
        <p className="map-caption">{mapError ? 'Không thể hiển thị bản đồ. Bạn vẫn có thể chọn địa điểm từ danh sách.' : 'Dữ liệu bản đồ minh họa • WGS84'}</p>
      </div>
      <aside className="panel stack">
        {selected ? <>
          <h2>Làng nghề khoai gieo</h2>
          <p>Nội dung thử nghiệm về nghề làm khoai gieo tại Hải Ninh.</p>
          <Link className="button primary" to={'/scene/' + selected.properties.scene_id}>Vào xưởng Hải Ninh</Link>
          {treasureEnabled && <section className="stack" aria-label="Cửa hàng có rương">
            <h2>Săn rương kho báu</h2>
            {!visibleStores ? <Status error={stores.error} retry={stores.reload} /> : visibleStores.length === 0 ? <p>Chưa có cửa hàng để ghé.</p> :
              visibleStores.map((store) => <div className="plot" key={store.shop_id}>
                <Link to={'/treasure/' + store.shop_id}>Ghé {store.name}</Link>
                <small>{store.own_store ? 'Cửa hàng của bạn' : store.claimed ? 'Bạn đã mở rương' : store.remaining_claims ? store.remaining_claims + ' lượt mở còn lại' : 'Rương đã hết lượt'}</small>
                {store.resets_at && <small>Chu kỳ mới {when(store.resets_at)}</small>}
              </div>)}
            <div className="row">
              {cursors.length > 0 && <button onClick={() => setPage({ location: location!, cursors: cursors.slice(0, -1) })}>Trang trước</button>}
              {visibleStores?.length === 50 && <button onClick={() => setPage({ location: location!, cursors: [...cursors, visibleStores[49].shop_id] })}>Trang sau</button>}
            </div>
          </section>}
          <h2>Mặt bằng trong game</h2>
          <ErrorMessage error={change.error} />
          {worldData.properties.features.filter(({ properties }) => properties.location_id === location)
            .map(({ properties: plot }) => <div className="plot" key={plot.id}>
              <strong>{plot.label}</strong>
              <small>{plot.expires_at ? 'Hết hạn ' + when(plot.expires_at) : plot.mine ? 'Của bạn' : plot.occupied ? 'Đang có người thuê' : plot.eligible ? xu(plot.rent) + ' / 7 ngày' : 'Chưa cho thuê'}</small>
              {plot.mine && <Link to={'/scene/' + plot.id}>Vào mặt bằng</Link>}
              {plot.eligible && (plot.mine || !plot.occupied) && <button disabled={change.busy}
                onClick={() => void change.run(() => send('/land/' + (plot.mine ? 'renew' : 'lease'), { property_id: plot.id }))}>
                {plot.mine ? 'Gia hạn' : 'Thuê mặt bằng'}
              </button>}
            </div>)}
        </> : <>
          <label>Tìm địa phương<input value={search} onChange={(event) => setSearch(event.target.value)} /></label>
          {locations.length === 0 && <p>Chưa tìm thấy địa phương.</p>}
          {locations.map(({ properties }) => <button className="place" key={properties.id}
            onClick={() => setLocation(properties.id)}>{properties.name}<span>Khoai gieo →</span></button>)}
        </>}
      </aside>
    </div>
  </section>
}
