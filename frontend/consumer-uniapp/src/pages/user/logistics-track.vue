<template>
  <view class="container">
    <!-- Search Bar -->
    <view class="search-section">
      <view class="search-box">
        <uni-icons type="search" size="18" color="#94a3b8"></uni-icons>
        <input 
          v-model="searchKey" 
          placeholder="输入订单号或物流单号查询" 
          confirm-type="search"
          @confirm="searchLogistics"
        />
        <view v-if="searchKey" class="clear-btn" @click="searchKey = ''">
          <uni-icons type="clear" size="16" color="#94a3b8"></uni-icons>
        </view>
      </view>
    </view>

    <scroll-view class="content" scroll-y>
      <!-- Recent Orders -->
      <view v-if="!searchKey" class="section">
        <view class="section-title">最近订单</view>
        <view class="order-list">
          <view 
            v-for="order in recentOrders" 
            :key="order.id"
            class="order-item"
            @click="viewDetail(order)"
          >
            <view class="order-info">
              <text class="order-no">{{ order.orderNo }}</text>
              <text class="order-status" :style="{ color: order.statusColor }">{{ order.statusText }}</text>
            </view>
            <view class="order-goods">
              <text class="goods-name">{{ order.goodsName }}</text>
              <text class="goods-count">x{{ order.count }}</text>
            </view>
            <view class="order-time">{{ order.time }}</view>
          </view>
        </view>
      </view>

      <!-- Search Results -->
      <view v-else-if="searchResults.length > 0" class="section">
        <view class="section-title">搜索结果</view>
        <view class="order-list">
          <view 
            v-for="order in searchResults" 
            :key="order.id"
            class="order-item"
            @click="viewDetail(order)"
          >
            <view class="order-info">
              <text class="order-no">{{ order.orderNo }}</text>
              <text class="order-status" :style="{ color: order.statusColor }">{{ order.statusText }}</text>
            </view>
            <view class="order-goods">
              <text class="goods-name">{{ order.goodsName }}</text>
              <text class="goods-count">x{{ order.count }}</text>
            </view>
          </view>
        </view>
      </view>

      <!-- Empty Search Result -->
      <view v-else-if="searched" class="empty-search">
        <text class="empty-icon">🔍</text>
        <text class="empty-text">未找到相关订单</text>
        <text class="empty-sub">请检查订单号或物流单号是否正确</text>
      </view>

      <!-- Quick Actions -->
      <view class="section">
        <view class="section-title">快捷服务</view>
        <view class="quick-actions">
          <view class="action-item" @click="contactCourier">
            <view class="action-icon" style="background: linear-gradient(135deg, #6366f1, #8b5cf6);">
              <uni-icons type="phone-filled" size="24" color="#fff"></uni-icons>
            </view>
            <text class="action-name">联系配送员</text>
          </view>
          <view class="action-item" @click="changeDeliveryTime">
            <view class="action-icon" style="background: linear-gradient(135deg, #10b981, #059669);">
              <uni-icons type="calendar-filled" size="24" color="#fff"></uni-icons>
            </view>
            <text class="action-name">修改配送时间</text>
          </view>
          <view class="action-item" @click="deliveryNote">
            <view class="action-icon" style="background: linear-gradient(135deg, #f59e0b, #d97706);">
              <uni-icons type="compose" size="24" color="#fff"></uni-icons>
            </view>
            <text class="action-name">配送备注</text>
          </view>
          <view class="action-item" @click="reportIssue">
            <view class="action-icon" style="background: linear-gradient(135deg, #f43f5e, #e11d48);">
              <uni-icons type="info-filled" size="24" color="#fff"></uni-icons>
            </view>
            <text class="action-name">异常反馈</text>
          </view>
        </view>
      </view>

      <!-- FAQ -->
      <view class="section">
        <view class="section-title">常见问题</view>
        <view class="faq-list">
          <view v-for="(faq, index) in faqs" :key="index" class="faq-item" @click="toggleFaq(index)">
            <view class="faq-question">
              <text>Q: {{ faq.question }}</text>
              <uni-icons :type="faq.open ? 'up' : 'down'" size="14" color="#94a3b8"></uni-icons>
            </view>
            <view v-if="faq.open" class="faq-answer">
              <text>{{ faq.answer }}</text>
            </view>
          </view>
        </view>
      </view>

      <view class="safe-bottom"></view>
    </scroll-view>
  </view>
</template>

<script setup lang="ts">
import { ref, reactive, onMounted } from 'vue';

const statusBarHeight = ref(0);
const searchKey = ref('');
const searched = ref(false);
const searchResults = ref<any[]>([]);

const recentOrders = ref([
  { id: '1', orderNo: 'LACC20240201001', goodsName: '澳洲牛排', count: 2, statusText: '配送中', statusColor: '#6366f1', time: '今天 14:30' },
  { id: '2', orderNo: 'LACC20240128002', goodsName: '挪威三文鱼', count: 1, statusText: '已送达', statusColor: '#10b981', time: '3天前' },
  { id: '3', orderNo: 'LACC20240125003', goodsName: '智利车厘子', count: 3, statusText: '已完成', statusColor: '#64748b', time: '1周前' },
]);

const faqs = reactive([
  { question: '如何查询订单物流信息？', answer: '您可以在物流追踪页面输入订单号查询，或在"我的订单"中点击对应订单查看物流详情。', open: false },
  { question: '配送时间可以修改吗？', answer: '订单在"待接单"状态下可以修改配送时间，配送中状态下请联系配送员协商。', open: false },
  { question: '冷链商品如何保证温度？', answer: '我们使用专业冷链配送箱和温度监控设备，全程保持商品在适宜温度范围内。', open: false },
  { question: '配送超时怎么办？', answer: '如遇配送超时，系统会自动补偿优惠券，您也可以联系客服申请额外补偿。', open: false },
]);

