from fastapi import APIRouter

from app.schemas.map_schema import MapSummary, WarehouseMap
from app.services.map_service import get_current_map, get_map_summary


router = APIRouter()


@router.get("/current", response_model=WarehouseMap)
def read_current_map() -> WarehouseMap:
    return get_current_map()


@router.get("/summary", response_model=MapSummary)
def read_map_summary() -> MapSummary:
    return get_map_summary()
