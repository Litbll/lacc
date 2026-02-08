<script setup lang="ts">
import { computed, onMounted, reactive, ref } from 'vue'
import { ElMessage } from 'element-plus'

import { productsApi } from '@/api/modules/products'
import type { Product } from '@/api/types'

const loading = ref(false)
const rows = ref<Product[]>([])

const filters = reactive({
  search: '',
  category: '',
  sort: '',
})

const categories = [
  { label: '全部', value: '' },
  { label: '水果', value: 'fruit' },
  { label: '海鲜', value: 'seafood' },
  { label: '乳制品', value: 'dairy' },
  { label: '肉类', value: 'meat' },
]

const sortOptions = [
  { label: '默认', value: '' },
  { label: '价格', value: 'price' },
  { label: '销量', value: 'sales' },
  { label: '评分', value: 'rating' },
]

const filtered = computed(() => rows.value)

async function load() {
  loading.value = true
  try {
    rows.value = await productsApi.list({
      search: filters.search || undefined,
      category: filters.category || undefined,
      sort: filters.sort || undefined,
      limit: 200,
      offset: 0,
    })
  } catch (e: any) {
    ElMessage.error(e?.response?.data?.detail || '加载商品失败')
  } finally {
    loading.value = false
  }
}

onMounted(load)
</script>

<template>
  <el-card class="card">
    <template #header>
      <div class="header">
        <div class="title">商品管理</div>
        <div class="filters">
          <el-input v-model="filters.search" placeholder="搜索商品名" clearable @change="load" />
          <el-select v-model="filters.category" placeholder="分类" @change="load">
            <el-option v-for="c in categories" :key="c.value" :label="c.label" :value="c.value" />
          </el-select>
          <el-select v-model="filters.sort" placeholder="排序" @change="load">
            <el-option v-for="s in sortOptions" :key="s.value" :label="s.label" :value="s.value" />
          </el-select>
          <el-button @click="load">刷新</el-button>
        </div>
      </div>
    </template>

    <el-table :data="filtered" v-loading="loading" stripe height="calc(100vh - 220px)">
      <el-table-column prop="id" label="ID" width="80" />
      <el-table-column prop="name" label="名称" min-width="180" />
      <el-table-column prop="category" label="分类" width="120" />
      <el-table-column prop="cold_chain_type" label="冷链类型" width="120" />
      <el-table-column label="价格" width="120">
        <template #default="{ row }">¥{{ Number(row.price).toFixed(2) }}</template>
      </el-table-column>
      <el-table-column label="库存" width="120">
        <template #default="{ row }">
          <el-tag :type="row.stock <= 0 ? 'danger' : row.stock < 20 ? 'warning' : 'success'" effect="light">
            {{ row.stock }}
          </el-tag>
        </template>
      </el-table-column>
      <el-table-column prop="sales" label="销量" width="120" />
      <el-table-column prop="rating" label="评分" width="120" />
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
  gap: 8px;
}
</style>
