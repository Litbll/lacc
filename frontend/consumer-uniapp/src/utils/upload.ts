import { getApiBaseUrl } from '@/utils/request';

type UploadOptions = {
  url: string;
  filePath: string;
  name?: string;
  formData?: Record<string, any>;
  needAuth?: boolean;
};

export function uploadFile<T = any>(options: UploadOptions): Promise<T> {
  const { url, filePath, name = 'file', formData, needAuth } = options;

  const headers: Record<string, string> = {};
  if (needAuth) {
    const token = uni.getStorageSync('token');
    if (!token) {
      uni.showToast({ title: '请先登录', icon: 'none' });
      return Promise.reject(new Error('未登录'));
    }
    headers.Authorization = `Bearer ${token}`;
  }

  return new Promise((resolve, reject) => {
    uni.uploadFile({
      url: `${getApiBaseUrl()}${url}`,
      filePath,
      name,
      formData,
      header: headers,
      success: (res) => {
        const status = (res as any).statusCode ?? 0;
        const raw = (res as any).data;
        let payload: any = raw;
        try {
          if (typeof raw === 'string') payload = JSON.parse(raw);
        } catch {
          // ignore
        }

        if (status >= 200 && status < 300) {
          if (payload && typeof payload === 'object' && payload.ok && 'data' in payload) {
            resolve(payload.data as T);
            return;
          }
          resolve(payload as T);
          return;
        }

        const msg =
          (payload && typeof payload === 'object' && payload.detail) ||
          (payload && typeof payload === 'object' && payload.message) ||
          `上传失败（${status}）`;
        uni.showToast({ title: String(msg), icon: 'none' });
        reject(new Error(String(msg)));
      },
      fail: (err) => {
        uni.showToast({ title: '上传失败', icon: 'none' });
        reject(err);
      },
    });
  });
}
