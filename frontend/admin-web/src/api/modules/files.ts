import { http } from '@/api/http'
import type { ApiEnvelope } from '@/api/types'

export type PublicImageUploadResult = {
  object_key: string
  url: string
}

export const filesApi = {
  async uploadPublicImage(file: File): Promise<PublicImageUploadResult> {
    const fd = new FormData()
    fd.append('image', file)
    const resp = await http.post<ApiEnvelope<PublicImageUploadResult>>('/api/v1/files/public-image', fd, {
      headers: { 'Content-Type': 'multipart/form-data' },
    })
    return resp.data.data
  },
}

