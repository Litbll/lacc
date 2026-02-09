---
name: user-center-pages-implementation
overview: 实现个人中心页面的订单状态和常用工具按钮对应的页面及功能，包括订单列表、地址管理、温控偏好、领券中心、服务帮助、设置等页面。
design:
  architecture:
    framework: vue
  styleKeywords:
    - Card-based
    - Clean
    - Blue-purple
    - Linear icons
    - Rounded corners
    - Hierarchical
  fontSystem:
    fontFamily: PingFang SC
    heading:
      size: 36rpx
      weight: 600
    subheading:
      size: 32rpx
      weight: 500
    body:
      size: 28rpx
      weight: 400
  colorSystem:
    primary:
      - "#3B5BFF"
      - "#5B7AFF"
      - "#8AA0FF"
    background:
      - "#F5F6FA"
      - "#FFFFFF"
      - "#F0F2F5"
    text:
      - "#1A1A1A"
      - "#666666"
      - "#999999"
      - "#FFFFFF"
    functional:
      - "#FF4D4F"
      - "#52C41A"
      - "#FAAD14"
      - "#1890FF"
todos:
  - id: explore-existing
    content: 使用[subagent:code-explorer]探索现有项目结构和代码风格
    status: completed
  - id: create-order-pages
    content: 实现订单列表页，支持五种状态筛选和订单卡片展示
    status: completed
    dependencies:
      - explore-existing
  - id: create-address-page
    content: 实现地址管理页，支持增删改查和默认地址设置
    status: completed
    dependencies:
      - explore-existing
  - id: create-preference-page
    content: 实现温控偏好页，支持温度范围滑块选择和保存
    status: completed
    dependencies:
      - explore-existing
  - id: create-logistics-page
    content: 实现物流追踪页，包含配送信息和时间轴展示
    status: completed
    dependencies:
      - explore-existing
  - id: create-coupon-page
    content: 实现领券中心页，支持优惠券列表和领取功能
    status: completed
    dependencies:
      - explore-existing
  - id: create-help-settings-pages
    content: 实现服务帮助页和设置页，完善常用工具入口
    status: completed
    dependencies:
      - explore-existing
---

## Product Overview

基于uni-app的个人中心页面功能扩展，实现订单状态管理和常用工具入口的完整页面及交互功能。项目为低空冷链物流小程序，需要补充个人中心模块下的子页面以完善用户体验闭环。

## Core Features

### 订单管理模块

- **订单列表页**：支持按状态筛选的订单列表展示，包含待付款、待接单、配送中、待评价、售后五种状态
- **订单状态标识**：配送中状态支持小红点提醒，直观展示待处理订单

### 常用工具模块

- **地址管理**：用户收货地址的增删改查管理
- **温控偏好**：冷链配送的温度范围偏好设置
- **物流追踪**：订单实时物流状态查询与地图展示
- **领券中心**：优惠券领取、展示与使用
- **服务帮助**：常见问题解答、客服入口、意见反馈
- **更多设置**：账户安全、通知设置、隐私管理、关于我们

## Tech Stack Selection

- **Framework**: uni-app (Vue3 + TypeScript)
- **Styling**: SCSS with uni-app rpx responsive unit
- **State Management**: Pinia
- **UI Components**: uni-ui (uni-icons, uni-list, uni-card, uni-steps)
- **Navigation**: uni-app pages.json configuration

## Architecture Design

### System Architecture

采用uni-app标准的小程序分层架构：

- **Presentation Layer**: Vue3 单文件组件 (.vue)
- **State Layer**: Pinia Store 管理用户状态和订单数据
- **Service Layer**: API 封装模块处理后端通信

```mermaid
graph TD
    A[个人中心页] --> B[订单状态入口]
    A --> C[常用工具入口]
    B --> D[订单列表页]
    C --> E[地址管理]
    C --> F[温控偏好]
    C --> G[物流追踪]
    C --> H[领券中心]
    C --> I[服务帮助]
    C --> J[设置页]
    D --> K[订单详情]
    G --> K
```

### Module Division

| 模块 | 职责 | 依赖 |
| --- | --- | --- |
| OrderModule | 订单列表、状态筛选、订单详情 | UserStore |
| AddressModule | 地址CRUD、默认地址设置 | UserStore |
| PreferenceModule | 温控设置、偏好保存 | UserStore |
| LogisticsModule | 物流查询、轨迹展示 | OrderModule |
| CouponModule | 优惠券列表、领取逻辑 | UserStore |
| HelpModule | 帮助文档、客服入口 | - |
| SettingModule | 系统设置、账户管理 | UserStore |


### Data Flow

用户点击入口 → 路由跳转 → 页面onLoad获取参数 → Pinia Store获取状态 → API请求数据 → 渲染组件 → 用户交互 → 更新状态 → 同步后端

## Implementation Details

### Core Directory Structure

