<script setup lang="ts">
import { computed, reactive, ref, onMounted, onBeforeUnmount } from 'vue'
import { useRoute, useRouter } from 'vue-router'
import { ElMessage } from 'element-plus'
import * as Icons from '@element-plus/icons-vue'
import { useAuthStore } from '@/stores/auth'

const auth = useAuthStore()
const router = useRouter()
const route = useRoute()

// --- Login Logic ---
const form = reactive({
  username: '',
  password: '',
})

const canSubmit = computed(() => Boolean(form.username.trim()) && Boolean(form.password))

async function onSubmit() {
  try {
    if (!canSubmit.value) {
      ElMessage.warning('请输入账号和密码')
      return
    }
    await auth.login({ username: form.username.trim(), password: form.password })
    ElMessage.success('登录成功')
    const redirect = (route.query.redirect as string) || '/dashboard'
    await router.replace(redirect)
  } catch (e: any) {
    ElMessage.error(e?.response?.data?.detail || '登录失败')
  }
}

// --- 3D Wave Animation ---
const canvasRef = ref<HTMLCanvasElement | null>(null)
let animationId: number
let mouseX = 0
let mouseY = 0
let windowWidth = 0
let windowHeight = 0

function initAnimation() {
  const canvas = canvasRef.value
  if (!canvas) return

  const ctx = canvas.getContext('2d')
  if (!ctx) return

  let waves: any[] = []
  
  // Configuration
  const config = {
    waveCount: 3,
    startColor: { r: 16, g: 185, b: 129 }, // #10b981 (Primary/Success Greenish)
    endColor: { r: 59, g: 130, b: 246 },   // #3b82f6 (Blue)
    alpha: 0.15,
  }

  function resize() {
    windowWidth = window.innerWidth
    windowHeight = window.innerHeight
    canvas!.width = windowWidth
    canvas!.height = windowHeight
  }

  window.addEventListener('resize', resize)
  resize()

  // Track mouse for interaction
  function onMouseMove(e: MouseEvent) {
    mouseX = e.clientX
    mouseY = e.clientY
  }
  window.addEventListener('mousemove', onMouseMove)

  class Wave {
    y: number
    wavelength: number
    amplitude: number
    speed: number
    offset: number
    color: string

    constructor(index: number, total: number) {
      this.y = windowHeight / 2
      this.wavelength = windowWidth / 2 + Math.random() * windowWidth
      this.amplitude = 50 + Math.random() * 50
      this.speed = 0.005 + Math.random() * 0.005
      this.offset = Math.random() * Math.PI * 2
      
      const ratio = index / total
      const r = config.startColor.r + (config.endColor.r - config.startColor.r) * ratio
      const g = config.startColor.g + (config.endColor.g - config.startColor.g) * ratio
      const b = config.startColor.b + (config.endColor.b - config.startColor.b) * ratio
      this.color = `rgba(${Math.floor(r)}, ${Math.floor(g)}, ${Math.floor(b)}, ${config.alpha})`
    }

    draw(ctx: CanvasRenderingContext2D, time: number) {
      ctx.fillStyle = this.color
      ctx.beginPath()
      ctx.moveTo(0, windowHeight)
      
      for (let x = 0; x <= windowWidth; x += 10) {
        // Basic wave
        let y = this.y + Math.sin(x / this.wavelength + this.offset + time * this.speed) * this.amplitude
        
        // Mouse interaction: create a "bulge" or "push" effect near mouse
        const dist = Math.hypot(x - mouseX, y - mouseY)
        const maxDist = 300
        if (dist < maxDist) {
          const power = (maxDist - dist) / maxDist
          // Repel vertically
          y += Math.sin((x - mouseX) * 0.05) * 40 * power
        }

        ctx.lineTo(x, y)
      }

      ctx.lineTo(windowWidth, windowHeight)
      ctx.closePath()
      ctx.fill()
    }
  }

  // Initialize waves
  for (let i = 0; i < config.waveCount; i++) {
    waves.push(new Wave(i, config.waveCount))
  }

  let time = 0
  function animate() {
    ctx!.clearRect(0, 0, windowWidth, windowHeight)
    time += 1
    
    // Draw waves
    waves.forEach(wave => wave.draw(ctx!, time))
    
    // Draw subtle particles
    drawParticles(ctx!)

    animationId = requestAnimationFrame(animate)
  }

  // Simple particles
  const particles: any[] = []
  for (let i = 0; i < 30; i++) {
    particles.push({
      x: Math.random() * windowWidth,
      y: Math.random() * windowHeight,
      size: Math.random() * 3,
      speedX: (Math.random() - 0.5) * 0.5,
      speedY: (Math.random() - 0.5) * 0.5,
      alpha: Math.random() * 0.5
    })
  }

  function drawParticles(ctx: CanvasRenderingContext2D) {
    ctx.fillStyle = 'rgba(16, 185, 129, 0.4)'
    particles.forEach(p => {
      p.x += p.speedX
      p.y += p.speedY

      // Wrap around
      if (p.x < 0) p.x = windowWidth
      if (p.x > windowWidth) p.x = 0
      if (p.y < 0) p.y = windowHeight
      if (p.y > windowHeight) p.y = 0

      // Mouse repulsion for particles
      const dx = p.x - mouseX
      const dy = p.y - mouseY
      const dist = Math.hypot(dx, dy)
      if (dist < 200) {
        const angle = Math.atan2(dy, dx)
        const force = (200 - dist) / 200
        p.x += Math.cos(angle) * force * 2
        p.y += Math.sin(angle) * force * 2
      }

      ctx.beginPath()
      ctx.arc(p.x, p.y, p.size, 0, Math.PI * 2)
      ctx.fill()
    })
  }

  animate()

  // Cleanup function for listeners
  return () => {
    window.removeEventListener('resize', resize)
    window.removeEventListener('mousemove', onMouseMove)
  }
}

