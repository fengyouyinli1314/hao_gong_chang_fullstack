import json
from pathlib import Path

from app.schemas.map_schema import WarehouseMap


PROJECT_ROOT = Path(__file__).resolve().parents[2]
MAP_PATH = PROJECT_ROOT / "data" / "maps" / "cad_map_v3.json"
GENERATOR_PATH = PROJECT_ROOT / "scripts" / "generate_cad_map_v3.py"


def test_generate_cad_map_script_exists_and_builds_valid_payload() -> None:
    assert GENERATOR_PATH.exists()

    namespace: dict[str, object] = {
        "__name__": "cad_map_v3_generator_test",
        "__file__": str(GENERATOR_PATH),
    }
    exec(GENERATOR_PATH.read_text(encoding="utf-8"), namespace)
    payload = namespace["build_map"]()

    WarehouseMap.model_validate(payload)
    assert MAP_PATH.exists()


def test_cad_map_top_level_fields_and_schema_are_valid() -> None:
    payload = json.loads(MAP_PATH.read_text(encoding="utf-8"))

    assert set(payload.keys()) == {
        "meta",
        "zones",
        "visual_blocks",
        "topology_nodes",
        "topology_edges",
        "devices",
        "simulation_resources",
        "layers",
    }
    validated = WarehouseMap.model_validate(payload)
    assert validated.meta.map_id == "cad_map_v3"
    assert validated.meta.is_demo_data is True


def test_cad_map_contains_required_zones_and_visual_blocks() -> None:
    payload = json.loads(MAP_PATH.read_text(encoding="utf-8"))
    zones = {zone["id"] for zone in payload["zones"]}
    visual_blocks = payload["visual_blocks"]

    assert len(zones) >= 6
    assert "SHUTTLE_STORAGE_ZONE" in zones
    assert "CTU_STORAGE_ZONE" in zones
    assert "DOUBLE_LAYER_CONVEYOR_ZONE" in zones
    assert len(visual_blocks) > 0
    assert count_by_type(visual_blocks, "shuttle_storage_goods") >= 800
    assert (
        count_by_type(visual_blocks, "shuttle_travel_route")
        + count_by_type(visual_blocks, "shuttle_lift_route")
    ) >= 80
    assert count_by_type(visual_blocks, "ctu_rack_block") >= 40
    assert count_by_type(visual_blocks, "ctu_travel_route") >= 20
    assert count_by_type(visual_blocks, "conveyor_upper") >= 8
    assert count_by_type(visual_blocks, "conveyor_lower") >= 8
    assert count_by_type(visual_blocks, "conveyor_branch") >= 7


def test_cad_map_keeps_stable_zone_layout_coordinates() -> None:
    payload = json.loads(MAP_PATH.read_text(encoding="utf-8"))
    zones = {zone["id"]: zone for zone in payload["zones"]}

    assert zones["SHUTTLE_STORAGE_ZONE"]["x"] == 60
    assert zones["SHUTTLE_STORAGE_ZONE"]["y"] == 330
    assert zones["PALLETIZING_ZONE"]["x"] == 70
    assert zones["PALLETIZING_ZONE"]["y"] == 90
    assert zones["TRANSFER_ZONE"]["x"] == 420
    assert zones["TRANSFER_ZONE"]["y"] == 230
    assert zones["DOUBLE_LAYER_CONVEYOR_ZONE"]["x"] == 880
    assert zones["DOUBLE_LAYER_CONVEYOR_ZONE"]["y"] == 120
    assert zones["CTU_STORAGE_ZONE"]["x"] == 1080
    assert zones["CTU_STORAGE_ZONE"]["y"] == 120
    assert zones["U_CONVEYOR_ZONE"]["x"] == 820
    assert zones["U_CONVEYOR_ZONE"]["y"] == 690


def test_conveyor_branches_are_synchronized_across_map_sections() -> None:
    payload = json.loads(MAP_PATH.read_text(encoding="utf-8"))
    expected_visual_ids = {f"VB_CONV_BRANCH_{index:02d}" for index in range(1, 8)}
    expected_node_ids = {f"CONV_BRANCH_{index:02d}" for index in range(1, 8)}
    expected_resource_ids = {f"RES_CONV_BRANCH_{index:02d}" for index in range(1, 8)}
    visual_blocks_by_id = {block["id"]: block for block in payload["visual_blocks"]}
    nodes_by_id = {node["id"]: node for node in payload["topology_nodes"]}
    resource_ids = {resource["id"] for resource in payload["simulation_resources"]}
    edge_pairs = {
        (edge["source"], edge["target"])
        for edge in payload["topology_edges"]
    }

    assert expected_visual_ids.issubset(visual_blocks_by_id)
    assert expected_node_ids.issubset(nodes_by_id)
    assert expected_resource_ids.issubset(resource_ids)
    original_branch_y_values = [
        visual_blocks_by_id[f"VB_CONV_BRANCH_{index:02d}"]["y"]
        for index in range(1, 7)
    ]
    assert original_branch_y_values == sorted(original_branch_y_values)
    assert visual_blocks_by_id["VB_CONV_BRANCH_07"]["y"] < visual_blocks_by_id["VB_CONV_BRANCH_01"]["y"]
    for index in range(1, 8):
        visual_block = visual_blocks_by_id[f"VB_CONV_BRANCH_{index:02d}"]
        node = nodes_by_id[f"CONV_BRANCH_{index:02d}"]
        assert node["type"] == "conveyor_branch"
        assert {"conveyor", "ctu"}.issubset(set(node["allowed_vehicle_types"]))
        assert node["deadlock_relevant"] is True
        assert node["x"] == visual_block["x"] + visual_block["width"]
        assert node["y"] == visual_block["y"]
        assert any(
            f"CONV_BRANCH_{index:02d}" in edge_pair
            for edge_pair in edge_pairs
        )


