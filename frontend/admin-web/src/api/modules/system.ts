import { http } from '@/api/http'
import type { AdminAccount, ApiEnvelope, ConsumerUser, Department, Employee, Role } from '@/api/types'

export type DepartmentCreate = { name: string; parent_id?: number | null }
export type RoleCreate = { code: string; name: string; description?: string | null; data_scope?: string }
export type RoleUpdate = { name?: string; description?: string | null; data_scope?: string }
export type RolePermissionsUpdate = { permission_codes: string[] }
export type AdminProfileUpdate = { display_name?: string | null }
export type AdminPasswordUpdate = { current_password: string; new_password: string }
export type AppConfigPayload = Record<string, any>

export type EmployeeCreate = {
  username: string
  display_name: string
  password: string
  department_id?: number | null
  supervisor_id?: number | null
  role_ids?: number[]
  is_active?: boolean
}

export type EmployeeUpdate = {
  display_name?: string
  department_id?: number | null
  supervisor_id?: number | null
  role_ids?: number[] | null
  is_active?: boolean
}

export const systemApi = {
  async departments(): Promise<Department[]> {
    const resp = await http.get<ApiEnvelope<Department[]>>('/api/v1/admin/departments')
    return resp.data.data
  },
  async createDepartment(payload: DepartmentCreate): Promise<Department> {
    const resp = await http.post<ApiEnvelope<Department>>('/api/v1/admin/departments', payload)
    return resp.data.data
  },

  async permissions(): Promise<Array<{ id: number; code: string; name: string; description: string | null }>> {
    const resp = await http.get<ApiEnvelope<any[]>>('/api/v1/admin/permissions')
    return resp.data.data
  },
  async roles(): Promise<Role[]> {
    const resp = await http.get<ApiEnvelope<Role[]>>('/api/v1/admin/roles')
    return resp.data.data
  },
  async createRole(payload: RoleCreate): Promise<Role> {
    const resp = await http.post<ApiEnvelope<Role>>('/api/v1/admin/roles', payload)
    return resp.data.data
  },
  async updateRole(roleId: number, payload: RoleUpdate): Promise<Role> {
    const resp = await http.put<ApiEnvelope<Role>>(`/api/v1/admin/roles/${roleId}`, payload)
    return resp.data.data
  },
  async deleteRole(roleId: number): Promise<void> {
    await http.delete<ApiEnvelope<{ deleted: boolean }>>(`/api/v1/admin/roles/${roleId}`)
  },
  async replaceRolePermissions(roleId: number, payload: RolePermissionsUpdate): Promise<{ role_id: number }> {
    const resp = await http.put<ApiEnvelope<{ role_id: number }>>(`/api/v1/admin/roles/${roleId}/permissions`, payload)
    return resp.data.data
  },

  async employees(): Promise<Employee[]> {
    const resp = await http.get<ApiEnvelope<Employee[]>>('/api/v1/admin/employees')
    return resp.data.data
  },
  async createEmployee(payload: EmployeeCreate): Promise<Employee> {
    const resp = await http.post<ApiEnvelope<Employee>>('/api/v1/admin/employees', payload)
    return resp.data.data
  },
  async updateEmployee(adminId: number, payload: EmployeeUpdate): Promise<Employee> {
    const resp = await http.patch<ApiEnvelope<Employee>>(`/api/v1/admin/employees/${adminId}`, payload)
    return resp.data.data
  },
  async resetEmployeePassword(adminId: number, password: string): Promise<void> {
    await http.post<ApiEnvelope<{ id: number }>>(`/api/v1/admin/employees/${adminId}/reset-password`, { password })
  },

  async consumers(): Promise<ConsumerUser[]> {
    const resp = await http.get<ApiEnvelope<ConsumerUser[]>>('/api/v1/admin/consumers')
    return resp.data.data
  },
  async updateConsumer(userId: number, isActive: boolean): Promise<ConsumerUser> {
    const resp = await http.patch<ApiEnvelope<ConsumerUser>>(`/api/v1/admin/consumers/${userId}`, { is_active: isActive })
    return resp.data.data
  },
  async resetConsumerPassword(userId: number, password: string): Promise<void> {
    await http.post<ApiEnvelope<{ id: number }>>(`/api/v1/admin/consumers/${userId}/reset-password`, { password })
  },

  async updateMe(payload: AdminProfileUpdate): Promise<AdminAccount> {
    const resp = await http.patch<ApiEnvelope<AdminAccount>>('/api/v1/admin/me', payload)
    return resp.data.data
  },
  async updateMyPassword(payload: AdminPasswordUpdate): Promise<void> {
    await http.post<ApiEnvelope<{ id: number }>>('/api/v1/admin/me/password', payload)
  },

  async getAdminConfig(): Promise<AppConfigPayload> {
    const resp = await http.get<ApiEnvelope<AppConfigPayload>>('/api/v1/admin/app/config')
    return resp.data.data
  },
  async updateAdminConfig(payload: AppConfigPayload): Promise<AppConfigPayload> {
    const resp = await http.put<ApiEnvelope<AppConfigPayload>>('/api/v1/admin/app/config', { payload })
    return resp.data.data
  },
}
