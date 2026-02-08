import { createApp } from 'vue'
import ElementPlus from 'element-plus'
import 'element-plus/dist/index.css'

import App from './App.vue'
import router from './router'
import { createPinia } from 'pinia'

import './styles/main.scss'

const app = createApp(App)
app.use(createPinia())
app.use(router)
app.use(ElementPlus)

app.config.errorHandler = (err, instance, info) => {
  // eslint-disable-next-line no-console
  console.error('[vue:errorHandler]', err, info, instance)
}

// Basic runtime error visibility (prevents "silent white screen" cases)
window.addEventListener('error', (e) => {
  // eslint-disable-next-line no-console
  console.error('[window:error]', e.error || e.message, e)
})
window.addEventListener('unhandledrejection', (e) => {
  // eslint-disable-next-line no-console
  console.error('[window:unhandledrejection]', e.reason, e)
})

app.mount('#app')
