<template>
  <view class="container">
    <!-- Search -->
    <view class="search-section">
      <view class="search-box">
        <uni-icons type="search" size="18" color="#94a3b8"></uni-icons>
        <input 
          v-model="searchKey" 
          placeholder="搜索问题关键词" 
          confirm-type="search"
          @confirm="searchHelp"
        />
      </view>
    </view>

    <!-- Service Cards -->
    <view class="service-cards">
      <view class="service-card online" @click="contactOnline">
        <view class="icon">💬</view>
        <view class="info">
          <text class="name">在线客服</text>
          <text class="desc">9:00-22:00 在线</text>
        </view>
        <uni-icons type="right" size="16" color="#fff"></uni-icons>
      </view>
      <view class="service-card phone" @click="callService">
        <view class="icon">📞</view>
        <view class="info">
          <text class="name">电话客服</text>
          <text class="desc">400-888-8888</text>
        </view>
        <uni-icons type="right" size="16" color="#fff"></uni-icons>
      </view>
    </view>

    <!-- FAQ Categories -->
    <view class="faq-section">
      <view class="section-title">常见问题</view>
      <view class="category-tabs">
        <view 
          v-for="cat in categories" 
          :key="cat.id"
          class="cat-item"
          :class="{ active: currentCategory === cat.id }"
          @click="switchCategory(cat.id)"
        >
          <text class="cat-icon">{{ cat.icon }}</text>
          <text class="cat-name">{{ cat.name }}</text>
        </view>
      </view>

      <!-- FAQ List -->
      <view class="faq-list">
        <view 
          v-for="(faq, index) in currentFaqs" 
          :key="index"
          class="faq-item"
          :class="{ open: faq.open }"
        >
          <view class="faq-header" @click="toggleFaq(index)">
            <view class="faq-q">
              <text class="q-tag">Q</text>
              <text class="q-text">{{ faq.question }}</text>
            </view>
            <uni-icons :type="faq.open ? 'up' : 'down'" size="14" color="#94a3b8"></uni-icons>
          </view>
          <view v-if="faq.open" class="faq-content">
            <view class="faq-a">
              <text class="a-tag">A</text>
              <text class="a-text">{{ faq.answer }}</text>
            </view>
          </view>
        </view>
      </view>
    </view>

    <!-- Feedback Entry -->
    <view class="feedback-section">
      <view class="section-title">意见反馈</view>
      <view class="feedback-card" @click="goToFeedback">
        <view class="feedback-icon">✍️</view>
        <view class="feedback-info">
          <text class="title">遇到问题？</text>
          <text class="desc">告诉我们，我们会尽快改进</text>
        </view>
        <uni-icons type="right" size="16" color="#94a3b8"></uni-icons>
      </view>
    </view>

    <!-- Bottom Safe Area -->
    <view class="safe-bottom"></view>
  </view>
</template>

<script setup lang="ts">
import { ref, computed, onMounted } from 'vue';

const statusBarHeight = ref(0);
const searchKey = ref('');
const currentCategory = ref('order');

const categories = [
  { id: 'order', name: '订单相关', icon: '📦' },
  { id: 'delivery', name: '配送问题', icon: '🚚' },
  { id: 'payment', name: '支付退款', icon: '💳' },
  { id: 'account', name: '账户安全', icon: '🔐' },
  { id: 'other', name: '其他问题', icon: '❓' },
];

