import type { FeatureCollection, Point, Polygon } from 'geojson'

export type Avatar = 'jade' | 'clay' | 'indigo'
export type Player = { id: string; username: string; display_name: string; role: string; balance: number; avatar: Avatar }
export type Location = { id: string; name: string; scene_id: string; source: string }
export type Plot = { id: string; label: string; location_id: string; kind: string; rent: number; eligible: boolean; occupied: boolean; mine: boolean; expires_at: string | null }
export type World = {
  locations: FeatureCollection<Point, Location>
  properties: FeatureCollection<Polygon, Plot>
  protected: FeatureCollection<Polygon, { id: string; label: string }>
}
export type SceneObject = {
  id: string; asset_id: string; x: number; y: number; rotation: number
  width: number; height: number; collision: boolean; interaction: 'lesson' | 'shop' | 'production' | null
}
export type Scene = {
  id: string; schema_version: 1; version: number; width: number; height: number; entrance: [number, number]
  objects: SceneObject[]
}
export type Lesson = { title: string; lesson: string; choices: string[] }
export type Batch = { id: string; heat: number; minutes: number; ready_at: string }
export type Career = { step: number; xp: number; unlocked: boolean; lessons: Lesson[]; batch: Batch | null }
export type Stock = { kind: string; quantity: number; value_xu: number }
export type Ledger = { amount: number; source: string; reference: string; recorded_at: string }
export type Shop = { name: string; property_id: string; price: number; is_open: boolean; active_property: boolean; trained_staff: boolean; registered_at: string }
export type Metrics = { potential: number; visits: number; purchases: number; conversion: number; revenue: number; cogs: number; materials: number; operating: number; marketing: number; gross: number; net: number; average_order: number; satisfaction: number; return_rate: number; reasons: { reason: string; total: number }[] }
export type Business = { shop: Shop | null; metrics: Metrics }
