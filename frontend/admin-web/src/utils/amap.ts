import AMapLoader from '@amap/amap-jsapi-loader'

type AMapConfig = {
  key: string
  securityJsCode: string
  version: string
  plugins: string[]
}

function amapConfig(): AMapConfig {
  const envKey = (import.meta.env.VITE_AMAP_KEY as string | undefined) || ''
  const envSec = (import.meta.env.VITE_AMAP_SECURITY_JS_CODE as string | undefined) || ''

  // fallback: keep current local default so the project works out-of-the-box
  const key = envKey || '66bb08e87324b18d2ee73528ac479815'
  const securityJsCode = envSec || '976850e9511d4c72510b20c9fb01e774'

  return {
    key,
    securityJsCode,
    version: '2.0',
    plugins: [
      'AMap.ControlBar',
      'AMap.ToolBar',
      'AMap.Scale',
      'AMap.MapType',
      'AMap.PolyEditor',
      'AMap.MarkerCluster',
      'AMap.MoveAnimation',
      'AMap.HeatMap',
    ],
  }
}

export async function loadAMap() {
  const config = amapConfig()

  if (typeof window !== 'undefined') {
    ;(window as any)._AMapSecurityConfig = {
      securityJsCode: config.securityJsCode,
    }
  }

  return AMapLoader.load({
    key: config.key,
    version: config.version,
    plugins: config.plugins,
  })
}
