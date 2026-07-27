from app.services.map_service import (
    get_map_file_path,
    get_map_summary,
    load_current_map,
    validate_map_data,
)


def test_load_current_map_returns_valid_model() -> None:
    current_map = load_current_map()

    assert current_map.meta.map_id == "cad_map_v3"
    assert len(current_map.zones) >= 6
    assert len(current_map.topology_nodes) >= 70
    assert len(current_map.topology_edges) >= 70


def test_validate_map_data_accepts_loaded_payload() -> None:
    current_map = load_current_map()
    validated = validate_map_data(current_map.model_dump())

    assert validated.meta.map_id == current_map.meta.map_id


def test_get_map_file_path_points_to_generated_map() -> None:
    assert get_map_file_path().name == "cad_map_v3.json"
    assert get_map_file_path().exists()


def test_get_map_summary_returns_expected_statistics() -> None:
    summary = get_map_summary()

    assert summary.map_id == "cad_map_v3"
    assert summary.zone_count >= 6
    assert summary.visual_block_count > 0
    assert summary.topology_node_count >= 70
    assert summary.topology_edge_count >= 70
    assert summary.simulation_resource_count == summary.resource_count
    assert summary.shuttle_storage_goods_count >= 800
    assert summary.shuttle_route_count + summary.shuttle_lift_route_count >= 80
    assert summary.shuttle_travel_route_count == summary.shuttle_route_count
    assert summary.shuttle_total_route_count >= 80
    assert summary.shuttle_deadlock_resource_count >= 20
    assert summary.ctu_rack_count >= 40
    assert summary.ctu_route_count >= 20
    assert summary.ctu_travel_route_count == summary.ctu_route_count
    assert summary.ctu_deadlock_resource_count >= 20
    assert summary.conveyor_upper_count >= 8
    assert summary.conveyor_lower_count >= 8
    assert summary.conveyor_branch_count >= 7
    assert summary.conveyor_resource_count >= 10
    assert summary.double_layer_conveyor_resource_count == summary.conveyor_resource_count
    assert summary.deadlock_relevant_node_count > 0
    assert summary.deadlock_relevant_edge_count > 0
    assert summary.deadlock_relevant_resource_count > 0
    assert summary.is_demo_data is True