const faqData: Record<string, any[]> = {
  order: [
    { question: '如何查看我的订单？', answer: '您可以在"我的"页面点击"我的订单"查看所有订单，或点击"查看全部"进入订单列表页。', open: false },
    { question: '订单可以取消吗？', answer: '订单在"待付款"和"待接单"状态下可以取消，配送中状态请联系客服处理。', open: false },
    { question: '如何修改订单信息？', answer: '订单提交后暂不支持修改商品信息，如需修改地址请在"待接单"状态下联系客服。', open: false },
    { question: '订单显示已完成但没收到货？', answer: '请先检查是否被代收或放在指定位置，如确实未收到请联系客服核实。', open: false },
  ],
  delivery: [
    { question: '配送范围是哪里？', answer: '目前支持济南市历下区、市中区、槐荫区、天桥区、历城区等区域配送。', open: false },
    { question: '配送时间是多久？', answer: '同城配送一般2小时内送达，冷链商品优先配送，确保新鲜。', open: false },
    { question: '可以指定配送时间吗？', answer: '下单时可选择配送时段，支持今天、明天及后天预约配送。', open: false },
    { question: '如何联系配送员？', answer: '订单配送中可点击"查看物流"获取配送员联系方式。', open: false },
  ],
  payment: [
    { question: '支持哪些支付方式？', answer: '目前支持微信支付、支付宝支付，部分订单支持余额支付。', open: false },
    { question: '如何申请退款？', answer: '在"我的订单"中找到对应订单，点击"申请售后"提交退款申请。', open: false },
    { question: '退款多久到账？', answer: '退款一般在1-3个工作日内原路退回，具体以银行处理时间为准。', open: false },
    { question: '优惠券怎么使用？', answer: '在结算页面选择可用优惠券，满足使用条件即可自动抵扣。', open: false },
  ],
  account: [
    { question: '如何修改手机号？', answer: '进入"更多设置"-"账户安全"-"修改手机号"，按提示完成验证即可。', open: false },
    { question: '忘记密码怎么办？', answer: '在登录页面点击"忘记密码"，通过手机号验证后重置密码。', open: false },
    { question: '如何注销账户？', answer: '请联系在线客服或拨打客服电话申请账户注销。', open: false },
    { question: '账户被盗怎么办？', answer: '请立即修改密码并联系客服冻结账户，避免财产损失。', open: false },
  ],
  other: [
    { question: '如何领取优惠券？', answer: '在"领券中心"页面可以领取各类优惠券，新用户还有专享大礼包。', open: false },
    { question: '会员有什么权益？', answer: '会员可享受专属折扣、免配送费、优先配送等多项权益。', open: false },
    { question: '如何投诉建议？', answer: '您可以通过"意见反馈"提交建议，或联系客服进行投诉。', open: false },
    { question: 'APP闪退怎么办？', answer: '请尝试清除缓存或重新安装APP，如问题持续请联系客服。', open: false },
  ],
};

const currentFaqs = computed(() => {
  return faqData[currentCategory.value] || [];
});

onMounted(() => {
  const info = uni.getSystemInfoSync();
  statusBarHeight.value = info.statusBarHeight || 0;
});

function switchCategory(id: string) {
  currentCategory.value = id;
}

function toggleFaq(index: number) {
  currentFaqs.value[index].open = !currentFaqs.value[index].open;
}

function searchHelp() {
  if (!searchKey.value.trim()) return;
  uni.showToast({ title: `搜索: ${searchKey.value}`, icon: 'none' });
}

function contactOnline() {
  uni.showToast({ title: '正在连接客服...', icon: 'loading' });
  setTimeout(() => {
    uni.showToast({ title: '客服接入成功', icon: 'success' });
  }, 1500);
}

function callService() {
  uni.makePhoneCall({ phoneNumber: '400-888-8888' });
}

function goToFeedback() {
  uni.navigateTo({ url: '/pages/user/feedback' });
}

function goBack() {
  uni.navigateBack();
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
  }
}

