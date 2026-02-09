<template>
  <view class="container">
    <view class="card glass">
      <text class="title">订单评价</text>
      <text class="sub">评价会用于计算商品平均评分（满分 5 分）。</text>

      <view class="form">
        <view class="row">
          <text class="label">评分</text>
          <slider
            :value="rating"
            min="1"
            max="5"
            step="1"
            activeColor="#6366f1"
            backgroundColor="#e2e8f0"
            @change="rating = Number(($event as any).detail.value)"
          />
          <text class="value">{{ rating }} 分</text>
        </view>

        <view class="row">
          <text class="label">评价内容</text>
          <textarea v-model="comment" class="textarea" placeholder="说说你的真实体验（可选）" maxlength="200" />
        </view>

        <button class="btn" :disabled="submitting" @click="submit">提交评价</button>
      </view>
    </view>
  </view>
</template>

<script setup lang="ts">
import { ref } from 'vue';
import { onLoad } from '@dcloudio/uni-app';
import { post } from '@/utils/request';

const orderId = ref<number | null>(null);
const rating = ref<number>(5);
const comment = ref<string>('');
const submitting = ref(false);

async function submit() {
  if (!orderId.value) return;
  if (submitting.value) return;
  submitting.value = true;
  try {
    await post(`/orders/${orderId.value}/feedback`, { rating: rating.value, comment: comment.value, photos: [] }, true);
    uni.showToast({ title: '评价已提交', icon: 'success' });
    setTimeout(() => uni.navigateBack(), 600);
  } catch (e) {
    console.error('提交评价失败:', e);
  } finally {
    submitting.value = false;
  }
}

onLoad((options: any) => {
  if (options?.id) orderId.value = Number(options.id);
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

.card {
  padding: 16px;
}

.title {
  font-size: 18px;
  font-weight: 800;
  color: #0f172a;
}

.sub {
  display: block;
  margin-top: 6px;
  color: #64748b;
  font-size: 12px;
}

.form {
  margin-top: 14px;
  display: flex;
  flex-direction: column;
  gap: 14px;
}

.row {
  display: flex;
  flex-direction: column;
  gap: 8px;
}

.label {
  color: #334155;
  font-size: 13px;
  font-weight: 700;
}

.value {
  color: #4f46e5;
  font-size: 13px;
  font-weight: 800;
}

.textarea {
  width: 100%;
  min-height: 120px;
  padding: 12px;
  border-radius: 14px;
  background: rgba(248, 250, 252, 0.9);
  border: 1px solid rgba(15, 23, 42, 0.08);
  font-size: 14px;
  color: #0f172a;
}

.btn {
  height: 44px;
  line-height: 44px;
  border-radius: 14px;
  background: linear-gradient(135deg, #6366f1, #8b5cf6);
  color: #fff;
  font-size: 14px;
  font-weight: 800;
}

.btn[disabled] {
  opacity: 0.6;
}
</style>

