import json
from dataclasses import dataclass
from pathlib import Path
from typing import Any


PROJECT_ROOT = Path(__file__).resolve().parents[1]
OUTPUT_PATH = PROJECT_ROOT / "data" / "maps" / "cad_map_v3.json"

GENERATION_STATS: dict[str, int] = {
    "skipped_storage_due_to_route_overlap": 0,
    "skipped_ctu_rack_due_to_route_overlap": 0,
}


@dataclass(frozen=True)
class MapParams:
    canvas_width: int = 1800
    canvas_height: int = 1000
    shuttle_zone_x: int = 60
    shuttle_zone_y: int = 330
    shuttle_zone_width: int = 760
    shuttle_zone_height: int = 560
    shuttle_storage_block_width: int = 12
    shuttle_storage_block_height: int = 7
    shuttle_gap_x: int = 5
    shuttle_gap_y: int = 5
    shuttle_horizontal_route_count: int = 5
    shuttle_vertical_route_count: int = 4
    ctu_zone_x: int = 1080
    ctu_zone_y: int = 120
    ctu_zone_width: int = 650
    ctu_zone_height: int = 730
    ctu_rack_row_count: int = 10
    ctu_rack_col_count: int = 6
    conveyor_x: int = 880
    conveyor_y: int = 120
    conveyor_height: int = 700
    conveyor_branch_count: int = 7


PARAMS = MapParams()


def style(fill: str, stroke: str, opacity: float = 1.0) -> dict[str, Any]:
    return {"fill": fill, "stroke": stroke, "opacity": opacity}


def visual_block(
    block_id: str,
    block_type: str,
    name: str,
    x: float,
    y: float,
    width: float,
    height: float,
    fill: str,
    stroke: str,
    layer: str,
    zone_id: str,
    participates_in_simulation: bool = False,
    opacity: float = 1.0,
) -> dict[str, Any]:
    return {
        "id": block_id,
        "type": block_type,
        "name": name,
        "x": x,
        "y": y,
        "width": width,
        "height": height,
        "fill": fill,
        "stroke": stroke,
        "opacity": opacity,
        "layer": layer,
        "zone_id": zone_id,
        "participates_in_simulation": participates_in_simulation,
    }


def rects_intersect(a: dict[str, Any], b: dict[str, Any]) -> bool:
    return not (
        float(a["x"]) + float(a["width"]) <= float(b["x"])
        or float(b["x"]) + float(b["width"]) <= float(a["x"])
        or float(a["y"]) + float(a["height"]) <= float(b["y"])
        or float(b["y"]) + float(b["height"]) <= float(a["y"])
    )


def overlaps_any(rect: dict[str, Any], corridors: list[dict[str, Any]]) -> bool:
    return any(rects_intersect(rect, corridor) for corridor in corridors)


def count_visual_blocks(blocks: list[dict[str, Any]], block_type: str) -> int:
    return sum(1 for block in blocks if block["type"] == block_type)


def build_conveyor_branch_specs(params: MapParams) -> list[dict[str, Any]]:
    segment_gap = params.conveyor_height / 9
    branch_y_values = {
        1: params.conveyor_y + 2 * segment_gap + 4,
        2: params.conveyor_y + 3 * segment_gap + 4,
        3: params.conveyor_y + 4 * segment_gap + 4,
        4: params.conveyor_y + 5 * segment_gap + 4,
        5: params.conveyor_y + 6 * segment_gap + 4,
        6: params.conveyor_y + 7 * segment_gap + 4,
        7: params.ctu_zone_y + 70,
    }
    return [
        {
            "index": 1,
            "role": "ctu_station_branch",
            "y": branch_y_values[1],
            "layer": "conveyor_upper",
            "fill": "#64748b",
            "stroke": "#475569",
            "main_source": "CONV_UP_02",
            "main_target": "CTU_RACK_STATION_03",
            "target": "CTU_RACK_STATION_03",
            "flow_type": "conveyor_upper_to_ctu",
            "edge_layer": "upper",
            "vehicles": ["conveyor", "ctu"],
        },
        {
            "index": 2,
            "role": "ctu_station_branch",
            "y": branch_y_values[2],
            "layer": "conveyor_upper",
            "fill": "#64748b",
            "stroke": "#475569",
            "main_source": "CONV_UP_03",
            "main_target": "CTU_RACK_STATION_05",
            "target": "CTU_RACK_STATION_05",
            "flow_type": "conveyor_upper_to_ctu",
            "edge_layer": "upper",
            "vehicles": ["conveyor", "ctu"],
        },
        {
            "index": 3,
            "role": "ctu_station_branch",
            "y": branch_y_values[3],
            "layer": "conveyor_upper",
            "fill": "#64748b",
            "stroke": "#475569",
            "main_source": "CONV_UP_04",
            "main_target": "CTU_RACK_STATION_07",
            "target": "CTU_RACK_STATION_07",
            "flow_type": "conveyor_upper_to_ctu",
            "edge_layer": "upper",
            "vehicles": ["conveyor", "ctu"],
        },
        {
            "index": 4,
            "role": "ctu_station_branch",
            "y": branch_y_values[4],
            "layer": "conveyor_upper",
            "fill": "#64748b",
            "stroke": "#475569",
            "main_source": "CONV_UP_05",
            "main_target": "CTU_RACK_STATION_09",
            "target": "CTU_RACK_STATION_09",
            "flow_type": "conveyor_upper_to_ctu",
            "edge_layer": "upper",
            "vehicles": ["conveyor", "ctu"],
        },
        {
            "index": 5,
            "role": "ctu_station_branch",
            "y": branch_y_values[5],
            "layer": "conveyor_upper",
            "fill": "#64748b",
            "stroke": "#475569",
            "main_source": "CONV_UP_06",
            "main_target": "CTU_RACK_STATION_11",
            "target": "CTU_RACK_STATION_11",
            "flow_type": "conveyor_upper_to_ctu",
            "edge_layer": "upper",
            "vehicles": ["conveyor", "ctu"],
        },
        {
            "index": 6,
            "role": "lower_return_branch",
            "y": branch_y_values[6],
            "layer": "conveyor_lower",
            "fill": "#a78bfa",
            "stroke": "#7c3aed",
            "main_source": "CTU_EXIT_01",
            "main_target": "CONV_DOWN_08",
            "target": "CONV_DOWN_08",
            "flow_type": "ctu_to_conveyor_return",
            "edge_layer": "lower",
            "vehicles": ["ctu", "conveyor"],
        },
        {
            "index": 7,
            "role": "ctu_entry_branch",
            "y": branch_y_values[7],
            "layer": "conveyor_upper",
            "fill": "#22d3ee",
            "stroke": "#0891b2",
            "main_source": "CONV_UP_01",
            "main_target": "CTU_ENTRY_01",
            "target": "CTU_ENTRY_01",
            "flow_type": "conveyor_upper_to_ctu",
            "edge_layer": "upper",
            "vehicles": ["conveyor", "ctu"],
        },
    ][: params.conveyor_branch_count]


