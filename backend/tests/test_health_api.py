from app.api.routes.health import health_check, router


def test_health_check() -> None:
    assert health_check() == {
        "status": "ok",
        "service": "warehouse-simulation-api",
    }


def test_health_route_is_registered() -> None:
    paths = {getattr(route, "path", None) for route in router.routes}

    assert "/health" in paths
