import axios from 'axios'
import { create } from 'zustand'

const api = axios.create({
  baseURL: import.meta.env.VITE_API_BASE_URL || '/api/v1',
  withCredentials: true,
  timeout: 8000,
})

type Session = { access_token: string }
type Identity = { token: string | null; setToken: (token: string | null) => void }
export const useSession = create<Identity>((set) => ({
  token: null,
  setToken: (token) => set({ token }),
}))
let refreshing: Promise<string> | undefined

export function refresh() {
  refreshing ??= api.post<Session>('/auth/refresh')
    .then(({ data }) => {
      useSession.getState().setToken(data.access_token)
      return data.access_token
    })
    .catch((error) => {
      useSession.getState().setToken(null)
      throw error
    })
    .finally(() => { refreshing = undefined })
  return refreshing
}

api.interceptors.request.use((config) => {
  const token = useSession.getState().token
  if (token) config.headers.Authorization = 'Bearer ' + token
  return config
})

api.interceptors.response.use((response) => response, async (error) => {
  const config = error.config
  if (!config || error.response?.status !== 401 || config.url?.startsWith('/auth/') || config.retried) {
    throw error
  }
  config.retried = true
  await refresh()
  return api(config)
})

export async function read<T>(path: string) { return (await api.get<T>(path)).data }
export async function save<T>(path: string, data: unknown) { return (await api.put<T>(path, data)).data }
export async function send<T>(path: string, data?: unknown, headers: Record<string, string> = {}) {
  return (await api.post<T>(path, data, { headers: { 'Idempotency-Key': crypto.randomUUID(), ...headers } })).data
}
export async function remove(path: string) { await api.delete(path) }

export async function signIn(mode: 'register' | 'login', credentials: Record<string, string>) {
  const { data } = await api.post<Session>('/auth/' + mode, credentials)
  useSession.getState().setToken(data.access_token)
}
export async function signOut() {
  await api.post('/auth/logout')
  useSession.getState().setToken(null)
}

const messages: Record<string, string> = {
  username_taken: 'Tên đăng nhập đã được sử dụng.',
  invalid_credentials: 'Tên đăng nhập hoặc mật khẩu chưa đúng.',
  insufficient_xu: 'Bạn chưa có đủ xu.',
  land_forbidden: 'Lô này chưa đủ điều kiện cho thuê.',
  land_unavailable: 'Lô này đang có người thuê.',
  lease_limit: 'Bạn đã đạt giới hạn thuê thêm ba lô.',
  lease_not_found: 'Không tìm thấy hợp đồng còn hiệu lực.',
  recipe_locked: 'Hoàn thành tám bài học với nghệ nhân để mở khóa công thức.',
  wrong_lesson_answer: 'Thử lại sau khi đọc hướng dẫn của nghệ nhân.',
  insufficient_stock: 'Bạn cần ít nhất hai củ khoai để làm một mẻ.',
  already_claimed: 'Mẻ này đã được thu hoạch.',
  batch_pending: 'Hãy hoàn thành mẻ đang làm.',
  batch_not_ready: 'Mẻ chưa đủ thời gian xử lý.',
  recovery_unavailable: 'Gói khoai hỗ trợ dành cho người có dưới 6 xu, kho trống và không có mẻ đang làm.',
  recovery_daily_limit: 'Bạn đã nhận khoai hỗ trợ hôm nay.',
  scene_version_conflict: 'Bố cục đã thay đổi. Hãy tải lại xưởng trước khi sửa tiếp.',
  treasure_already_claimed: 'Bạn đã mở rương này trong chu kỳ hiện tại.',
  treasure_cycle_changed: 'Đã sang chu kỳ mới. Hãy ghé lại cửa hàng.',
  treasure_visit_required: 'Hãy ghé cửa hàng trong game trước khi mở rương.',
  treasure_exhausted: 'Rương đã hết lượt.',
  treasure_daily_limit: 'Bạn đã đạt giới hạn mở rương hôm nay.',
  treasure_global_limit: 'Đã hết quỹ phát xu hôm nay. Quỹ làm mới lúc 00:00 giờ Việt Nam.',
  treasure_own_store: 'Bạn chỉ có thể mở rương tại cửa hàng khác.',
  treasure_temporarily_unavailable: 'Dịch vụ mở rương đang gián đoạn. Hãy thử lại.',
  listing_not_found: 'Cửa hàng hiện chưa mở cho khách tham quan.',
  verified_venue_exists: 'Mã địa điểm đã được duyệt cho một hồ sơ khác.',
  registry_key_required: 'Nhập mã định danh địa điểm kinh doanh từ hồ sơ chính thức.',
  verification_property_changed: 'Cửa hàng đã chuyển mặt bằng. Cần gửi lại hồ sơ.',
  rate_limited: 'Bạn đã thử nhiều lần. Hãy đợi một phút.',
  auth_temporarily_unavailable: 'Dịch vụ đăng nhập đang gián đoạn. Vui lòng thử lại.',
}

export function explain(error: unknown) {
  if (!axios.isAxiosError(error)) return 'Có lỗi xảy ra. Hãy thử lại.'
  if (!error.response) return 'Mất kết nối với máy chủ. Hãy thử lại.'
  const detail = error.response.data?.detail
  if (typeof detail === 'string' && messages[detail]) return messages[detail]
  if (error.response.status === 422) return 'Hãy kiểm tra lại dữ liệu. Vị trí đồ vật phải nằm trong xưởng và lối vào phải thông thoáng.'
  return 'Thao tác chưa thực hiện được. Hãy tải lại và thử lại.'
}