def node(
    node_id: str,
    name: str,
    node_type: str,
    x: float,
    y: float,
    zone_id: str,
    allowed_vehicle_types: list[str],
    capacity: int = 1,
    deadlock_relevant: bool = True,
) -> dict[str, Any]:
    return {
        "id": node_id,
        "name": name,
        "type": node_type,
        "x": x,
        "y": y,
        "zone_id": zone_id,
        "allowed_vehicle_types": allowed_vehicle_types,
        "participates_in_simulation": True,
        "capacity": capacity,
        "status": "idle",
        "deadlock_relevant": deadlock_relevant,
    }


def edge(
    edge_id: str,
    source: str,
    target: str,
    edge_type: str,
    flow_type: str,
    allowed_vehicle_types: list[str],
    layer: str,
    direction: str = "one_way",
    distance: float = 10.0,
    capacity: int = 1,
    speed_limit: float = 1.0,
    deadlock_relevant: bool = True,
) -> dict[str, Any]:
    return {
        "id": edge_id,
        "source": source,
        "target": target,
        "type": edge_type,
        "direction": direction,
        "distance": distance,
        "capacity": capacity,
        "speed_limit": speed_limit,
        "allowed_vehicle_types": allowed_vehicle_types,
        "layer": layer,
        "flow_type": flow_type,
        "participates_in_simulation": True,
        "deadlock_relevant": deadlock_relevant,
    }


def device(
    device_id: str,
    name: str,
    device_type: str,
    x: float,
    y: float,
    zone_id: str,
    allowed_zone_ids: list[str],
) -> dict[str, Any]:
    return {
        "id": device_id,
        "name": name,
        "type": device_type,
        "x": x,
        "y": y,
        "zone_id": zone_id,
        "status": "idle",
        "current_task_id": None,
        "allowed_zone_ids": allowed_zone_ids,
    }


def resource(
    resource_id: str,
    name: str,
    resource_type: str,
    related_object_id: str,
    zone_id: str,
    capacity: int = 1,
    deadlock_relevant: bool = True,
) -> dict[str, Any]:
    return {
        "id": resource_id,
        "name": name,
        "type": resource_type,
        "related_object_id": related_object_id,
        "capacity": capacity,
        "current_occupancy": 0,
        "zone_id": zone_id,
        "deadlock_relevant": deadlock_relevant,
    }


def build_zones(params: MapParams = PARAMS) -> list[dict[str, Any]]:
    # 以下 zone 坐标为人工校准后的稳定布局，后续新增支线、节点、资源时不得自动重排主体区域。
    return [
        {
            "id": "SHUTTLE_STORAGE_ZONE",
            "name": "Left shuttle storage zone",
            "type": "shuttle_storage",
            "x": params.shuttle_zone_x,
            "y": params.shuttle_zone_y,
            "width": params.shuttle_zone_width,
            "height": params.shuttle_zone_height,
            "style": style("transparent", "#00b050"),
            "description": "Offline simulation zone for dense four-way shuttle storage.",
        },
        {
            "id": "PALLETIZING_ZONE",
            "name": "Palletizing and buffer zone",
            "type": "palletizing_buffer",
            "x": 70,
            "y": 90,
            "width": 620,
            "height": 120,
            "style": style("transparent", "#f59e0b"),
            "description": "Palletizing and upper buffer slots.",
        },
        {
            "id": "TRANSFER_ZONE",
            "name": "Depalletizer buffer transfer zone",
            "type": "transfer",
            "x": 420,
            "y": 230,
            "width": 440,
            "height": 150,
            "style": style("transparent", "#60a5fa"),
            "description": "Transfer area between shuttle storage and conveyors.",
        },
        {
            "id": "DOUBLE_LAYER_CONVEYOR_ZONE",
            "name": "Double layer conveyor main line",
            "type": "double_layer_conveyor",
            "x": params.conveyor_x,
            "y": params.conveyor_y,
            "width": 180,
            "height": params.conveyor_height,
            "style": style("transparent", "#22d3ee"),
            "description": "Upper and lower conveyor trunks with branch connections.",
        },
        {
            "id": "CTU_STORAGE_ZONE",
            "name": "Right CTU storage zone",
            "type": "ctu_storage",
            "x": params.ctu_zone_x,
            "y": params.ctu_zone_y,
            "width": params.ctu_zone_width,
            "height": params.ctu_zone_height,
            "style": style("transparent", "#94a3b8"),
            "description": "CTU rack area with aisles, stations, queue points, and conflicts.",
        },
        {
            "id": "U_CONVEYOR_ZONE",
            "name": "Lower inverted U conveyor",
            "type": "u_conveyor",
            "x": 820,
            "y": 690,
            "width": 280,
            "height": 180,
            "style": style("transparent", "#10b981"),
            "description": "Lower return conveyor connecting inbound, outbound, and review.",
        },
    ]