let cleanup: (() => void) | undefined

onMounted(() => {
  cleanup = initAnimation()
})

onBeforeUnmount(() => {
  if (animationId) cancelAnimationFrame(animationId)
  if (cleanup) cleanup()
})
</script>

<template>
  <div class="login-page">
    <canvas ref="canvasRef" class="bg-canvas"></canvas>
    
    <transition name="slide-up" appear>
      <div class="login-container">
        <div class="login-box glass-panel">
          <!-- Brand Side -->
          <div class="brand-side">
            <div class="brand-content">
              <div class="logo-area">
                <el-icon :size="48" class="logo-icon"><Icons.Promotion /></el-icon>
                <h1 class="app-name">LACC System</h1>
              </div>
              <p class="app-desc">低空冷链物流管理平台</p>
              
              <div class="feature-list">
                <div class="feature-item">
                  <el-icon><Icons.ElementPlus /></el-icon>
                  <span>全域无人机调度监测</span>
                </div>
                <div class="feature-item">
                  <el-icon><Icons.DataLine /></el-icon>
                  <span>实时冷链数据遥测</span>
                </div>
                <div class="feature-item">
                  <el-icon><Icons.Connection /></el-icon>
                  <span>智能路由规划系统</span>
                </div>
              </div>

              <div class="brand-footer">
                v1.2.0-Alpha
              </div>
            </div>
            
            <!-- Deco shapes -->
            <div class="circle c1"></div>
            <div class="circle c2"></div>
          </div>

          <!-- Form Side -->
          <div class="form-side">
            <div class="form-header">
              <h2>欢迎登录</h2>
              <p>请输入您的管理员账号</p>
            </div>

            <el-form :model="form" class="login-form" @submit.prevent="onSubmit">
              <el-form-item>
                <el-input 
                  v-model="form.username" 
                  placeholder="请输入账号" 
                  size="large"
                  class="custom-input"
                >
                  <template #prefix>
                    <el-icon class="input-icon"><Icons.User /></el-icon>
                  </template>
                </el-input>
              </el-form-item>

              <el-form-item>
                <el-input
                  v-model="form.password"
                  type="password"
                  placeholder="请输入密码"
                  size="large"
                  show-password
                  class="custom-input"
                  @keyup.enter="onSubmit"
                >
                  <template #prefix>
                    <el-icon class="input-icon"><Icons.Lock /></el-icon>
                  </template>
                </el-input>
              </el-form-item>

              <div class="form-actions">
                <el-link underline="never" type="info">忘记密码？请联系系统管理员</el-link>
              </div>

              <el-button
                type="primary"
                :loading="auth.loading"
                class="submit-btn"
                size="large"
                :disabled="!canSubmit"
                @click="onSubmit"
              >
                立即登录 <el-icon class="el-icon--right"><Icons.ArrowRight /></el-icon>
              </el-button>
            </el-form>
          </div>
        </div>
      </div>
    </transition>
  </div>
</template>

<style scoped lang="scss">
.login-page {
  position: relative;
  width: 100vw;
  height: 100vh;
  overflow: hidden;
  background-color: #f8fafc; /* Light soothing background */
  display: flex;
  align-items: center;
  justify-content: center;
}

.bg-canvas {
  position: absolute;
  top: 0;
  left: 0;
  width: 100%;
  height: 100%;
  pointer-events: none; /* Let clicks pass through if needed, but we capture mouse on window */
  z-index: 0;
}

.login-container {
  z-index: 10;
  width: 100%;
  max-width: 900px;
  padding: 20px;
}

.glass-panel {
  display: flex;
  min-height: 520px;
  background: rgba(255, 255, 255, 0.8);
  backdrop-filter: blur(20px);
  border: 1px solid rgba(255, 255, 255, 0.6);
  border-radius: 24px;
  box-shadow: 
    0 20px 40px -8px rgba(0, 0, 0, 0.1),
    0 12px 18px -6px rgba(0, 0, 0, 0.05);
  overflow: hidden;
  transition: transform 0.3s ease, box-shadow 0.3s ease;

  &:hover {
    transform: translateY(-5px);
    box-shadow: 
      0 25px 50px -10px rgba(0, 0, 0, 0.15),
      0 15px 25px -8px rgba(0, 0, 0, 0.08);
  }
}

