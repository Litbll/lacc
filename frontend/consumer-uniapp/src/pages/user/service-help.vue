<template>
  <view class="container">
    <!-- Search -->
    <view class="search-section">
      <view class="search-box">
        <uni-icons type="search" size="18" color="#94a3b8"></uni-icons>
        <input
          v-model="searchKey"
          :placeholder="searchPlaceholder"
          confirm-type="search"
          @confirm="searchHelp"
        />
      </view>
    </view>

    <!-- Service Cards -->
    <view class="service-cards">
      <view
        v-for="card in serviceCards"
        :key="card.type"
        class="service-card"
        :class="card.type"
        @click="handleServiceCard(card)"
      >
        <view class="icon">{{ card.icon }}</view>
        <view class="info">
          <text class="name">{{ card.name }}</text>
          <text class="desc">{{ card.desc }}</text>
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
        <view class="feedback-icon">✅</view>
        <view class="feedback-info">
          <text class="title">{{ feedbackEntry.title }}</text>
          <text class="desc">{{ feedbackEntry.desc }}</text>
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
import { getAppConfig, type AppConfig } from '@/api/app-config';

const searchKey = ref('');
const searchPlaceholder = ref('搜索问题关键词');
const serviceCards = ref<Array<{ type: string; icon: string; name: string; desc: string }>>([]);
const categories = ref<Array<{ id: string; name: string; icon: string }>>([]);
const feedbackEntry = ref({ title: '', desc: '' });
const servicePhone = ref('400-888-8888');

const faqData = ref<Record<string, Array<{ question: string; answer: string; open: boolean }>>>({});
const currentCategory = ref('');

const currentFaqs = computed(() => faqData.value[currentCategory.value] || []);

async function loadConfig() {
  try {
    const config = await getAppConfig();
    searchPlaceholder.value = config.help?.search_placeholder || searchPlaceholder.value;
    serviceCards.value = config.help?.service_cards || [];
    categories.value = config.help?.categories || [];
    feedbackEntry.value = config.help?.feedback_entry || feedbackEntry.value;
    servicePhone.value = config.logistics?.contact_phone || servicePhone.value;

    const nextFaqs: Record<string, Array<{ question: string; answer: string; open: boolean }>> = {};
    const sourceFaqs = config.help?.faqs || {};
    Object.entries(sourceFaqs).forEach(([key, items]) => {
      nextFaqs[key] = (items || []).map((item) => ({
        question: item.question,
        answer: item.answer,
        open: false,
      }));
    });
    faqData.value = nextFaqs;

    if (!currentCategory.value) {
      const firstCategory = categories.value?.[0]?.id;
      currentCategory.value = firstCategory || Object.keys(nextFaqs)[0] || '';
    }
  } catch (error) {
    console.error('Failed to load app config:', error);
  }
}

function switchCategory(id: string) {
  currentCategory.value = id;
}

function toggleFaq(index: number) {
  const list = currentFaqs.value;
  if (!list[index]) return;
  list[index].open = !list[index].open;
}

function searchHelp() {
  const keyword = searchKey.value.trim();
  if (!keyword) {
    uni.showToast({ title: '请输入关键词', icon: 'none' });
    return;
  }
  let matched = false;
  Object.entries(faqData.value).forEach(([catId, faqs]) => {
    faqs.forEach((faq) => {
      if (faq.question.includes(keyword) || faq.answer.includes(keyword)) {
        if (!matched) currentCategory.value = catId;
        faq.open = true;
        matched = true;
      }
    });
  });
  if (!matched) {
    uni.showToast({ title: '未找到相关问题', icon: 'none' });
  }
}

function handleServiceCard(card: { type?: string }) {
  if (card?.type === 'phone') {
    callService();
  } else {
    contactOnline();
  }
}

function contactOnline() {
  uni.showToast({ title: '正在连接客服...', icon: 'loading' });
  setTimeout(() => {
    uni.showToast({ title: '客服接入成功', icon: 'success' });
  }, 1200);
}

function callService() {
  uni.makePhoneCall({ phoneNumber: servicePhone.value });
}

function goToFeedback() {
  uni.navigateTo({ url: '/pages/user/feedback' });
}

onMounted(() => {
  loadConfig();
});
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