onMounted(() => {
  const info = uni.getSystemInfoSync();
  statusBarHeight.value = info.statusBarHeight || 0;
});

function searchLogistics() {
  if (!searchKey.value.trim()) {
    uni.showToast({ title: '请输入订单号', icon: 'none' });
    return;
  }
  searched.value = true;
  // 模拟搜索
  searchResults.value = recentOrders.value.filter(o => 
    o.orderNo.includes(searchKey.value) || o.goodsName.includes(searchKey.value)
  );
}

function viewDetail(order: any) {
  uni.navigateTo({ url: `/pages/order/tracking?orderId=${order.id}` });
}

function goBack() {
  uni.navigateBack();
}

function contactCourier() {
  uni.showActionSheet({
    itemList: ['拨打配送员电话', '在线联系配送员'],
    success: (res) => {
      if (res.tapIndex === 0) {
        uni.makePhoneCall({ phoneNumber: '400-888-8888' });
      } else {
        uni.showToast({ title: '正在连接客服...', icon: 'loading' });
      }
    }
  });
}

function changeDeliveryTime() {
  uni.showToast({ title: '功能开发中', icon: 'none' });
}

function deliveryNote() {
  uni.showModal({
    title: '配送备注',
    editable: true,
    placeholderText: '请输入配送备注（如：放门口、打电话等）',
    success: (res) => {
      if (res.confirm && res.content) {
        uni.showToast({ title: '备注已保存', icon: 'success' });
      }
    }
  });
}

function reportIssue() {
  uni.navigateTo({ url: '/pages/user/service-help?tab=feedback' });
}

function toggleFaq(index: number) {
  faqs[index].open = !faqs[index].open;
}
</script>

<style lang="scss" scoped>
.container {
  min-height: 100vh;
  background: #f8fafc;
}

.search-section {
  padding: 20rpx 30rpx;
  background: #fff;
  border-bottom: 1rpx solid #f1f5f9;

  .search-box {
    display: flex;
    align-items: center;
    gap: 16rpx;
    padding: 20rpx 24rpx;
    background: #f1f5f9;
    border-radius: 40rpx;

    input {
      flex: 1;
      font-size: 28rpx;
      color: #1e293b;
    }

    .clear-btn {
      width: 40rpx;
      height: 40rpx;
      display: flex;
      align-items: center;
      justify-content: center;
    }
  }
}

.content {
  height: calc(100vh - 240rpx - v-bind(statusBarHeight));

  .section {
    margin-bottom: 20rpx;

    .section-title {
      font-size: 30rpx;
      font-weight: 700;
      color: #1e293b;
      padding: 30rpx;
      background: #fff;
      border-bottom: 1rpx solid #f8fafc;
    }

    .order-list {
      background: #fff;

      .order-item {
        padding: 24rpx 30rpx;
        border-bottom: 1rpx solid #f8fafc;

        &:last-child {
          border-bottom: none;
        }

        .order-info {
          display: flex;
          justify-content: space-between;
          align-items: center;
          margin-bottom: 12rpx;

          .order-no {
            font-size: 26rpx;
            color: #64748b;
          }

          .order-status {
            font-size: 26rpx;
            font-weight: 600;
          }
        }

        .order-goods {
          display: flex;
          justify-content: space-between;
          align-items: center;
          margin-bottom: 12rpx;

          .goods-name {
            font-size: 28rpx;
            color: #1e293b;
          }

          .goods-count {
            font-size: 26rpx;
            color: #94a3b8;
          }
        }

        .order-time {
          font-size: 24rpx;
          color: #94a3b8;
        }
      }
    }

    .quick-actions {
      display: grid;
      grid-template-columns: repeat(4, 1fr);
      gap: 20rpx;
      padding: 30rpx;
      background: #fff;

      .action-item {
        display: flex;
        flex-direction: column;
        align-items: center;
        gap: 12rpx;

        .action-icon {
          width: 100rpx;
          height: 100rpx;
          border-radius: 28rpx;
          display: flex;
          align-items: center;
          justify-content: center;
        }

        .action-name {
          font-size: 24rpx;
          color: #475569;
        }
      }
    }

    .faq-list {
      background: #fff;

      .faq-item {
        border-bottom: 1rpx solid #f8fafc;

        &:last-child {
          border-bottom: none;
        }

        .faq-question {
          display: flex;
          justify-content: space-between;
          align-items: center;
          padding: 24rpx 30rpx;

          text {
            font-size: 28rpx;
            color: #1e293b;
          }
        }

        .faq-answer {
          padding: 0 30rpx 24rpx;

          text {
            font-size: 26rpx;
            color: #64748b;
            line-height: 1.6;
          }
        }
      }
    }
  }

  .empty-search {
    display: flex;
    flex-direction: column;
    align-items: center;
    padding: 80rpx 40rpx;
    background: #fff;

    .empty-icon {
      font-size: 80rpx;
      margin-bottom: 20rpx;
    }

    .empty-text {
      font-size: 30rpx;
      color: #1e293b;
      margin-bottom: 12rpx;
    }

    .empty-sub {
      font-size: 26rpx;
      color: #94a3b8;
    }
  }

  .safe-bottom {
    height: 40rpx;
  }
}
</style>
