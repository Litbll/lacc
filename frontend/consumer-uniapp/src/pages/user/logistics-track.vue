13<template>

  <view class="container">

    <!-- Search Bar -->

    <view class="search-section">

      <view class="search-box">

        <uni-icons type="search" size="18" color="#94a3b8"></uni-icons>

        <input
          v-model="searchKey"
          :placeholder="searchPlaceholder"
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

        <view class="section-title">最近订单/view>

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

        <text class="empty-text">未找到相关订单/text>

        <text class="empty-sub">请检查订单号或物流单号是否正确/text>

      </view>



      <!-- Quick Actions -->

      <view class="section">

        <view class="section-title">快捷服务</view>

        <view class="quick-actions">
          <view
            v-for="action in quickActions"
            :key="action.label"
            class="action-item"
            @click="handleQuickAction(action)"
          >
            <view class="action-icon" :style="{ background: action.gradient }">
              <uni-icons :type="action.icon" size="24" color="#fff"></uni-icons>
            </view>
            <text class="action-name">{{ action.label }}</text>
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
import { getAppConfig, type AppConfig } from '@/api/app-config';
import { getOrderDetail, getOrderList, type Order, type OrderDetail } from '@/api/order';


const statusBarHeight = ref(0);

const searchKey = ref('');

const searched = ref(false);

const searchResults = ref<any[]>([]);

const appConfig = ref<AppConfig | null>(null);
const searchPlaceholder = ref('붩ŻŲѯ');
const statusMap = ref<Record<string, { text: string; color: string }>>({});
const recentOrders = ref<any[]>([]);
const quickActions = ref<Array<{ label: string; icon: string; gradient: string; action: string }>>([]);
const faqs = reactive<Array<{ question: string; answer: string; open: boolean }>>([]);

async function loadConfig() {
  try {
    const config = await getAppConfig();
    appConfig.value = config;
    searchPlaceholder.value = config.logistics?.search_placeholder || searchPlaceholder.value;
    statusMap.value = config.order_list?.status_map || {};
    quickActions.value = config.logistics?.quick_actions || [];
    const nextFaqs = (config.logistics?.faqs || []).map((f: any) => ({ ...f, open: false }));
    faqs.splice(0, faqs.length, ...nextFaqs);
  } catch (error) {
    console.error('Failed to load app config:', error);
  }
}

function formatTime(timeStr: string): string {
  if (!timeStr) return '';
  const date = new Date(timeStr);
  const mm = String(date.getMonth() + 1).padStart(2, '0');
  const dd = String(date.getDate()).padStart(2, '0');
  const hh = String(date.getHours()).padStart(2, '0');
  const min = String(date.getMinutes()).padStart(2, '0');
  return `${mm}-${dd} ${hh}:${min}`;
}

async function buildOrderSummary(order: Order) {
  let goodsName = order.order_no;
  let count = 0;
  try {
    const detail = await getOrderDetail(order.id);
    const items = (detail as OrderDetail).items || [];
    if (items.length) {
      goodsName = items[0].name;
      count = items.reduce((sum, item) => sum + Number(item.quantity || 0), 0);
    }
  } catch (e) {
    console.warn('Failed to load order detail:', e);
  }
  const meta = statusMap.value[order.status] || { text: order.status, color: '#64748b' };
  return {
    id: order.id,
    orderNo: order.order_no,
    goodsName,
    count,
    statusText: meta.text,
    statusColor: meta.color,
    time: formatTime(order.created_at),
  };
}

async function loadRecentOrders() {
  try {
    const list = await getOrderList({ limit: 5, offset: 0 });
    const summaries = await Promise.all(list.map((order) => buildOrderSummary(order)));
    recentOrders.value = summaries;
  } catch (error) {
    console.error('Failed to load orders:', error);
    recentOrders.value = [];
  }
}

function handleQuickAction(action: { action: string }) {
  switch (action.action) {
    case 'contact_courier':
      contactCourier();
      return;
    case 'change_time':
      changeDeliveryTime();
      return;
    case 'delivery_note':
      deliveryNote();
      return;
    case 'report_issue':
      reportIssue();
      return;
    default:
      return;
  }
}









onMounted(async () => {
  const info = uni.getSystemInfoSync();
  statusBarHeight.value = info.statusBarHeight || 0;
  await loadConfig();
  await loadRecentOrders();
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

    itemList: ['拨打配员电话', '在线联系配员'],

    success: (res) => {

      if (res.tapIndex === 0) {
        const phone = appConfig.value?.logistics?.contact_phone || '400-888-8888';
        uni.makePhoneCall({ phoneNumber: phone });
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

    title: '配送备注,

    editable: true,

    placeholderText: '请输入配送备注（如：放门口打电话等）',

    success: (res) => {

      if (res.confirm && res.content) {

        uni.showToast({ title: '备注已保存, icon: 'success' });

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







