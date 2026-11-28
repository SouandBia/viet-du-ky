export function Status({ error, retry }: { error?: string; retry?: () => void }) {
  return error
    ? <div className="notice"><p role="alert">{error}</p>{retry && <button onClick={retry}>Thử lại</button>}</div>
    : <p className="notice" role="status">Đang tải…</p>
}

export function ErrorMessage({ error }: { error: string }) {
  return error ? <p className="notice" role="alert">{error}</p> : null
}

export const xu = (amount: number) => new Intl.NumberFormat('vi-VN').format(amount) + ' xu'
export const percent = (value: number) => new Intl.NumberFormat('vi-VN', { style: 'percent', maximumFractionDigits: 1 }).format(value)
export const when = (date: string) => new Intl.DateTimeFormat('vi-VN', { dateStyle: 'short', timeStyle: 'short', timeZone: 'Asia/Ho_Chi_Minh' }).format(new Date(date))
