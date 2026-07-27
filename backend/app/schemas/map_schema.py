from typing import Literal

from pydantic import BaseModel, ConfigDict, Field


VehicleType = Literal["shuttle", "ctu", "conveyor", "manual"]
EdgeLayer = Literal["ground", "upper", "lower", "none"]
EdgeDirection = Literal["one_way", "bidirectional"]
ResourceStatus = Literal["idle", "occupied", "blocked", "maintenance"]


class FlexibleModel(BaseModel):
    model_config = ConfigDict(extra="allow")


class MapMeta(FlexibleModel):
    map_id: str
    name: str
    version: str
    width: int
    height: int
    description: str
    coordinate_system: str
    is_demo_data: bool


class ZoneStyle(FlexibleModel):
    fill: str
    stroke: str
    opacity: float = Field(ge=0, le=1)


class Zone(FlexibleModel):
    id: str
    name: str
    type: str
    x: float
    y: float
    width: float
    height: float
    style: ZoneStyle
    description: str


class VisualBlock(FlexibleModel):
    id: str
    type: str
    name: str
    x: float
    y: float
    width: float
    height: float
    fill: str
    stroke: str
    opacity: float = Field(ge=0, le=1)
    layer: str
    participates_in_simulation: bool


class TopologyNode(FlexibleModel):
    id: str
    name: str
    type: str
    x: float
    y: float
    zone_id: str
    allowed_vehicle_types: list[VehicleType]
    participates_in_simulation: bool
    capacity: int = Field(ge=1)
    status: ResourceStatus
    deadlock_relevant: bool


class TopologyEdge(FlexibleModel):
    id: str
    source: str
    target: str
    type: str
    direction: EdgeDirection
    distance: float = Field(gt=0)
    capacity: int = Field(ge=1)
    speed_limit: float = Field(gt=0)
    allowed_vehicle_types: list[VehicleType]
    layer: EdgeLayer
    flow_type: str
    participates_in_simulation: bool
    deadlock_relevant: bool


class Device(FlexibleModel):
    id: str
    name: str
    type: str
    x: float
    y: float
    zone_id: str
    status: str
    current_task_id: str | None = None
    allowed_zone_ids: list[str]


class SimulationResource(FlexibleModel):
    id: str
    name: str
    type: str
    related_object_id: str
    capacity: int = Field(ge=1)
    current_occupancy: int = Field(ge=0)
    zone_id: str
    deadlock_relevant: bool


class Layer(FlexibleModel):
    id: str
    name: str
    visible_by_default: bool
    debug_only: bool
    z_index: int


class WarehouseMap(FlexibleModel):
    meta: MapMeta
    zones: list[Zone]
    visual_blocks: list[VisualBlock]
    topology_nodes: list[TopologyNode]
    topology_edges: list[TopologyEdge]
    devices: list[Device]
    simulation_resources: list[SimulationResource]
    layers: list[Layer]


class MapSummary(FlexibleModel):
    map_id: str
    map_name: str
    version: str
    width: int
    height: int
    zone_count: int
    visual_block_count: int
    topology_node_count: int
    topology_edge_count: int
    device_count: int
    resource_count: int
    simulation_resource_count: int
    layer_count: int
    shuttle_storage_goods_count: int
    shuttle_route_count: int
    shuttle_travel_route_count: int
    shuttle_lift_route_count: int
    shuttle_total_route_count: int
    shuttle_deadlock_resource_count: int
    ctu_rack_count: int
    ctu_route_count: int
    ctu_travel_route_count: int
    ctu_deadlock_resource_count: int
    conveyor_upper_count: int
    conveyor_lower_count: int
    conveyor_branch_count: int
    conveyor_resource_count: int
    double_layer_conveyor_resource_count: int
    deadlock_relevant_node_count: int
    deadlock_relevant_edge_count: int
    deadlock_relevant_resource_count: int
    is_demo_data: bool