def build_shuttle_visual_blocks(params: MapParams) -> list[dict[str, Any]]:
    route_blocks: list[dict[str, Any]] = []
    storage_blocks: list[dict[str, Any]] = []
    other_blocks: list[dict[str, Any]] = []
    storage_rows = 41
    storage_cols = 42
    origin_x = params.shuttle_zone_x + 28
    origin_y = params.shuttle_zone_y + 34

    horizontal_y_values = evenly_spaced(
        params.shuttle_zone_y + 56,
        params.shuttle_zone_y + params.shuttle_zone_height - 74,
        params.shuttle_horizontal_route_count,
    )
    for route_index, y in enumerate(horizontal_y_values, start=1):
        for segment in range(12):
            route_blocks.append(
                visual_block(
                    f"VB_SHUTTLE_ROUTE_H{route_index:02d}_{segment + 1:02d}",
                    "shuttle_travel_route",
                    f"Shuttle horizontal main route {route_index}-{segment + 1}",
                    params.shuttle_zone_x + 10 + segment * 62,
                    y,
                    56,
                    10,
                    "#00b050",
                    "#00843d",
                    "shuttle_routes",
                    "SHUTTLE_STORAGE_ZONE",
                )
            )

    vertical_x_values = evenly_spaced(
        params.shuttle_zone_x + 170,
        params.shuttle_zone_x + params.shuttle_zone_width - 90,
        params.shuttle_vertical_route_count,
    )
    for route_index, x in enumerate(vertical_x_values, start=1):
        for segment in range(6):
            route_blocks.append(
                visual_block(
                    f"VB_SHUTTLE_ROUTE_V{route_index:02d}_{segment + 1:02d}",
                    "shuttle_travel_route",
                    f"Shuttle vertical main route {route_index}-{segment + 1}",
                    x,
                    params.shuttle_zone_y + 20 + segment * 86,
                    10,
                    76,
                    "#00b050",
                    "#00843d",
                    "shuttle_routes",
                    "SHUTTLE_STORAGE_ZONE",
                )
            )

    route_blocks.append(
        visual_block(
            "VB_SHUTTLE_EXIT_ROUTE_01",
            "shuttle_travel_route",
            "Shuttle storage exit route 01",
            params.shuttle_zone_x + params.shuttle_zone_width - 120,
            params.shuttle_zone_y + 190,
            118,
            14,
            "#00b050",
            "#00843d",
            "shuttle_routes",
            "SHUTTLE_STORAGE_ZONE",
        )
    )

    for lift_index, x in enumerate([250, 420, 590, 760], start=1):
        route_blocks.append(
            visual_block(
                f"VB_SHUTTLE_LIFT_{lift_index:02d}",
                "shuttle_lift_route",
                f"四向车升降/提升通道 {lift_index:02d}",
                x,
                params.shuttle_zone_y + 6,
                14,
                params.shuttle_zone_height - 12,
                "#16a34a",
                "#166534",
                "shuttle_routes",
                "SHUTTLE_STORAGE_ZONE",
                opacity=0.42,
            )
        )

    GENERATION_STATS["skipped_storage_due_to_route_overlap"] = 0
    for row in range(storage_rows):
        for col in range(storage_cols):
            block = visual_block(
                f"VB_SHUTTLE_GOODS_{row + 1:02d}_{col + 1:02d}",
                "shuttle_storage_goods",
                f"Shuttle storage goods {row + 1:02d}-{col + 1:02d}",
                origin_x
                + col
                * (params.shuttle_storage_block_width + params.shuttle_gap_x),
                origin_y
                + row
                * (params.shuttle_storage_block_height + params.shuttle_gap_y),
                params.shuttle_storage_block_width,
                params.shuttle_storage_block_height,
                "#d92f2f",
                "#991b1b",
                "shuttle_storage",
                "SHUTTLE_STORAGE_ZONE",
            )
            if overlaps_any(block, route_blocks):
                GENERATION_STATS["skipped_storage_due_to_route_overlap"] += 1
                continue
            storage_blocks.append(block)

    if len(storage_blocks) < 800:
        raise RuntimeError(
            f"shuttle_storage_goods count is too low after route avoidance: {len(storage_blocks)}"
        )
    maintenance_points = [
        (140, 360),
        (350, 360),
        (560, 360),
        (740, 455),
        (230, 760),
        (620, 760),
    ]
    for index, (x, y) in enumerate(maintenance_points, start=1):
        other_blocks.append(
            visual_block(
                f"VB_SHUTTLE_MAINT_{index:02d}",
                "shuttle_maintenance_point",
                f"Shuttle maintenance point {index:02d}",
                x,
                y,
                18,
                18,
                "#64748b",
                "#e2e8f0",
                "shuttle_routes",
                "SHUTTLE_STORAGE_ZONE",
            )
        )

    return [*route_blocks, *storage_blocks, *other_blocks]


def build_ctu_visual_blocks(params: MapParams) -> list[dict[str, Any]]:
    route_blocks: list[dict[str, Any]] = []
    rack_blocks: list[dict[str, Any]] = []
    rack_width = 74
    rack_height = 28
    rack_gap_y = 32
    rack_x_values = [
        params.ctu_zone_x + 28,
        params.ctu_zone_x + 120,
        params.ctu_zone_x + 212,
        params.ctu_zone_x + 318,
        params.ctu_zone_x + 410,
        params.ctu_zone_x + 525,
    ]
    origin_y = params.ctu_zone_y + 72

    for route_index in range(10):
        y = params.ctu_zone_y + 54 + route_index * 60
        for segment in range(2):
            route_blocks.append(
                visual_block(
                    f"VB_CTU_ROUTE_H{route_index + 1:02d}_{segment + 1:02d}",
                    "ctu_travel_route",
                    f"CTU travel route {route_index + 1}-{segment + 1}",
                    params.ctu_zone_x + 18 + segment * 315,
                    y,
                    292,
                    8,
                    "#00b050",
                    "#00843d",
                    "ctu_routes",
                    "CTU_STORAGE_ZONE",
                )
            )

    for route_index, x in enumerate([1180, 1385, 1590, 1690], start=1):
        route_blocks.append(
            visual_block(
                f"VB_CTU_ROUTE_V{route_index:02d}",
                "ctu_travel_route",
                f"CTU vertical route {route_index}",
                x,
                params.ctu_zone_y + 54,
                8,
                570,
                "#00b050",
                "#00843d",
                "ctu_routes",
                "CTU_STORAGE_ZONE",
            )
        )

    route_blocks.extend(
        [
            visual_block(
                "VB_CTU_ENTRY_CONNECTOR_H01",
                "ctu_travel_route",
                "CTU entry connector horizontal",
                params.ctu_zone_x - 20,
                params.ctu_zone_y + 66,
                38,
                8,
                "#00b050",
                "#00843d",
                "ctu_routes",
                "CTU_STORAGE_ZONE",
                True,
            ),
            visual_block(
                "VB_CTU_ENTRY_CONNECTOR_V01",
                "ctu_travel_route",
                "CTU entry connector vertical",
                params.ctu_zone_x + 14,
                params.ctu_zone_y + 54,
                8,
                20,
                "#00b050",
                "#00843d",
                "ctu_routes",
                "CTU_STORAGE_ZONE",
                True,
            ),
            visual_block(
                "VB_CTU_EXIT_CONNECTOR_H01",
                "ctu_travel_route",
                "CTU exit connector horizontal",
                params.ctu_zone_x - 20,
                params.ctu_zone_y + 556,
                38,
                8,
                "#00b050",
                "#00843d",
                "ctu_routes",
                "CTU_STORAGE_ZONE",
                True,
            ),
            visual_block(
                "VB_CTU_EXIT_CONNECTOR_V01",
                "ctu_travel_route",
                "CTU exit connector vertical",
                params.ctu_zone_x + 14,
                params.ctu_zone_y + 534,
                8,
                30,
                "#00b050",
                "#00843d",
                "ctu_routes",
                "CTU_STORAGE_ZONE",
                True,
            ),
        ]
    )

    GENERATION_STATS["skipped_ctu_rack_due_to_route_overlap"] = 0
    for row in range(params.ctu_rack_row_count):
        for col, x in enumerate(rack_x_values, start=1):
            block = visual_block(
                f"VB_CTU_RACK_{row + 1:02d}_{col:02d}",
                "ctu_rack_block",
                f"CTU rack block {row + 1:02d}-{col:02d}",
                x,
                origin_y + row * (rack_height + rack_gap_y),
                rack_width,
                rack_height,
                "#9ca3af",
                "#6b7280",
                "ctu_storage",
                "CTU_STORAGE_ZONE",
            )
            if overlaps_any(block, route_blocks):
                GENERATION_STATS["skipped_ctu_rack_due_to_route_overlap"] += 1
                continue
            rack_blocks.append(block)

    if len(rack_blocks) < 40:
        raise RuntimeError(
            f"ctu_rack_block count is too low after route avoidance: {len(rack_blocks)}"
        )

    return [*route_blocks, *rack_blocks]


