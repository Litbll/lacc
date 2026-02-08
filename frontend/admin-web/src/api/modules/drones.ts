import { http } from '@/api/http'
import type { ApiEnvelope, Drone, DroneTelemetry } from '@/api/types'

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
}

