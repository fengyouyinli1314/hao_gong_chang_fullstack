from pathlib import Path
from typing import Any

from app.repositories.json_repository import read_json_file
from app.schemas.map_schema import MapSummary, WarehouseMap


def get_project_root() -> Path:
    return Path(__file__).resolve().parents[3]


def get_map_file_path() -> Path:
    return get_project_root() / "data" / "maps" / "cad_map_v3.json"


def validate_map_data(payload: dict[str, Any]) -> WarehouseMap:
    return WarehouseMap.model_validate(payload)


def load_current_map() -> WarehouseMap:
    map_path = get_map_file_path()
    payload = read_json_file(map_path)
    if payload is None:
        raise FileNotFoundError(f"Map file not found: {map_path}")
    return validate_map_data(payload)


def get_current_map() -> WarehouseMap:
    return load_current_map()


def _count_visual_blocks(current_map: WarehouseMap, block_type: str) -> int:
    return sum(1 for block in current_map.visual_blocks if block.type == block_type)


def _count_deadlock_resources(current_map: WarehouseMap, zone_id: str) -> int:
    return sum(
        1
        for resource in current_map.simulation_resources
        if resource.zone_id == zone_id and resource.deadlock_relevant
    )


def _count_conveyor_resources(current_map: WarehouseMap) -> int:
    return sum(
        1
        for resource in current_map.simulation_resources
        if resource.deadlock_relevant
        and (
            resource.zone_id == "DOUBLE_LAYER_CONVEYOR_ZONE"
            or resource.type == "conveyor_segment"
        )
    )


def get_map_summary() -> MapSummary:
    current_map = load_current_map()
    shuttle_travel_route_count = _count_visual_blocks(
        current_map, "shuttle_travel_route"
    )
    shuttle_lift_route_count = _count_visual_blocks(
        current_map, "shuttle_lift_route"
    )
    ctu_travel_route_count = _count_visual_blocks(current_map, "ctu_travel_route")
    conveyor_resource_count = _count_conveyor_resources(current_map)
    return MapSummary(
        map_id=current_map.meta.map_id,
        map_name=current_map.meta.name,
        version=current_map.meta.version,
        width=current_map.meta.width,
        height=current_map.meta.height,
        zone_count=len(current_map.zones),
        visual_block_count=len(current_map.visual_blocks),
        topology_node_count=len(current_map.topology_nodes),
        topology_edge_count=len(current_map.topology_edges),
        device_count=len(current_map.devices),
        resource_count=len(current_map.simulation_resources),
        simulation_resource_count=len(current_map.simulation_resources),
        layer_count=len(current_map.layers),
        shuttle_storage_goods_count=_count_visual_blocks(
            current_map, "shuttle_storage_goods"
        ),
        shuttle_route_count=shuttle_travel_route_count,
        shuttle_travel_route_count=shuttle_travel_route_count,
        shuttle_lift_route_count=shuttle_lift_route_count,
        shuttle_total_route_count=shuttle_travel_route_count
        + shuttle_lift_route_count,
        shuttle_deadlock_resource_count=_count_deadlock_resources(
            current_map, "SHUTTLE_STORAGE_ZONE"
        ),
        ctu_rack_count=_count_visual_blocks(current_map, "ctu_rack_block"),
        ctu_route_count=ctu_travel_route_count,
        ctu_travel_route_count=ctu_travel_route_count,
        ctu_deadlock_resource_count=_count_deadlock_resources(
            current_map, "CTU_STORAGE_ZONE"
        ),
        conveyor_upper_count=_count_visual_blocks(current_map, "conveyor_upper"),
        conveyor_lower_count=_count_visual_blocks(current_map, "conveyor_lower"),
        conveyor_branch_count=_count_visual_blocks(current_map, "conveyor_branch"),
        conveyor_resource_count=conveyor_resource_count,
        double_layer_conveyor_resource_count=conveyor_resource_count,
        deadlock_relevant_node_count=sum(
            1 for node in current_map.topology_nodes if node.deadlock_relevant
        ),
        deadlock_relevant_edge_count=sum(
            1 for edge in current_map.topology_edges if edge.deadlock_relevant
        ),
        deadlock_relevant_resource_count=sum(
            1
            for resource in current_map.simulation_resources
            if resource.deadlock_relevant
        ),
        is_demo_data=current_map.meta.is_demo_data,
    )