def build_conveyor_visual_blocks(params: MapParams) -> list[dict[str, Any]]:
    blocks: list[dict[str, Any]] = []
    segment_gap = params.conveyor_height / 9

    for index in range(1, 9):
        y = params.conveyor_y + index * segment_gap
        blocks.append(
            visual_block(
                f"VB_CONV_UPPER_{index:02d}",
                "conveyor_upper",
                f"Upper conveyor segment {index:02d}",
                params.conveyor_x + 30,
                y,
                42,
                16,
                "#22d3ee",
                "#0891b2",
                "conveyor_upper",
                "DOUBLE_LAYER_CONVEYOR_ZONE",
                True,
            )
        )
        blocks.append(
            visual_block(
                f"VB_CONV_LOWER_{index:02d}",
                "conveyor_lower",
                f"Lower conveyor segment {index:02d}",
                params.conveyor_x + 100,
                y,
                42,
                16,
                "#a78bfa",
                "#7c3aed",
                "conveyor_lower",
                "DOUBLE_LAYER_CONVEYOR_ZONE",
                True,
            )
        )

    for spec in build_conveyor_branch_specs(params):
        index = int(spec["index"])
        blocks.append(
            visual_block(
                f"VB_CONV_BRANCH_{index:02d}",
                "conveyor_branch",
                f"Conveyor branch {index:02d} {spec['role']}",
                params.conveyor_x + 72,
                float(spec["y"]),
                120,
                8,
                str(spec["fill"]),
                str(spec["stroke"]),
                str(spec["layer"]),
                "DOUBLE_LAYER_CONVEYOR_ZONE",
                True,
            )
        )
        blocks[-1]["role"] = spec["role"]

    return blocks


def build_transfer_visual_blocks() -> list[dict[str, Any]]:
    blocks: list[dict[str, Any]] = []
    for index in range(10):
        blocks.append(
            visual_block(
                f"VB_PALLET_SLOT_{index + 1:02d}",
                "palletizing_slot",
                f"Palletizing slot {index + 1:02d}",
                110 + index * 52,
                130,
                34,
                26,
                "#fb923c",
                "#c2410c",
                "transfer",
                "PALLETIZING_ZONE",
            )
        )

    blocks.extend(
        [
            visual_block(
                "VB_DEPALLETIZER_01",
                "depalletizer",
                "Depalletizer 01",
                600,
                285,
                44,
                34,
                "#f97316",
                "#c2410c",
                "transfer",
                "TRANSFER_ZONE",
                True,
            ),
            visual_block(
                "VB_DEPALLETIZER_02",
                "depalletizer",
                "Depalletizer 02",
                705,
                285,
                44,
                34,
                "#f97316",
                "#c2410c",
                "transfer",
                "TRANSFER_ZONE",
                True,
            ),
            visual_block(
                "VB_BUFFER_IN_01",
                "buffer",
                "Buffer in 01",
                520,
                282,
                44,
                34,
                "#60a5fa",
                "#2563eb",
                "transfer",
                "TRANSFER_ZONE",
                True,
            ),
            visual_block(
                "VB_BUFFER_OUT_01",
                "buffer",
                "Buffer out 01",
                780,
                282,
                44,
                34,
                "#60a5fa",
                "#2563eb",
                "transfer",
                "TRANSFER_ZONE",
                True,
            ),
            visual_block(
                "VB_INBOUND_01",
                "inbound_port",
                "Inbound port 01",
                780,
                830,
                34,
                34,
                "#3b82f6",
                "#1d4ed8",
                "transfer",
                "U_CONVEYOR_ZONE",
                True,
            ),
            visual_block(
                "VB_OUTBOUND_01",
                "outbound_port",
                "Outbound port 01",
                1060,
                830,
                34,
                34,
                "#3b82f6",
                "#1d4ed8",
                "transfer",
                "U_CONVEYOR_ZONE",
                True,
            ),
            visual_block(
                "VB_REVIEW_01",
                "review_lane",
                "Manual review lane 01",
                920,
                850,
                90,
                24,
                "#14b8a6",
                "#0f766e",
                "transfer",
                "U_CONVEYOR_ZONE",
                True,
            ),
        ]
    )
    return blocks

def build_visual_blocks(params: MapParams = PARAMS) -> list[dict[str, Any]]:
    return [
        *build_shuttle_visual_blocks(params),
        *build_ctu_visual_blocks(params),
        *build_conveyor_visual_blocks(params),
        *build_transfer_visual_blocks(),
    ]


