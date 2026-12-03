/** 海洋监测数据看板、赤潮预警、站点地图等前端组件的类型定义 */

/** 业务模块配置：工作台按此渲染字段、状态与可执行操作 */
export type ModuleMeta = {
  key: string
  name: string
  entity: string
  desc: string
  fields: string[]
  statuses: string[]
  actions: string[]
  hold: unknown
  actionTargets: Record<string, string>
  metrics: string[]
}

/** 业务记录行：模块字段为中文键，另带状态与跨模块链接等附加键 */
export type EntryRow = {
  id: number | string
  status?: string
  pending?: boolean
  abnormal?: boolean
  [key: string]: unknown
}

export type ActionResult = {
  ok: boolean
  message: string
  entry?: EntryRow | null
}

export type PageResult = {
  items: EntryRow[]
  total: number
  page: number
  size: number
}

export type OverviewResult = {
  cards: { label: string; value: number }[]
  modules: { name: string; created: number; pending: number; abnormal: number }[]
}

export type DashboardData = {
  system: string
  version: string
  modules: number
  stations: number
  active_stations: number
  total_records: number
  red_tide_active: number
  deployed_equipment: number
  published_assessments: number
  active_voyages: number
  data_chains: Record<string, boolean>
  generated_at: string
}

export type StationMapData = {
  stations: StationMapItem[]
  total: number
}

export type StationMapItem = {
  station_id: number
  station_name: string
  station_code: string
  sea_area: string
  coords: string
  station_type: string
  status: string
  water_quality: number
  nutrient: number
  current: number
  meteo: number
  equipment: number
  plankton: number
  benthos: number
  sediment: number
  red_tide_risk: boolean
  data_completeness: string
}

export type RedTidePanelData = {
  active_count: number
  total_alerts: number
  risk_areas: RedTideArea[]
  overall_risk: string
}

export type RedTideArea = {
  area: string
  species: string
  density: string
  area_km2: string
  days: string
  quality_records: number
  nutrient_records: number
  severity: string
}

export type ChainData = {
  station: string
  quality_records: number
  nutrient_records: number
  red_tide_alerts: number
  risk_level: string
}

export type BioChainData = {
  area: string
  plankton: number
  benthos: number
  sediment: number
  biodiversity: number
  assessment: number
  avg_shannon: number
  health: string
}

export type HealthIndex = {
  station: string
  total_score: number
  grade: string
  breakdown: {
    water_quality: number
    nutrient: number
    biology: number
    pollution: number
  }
  data_records: number
}

export type OutlierData = {
  total_abnormal: number
  total_pending: number
  module_details: Record<string, {
    total: number
    abnormal: number
    pending: number
    anomaly_rate: string
  }>
  system_status: string
}

export type BiodiversityHotspot = {
  area: string
  shannon: number
  simpson: number
  species_count: number
  status: string
  plankton_records: number
  benthos_records: number
  health_score: number
  grade: string
}

export type PollutionRisk = {
  area: string
  pollution_types: string[]
  confirmed: number
  pending: number
  quality_records: number
  nutrient_records: number
  risk_level: string
}

export type EquipmentStatus = {
  total_equipment: number
  deployed: number
  with_calibration: number
  without_calibration: number
  calibration_coverage: string
  by_type: Record<string, number>
  calibration_summary: Record<string, number>
  equipment_list: {
    equipment_id: string
    type: string
    station: string
    status: string
    calibrations: number
    quality_data: number
    nutrient_data: number
    last_calibration?: string
  }[]
}

export type DependencyMap = {
  modules: string[]
  total_modules: number
  dependencies: Record<string, {
    provides_to: string[]
    depends_on: string[]
    role: string
  }>
}