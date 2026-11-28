import { useState } from 'react'
import { signIn } from '../api/client'
import { useMutation } from '../app/hooks'
import { ErrorMessage } from '../components/Status'

export function Auth() {
  const [mode, setMode] = useState<'login' | 'register'>('login')
  const change = useMutation()
  return <main className="auth">
    <section className="auth-intro">
      <p className="eyebrow">Game mô phỏng kinh doanh</p>
      <h1>Việt Du Ký</h1>
      <p>Ghé Hải Ninh, học nghề làm khoai gieo và mở cửa hàng đầu tiên của bạn.</p>
      <div className="auth-landscape" aria-hidden="true"><i /><span /><b /></div>
    </section>
    <section className="panel auth-card">
      <div className="row" aria-label="Tài khoản">
        <button aria-pressed={mode === 'login'} onClick={() => setMode('login')}>Đăng nhập</button>
        <button aria-pressed={mode === 'register'} onClick={() => setMode('register')}>Đăng ký</button>
      </div>
      <h2>{mode === 'login' ? 'Tiếp tục hành trình' : 'Tạo nhân vật'}</h2>
      <form key={mode} className="stack" onSubmit={(event) => {
        event.preventDefault()
        const fields = new FormData(event.currentTarget)
        const credentials = Object.fromEntries(Array.from(fields, ([key, value]) => [key, String(value)]))
        void change.run(() => signIn(mode, credentials))
      }}>
        <label>Tên đăng nhập<input name="username" autoComplete="username" pattern="[a-z0-9_]{3,32}" required placeholder="Chữ thường, số hoặc dấu _" /></label>
        {mode === 'register' && <label>Tên nhân vật<input name="display_name" minLength={2} maxLength={48} required /></label>}
        <label>Mật khẩu<input name="password" type="password" autoComplete={mode === 'login' ? 'current-password' : 'new-password'} minLength={12} maxLength={128} required /></label>
        <ErrorMessage error={change.error} />
        <button className="primary" disabled={change.busy}>{mode === 'login' ? 'Vào game' : 'Nhận đất khởi nghiệp'}</button>
      </form>
    </section>
  </main>
}
