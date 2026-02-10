<script setup lang="ts">
import { computed, onMounted, reactive, ref } from 'vue'
import { ElMessage } from 'element-plus'

import { feedbacksApi } from '@/api/modules/feedbacks'
import { productsApi } from '@/api/modules/products'
import type { FeedbackItem, Product } from '@/api/types'
import { usePermissions } from '@/composables/usePermissions'

const { can } = usePermissions()
const canRead = computed(() => can('feedback:read'))

const loading = ref(false)
const rows = ref<FeedbackItem[]>([])
const products = ref<Product[]>([])

const filters = reactive({
  product_id: undefined as number | undefined,
  user_id: '',
  rating: undefined as number | undefined,
  is_public: undefined as boolean | undefined,
})

async function loadBase() {
  try {
    products.value = await productsApi.list({ limit: 500, offset: 0 })
  } catch (e: any) {
    ElMessage.error(e?.response?.data?.detail || '加载商品失败')
  }
}

async function load() {
  if (!canRead.value) return
  loading.value = true
  try {
    rows.value = await feedbacksApi.list({
      product_id: filters.product_id,
      user_id: filters.user_id ? Number(filters.user_id) : undefined,
      rating: filters.rating,
      is_public: filters.is_public,
      limit: 100,
      offset: 0,
    })
  } catch (e: any) {
    ElMessage.error(e?.response?.data?.detail || '加载评价失败')
  } finally {
    loading.value = false
  }
}

onMounted(async () => {
  await loadBase()
  await load()
})
</script>

<template>
  <el-card class="card">
    <template #header>
      <div class="header">
        <div class="title">评价管理</div>
        <div class="filters">
          <el-select v-model="filters.product_id" placeholder="商品" clearable style="width: 180px" @change="load">
            <el-option v-for="p in products" :key="p.id" :label="p.name" :value="p.id" />
          </el-select>
          <el-input v-model="filters.user_id" placeholder="用户ID" clearable style="width: 120px" @change="load" />
          <el-select v-model="filters.rating" placeholder="评分" clearable style="width: 120px" @change="load">
            <el-option v-for="n in [5,4,3,2,1]" :key="n" :label="`${n} 星及以上`" :value="n" />
          </el-select>
          <el-select v-model="filters.is_public" placeholder="是否公开" clearable style="width: 140px" @change="load">
            <el-option label="公开" :value="true" />
            <el-option label="不公开" :value="false" />
          </el-select>
          <el-button @click="load">刷新</el-button>
        </div>
      </div>
    </template>

    <el-table :data="rows" v-loading="loading" stripe>
      <el-table-column prop="id" label="ID" width="80" />
      <el-table-column prop="user_name" label="用户" width="140" />
      <el-table-column label="商品" min-width="200">
        <template #default="{ row }">
          <div class="product-list">
            <span v-for="p in row.products || []" :key="p.id">{{ p.name }}</span>
          </div>
        </template>
      </el-table-column>
      <el-table-column prop="rating" label="评分" width="140">
        <template #default="{ row }">
          <el-rate :model-value="Number(row.rating || 0)" disabled allow-half />
        </template>
      </el-table-column>
      <el-table-column prop="comment" label="评价内容" min-width="220" show-overflow-tooltip />
      <el-table-column prop="is_public" label="公开" width="100">
        <template #default="{ row }">{{ row.is_public ? '是' : '否' }}</template>
      </el-table-column>
      <el-table-column prop="created_at" label="时间" min-width="180" />
      <el-table-column label="照片" width="140">
        <template #default="{ row }">
          <div class="photo-grid" v-if="row.photos && row.photos.length">
            <img v-for="(u, i) in row.photos.slice(0, 3)" :key="i" :src="u" alt="photo" />
          </div>
          <span v-else>—</span>
        </template>
      </el-table-column>
    </el-table>
  </el-card>
</template>

<style scoped lang="scss">
.card {
  border-radius: 14px;
}
.header {
  display: flex;
  align-items: center;
  justify-content: space-between;
  gap: 12px;
}
.title {
  font-weight: 800;
}
.filters {
  display: flex;
  align-items: center;
  gap: 10px;
  flex-wrap: wrap;
}
.product-list {
  display: flex;
  flex-direction: column;
  gap: 4px;
  font-size: 12px;
  color: rgba(15, 23, 42, 0.75);
}
.photo-grid {
  display: grid;
  grid-template-columns: repeat(3, 36px);
  gap: 6px;
}
.photo-grid img {
  width: 36px;
  height: 36px;
  object-fit: cover;
  border-radius: 6px;
}
</style>
