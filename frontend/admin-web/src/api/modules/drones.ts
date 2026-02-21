import { http } from '@/api/http'
import type { ApiEnvelope, Drone, DroneTelemetry } from '@/api/types'
export type DroneCreate = {
  drone_code: string
  sn_code: string
  status: string
  battery_pct: number
  payload_capacity_kg: number
  lat?: number | null
  lng?: number | null
  altitude_m?: number | null
  speed_mps?: number | null
}
export const dronesApi = {
  async list(): Promise<Drone[]> {
    const resp = await http.get<ApiEnvelope<Drone[]>>('/api/v1/drones')
    return resp.data.data
  },
  async get(id: number): Promise<Drone> {
    const resp = await http.get<ApiEnvelope<Drone>>(`/api/v1/drones/${id}`)
    return resp.data.data
  },
  async telemetry(id: number): Promise<DroneTelemetry[]> {
    const resp = await http.get<ApiEnvelope<DroneTelemetry[]>>(`/api/v1/drones/${id}/telemetry`)
    return resp.data.data
  },
  async activeRoute(id: number): Promise<any> {
    const resp = await http.get<ApiEnvelope<any>>(`/api/v1/drones/${id}/active-route`)
    return resp.data.data
  },
  async create(payload: DroneCreate): Promise<Drone> {
    const resp = await http.post<ApiEnvelope<Drone>>('/api/v1/drones', payload)
    return resp.data.data
  },
  async update(id: number, payload: Partial<DroneCreate>): Promise<Drone> {
    const resp = await http.patch<ApiEnvelope<Drone>>(`/api/v1/drones/${id}`, payload)
    return resp.data.data
  },
  async manualDispatch(id: number, payload: { lat: number; lng: number }): Promise<any> {
    const resp = await http.post<ApiEnvelope<any>>(`/api/v1/drones/${id}/manual-dispatch`, payload)
    return resp.data.data
  },
}
