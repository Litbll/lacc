<script setup lang="ts">
import { onLaunch, onShow, onHide } from "@dcloudio/uni-app";
onLaunch(() => {
  console.log("App Launch");
});
onShow(() => {
  console.log("App Show");
});
onHide(() => {
  console.log("App Hide");
});
</script>
<style lang="scss">
/* 每个页面公共css */
@use "@/styles/theme.scss" as *;
.container { padding: 40rpx; }

page {
  background-color: $app-bg;
  color: $text-main;
  font-family: -apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, sans-serif;
  -webkit-font-smoothing: antialiased;
}

/* Global defaults (mini-app friendly) */
view,
text,
input,
textarea,
scroll-view,
image {
  box-sizing: border-box;
}

/* Global utility styles */
.glass {
  @include glass-panel;
  box-shadow: $shadow-md;
  border-radius: $radius-md;
}

.glass-light {
  background: rgba(255, 255, 255, 0.65);
  border: 1px solid rgba(255, 255, 255, 0.6);
  backdrop-filter: blur(14px) saturate(180%);
}

.shadow-sm {
  box-shadow: 0 8rpx 24rpx rgba(2, 6, 23, 0.05);
}

.shadow-lg {
  box-shadow: 0 28rpx 90rpx rgba(2, 6, 23, 0.14);
}

.shadow-premium {
  box-shadow: 0 30rpx 100rpx rgba(30, 27, 75, 0.22);
}

.pressable {
  transition: transform 0.18s ease, filter 0.18s ease;
  &:active {
    transform: scale(0.98);
    filter: brightness(0.98);
  }
}

.text-muted {
  color: $text-muted;
}

.safe-bottom {
  @include safe-bottom;
}

.fade-in {
  animation: fadeIn 0.5s ease-out;
}

@keyframes fadeIn {
  from { opacity: 0; transform: translateY(20rpx); }
  to { opacity: 1; transform: translateY(0); }
}
</style>
