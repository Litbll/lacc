<template>
  <view class="container">
    <view class="header glass">
      <view class="title-row">
        <text class="title">订单详情</text>
        <text class="status" :style="{ color: statusColor }">{{ statusText }}</text>
      </view>
      <view class="meta">
        <text class="meta-item">订单号：{{ order?.order_no || '-' }}</text>
        <text class="meta-item">下单时间：{{ formatTime(order?.created_at) }}</text>
      </view>
      <view class="amount-row">
        <text class="amount-label">订单金额</text>
        <text class="amount">¥{{ order?.total_price?.toFixed?.(2) ?? '0.00' }}</text>
      </view>
    </view>

    <view class="section glass">
      <view class="section-title">商品明细</view>
      <view v-if="items.length" class="item-list">
        <view v-for="it in items" :key="it.id || `${it.product_id}-${it.total_price ?? it.unit_price ?? 0}`" class="item">
          <view class="item-left">
            <image v-if="it.product?.image_url" class="thumb" :src="it.product.image_url" mode="aspectFill" />
            <view v-else class="thumb placeholder">📦</view>
          </view>
          <view class="item-mid">
            <text class="name">{{ it.product?.name || `商品 #${it.product_id}` }}</text>
            <text class="sub">数量：{{ it.quantity }}</text>
          </view>
          <view class="item-right">
            <text class="price">¥{{ Number(it.total_price ?? it.unit_price ?? 0).toFixed(2) }}</text>
          </view>
        </view>
      </view>
      <view v-else class="empty">暂无商品明细</view>
    </view>

    <view class="section glass">
      <view class="section-title">操作</view>
      <view class="actions">
        <button class="btn" @click="goTrack">查看物流</button>
        <button
          v-if="order?.status === 'delivered' && !order?.confirmed_at"
          class="btn btn-secondary"
          :disabled="confirming"
          @click="confirmReceipt"
        >确认收货</button>
        <button
          v-if="order?.status === 'delivered' && order?.confirmed_at"
          class="btn btn-secondary"
          @click="goReview"
        >去评价</button>
      </view>
    </view>
  </view>
</template>

<script setup lang="ts">
import { computed, ref } from 'vue';
import { onLoad } from '@dcloudio/uni-app';
import { confirmOrder, getOrderDetail, type Order } from '@/api/order';
import { getProductById, type Product } from '@/api/product';

type OrderItemRow = {
  id?: number;
  order_id?: number;
  product_id: number;
  quantity: number;
  unit_price?: number;
  total_price?: number;
  product?: Product;
};

const orderId = ref<number | null>(null);
const order = ref<Order | null>(null);
const items = ref<OrderItemRow[]>([]);
const confirming = ref(false);

const statusMap: Record<string, { text: string; color: string }> = {
  created: { text: '已创建', color: '#6366f1' },
  pending: { text: '待处理', color: '#f59e0b' },
  paid: { text: '已支付', color: '#10b981' },
  dispatched: { text: '已派单', color: '#3b82f6' },
  delivering: { text: '配送中', color: '#6366f1' },
  delivered: { text: '已送达', color: '#10b981' },
  cancelled: { text: '已取消', color: '#94a3b8' },
};

const statusText = computed(() => statusMap[String(order.value?.status || '')]?.text || String(order.value?.status || ''));
const statusColor = computed(() => statusMap[String(order.value?.status || '')]?.color || '#64748b');

function formatTime(timeStr?: string) {
  if (!timeStr) return '-';
  const d = new Date(timeStr);
  return `${d.getFullYear()}-${String(d.getMonth() + 1).padStart(2, '0')}-${String(d.getDate()).padStart(2, '0')} ${String(d.getHours()).padStart(2, '0')}:${String(d.getMinutes()).padStart(2, '0')}`;
}

async function load() {
  if (!orderId.value) return;
  const data: any = await getOrderDetail(orderId.value);
  order.value = data as Order;
  items.value = Array.isArray(data?.items) ? (data.items as OrderItemRow[]) : [];

  const uniqueProductIds = Array.from(new Set(items.value.map(i => i.product_id).filter(Boolean)));
  const productMap = new Map<number, Product>();
  await Promise.all(
    uniqueProductIds.map(async (pid) => {
      try {
        const p = await getProductById(pid);
        productMap.set(pid, p);
      } catch {
        // ignore
      }
    }),
  );
  items.value = items.value.map((it) => ({ ...it, product: productMap.get(it.product_id) }));
}

