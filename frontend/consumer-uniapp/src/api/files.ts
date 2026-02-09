import { request } from '@/utils/request';
import { uploadFile } from '@/utils/upload';

export async function getMyAvatarUrl(): Promise<string> {
  const data = await request<{ url: string | null }>({
    url: '/files/avatar/url',
    method: 'GET',
    needAuth: true,
  });
  return data?.url || '';
}

export async function uploadMyAvatar(filePath: string): Promise<void> {
  await uploadFile({
    url: '/files/avatar',
    filePath,
    name: 'image',
    needAuth: true,
  });
}