```
src/
├── pages/
│   └── user/
│       ├── index.vue              # 个人中心主页面（已存在，需添加跳转）
│       ├── order-list.vue         # 订单列表（新）
│       ├── address-manage.vue     # 地址管理（新）
│       ├── temperature-preference.vue # 温控偏好（新）
│       ├── logistics-track.vue    # 物流追踪（新）
│       ├── coupon-center.vue      # 领券中心（新）
│       ├── service-help.vue       # 服务帮助（新）
│       └── settings.vue           # 更多设置（新）
├── components/
│   └── user/
│       ├── order-status-item.vue  # 订单状态图标组件
│       ├── tool-grid-item.vue     # 工具入口网格项
│       ├── address-form.vue       # 地址编辑表单
│       ├── coupon-card.vue        # 优惠券卡片
│       └── logistics-timeline.vue # 物流时间轴
├── stores/
│   ├── user.ts                    # 用户状态
│   ├── order.ts                   # 订单状态（新）
│   ├── address.ts                 # 地址状态（新）
│   └── coupon.ts                  # 优惠券状态（新）
├── services/
│   ├── order.api.ts               # 订单API（新）
│   ├── address.api.ts             # 地址API（新）
│   ├── coupon.api.ts              # 优惠券API（新）
│   └── logistics.api.ts           # 物流API（新）
└── types/
    └── user.d.ts                  # 用户相关类型定义（补充）
```

### Key Code Structures

**订单状态类型定义**

```typescript
// types/order.d.ts
export enum OrderStatus {
  PENDING_PAY = 'pending_pay',
  PENDING_ACCEPT = 'pending_accept',
  DELIVERING = 'delivering',
  PENDING_REVIEW = 'pending_review',
  AFTER_SALE = 'after_sale'
}

export interface OrderItem {
  id: string;
  orderNo: string;
  status: OrderStatus;
  goodsName: string;
  goodsImage: string;
  totalAmount: number;
  createTime: string;
  deliveryInfo?: DeliveryInfo;
}
```

**地址数据接口**

```typescript
// types/address.d.ts
export interface AddressItem {
  id: string;
  name: string;
  phone: string;
  province: string;
  city: string;
  district: string;
  detail: string;
  isDefault: boolean;
  tag?: string;
}
```

### Technical Implementation Plan

| 功能 | 关键技术 | 实现要点 |
| --- | --- | --- |
| 订单列表 | uni-list + 自定义筛选tab | 下拉刷新、上拉加载、状态切换 |
| 地址管理 | 省市区选择器 | 微信原生picker + 地址解析 |
| 温控偏好 | slider + radio组合 | 温度区间滑块、保存偏好 |
| 物流追踪 | 地图组件 + timeline | 无人机轨迹模拟、节点时间轴 |
| 领券中心 | 卡片列表 + 倒计时 | 优惠券状态、领取动画 |
| 服务帮助 | 折叠面板 + 富文本 | FAQ分类、在线客服 |
| 设置页 | 列表项 + 开关 | 本地存储、权限管理 |


### Performance Optimization

- 订单列表分页加载（pageSize=10）
- 图片懒加载（lazy-load）
- 地址数据本地缓存（uni.setStorage）
- 页面预加载（preloadPage）

### Security Measures

- 敏感操作需登录态校验（token验证）
- 地址手机号脱敏展示
- 支付相关页面禁止截屏（uni.setVisualEffectOnCapture）

## Design Approach

基于uni-app小程序规范，采用现代简洁的卡片式设计语言，契合低空冷链物流的行业属性。设计强调信息层级清晰、操作路径简短、视觉反馈即时。

### Page Planning

共设计6个核心页面，保持与现有个人中心页的视觉一致性：

| 页面 | 核心区块 | 设计要点 |
| --- | --- | --- |
| 订单列表 | 状态筛选tab、订单卡片列表、空状态 | 顶部固定筛选，卡片展示商品缩略图、金额、状态操作按钮 |
| 地址管理 | 地址卡片列表、新增按钮、编辑弹窗 | 默认地址标识、滑动删除、底部悬浮新增按钮 |
| 温控偏好 | 温度范围选择、保存按钮 | 滑块选择-18℃~4℃区间，可视化温度条 |
| 物流追踪 | 地图区域、配送信息、时间轴 | 顶部地图展示无人机位置，下方节点时间轴 |
| 领券中心 | 优惠券分类tab、券卡片、使用规则 | 未领取/已领取状态区分，倒计时展示 |
| 服务帮助 | 搜索栏、问题分类、FAQ列表、客服入口 | 折叠展开交互，底部固定客服按钮 |
| 设置页 | 分组列表、开关控件、退出登录 | 分组标题+列表项，危险操作红色警示 |


### Design Style

采用蓝紫色系主色调呼应品牌，白色卡片承载内容，灰色背景区分层级。图标使用线性风格保持轻盈感，关键状态使用面性图标强化识别。圆角统一为16rpx，阴影柔和不突兀。

### Responsive Considerations

- 使用rpx单位适配各尺寸屏幕
- 安全区域适配（safe-area-inset-bottom）
- 横屏限制（锁定竖屏）

## Agent Extensions

### SubAgent

- **code-explorer**
- Purpose: 探索现有项目结构，了解个人中心页面当前实现、路由配置、组件复用情况
- Expected outcome: 输出现有pages/user/index.vue的代码结构、已有API封装方式、类型定义文件位置，确保新页面与现有代码风格一致