.service-cards {
  display: grid;
  grid-template-columns: repeat(2, 1fr);
  gap: 20rpx;
  padding: 20rpx;

  .service-card {
    display: flex;
    align-items: center;
    gap: 20rpx;
    padding: 30rpx;
    border-radius: 20rpx;

    &.online {
      background: linear-gradient(135deg, #6366f1 0%, #8b5cf6 100%);
    }

    &.phone {
      background: linear-gradient(135deg, #10b981 0%, #059669 100%);
    }

    .icon {
      width: 64rpx;
      height: 64rpx;
      background: rgba(255, 255, 255, 0.2);
      border-radius: 16rpx;
      display: flex;
      align-items: center;
      justify-content: center;
      font-size: 36rpx;
    }

    .info {
      flex: 1;

      .name {
        display: block;
        font-size: 28rpx;
        font-weight: 700;
        color: #fff;
        margin-bottom: 4rpx;
      }

      .desc {
        display: block;
        font-size: 22rpx;
        color: rgba(255, 255, 255, 0.8);
      }
    }
  }
}

.faq-section {
  background: #fff;
  margin-bottom: 20rpx;

  .section-title {
    font-size: 30rpx;
    font-weight: 700;
    color: #1e293b;
    padding: 30rpx;
    border-bottom: 1rpx solid #f8fafc;
  }

  .category-tabs {
    display: flex;
    padding: 20rpx;
    gap: 16rpx;
    overflow-x: auto;
    border-bottom: 1rpx solid #f8fafc;

    .cat-item {
      display: flex;
      flex-direction: column;
      align-items: center;
      gap: 8rpx;
      padding: 20rpx 32rpx;
      background: #f8fafc;
      border-radius: 16rpx;
      min-width: 140rpx;

      &.active {
        background: rgba(99, 102, 241, 0.1);

        .cat-name {
          color: #6366f1;
          font-weight: 600;
        }
      }

      .cat-icon {
        font-size: 40rpx;
      }

      .cat-name {
        font-size: 24rpx;
        color: #64748b;
      }
    }
  }

  .faq-list {
    .faq-item {
      border-bottom: 1rpx solid #f8fafc;

      &:last-child {
        border-bottom: none;
      }

      .faq-header {
        display: flex;
        align-items: center;
        justify-content: space-between;
        padding: 24rpx 30rpx;

        .faq-q {
          display: flex;
          align-items: center;
          gap: 16rpx;
          flex: 1;

          .q-tag {
            width: 36rpx;
            height: 36rpx;
            background: #6366f1;
            color: #fff;
            font-size: 22rpx;
            font-weight: 700;
            border-radius: 8rpx;
            display: flex;
            align-items: center;
            justify-content: center;
          }

          .q-text {
            flex: 1;
            font-size: 28rpx;
            color: #1e293b;
          }
        }
      }

      .faq-content {
        padding: 0 30rpx 24rpx;
        background: #fafafa;

        .faq-a {
          display: flex;
          gap: 16rpx;

          .a-tag {
            width: 36rpx;
            height: 36rpx;
            background: #10b981;
            color: #fff;
            font-size: 22rpx;
            font-weight: 700;
            border-radius: 8rpx;
            display: flex;
            align-items: center;
            justify-content: center;
            flex-shrink: 0;
          }

          .a-text {
            flex: 1;
            font-size: 26rpx;
            color: #64748b;
            line-height: 1.6;
          }
        }
      }
    }
  }
}

.feedback-section {
  background: #fff;
  padding: 0 30rpx 30rpx;

  .section-title {
    font-size: 30rpx;
    font-weight: 700;
    color: #1e293b;
    padding: 30rpx 0;
  }

  .feedback-card {
    display: flex;
    align-items: center;
    gap: 20rpx;
    padding: 30rpx;
    background: linear-gradient(135deg, #fef3c7 0%, #fde68a 100%);
    border-radius: 20rpx;

    .feedback-icon {
      width: 80rpx;
      height: 80rpx;
      background: #fff;
      border-radius: 20rpx;
      display: flex;
      align-items: center;
      justify-content: center;
      font-size: 40rpx;
    }

    .feedback-info {
      flex: 1;

      .title {
        display: block;
        font-size: 30rpx;
        font-weight: 700;
        color: #92400e;
        margin-bottom: 8rpx;
      }

      .desc {
        display: block;
        font-size: 24rpx;
        color: #b45309;
      }
    }
  }
}

.safe-bottom {
  height: calc(40rpx + env(safe-area-inset-bottom));
}
</style>