/* --- Brand Side --- */
.brand-side {
  flex: 1;
  background: linear-gradient(135deg, #0f172a 0%, #1e293b 100%);
  position: relative;
  color: white;
  padding: 40px;
  display: flex;
  flex-direction: column;
  justify-content: center;
  overflow: hidden;
  min-width: 320px;
}

.brand-content {
  position: relative;
  z-index: 2;
}

.logo-area {
  display: flex;
  align-items: center;
  gap: 16px;
  margin-bottom: 12px;
  
  .logo-icon {
    color: #10b981;
    filter: drop-shadow(0 0 10px rgba(16, 185, 129, 0.4));
  }
}

.app-name {
  font-size: 32px;
  font-weight: 800;
  letter-spacing: -0.5px;
  margin: 0;
}

.app-desc {
  font-size: 16px;
  color: #94a3b8;
  margin: 0 0 40px 0;
}

.feature-list {
  display: flex;
  flex-direction: column;
  gap: 20px;
}

.feature-item {
  display: flex;
  align-items: center;
  gap: 12px;
  font-size: 14px;
  color: #e2e8f0;
  background: rgba(255, 255, 255, 0.05);
  padding: 12px 16px;
  border-radius: 12px;
  border: 1px solid rgba(255, 255, 255, 0.05);
  transition: background 0.2s;

  &:hover {
    background: rgba(255, 255, 255, 0.1);
  }

  .el-icon {
    color: #38bdf8;
  }
}

.brand-footer {
  position: absolute;
  bottom: -60px; /* Adjust based on layout, or just use flex margin */
  left: 0;
  font-family: monospace;
  font-size: 12px;
  color: #475569;
}

/* Decorative Circles */
.circle {
  position: absolute;
  border-radius: 50%;
  filter: blur(60px);
  z-index: 1;
}

.c1 {
  width: 200px;
  height: 200px;
  background: rgba(16, 185, 129, 0.2);
  top: -50px;
  right: -50px;
}

.c2 {
  width: 300px;
  height: 300px;
  background: rgba(59, 130, 246, 0.15);
  bottom: -100px;
  left: -80px;
}

/* --- Form Side --- */
.form-side {
  flex: 1.2;
  background: white;
  padding: 60px 50px;
  display: flex;
  flex-direction: column;
  justify-content: center;
}

.form-header {
  margin-bottom: 40px;
  
  h2 {
    font-size: 28px;
    font-weight: 700;
    color: #1e293b;
    margin: 0 0 8px 0;
  }

  p {
    color: #64748b;
    font-size: 14px;
    margin: 0;
  }
}

.custom-input {
  --el-input-height: 50px;
  --el-input-bg-color: #f8fafc;
  --el-input-border-color: #e2e8f0;
  --el-input-hover-border-color: #cbd5e1;
  --el-input-focus-border-color: #10b981;
  font-size: 15px;

  :deep(.el-input__wrapper) {
    border-radius: 12px;
    box-shadow: none !important;
    border: 1px solid var(--el-input-border-color);
    transition: all 0.2s;
    
    &.is-focus {
      border-color: var(--el-input-focus-border-color);
      background: white;
      box-shadow: 0 0 0 4px rgba(16, 185, 129, 0.1) !important;
    }
  }
  
  .input-icon {
    font-size: 18px;
    color: #94a3b8;
  }
}

.form-actions {
  display: flex;
  justify-content: flex-end;
  align-items: center;
  margin-bottom: 32px;
}

.submit-btn {
  width: 100%;
  height: 50px;
  font-size: 16px;
  font-weight: 600;
  border-radius: 12px;
  background: linear-gradient(90deg, #10b981 0%, #059669 100%);
  border: none;
  transition: all 0.2s;
  letter-spacing: 1px;

  &:hover {
    background: linear-gradient(90deg, #059669 0%, #047857 100%);
    transform: translateY(-1px);
    box-shadow: 0 8px 20px -6px rgba(16, 185, 129, 0.4);
  }

  &:active {
    transform: translateY(1px);
  }
}

/* Transitions */
.slide-up-enter-active,
.slide-up-leave-active {
  transition: all 0.6s cubic-bezier(0.16, 1, 0.3, 1);
}

.slide-up-enter-from,
.slide-up-leave-to {
  opacity: 0;
  transform: translateY(30px);
}

@media (max-width: 768px) {
  .glass-panel {
    flex-direction: column;
    min-height: auto;
  }
  
  .brand-side {
    padding: 30px;
    min-width: auto;
  }
  
  .form-side {
    padding: 40px 30px;
  }

  .c1, .c2 {
    display: none;
  }
}
</style>
