import { ref } from 'vue';

export function useSystemInfo() {
    const statusBarHeight = ref(0);
    const titleBarHeight = ref(44); // Default for most devices
    const navHeight = ref(64);
    const windowWidth = ref(375);
    const windowHeight = ref(667);
    const safeAreaBottom = ref(0);

    const info = uni.getSystemInfoSync();
    statusBarHeight.value = info.statusBarHeight || 0;
    windowWidth.value = info.windowWidth;
    windowHeight.value = info.windowHeight;
    safeAreaBottom.value = info.safeAreaInsets?.bottom || 0;

    // #ifdef MP-WEIXIN
    const menuButtonInfo = uni.getMenuButtonBoundingClientRect();
    // Calculate title bar height based on menu button position
    titleBarHeight.value = (menuButtonInfo.top - statusBarHeight.value) * 2 + menuButtonInfo.height;
    navHeight.value = statusBarHeight.value + titleBarHeight.value;
    // #endif

    return {
        statusBarHeight,
        titleBarHeight,
        navHeight,
        windowWidth,
        windowHeight,
        safeAreaBottom
    };
}