def build_shuttle_nodes(params: MapParams) -> list[dict[str, Any]]:
    nodes: list[dict[str, Any]] = [
        node(
            "SHUTTLE_EXIT_01",
            "Shuttle storage exit 01",
            "shuttle_exit",
            params.shuttle_zone_x + params.shuttle_zone_width - 20,
            params.shuttle_zone_y + 205,
            "SHUTTLE_STORAGE_ZONE",
            ["shuttle"],
        )
    ]

    cross_points = [(240, 420), (430, 420), (620, 585), (760, 585)]
    for index, (x, y) in enumerate(cross_points, start=1):
        nodes.append(
            node(
                f"SHUTTLE_MAIN_CROSS_{index:02d}",
                f"Shuttle main cross {index:02d}",
                "shuttle_cross",
                x,
                y,
                "SHUTTLE_STORAGE_ZONE",
                ["shuttle"],
            )
        )

    for index in range(1, 13):
        nodes.append(
            node(
                f"SHUTTLE_AISLE_{index:02d}",
                f"Shuttle aisle {index:02d}",
                "shuttle_aisle",
                115 + ((index - 1) % 6) * 110,
                505 + ((index - 1) // 6) * 215,
                "SHUTTLE_STORAGE_ZONE",
                ["shuttle"],
            )
        )

    for index, x in enumerate([250, 420, 590, 760], start=1):
        nodes.append(
            node(
                f"SHUTTLE_LIFT_{index:02d}",
                f"Shuttle lift {index:02d}",
                "shuttle_lift",
                x,
                params.shuttle_zone_y + 85 + (index % 2) * 275,
                "SHUTTLE_STORAGE_ZONE",
                ["shuttle"],
            )
        )

    return nodes


def build_transfer_nodes() -> list[dict[str, Any]]:
    return [
        node(
            "TRANSFER_01",
            "Transfer point 01",
            "transfer",
            850,
            320,
            "TRANSFER_ZONE",
            ["shuttle", "conveyor"],
            2,
        ),
        node(
            "DEPALLETIZER_01",
            "Depalletizer 01",
            "depalletizer",
            620,
            300,
            "TRANSFER_ZONE",
            ["conveyor"],
        ),
        node(
            "DEPALLETIZER_02",
            "Depalletizer 02",
            "depalletizer",
            725,
            300,
            "TRANSFER_ZONE",
            ["conveyor"],
        ),
        node(
            "BUFFER_IN_01",
            "Buffer in 01",
            "buffer",
            540,
            300,
            "TRANSFER_ZONE",
            ["shuttle", "conveyor"],
            2,
        ),
        node(
            "BUFFER_OUT_01",
            "Buffer out 01",
            "buffer",
            800,
            300,
            "TRANSFER_ZONE",
            ["conveyor"],
            2,
        ),
    ]


def build_conveyor_nodes(params: MapParams) -> list[dict[str, Any]]:
    nodes: list[dict[str, Any]] = []
    segment_gap = params.conveyor_height / 9
    for index in range(1, 9):
        y = params.conveyor_y + index * segment_gap
        nodes.append(
            node(
                f"CONV_UP_{index:02d}",
                f"Upper conveyor node {index:02d}",
                "conveyor_upper",
                params.conveyor_x + 51,
                y,
                "DOUBLE_LAYER_CONVEYOR_ZONE",
                ["conveyor"],
                3,
            )
        )
        nodes.append(
            node(
                f"CONV_DOWN_{index:02d}",
                f"Lower conveyor node {index:02d}",
                "conveyor_lower",
                params.conveyor_x + 121,
                y,
                "DOUBLE_LAYER_CONVEYOR_ZONE",
                ["conveyor"],
                3,
            )
        )

    for spec in build_conveyor_branch_specs(params):
        index = int(spec["index"])
        nodes.append(
            node(
                f"CONV_BRANCH_{index:02d}",
                f"Conveyor branch node {index:02d} {spec['role']}",
                "conveyor_branch",
                params.conveyor_x + 192,
                float(spec["y"]),
                "DOUBLE_LAYER_CONVEYOR_ZONE",
                ["conveyor", "ctu"],
                2,
            )
        )
        nodes[-1]["role"] = spec["role"]

    return nodes


def build_ctu_nodes(params: MapParams) -> list[dict[str, Any]]:
    nodes: list[dict[str, Any]] = [
        node(
            "CTU_ENTRY_01",
            "CTU entry 01",
            "ctu_entry",
            params.ctu_zone_x - 20,
            params.ctu_zone_y + 70,
            "CTU_STORAGE_ZONE",
            ["ctu", "conveyor"],
            2,
        ),
        node(
            "CTU_EXIT_01",
            "CTU exit 01",
            "ctu_exit",
            params.ctu_zone_x - 20,
            params.ctu_zone_y + 560,
            "CTU_STORAGE_ZONE",
            ["ctu", "conveyor"],
            2,
        ),
    ]

    for index in range(1, 9):
        nodes.append(
            node(
                f"CTU_AISLE_{index:02d}",
                f"CTU aisle {index:02d}",
                "ctu_aisle",
                params.ctu_zone_x + 90 + ((index - 1) % 4) * 125,
                params.ctu_zone_y + 150 + ((index - 1) // 4) * 245,
                "CTU_STORAGE_ZONE",
                ["ctu"],
            )
        )

    for index in range(1, 13):
        nodes.append(
            node(
                f"CTU_RACK_STATION_{index:02d}",
                f"CTU rack station {index:02d}",
                "ctu_rack_station",
                params.ctu_zone_x + 170 + ((index - 1) % 6) * 86,
                params.ctu_zone_y + 220 + ((index - 1) // 6) * 255,
                "CTU_STORAGE_ZONE",
                ["ctu"],
            )
        )

    for index, y in enumerate([params.ctu_zone_y + 105, params.ctu_zone_y + 605], start=1):
        nodes.append(
            node(
                f"CTU_QUEUE_POINT_{index:02d}",
                f"CTU queue point {index:02d}",
                "ctu_queue_point",
                params.ctu_zone_x + 25,
                y,
                "CTU_STORAGE_ZONE",
                ["ctu"],
                2,
            )
        )

    for index, y in enumerate([params.ctu_zone_y + 190, params.ctu_zone_y + 520], start=1):
        nodes.append(
            node(
                f"CTU_CONFLICT_POINT_{index:02d}",
                f"CTU conflict point {index:02d}",
                "ctu_conflict_point",
                params.ctu_zone_x + 95,
                y,
                "CTU_STORAGE_ZONE",
                ["ctu"],
            )
        )

    return nodes


def build_u_conveyor_nodes() -> list[dict[str, Any]]:
    return [
        node("U_CONV_LEFT_TOP", "U conveyor left top", "u_conveyor", 830, 720, "U_CONVEYOR_ZONE", ["conveyor"], 2, False),
        node("U_CONV_LEFT_BOTTOM", "U conveyor left bottom", "u_conveyor", 830, 840, "U_CONVEYOR_ZONE", ["conveyor"], 2, False),
        node("U_CONV_RIGHT_TOP", "U conveyor right top", "u_conveyor", 1080, 720, "U_CONVEYOR_ZONE", ["conveyor"], 2, False),
        node("U_CONV_RIGHT_BOTTOM", "U conveyor right bottom", "u_conveyor", 1080, 840, "U_CONVEYOR_ZONE", ["conveyor"], 2, False),
        node("U_CONV_BOTTOM_MID", "U conveyor bottom midpoint", "u_conveyor", 955, 860, "U_CONVEYOR_ZONE", ["conveyor"], 2, False),
        node("INBOUND_01", "Inbound port 01", "inbound", 780, 840, "U_CONVEYOR_ZONE", ["conveyor"], 1, False),
        node("OUTBOUND_01", "Outbound port 01", "outbound", 1130, 840, "U_CONVEYOR_ZONE", ["conveyor"], 1, False),
        node("REVIEW_01", "Manual review lane 01", "review", 955, 900, "U_CONVEYOR_ZONE", ["manual", "conveyor"], 1, True),
    ]


def build_topology_nodes(params: MapParams = PARAMS) -> list[dict[str, Any]]:
    return [
        *build_shuttle_nodes(params),
        *build_transfer_nodes(),
        *build_conveyor_nodes(params),
        *build_ctu_nodes(params),
        *build_u_conveyor_nodes(),
    ]


def build_shuttle_edges() -> list[dict[str, Any]]:
    edges: list[dict[str, Any]] = []

    for index in range(1, 5):
        edges.append(
            edge(
                f"TE_SHUTTLE_MAIN_{index:02d}_{index + 1:02d}",
                f"SHUTTLE_MAIN_CROSS_{index:02d}",
                f"SHUTTLE_MAIN_CROSS_{index + 1:02d}",
                "shuttle_internal",
                "shuttle_internal",
                ["shuttle"],
                "ground",
                "bidirectional",
                70,
            )
        )

    for index in range(1, 13):
        cross_index = min(4, ((index - 1) // 3) + 1)
        edges.append(
            edge(
                f"TE_SHUTTLE_AISLE_{index:02d}_MAIN_{cross_index:02d}",
                f"SHUTTLE_AISLE_{index:02d}",
                f"SHUTTLE_MAIN_CROSS_{cross_index:02d}",
                "shuttle_internal",
                "shuttle_internal",
                ["shuttle"],
                "ground",
                "bidirectional",
                45,
            )
        )

    for index in range(1, 4):
        edges.append(
            edge(
                f"TE_SHUTTLE_LIFT_{index:02d}_MAIN_{index:02d}",
                f"SHUTTLE_LIFT_{index:02d}",
                f"SHUTTLE_MAIN_CROSS_{index:02d}",
                "shuttle_internal",
                "shuttle_internal",
                ["shuttle"],
                "ground",
                "bidirectional",
                35,
            )
        )

    edges.append(
        edge(
            "TE_SHUTTLE_MAIN_04_EXIT",
            "SHUTTLE_MAIN_CROSS_04",
            "SHUTTLE_EXIT_01",
            "shuttle_internal",
            "shuttle_internal",
            ["shuttle"],
            "ground",
            "bidirectional",
            40,
        )
    )
    edges.append(
        edge(
            "TE_SHUTTLE_EXIT_TRANSFER",
            "SHUTTLE_EXIT_01",
            "TRANSFER_01",
            "shuttle_to_transfer",
            "shuttle_to_transfer",
            ["shuttle"],
            "ground",
            "one_way",
            80,
        )
    )

    return edges


def build_transfer_edges() -> list[dict[str, Any]]:
    specs = [
        ("TE_TRANSFER_BUFFER_IN", "TRANSFER_01", "BUFFER_IN_01", "shuttle_to_transfer", ["shuttle", "conveyor"], "ground"),
        ("TE_BUFFER_IN_DEPALLETIZER_01", "BUFFER_IN_01", "DEPALLETIZER_01", "shuttle_to_transfer", ["conveyor"], "ground"),
        ("TE_BUFFER_IN_DEPALLETIZER_02", "BUFFER_IN_01", "DEPALLETIZER_02", "shuttle_to_transfer", ["conveyor"], "ground"),
        ("TE_DEPALLETIZER_01_BUFFER_OUT", "DEPALLETIZER_01", "BUFFER_OUT_01", "transfer_to_ctu", ["conveyor"], "ground"),
        ("TE_DEPALLETIZER_02_BUFFER_OUT", "DEPALLETIZER_02", "BUFFER_OUT_01", "transfer_to_ctu", ["conveyor"], "ground"),
        ("TE_BUFFER_OUT_CONV_UP_04", "BUFFER_OUT_01", "CONV_UP_04", "transfer_to_ctu", ["conveyor"], "upper"),
        ("TE_CONV_DOWN_04_BUFFER_IN", "CONV_DOWN_04", "BUFFER_IN_01", "empty_container_return", ["conveyor"], "lower"),
    ]
    return [
        edge(edge_id, source, target, "handoff_path", flow_type, vehicles, layer, capacity=2)
        for edge_id, source, target, flow_type, vehicles, layer in specs
    ]


def build_conveyor_edges(params: MapParams) -> list[dict[str, Any]]:
    edges: list[dict[str, Any]] = []

    for index in range(1, 8):
        edges.append(
            edge(
                f"TE_CONV_UP_{index:02d}_{index + 1:02d}",
                f"CONV_UP_{index:02d}",
                f"CONV_UP_{index + 1:02d}",
                "conveyor_upper",
                "conveyor_upper_to_ctu",
                ["conveyor"],
                "upper",
                "one_way",
                54,
                3,
                1.2,
            )
        )
        edges.append(
            edge(
                f"TE_CONV_DOWN_{index + 1:02d}_{index:02d}",
                f"CONV_DOWN_{index + 1:02d}",
                f"CONV_DOWN_{index:02d}",
                "conveyor_lower",
                "conveyor_lower_return",
                ["conveyor"],
                "lower",
                "one_way",
                54,
                3,
                1.2,
            )
        )

    for spec in build_conveyor_branch_specs(params):
        index = int(spec["index"])
        branch_id = f"CONV_BRANCH_{index:02d}"
        main_source = str(spec["main_source"])
        target = str(spec["target"])
        vehicles = list(spec["vehicles"])
        edge_layer = str(spec["edge_layer"])
        flow_type = str(spec["flow_type"])
        role = str(spec["role"])
        if role == "lower_return_branch":
            edges.append(
                edge(
                    f"TE_CTU_EXIT_BRANCH_{index:02d}",
                    "CTU_EXIT_01",
                    branch_id,
                    "conveyor_branch",
                    flow_type,
                    vehicles,
                    edge_layer,
                    "one_way",
                    42,
                    2,
                    1.0,
                )
            )
            edges.append(
                edge(
                    f"TE_BRANCH_{index:02d}_CONV_DOWN_08",
                    branch_id,
                    "CONV_DOWN_08",
                    "conveyor_branch",
                    flow_type,
                    vehicles,
                    edge_layer,
                    "one_way",
                    35,
                    2,
                    1.0,
                )
            )
            continue

        edges.append(
            edge(
                f"TE_{main_source}_BRANCH_{index:02d}",
                main_source,
                branch_id,
                "conveyor_branch",
                flow_type,
                vehicles,
                edge_layer,
                "one_way",
                35,
                2,
                1.0,
            )
        )
        edges.append(
            edge(
                f"TE_BRANCH_{index:02d}_{target}",
                branch_id,
                target,
                "conveyor_branch",
                flow_type,
                vehicles,
                edge_layer,
                "one_way",
                80,
                2,
                1.0,
            )
        )

    edges.append(
        edge(
            "TE_CONV_UP_08_CTU_ENTRY",
            "CONV_UP_08",
            "CTU_ENTRY_01",
            "handoff_path",
            "conveyor_upper_to_ctu",
            ["conveyor", "ctu"],
            "upper",
            capacity=2,
        )
    )
    edges.append(
        edge(
            "TE_CTU_EXIT_CONV_DOWN_08",
            "CTU_EXIT_01",
            "CONV_DOWN_08",
            "handoff_path",
            "ctu_to_conveyor_return",
            ["ctu", "conveyor"],
            "lower",
            capacity=2,
        )
    )

    return edges


def build_ctu_edges() -> list[dict[str, Any]]:
    edges: list[dict[str, Any]] = [
        edge("TE_CTU_ENTRY_AISLE_01", "CTU_ENTRY_01", "CTU_AISLE_01", "handoff_path", "conveyor_upper_to_ctu", ["conveyor", "ctu"], "upper", capacity=2),
        edge("TE_CTU_ENTRY_QUEUE_01", "CTU_ENTRY_01", "CTU_QUEUE_POINT_01", "ctu_internal", "ctu_internal", ["ctu"], "ground", capacity=2),
        edge("TE_CTU_QUEUE_01_CONFLICT_01", "CTU_QUEUE_POINT_01", "CTU_CONFLICT_POINT_01", "ctu_internal", "ctu_internal", ["ctu"], "ground", capacity=1),
        edge("TE_CTU_CONFLICT_01_AISLE_01", "CTU_CONFLICT_POINT_01", "CTU_AISLE_01", "ctu_internal", "ctu_internal", ["ctu"], "ground", capacity=1),
    ]

    for index in range(1, 8):
        edges.append(
            edge(
                f"TE_CTU_AISLE_{index:02d}_{index + 1:02d}",
                f"CTU_AISLE_{index:02d}",
                f"CTU_AISLE_{index + 1:02d}",
                "ctu_internal",
                "ctu_internal",
                ["ctu"],
                "ground",
                "bidirectional",
                48,
            )
        )

    for index in range(1, 13):
        aisle_index = ((index - 1) % 8) + 1
        edges.append(
            edge(
                f"TE_CTU_AISLE_{aisle_index:02d}_STATION_{index:02d}",
                f"CTU_AISLE_{aisle_index:02d}",
                f"CTU_RACK_STATION_{index:02d}",
                "ctu_internal",
                "ctu_internal",
                ["ctu"],
                "ground",
                "bidirectional",
                28,
            )
        )

    edges.extend(
        [
            edge("TE_CTU_AISLE_08_EXIT", "CTU_AISLE_08", "CTU_EXIT_01", "handoff_path", "ctu_to_conveyor_return", ["ctu", "conveyor"], "lower", capacity=2),
            edge("TE_CTU_AISLE_08_CONFLICT_02", "CTU_AISLE_08", "CTU_CONFLICT_POINT_02", "ctu_internal", "ctu_internal", ["ctu"], "ground"),
            edge("TE_CTU_CONFLICT_02_QUEUE_02", "CTU_CONFLICT_POINT_02", "CTU_QUEUE_POINT_02", "ctu_internal", "ctu_internal", ["ctu"], "ground", capacity=2),
            edge("TE_CTU_QUEUE_02_EXIT", "CTU_QUEUE_POINT_02", "CTU_EXIT_01", "ctu_to_conveyor_return", "ctu_to_conveyor_return", ["ctu"], "ground", capacity=2),
            edge("TE_CTU_CONFLICT_01_02", "CTU_CONFLICT_POINT_01", "CTU_CONFLICT_POINT_02", "ctu_internal", "ctu_internal", ["ctu"], "ground", "bidirectional", 90),
        ]
    )

    return edges


def build_u_conveyor_edges() -> list[dict[str, Any]]:
    specs = [
        ("TE_CONV_DOWN_01_U_RIGHT_TOP", "CONV_DOWN_01", "U_CONV_RIGHT_TOP"),
        ("TE_U_RIGHT_TOP_BOTTOM", "U_CONV_RIGHT_TOP", "U_CONV_RIGHT_BOTTOM"),
        ("TE_U_RIGHT_BOTTOM_MID", "U_CONV_RIGHT_BOTTOM", "U_CONV_BOTTOM_MID"),
        ("TE_U_BOTTOM_MID_LEFT_BOTTOM", "U_CONV_BOTTOM_MID", "U_CONV_LEFT_BOTTOM"),
        ("TE_U_LEFT_BOTTOM_TOP", "U_CONV_LEFT_BOTTOM", "U_CONV_LEFT_TOP"),
        ("TE_U_LEFT_TOP_CONV_UP_01", "U_CONV_LEFT_TOP", "CONV_UP_01"),
        ("TE_INBOUND_U_LEFT_BOTTOM", "INBOUND_01", "U_CONV_LEFT_BOTTOM"),
        ("TE_U_RIGHT_BOTTOM_OUTBOUND", "U_CONV_RIGHT_BOTTOM", "OUTBOUND_01"),
        ("TE_U_BOTTOM_MID_REVIEW", "U_CONV_BOTTOM_MID", "REVIEW_01"),
    ]
    return [
        edge(
            edge_id,
            source,
            target,
            "u_conveyor_path",
            "u_conveyor_return",
            ["conveyor"],
            "ground",
            capacity=2,
            deadlock_relevant=False,
        )
        for edge_id, source, target in specs
    ]


def build_topology_edges(params: MapParams = PARAMS) -> list[dict[str, Any]]:
    return [
        *build_shuttle_edges(),
        *build_transfer_edges(),
        *build_conveyor_edges(params),
        *build_ctu_edges(),
        *build_u_conveyor_edges(),
    ]


def build_devices() -> list[dict[str, Any]]:
    return [
        device("SHUTTLE_01", "Shuttle 01", "shuttle", 180, 430, "SHUTTLE_STORAGE_ZONE", ["SHUTTLE_STORAGE_ZONE", "TRANSFER_ZONE"]),
        device("SHUTTLE_02", "Shuttle 02", "shuttle", 320, 560, "SHUTTLE_STORAGE_ZONE", ["SHUTTLE_STORAGE_ZONE", "TRANSFER_ZONE"]),
        device("SHUTTLE_03", "Shuttle 03", "shuttle", 520, 690, "SHUTTLE_STORAGE_ZONE", ["SHUTTLE_STORAGE_ZONE", "TRANSFER_ZONE"]),
        device("CTU_01", "CTU 01", "ctu", 1240, 260, "CTU_STORAGE_ZONE", ["CTU_STORAGE_ZONE", "DOUBLE_LAYER_CONVEYOR_ZONE"]),
        device("CTU_02", "CTU 02", "ctu", 1360, 430, "CTU_STORAGE_ZONE", ["CTU_STORAGE_ZONE", "DOUBLE_LAYER_CONVEYOR_ZONE"]),
        device("CTU_03", "CTU 03", "ctu", 1480, 590, "CTU_STORAGE_ZONE", ["CTU_STORAGE_ZONE", "DOUBLE_LAYER_CONVEYOR_ZONE"]),
        device("DEPALLETIZER_01", "Depalletizer 01", "depalletizer", 620, 300, "TRANSFER_ZONE", ["TRANSFER_ZONE"]),
        device("DEPALLETIZER_02", "Depalletizer 02", "depalletizer", 725, 300, "TRANSFER_ZONE", ["TRANSFER_ZONE"]),
        device("ELEVATOR_01", "Elevator 01", "elevator", 900, 520, "DOUBLE_LAYER_CONVEYOR_ZONE", ["DOUBLE_LAYER_CONVEYOR_ZONE", "TRANSFER_ZONE"]),
        device("CONVEYOR_UPPER_01", "Upper conveyor 01", "conveyor", 920, 380, "DOUBLE_LAYER_CONVEYOR_ZONE", ["DOUBLE_LAYER_CONVEYOR_ZONE", "CTU_STORAGE_ZONE"]),
        device("CONVEYOR_LOWER_01", "Lower conveyor 01", "conveyor", 990, 380, "DOUBLE_LAYER_CONVEYOR_ZONE", ["DOUBLE_LAYER_CONVEYOR_ZONE", "U_CONVEYOR_ZONE"]),
    ]


def build_layers() -> list[dict[str, Any]]:
    layer_ids = [
        "background",
        "zones",
        "shuttle_storage",
        "shuttle_routes",
        "transfer",
        "conveyor_upper",
        "conveyor_lower",
        "ctu_storage",
        "ctu_routes",
        "devices",
        "topology",
        "labels",
    ]
    return [
        {
            "id": layer_id,
            "name": layer_id.replace("_", " ").title(),
            "visible_by_default": layer_id != "topology",
            "debug_only": layer_id == "topology",
            "z_index": index * 10,
        }
        for index, layer_id in enumerate(layer_ids, start=1)
    ]


def infer_edge_zone(source: str, nodes_by_id: dict[str, dict[str, Any]]) -> str:
    return str(nodes_by_id.get(source, {}).get("zone_id", "DOUBLE_LAYER_CONVEYOR_ZONE"))


def build_resources(
    nodes: list[dict[str, Any]], edges: list[dict[str, Any]]
) -> list[dict[str, Any]]:
    resources: list[dict[str, Any]] = []
    nodes_by_id = {str(item["id"]): item for item in nodes}

    for item in nodes:
        if item["deadlock_relevant"]:
            resources.append(
                resource(
                    f"RES_NODE_{item['id']}",
                    f"Node resource {item['id']}",
                    "node",
                    str(item["id"]),
                    str(item["zone_id"]),
                    int(item["capacity"]),
                    True,
                )
            )

    for item in nodes:
        if item["type"] == "conveyor_branch":
            resources.append(
                resource(
                    f"RES_{item['id']}",
                    f"Conveyor branch resource {item['id']}",
                    "conveyor_segment",
                    str(item["id"]),
                    "DOUBLE_LAYER_CONVEYOR_ZONE",
                    int(item["capacity"]),
                    True,
                )
            )

    for item in edges:
        if item["deadlock_relevant"]:
            resource_type = (
                "conveyor_segment"
                if item["type"]
                in {"conveyor_upper", "conveyor_lower", "conveyor_branch"}
                else "edge"
            )
            resources.append(
                resource(
                    f"RES_EDGE_{item['id']}",
                    f"Edge resource {item['id']}",
                    resource_type,
                    str(item["id"]),
                    infer_edge_zone(str(item["source"]), nodes_by_id),
                    int(item["capacity"]),
                    True,
                )
            )

    resources.extend(
        [
            resource("RES_BUFFER_IN_01", "Buffer resource in 01", "buffer", "BUFFER_IN_01", "TRANSFER_ZONE", 2, True),
            resource("RES_BUFFER_OUT_01", "Buffer resource out 01", "buffer", "BUFFER_OUT_01", "TRANSFER_ZONE", 2, True),
            resource("RES_ELEVATOR_01", "Elevator resource 01", "elevator", "ELEVATOR_01", "DOUBLE_LAYER_CONVEYOR_ZONE", 1, True),
            resource("RES_REVIEW_01", "Manual review lane resource 01", "review_lane", "REVIEW_01", "U_CONVEYOR_ZONE", 1, True),
        ]
    )
    return resources


def evenly_spaced(start: float, end: float, count: int) -> list[float]:
    if count <= 1:
        return [start]
    step = (end - start) / (count - 1)
    return [start + step * index for index in range(count)]


def build_map(params: MapParams = PARAMS) -> dict[str, Any]:
    visual_blocks = build_visual_blocks(params)
    topology_nodes = build_topology_nodes(params)
    topology_edges = build_topology_edges(params)
    return {
        "meta": {
            "map_id": "cad_map_v3",
            "name": "Warehouse CAD simulation map V3",
            "version": "0.4.0",
            "width": params.canvas_width,
            "height": params.canvas_height,
            "description": "Offline simulation map for shuttle storage, CTU storage, and double-layer conveyors.",
            "coordinate_system": "canvas_px_origin_top_left",
            "is_demo_data": True,
        },
        "zones": build_zones(params),
        "visual_blocks": visual_blocks,
        "topology_nodes": topology_nodes,
        "topology_edges": topology_edges,
        "devices": build_devices(),
        "simulation_resources": build_resources(topology_nodes, topology_edges),
        "layers": build_layers(),
    }


def main() -> None:
    OUTPUT_PATH.parent.mkdir(parents=True, exist_ok=True)
    warehouse_map = build_map()
    temp_path = OUTPUT_PATH.with_suffix(".json.tmp")
    with temp_path.open("w", encoding="utf-8") as file:
        json.dump(warehouse_map, file, ensure_ascii=False, indent=2)
        file.write("\n")
    temp_path.replace(OUTPUT_PATH)
    visual_blocks = warehouse_map["visual_blocks"]
    print(f"Generated {OUTPUT_PATH}")
    print(
        "shuttle_storage_goods_count",
        count_visual_blocks(visual_blocks, "shuttle_storage_goods"),
    )
    print(
        "shuttle_route_count",
        count_visual_blocks(visual_blocks, "shuttle_travel_route"),
    )
    print(
        "shuttle_lift_route_count",
        count_visual_blocks(visual_blocks, "shuttle_lift_route"),
    )
    print("ctu_rack_count", count_visual_blocks(visual_blocks, "ctu_rack_block"))
    print("ctu_route_count", count_visual_blocks(visual_blocks, "ctu_travel_route"))
    print(
        "conveyor_branch_count",
        count_visual_blocks(visual_blocks, "conveyor_branch"),
    )
    print(
        "skipped_storage_due_to_route_overlap",
        GENERATION_STATS["skipped_storage_due_to_route_overlap"],
    )
    print(
        "skipped_ctu_rack_due_to_route_overlap",
        GENERATION_STATS["skipped_ctu_rack_due_to_route_overlap"],
    )


if __name__ == "__main__":
    main()