def test_required_handoff_topology_edges_are_present() -> None:
    payload = json.loads(MAP_PATH.read_text(encoding="utf-8"))
    edge_pairs = {
        (edge["source"], edge["target"])
        for edge in payload["topology_edges"]
    }

    assert ("CONV_UP_08", "CTU_ENTRY_01") in edge_pairs
    assert ("CTU_ENTRY_01", "CTU_AISLE_01") in edge_pairs
    assert ("CTU_AISLE_08", "CTU_EXIT_01") in edge_pairs
    assert ("CTU_EXIT_01", "CONV_DOWN_08") in edge_pairs
    assert ("CONV_DOWN_01", "U_CONV_RIGHT_TOP") in edge_pairs
    assert ("U_CONV_LEFT_TOP", "CONV_UP_01") in edge_pairs


def test_storage_and_ctu_blocks_do_not_overlap_travel_routes() -> None:
    payload = json.loads(MAP_PATH.read_text(encoding="utf-8"))
    visual_blocks = payload["visual_blocks"]
    shuttle_corridors = [
        block
        for block in visual_blocks
        if block["type"] in {"shuttle_travel_route", "shuttle_lift_route"}
    ]
    shuttle_storage_blocks = [
        block
        for block in visual_blocks
        if block["type"] == "shuttle_storage_goods"
    ]
    ctu_corridors = [
        block for block in visual_blocks if block["type"] == "ctu_travel_route"
    ]
    ctu_rack_blocks = [
        block for block in visual_blocks if block["type"] == "ctu_rack_block"
    ]

    assert shuttle_storage_blocks
    assert shuttle_corridors
    assert ctu_rack_blocks
    assert ctu_corridors
    assert not any(
        rects_intersect(storage_block, corridor)
        for storage_block in shuttle_storage_blocks
        for corridor in shuttle_corridors
    )
    assert not any(
        rects_intersect(rack_block, corridor)
        for rack_block in ctu_rack_blocks
        for corridor in ctu_corridors
    )


def test_cad_map_contains_required_topology() -> None:
    payload = json.loads(MAP_PATH.read_text(encoding="utf-8"))
    node_ids = {node["id"] for node in payload["topology_nodes"]}
    edge_pairs = {
        (edge["source"], edge["target"], edge["flow_type"])
        for edge in payload["topology_edges"]
    }
    edge_types = {edge["type"] for edge in payload["topology_edges"]}
    edge_layers = {edge["layer"] for edge in payload["topology_edges"]}

    assert len(node_ids) >= 70
    assert len(edge_pairs) >= 70
    assert {
        "SHUTTLE_EXIT_01",
        "CTU_ENTRY_01",
        "CTU_EXIT_01",
        "CONV_UP_01",
        "CONV_DOWN_01",
    }.issubset(node_ids)
    assert ("SHUTTLE_AISLE_01", "SHUTTLE_MAIN_CROSS_01", "shuttle_internal") in edge_pairs
    assert ("CONV_UP_01", "CONV_UP_02", "conveyor_upper_to_ctu") in edge_pairs
    assert ("CONV_DOWN_02", "CONV_DOWN_01", "conveyor_lower_return") in edge_pairs
    assert "shuttle_internal" in edge_types
    assert "ctu_internal" in edge_types
    assert "upper" in edge_layers
    assert "lower" in edge_layers
    assert count_ids_by_prefix(node_ids, "SHUTTLE_AISLE_") >= 12
    assert count_ids_by_prefix(node_ids, "CTU_AISLE_") >= 8
    assert count_ids_by_prefix(node_ids, "CTU_RACK_STATION_") >= 12
    assert count_ids_by_prefix(node_ids, "CONV_UP_") >= 8
    assert count_ids_by_prefix(node_ids, "CONV_DOWN_") >= 8


def test_cad_map_contains_deadlock_relevant_resources() -> None:
    payload = json.loads(MAP_PATH.read_text(encoding="utf-8"))
    resources = payload["simulation_resources"]

    assert (
        count_deadlock_resources(resources, "SHUTTLE_STORAGE_ZONE") >= 20
    )
    assert count_deadlock_resources(resources, "CTU_STORAGE_ZONE") >= 20
    assert (
        count_deadlock_resources(resources, "DOUBLE_LAYER_CONVEYOR_ZONE") >= 10
    )


def count_by_type(items: list[dict[str, object]], item_type: str) -> int:
    return sum(1 for item in items if item["type"] == item_type)


def count_ids_by_prefix(item_ids: set[str], prefix: str) -> int:
    return sum(1 for item_id in item_ids if item_id.startswith(prefix))


def count_deadlock_resources(
    resources: list[dict[str, object]], zone_id: str
) -> int:
    return sum(
        1
        for resource in resources
        if resource["deadlock_relevant"] and resource["zone_id"] == zone_id
    )


def rects_intersect(a: dict[str, object], b: dict[str, object]) -> bool:
    return not (
        float(a["x"]) + float(a["width"]) <= float(b["x"])
        or float(b["x"]) + float(b["width"]) <= float(a["x"])
        or float(a["y"]) + float(a["height"]) <= float(b["y"])
        or float(b["y"]) + float(b["height"]) <= float(a["y"])
    )
