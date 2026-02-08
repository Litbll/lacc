import AMapLoader from '@amap/amap-jsapi-loader';

/**
 * AMap Configuration Utility
 * 
 * USER: Please replace the placeholder values below with your actual keys.
 */
const AMAP_CONFIG = {
    key: '66bb08e87324b18d2ee73528ac479815', // 申请好的Web端开发者Key
    securityJsCode: '976850e9511d4c72510b20c9fb01e774', // 安全密钥
    version: '2.0', // JSAPI 版本
    plugins: [
        'AMap.ControlBar',
        'AMap.ToolBar',
        'AMap.Scale',
        'AMap.MapType',
        'AMap.PolyEditor',
        'AMap.MarkerCluster',
        'AMap.MoveAnimation'
    ]
};

// Required for AMap 2.0+ security policy
if (typeof window !== 'undefined') {
    (window as any)._AMapSecurityConfig = {
        securityJsCode: AMAP_CONFIG.securityJsCode,
    };
}

export async function loadAMap() {
    return AMapLoader.load({
        key: AMAP_CONFIG.key,
        version: AMAP_CONFIG.version,
        plugins: AMAP_CONFIG.plugins,
    });
}
