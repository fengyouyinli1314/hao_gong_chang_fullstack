export type DisplayMode = 'demo' | 'debug'
export type VehicleType = 'shuttle' | 'ctu' | 'conveyor' | 'manual'
export type EdgeLayer = 'ground' | 'upper' | 'lower' | 'none'
export type EdgeDirection = 'one_way' | 'bidirectional'

export interface MapMeta {
  map_id: string
  name: string
  version: string
  width: number
  height: number
  description: string
  coordinate_system: string
  is_demo_data: boolean
}

export interface ZoneStyle {
  fill: string
  stroke: string
  opacity: number
}

export interface Zone {
  id: string
  name: string
  type: string
  x: number
  y: number
  width: number
  height: number
  style: ZoneStyle
  description: string
}

export interface VisualBlock {
  id: string
  type: string
  name: string
  x: number
  y: number
  width: number
  height: number
  fill: string
  stroke: string
  opacity: number
  layer: string
  participates_in_simulation: boolean
  zone_id?: string
}

export interface TopologyNode {
  id: string
  name: string
  type: string
  x: number
  y: number
  zone_id: string
  allowed_vehicle_types: VehicleType[]
  participates_in_simulation: boolean
  capacity: number
  status: string
  deadlock_relevant: boolean
}

export interface TopologyEdge {
  id: string
  source: string
  target: string
  type: string
  direction: EdgeDirection
  distance: number
  capacity: number
  speed_limit: number
  allowed_vehicle_types: VehicleType[]
  layer: EdgeLayer
  flow_type: string
  participates_in_simulation: boolean
  deadlock_relevant: boolean
}

export interface Device {
  id: string
  name: string
  type: string
  x: number
  y: number
  zone_id: string
  status: string
  current_task_id: string | null
  allowed_zone_ids: string[]
}

export interface SimulationResource {
  id: string
  name: string
  type: string
  related_object_id: string
  capacity: number
  current_occupancy: number
  zone_id: string
  deadlock_relevant: boolean
}

export interface LayerConfig {
  id: string
  name: string
  visible_by_default: boolean
  debug_only: boolean
  z_index: number
}

export interface WarehouseMap {
  meta: MapMeta
  zones: Zone[]
  visual_blocks: VisualBlock[]
  topology_nodes: TopologyNode[]
  topology_edges: TopologyEdge[]
  devices: Device[]
  simulation_resources: SimulationResource[]
  layers: LayerConfig[]
}

export interface MapSummary {
  map_id: string
  map_name: string
  version: string
  width: number
  height: number
  zone_count: number
  visual_block_count: number
  topology_node_count: number
  topology_edge_count: number
  device_count: number
  resource_count: number
  simulation_resource_count: number
  layer_count: number
  shuttle_storage_goods_count: number
  shuttle_route_count: number
  shuttle_travel_route_count: number
  shuttle_lift_route_count: number
  shuttle_total_route_count: number
  shuttle_deadlock_resource_count: number
  ctu_rack_count: number
  ctu_route_count: number
  ctu_travel_route_count: number
  ctu_deadlock_resource_count: number
  conveyor_upper_count: number
  conveyor_lower_count: number
  conveyor_branch_count: number
  conveyor_resource_count: number
  double_layer_conveyor_resource_count: number
  deadlock_relevant_node_count: number
  deadlock_relevant_edge_count: number
  deadlock_relevant_resource_count: number
  is_demo_data: boolean
}

export interface SelectedMapObject {
  id: string
  name: string
  type: string
  category: 'zone' | 'visual_block' | 'topology_node' | 'topology_edge'
  details: Record<string, string | number | boolean | string[] | null>
}
