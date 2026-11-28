import { lazy, Suspense, useEffect, useState } from 'react'
import { createRoot } from 'react-dom/client'
import { BrowserRouter, Navigate, NavLink, Route, Routes } from 'react-router-dom'
import { refresh, signOut, useSession } from './api/client'
import { useMutation, useResource } from './app/hooks'
import { ErrorMessage, Status, xu } from './components/Status'
import { Admin, type Features } from './features/Admin'
import { Community, Drafts, Payments } from './features/Extensions'
import { Auth } from './features/Auth'
import { Business } from './features/Business'
import { Production } from './features/Career'
import { Profile } from './features/Profile'
import type { Player } from './types/game'
import './style.css'

const WorldMap = lazy(() => import('./map/WorldMap').then(({ WorldMap }) => ({ default: WorldMap })))
const SceneRoute = lazy(() => import('./features/SceneRoute'))
const TreasureVisit = lazy(() => import('./features/treasure/TreasureVisit'))

function Traveler() {
  const player = useResource<Player>('/me')
  const features = useResource<Features>('/features')
  const mode = features.data
  const logout = useMutation()
  if (!player.data) return <main className="shell"><Status error={player.error} retry={player.reload} /></main>
  return <>
    <header className="topbar">
      <div className="bar-inner">
        <NavLink className="identity" to="/"><span aria-hidden="true">◆</span> Việt Du Ký</NavLink>
        <nav aria-label="Điều hướng">
          <NavLink to="/" end>Bản đồ</NavLink>
          <NavLink to="/production">Kho và nghề</NavLink>
          <NavLink to="/business">Cửa hàng</NavLink>
          <NavLink to="/profile">Nhân vật</NavLink>
          {mode?.ai_scene && <NavLink to="/ai-scenes">Không gian từ ảnh</NavLink>}
          {mode?.community && <NavLink to="/community">Cộng đồng</NavLink>}
          {mode?.payment && <NavLink to="/payments">Gói xu demo</NavLink>}
          {player.data.role === 'admin' && <NavLink to="/admin">Quản trị</NavLink>}
        </nav>
        <div className="row"><span className="wallet" data-testid="wallet">{xu(player.data.balance)}</span>
          <button disabled={logout.busy} onClick={() => void logout.run(signOut)}>Đăng xuất</button></div>
      </div>
      <ErrorMessage error={logout.error} />
    </header>
    <main className="shell">
      <Suspense fallback={<Status />}>
        <Routes>
          <Route path="/" element={<WorldMap onWallet={player.reload} treasureEnabled={mode?.treasure ?? false} />} />
          <Route path="/treasure/:shopId" element={mode?.treasure ? <TreasureVisit avatar={player.data.avatar} onWallet={player.reload} /> : mode ? <Navigate to="/" replace /> : <Status error={features.error} retry={features.reload} />} />
          <Route path="/scene/:sceneId" element={<SceneRoute avatar={player.data.avatar} onWallet={player.reload} />} />
          <Route path="/production" element={<><div className="section-header"><h1>Nghề khoai gieo</h1></div><Production onWallet={player.reload} /></>} />
          <Route path="/business" element={<Business onWallet={player.reload} />} />
          <Route path="/profile" element={<Profile player={player.data} onReload={player.reload} />} />
          <Route path="/ai-scenes" element={mode?.ai_scene ? <Drafts /> : <Status error={features.error ?? (mode ? 'Tính năng này đang tắt.' : undefined)} retry={features.error ? features.reload : undefined} />} />
          <Route path="/community" element={mode?.community ? <Community avatar={player.data.avatar} /> : <Status error={features.error ?? (mode ? 'Tính năng này đang tắt.' : undefined)} retry={features.error ? features.reload : undefined} />} />
          <Route path="/payments" element={mode?.payment ? <Payments onWallet={player.reload} /> : <Status error={features.error ?? (mode ? 'Tính năng này đang tắt.' : undefined)} retry={features.error ? features.reload : undefined} />} />
          <Route path="/admin" element={player.data.role === 'admin' ? <Admin mode={mode} /> : <Navigate to="/" replace />} />
          <Route path="*" element={<Navigate to="/" replace />} />
        </Routes>
      </Suspense>
    </main>
  </>
}

function App() {
  const token = useSession((state) => state.token)
  const [booting, setBooting] = useState(true)
  useEffect(() => { void refresh().catch(() => undefined).finally(() => setBooting(false)) }, [])
  if (booting) return <main className="shell"><Status /></main>
  return token ? <Traveler /> : <Auth />
}

createRoot(document.getElementById('root')!).render(<BrowserRouter><App /></BrowserRouter>)
