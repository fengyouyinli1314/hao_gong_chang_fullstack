import { http } from './http'
import type { MapSummary, WarehouseMap } from '@/types/map'

export interface HealthResponse {
  status: string
  service: string
}

export async function getHealth(): Promise<HealthResponse> {
  const response = await http.get<HealthResponse>('/health')
  return response.data
}

export async function getCurrentMap(): Promise<WarehouseMap> {
  const response = await http.get<WarehouseMap>('/maps/current')
  return response.data
}

export async function getMapSummary(): Promise<MapSummary> {
  const response = await http.get<MapSummary>('/maps/summary')
  return response.data
}
