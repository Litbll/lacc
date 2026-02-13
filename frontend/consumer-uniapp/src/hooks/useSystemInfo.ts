import { ref } from 'vue';

export function useSystemInfo() {
    const statusBarHeight = ref(0);
    const titleBarHeight = ref(44); 
    const navHeight = ref(64);
    const windowWidth = ref(375);
    const windowHeight = ref(667);
    const safeAreaBottom = ref(0);

    const info = uni.getSystemInfoSync();
    statusBarHeight.value = info.statusBarHeight || 0;
    windowWidth.value = info.windowWidth;
    windowHeight.value = info.windowHeight;
    safeAreaBottom.value = info.safeAreaInsets?.bottom || 0;

    
    const menuButtonInfo = uni.getMenuButtonBoundingClientRect();
    
    titleBarHeight.value = (menuButtonInfo.top - statusBarHeight.value) * 2 + menuButtonInfo.height;
    navHeight.value = statusBarHeight.value + titleBarHeight.value;
    

    return {
        statusBarHeight,
        titleBarHeight,
        navHeight,
        windowWidth,
        windowHeight,
        safeAreaBottom
    };
}