function goTrack() {
  if (!orderId.value) return;
  uni.navigateTo({ url: `/pages/order/tracking?orderId=${orderId.value}` });
}

function goReview() {
  if (!orderId.value) return;
  uni.navigateTo({ url: `/pages/order/review?id=${orderId.value}` });
}

async function confirmReceipt() {
  if (!orderId.value || confirming.value) return;
  confirming.value = true;
  try {
    const updated = await confirmOrder(orderId.value);
    order.value = { ...(order.value || {}), ...updated };
    uni.showToast({ title: '已确认收货', icon: 'success' });
  } catch (e) {
    uni.showToast({ title: '确认失败，请稍后再试', icon: 'none' });
  } finally {
    confirming.value = false;
  }
}

onLoad((options: any) => {
  if (options?.id) orderId.value = Number(options.id);
  load();
});
</script>

<style scoped>
.container {
  padding: 16px;
  min-height: 100vh;
  background: #f8fafc;
}

.glass {
  background: rgba(255, 255, 255, 0.86);
  border: 1px solid rgba(15, 23, 42, 0.06);
  box-shadow: 0 10px 30px rgba(15, 23, 42, 0.08);
  border-radius: 16px;
  backdrop-filter: blur(10px);
}

.header {
  padding: 14px 14px 12px;
}

.title-row {
  display: flex;
  align-items: center;
  justify-content: space-between;
  margin-bottom: 8px;
}

.title {
  font-size: 18px;
  font-weight: 700;
  color: #0f172a;
}

.status {
  font-size: 13px;
  font-weight: 700;
}

.meta {
  display: flex;
  flex-direction: column;
  gap: 4px;
  color: #64748b;
  font-size: 12px;
}

.amount-row {
  display: flex;
  align-items: baseline;
  justify-content: space-between;
  margin-top: 10px;
  padding-top: 10px;
  border-top: 1px dashed rgba(15, 23, 42, 0.12);
}

.amount-label {
  color: #64748b;
  font-size: 12px;
}

.amount {
  color: #0f172a;
  font-size: 20px;
  font-weight: 800;
  letter-spacing: 0.2px;
}

.section {
  margin-top: 12px;
  padding: 12px 14px;
}

.section-title {
  font-size: 14px;
  font-weight: 700;
  color: #0f172a;
  margin-bottom: 10px;
}

.item-list {
  display: flex;
  flex-direction: column;
  gap: 10px;
}

.item {
  display: flex;
  gap: 10px;
  padding: 10px;
  border-radius: 14px;
  background: rgba(248, 250, 252, 0.9);
  border: 1px solid rgba(15, 23, 42, 0.06);
}

.thumb {
  width: 48px;
  height: 48px;
  border-radius: 12px;
  background: #e2e8f0;
}

.placeholder {
  display: flex;
  align-items: center;
  justify-content: center;
  font-size: 18px;
  color: #475569;
}

.item-mid {
  flex: 1;
  display: flex;
  flex-direction: column;
  justify-content: center;
  gap: 4px;
}

.name {
  font-size: 14px;
  font-weight: 700;
  color: #0f172a;
}

.sub {
  font-size: 12px;
  color: #64748b;
}

.item-right {
  display: flex;
  align-items: center;
}

.price {
  font-size: 13px;
  font-weight: 800;
  color: #0f172a;
}

.empty {
  color: #94a3b8;
  font-size: 12px;
  padding: 8px 0;
}

.actions {
  display: flex;
  gap: 10px;
}

.btn {
  flex: 1;
  height: 40px;
  line-height: 40px;
  border-radius: 12px;
  background: linear-gradient(135deg, #6366f1, #8b5cf6);
  color: #fff;
  font-size: 14px;
  font-weight: 700;
}

.btn-secondary {
  background: #eef2ff;
  color: #4f46e5;
}
</style>
