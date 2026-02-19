<script setup lang="ts">
import { onLaunch } from '@dcloudio/uni-app'
import { useUserStore } from './stores/user'

onLaunch(() => {
  const userStore = useUserStore()
  userStore.loadFromStorage()
})
</script>

<style>
@import './styles/global.css';
@import './styles/liquid-glass.css';
</style>
