from app.api.routes.health import health_check
from app.api.routes.maps import read_current_map, read_map_summary, router
from app.main import app
from fastapi.testclient import TestClient


def test_health_route_function_still_returns_ok() -> None:
    assert health_check()["status"] == "ok"


def test_map_routes_are_registered() -> None:
    paths = {getattr(route, "path", None) for route in router.routes}

    assert "/current" in paths
    assert "/summary" in paths


def test_current_map_route_returns_required_top_level_fields() -> None:
    payload = read_current_map().model_dump()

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


def test_map_summary_route_returns_expected_counts() -> None:
    summary = read_map_summary().model_dump()

    assert summary["zone_count"] >= 6
    assert summary["visual_block_count"] > 0
    assert summary["topology_node_count"] >= 70
    assert summary["topology_edge_count"] >= 70
    assert summary["simulation_resource_count"] == summary["resource_count"]
    assert summary["shuttle_storage_goods_count"] >= 800
    assert summary["shuttle_route_count"] + summary["shuttle_lift_route_count"] >= 80
    assert summary["shuttle_travel_route_count"] == summary["shuttle_route_count"]
    assert summary["shuttle_total_route_count"] >= 80
    assert summary["shuttle_deadlock_resource_count"] >= 20
    assert summary["ctu_rack_count"] >= 40
    assert summary["ctu_route_count"] >= 20
    assert summary["ctu_travel_route_count"] == summary["ctu_route_count"]
    assert summary["ctu_deadlock_resource_count"] >= 20
    assert summary["conveyor_upper_count"] >= 8
    assert summary["conveyor_lower_count"] >= 8
    assert summary["conveyor_branch_count"] >= 7
    assert summary["conveyor_resource_count"] >= 10
    assert summary["double_layer_conveyor_resource_count"] == summary["conveyor_resource_count"]
    assert summary["deadlock_relevant_resource_count"] > 0
    assert summary["is_demo_data"] is True


def test_api_routes_return_200() -> None:
    client = TestClient(app)

    assert client.get("/api/health").status_code == 200
    assert client.get("/api/maps/current").status_code == 200
    assert client.get("/api/maps/summary").status_code == 200
