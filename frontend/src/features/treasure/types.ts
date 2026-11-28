import type { Scene } from '../../types/game'

export type ChestShop = {
  shop_id: string; name: string; location_id: string; lng: number; lat: number
  remaining_claims: number; resets_at: string | null; claimed: boolean; own_store: boolean
}
export type ChestStatus = {
  id: string; shop_id: string; name: string; location_id: string
  starts_at: string; resets_at: string; server_time: string
  remaining_claims: number; claimed: boolean; visited: boolean; own_store: boolean; reward: number | null
  verified_business?: { name: string; address: string | null; lng: number | null; lat: number | null }
}
export type ChestVisit = { scene: Scene; name: string; chest: ChestStatus }
export type ChestResult = { chest_id: string; amount: number; remaining_claims: number; resets_at: string }
export type ChestHistoryItem = { chest_id: string; shop_id: string; store_name: string; amount: number; claimed_at: string }

