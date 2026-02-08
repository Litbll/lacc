# 低空冷链物流平台 - Java + Python 混合开发分配方案

**版本**: v1.0  
**日期**: 2026年2月8日  
**交付周期**: 6个月（到8月中旬上线）  
**预期成果**: 日均订单1000+，高可用、可扩展的微服务架构

---

## 第一部分：整体架构与模块分配

### 1.1 核心模块分配表

| 模块 | 语言 | 优先级 | 负责人 | 工作量 | 交付周期 |
|------|------|--------|--------|--------|---------|
| **订单服务** | Java | P0 | Java Team Lead | 160h | W1-3 |
| **库存服务** | Java | P0 | Java Dev 1 | 140h | W1-3 |
| **支付服务** | Java | P0 | Java Dev 2 | 120h | W2-4 |
| **用户权限** | Java | P0 | Java Dev 3 | 100h | W1-2 |
| **API网关** | Java/Kong | P0 | DevOps Lead | 80h | W1-2 |
| **数据分析** | Python | P1 | Python Lead | 120h | W3-4 |
| **路线优化** | Python | P1 | Python Dev 1 | 140h | W2-4 |
| **IoT/MQTT** | Python | P1 | Python Dev 2 | 100h | W2-3 |
| **冷链监测** | Python | P1 | Python Dev 2 | 80h | W3-4 |
| **前端管理端** | Vue3 | P1 | Frontend Lead | 150h | W1-5 |
| **小程序端** | UniApp | P2 | Frontend Dev 1 | 200h | W4-6 |
| **基础设施** | DevOps | P0 | DevOps | 100h | W1-6 |

**总计**: **1310小时** (折合约6人×6个月 = 1440h容量) ✅ 可行

---

### 1.2 架构图

```
┌──────────────────────────────────────────────────────────────┐
│                     C 端应用层                                │
├────────────────────┬──────────────────┬──────────────────────┤
│  小程序(UniApp)    │  管理端(Vue3)    │   H5商城(可选)        │
└────────────────────┴──────────────────┴──────────────────────┘
                            │
                            ▼
┌──────────────────────────────────────────────────────────────┐
│              API网关 (Kong/SpringBoot)                        │
│           认证、限流、请求日志、路由转发                      │
└──────────────────┬──────────────────────────────────────────┘
                   │
        ┌──────────┼──────────┬──────────┬─────────┐
        │          │          │          │         │
        ▼          ▼          ▼          ▼         ▼
    ┌─────┐   ┌─────┐   ┌─────┐   ┌──────┐  ┌────────┐
    │订单 │   │库存 │   │支付 │   │权限  │  │配置&  │
    │Service   │Service   │Service   │Auth  │  │基础  │
    │ (Java)   │(Java)    │(Java)    │(Java)   │Service│
    │ :8001    │ :8002    │ :8003    │:8004    │(Java) │
    └─┬───┘   └──┬──┘   └──┬──┘   └──┬───┘  └────┬──┘
      │        │        │        │        │
      └────────┼────────┴────────┴────────┤
               │ Kafka同步         │
               ▼                  ▼
        ┌──────────────────────────────────┐
        │   Kafka Topic消息队列             │
        │ • order-events                   │
        │ • order-route-optimized          │
        │ • order-dispatched               │
        │ • order-status-changed           │
        └──┬────────┬─────────┬────────┬──┘
           │        │         │        │
           ▼        ▼         ▼        ▼
    ┌────────────────────────────────────────┐
    │         Python 微服务集群              │
    ├────────────────────────────────────────┤
    │ • 数据分析服务 (:8101)                 │
    │ • 路线优化服务 (:8102)                 │
    │ • IoT/MQTT服务 (:8103)                │
    │ • 冷链监测服务 (:8104)                │
    │ • WebSocket推送服务 (与IoT整合)       │
    └────────────────────────────────────────┘
           │
        ┌──┴────────┬─────────┬──────────┐
        ▼           ▼         ▼          ▼
    ┌────────┐ ┌────────┐ ┌──────┐  ┌────────┐
    │MQTT    │ │Kafka   │ │Redis │  │MongoDB │
    │Broker  │ │Broker  │ │Cache │  │时序库  │
    │:1883   │ │:9092   │ │:6379 │  │:27017  │
    └────────┘ └────────┘ └──────┘  └────────┘
        │          │        │        │
        └──┬───────┴────────┘        │
           │                         │
           └─────────────┬───────────┘
                         ▼
                    ┌──────────┐
                    │ MySQL    │
                    │ 业务库   │
                    │ :3306    │
                    └──────────┘
```

---

## 第二部分：模块详细分配

### 2.1 Java 后端服务 (3人团队)

#### 2.1.1 订单服务 (Order Service) - Java Dev Lead

**工作范围**:
- 订单CRUD、状态流转、查询列表
- 订单派单分配、异常订单处理
- 与库存/支付服务的协调
- 订单数据缓存策略

```
文件结构：
orders-service-java/
├── pom.xml
├── src/main/java/
│   └── com/coldchain/order/
│       ├── OrderApplication.java         # 启动类
│       ├── config/
│       │   ├── KafkaConfig.java          # Kafka生产者配置
│       │   ├── RedisConfig.java          # Redis缓存配置
│       │   └── JpaConfig.java            # JPA配置（事务、分页）
│       ├── controller/
│       │   └── OrderController.java      # REST接口
│       ├── service/
│       │   ├── OrderService.java         # 业务逻辑（核心）
│       │   ├── OrderDomainService.java   # 领域服务
│       │   └── KafkaProducerService.java # 事件发布
│       ├── model/
│       │   ├── Order.java                # JPA实体
│       │   ├── OrderItem.java            # 订单项
│       │   └── OrderStatus.java          # 状态枚举
│       ├── repository/
│       │   └── OrderRepository.java      # JPA Repository
│       ├── dto/
│       │   ├── OrderCreateRequest.java
│       │   ├── OrderResponse.java
│       │   └── OrderStatusUpdateRequest.java
│       └── exception/
│           └── OrderException.java
├── src/main/resources/
│   ├── application.yml                   # 配置文件
│   └── db/migration/
│       └── V1__init_order_schema.sql     # 数据库迁移
└── src/test/java/                        # 单元测试
```

**关键实现点**:
```java
// OrderService.java - 核心业务逻辑
@Service
@Transactional
public class OrderService {
    
    // 创建订单 + 发布Kafka事件
    public Order createOrder(OrderCreateRequest req) {
        // 1. 创建订单
        // 2. 发布 order-created 事件 → Kafka
        // 3. Redis缓存
    }
    
    // 派单（调用库存预占 + 路线优化）
    public void dispatchOrder(Long orderId) {
        // 1. 查询库存服务：确保有货
        // 2. 库存预占
        // 3. 发布 order-dispatch-requested 事件 → Kafka
        // 4. Python路线优化服务消费，返回结果
        // 5. 更新订单 route_id, eta_at, status='dispatched'
        // 6. 发布 order-dispatched 事件 → Kafka
        // 7. Redis更新缓存
    }
}
```

**数据库表**:
```sql
CREATE TABLE orders (
  id BIGINT PRIMARY KEY AUTO_INCREMENT,
  order_no VARCHAR(32) UNIQUE NOT NULL,
  user_id BIGINT NOT NULL,
  status VARCHAR(20) NOT NULL,
  # ... 其他字段 ...
  route_id BIGINT,
  eta_at TIMESTAMP,
  created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
  updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
  INDEX idx_user_id (user_id),
  INDEX idx_status (status),
  INDEX idx_route_id (route_id)
);

CREATE TABLE order_items (
  id BIGINT PRIMARY KEY AUTO_INCREMENT,
  order_id BIGINT NOT NULL,
  product_id BIGINT NOT NULL,
  quantity INT NOT NULL,
  unit_price DECIMAL(10, 2),
  total_price DECIMAL(10, 2),
  FOREIGN KEY (order_id) REFERENCES orders(id)
);
```

**关键API**：
```
POST   /api/v1/orders/create          # 创建订单
GET    /api/v1/orders/{id}            # 订单详情（从缓存读，缓存miss走DB）
GET    /api/v1/orders/list            # 订单列表（分页）
POST   /api/v1/orders/{id}/dispatch   # 派单
POST   /api/v1/orders/{id}/status     # 更新状态
POST   /api/v1/orders/{id}/cancel     # 取消订单
```

**交付清单**:
- ✅ 订单CRUD功能完备
- ✅ 与Kafka事件发布整合
- ✅ Redis缓存同步机制
- ✅ 单元测试 > 80%覆盖
- ✅ API文档（Swagger）
- ✅ 60秒以内 P99响应时间 < 200ms

**周期**: W1-3 (160 hours)

---

#### 2.1.2 库存服务 (Inventory Service) - Java Dev 1

**工作范围**:
- 库存查询、扣减、预占、释放
- 库存预警规则
- 库存流水记录
- 与订单服务的协调

```
文件结构：
inventory-service-java/
├── src/main/java/com/coldchain/inventory/
│   ├── InventoryApplication.java
│   ├── service/
│   │   ├── InventoryService.java       # 核心服务
│   │   ├── StockFlowService.java       # 流水记录
│   │   └── AlertService.java           # 库存预警
│   ├── model/
│   │   ├── Inventory.java              # 库存主表
│   │   └── StockFlow.java              # 库存流水
│   ├── repository/
│   │   ├── InventoryRepository.java
│   │   └── StockFlowRepository.java
│   └── controller/
│       └── InventoryController.java
└── src/main/resources/db/migration/
    └── V1__init_inventory_schema.sql
```

**关键实现点**:
```java
// InventoryService.java
@Service
@Transactional
public class InventoryService {
    
    // 库存预占：订单派单时调用
    // 使用行级锁 (SELECT ... FOR UPDATE) 防超卖
    public void reserve(Long productId, Integer quantity) {
        Inventory inv = inventoryRepository
            .findByIdForUpdate(productId);  // 行级锁
            
        if (inv.getAvailable() < quantity) {
            throw new InsufficientStockException();
        }
        
        inv.setReserved(inv.getReserved() + quantity);
        inv.setAvailable(inv.getAvailable() - quantity);
        inventoryRepository.save(inv);
        
        // 记录流水
        StockFlow flow = new StockFlow(
            productId, -quantity, "reserve", orderId
        );
        stockFlowRepository.save(flow);
    }
    
    // 库存确认：订单完成时调用
    public void confirm(Long orderId) {
        List<OrderItem> items = getOrderItems(orderId);
        for (OrderItem item : items) {
            Inventory inv = inventoryRepository.findByIdForUpdate(item.getProductId());
            inv.setSold(inv.getSold() + item.getQuantity());
            inv.setReserved(inv.getReserved() - item.getQuantity());
            inventoryRepository.save(inv);
            
            // 检查预警
            if (inv.getAvailable() < inv.getLowThreshold()) {
                publishAlert(productId, "库存不足");
            }
        }
    }
}
```

**数据库表**:
```sql
CREATE TABLE inventory (
  id BIGINT PRIMARY KEY AUTO_INCREMENT,
  product_id BIGINT NOT NULL UNIQUE,
  total INT NOT NULL,           # 总库存
  available INT NOT NULL,       # 可用
  reserved INT NOT NULL,        # 预占
  sold INT NOT NULL,            # 已售
  low_threshold INT DEFAULT 10, # 预警阈值
  created_at TIMESTAMP,
  updated_at TIMESTAMP,
  INDEX idx_product_id (product_id)
);

CREATE TABLE stock_flow (
  id BIGINT PRIMARY KEY AUTO_INCREMENT,
  product_id BIGINT NOT NULL,
  quantity INT NOT NULL,
  type ENUM('in', 'out', 'reserve', 'release', 'adjust'),
  source_order_id BIGINT,
  remarks VARCHAR(255),
  created_at TIMESTAMP,
  INDEX idx_product_id (product_id),
  INDEX idx_created_at (created_at)
);
```

**关键API**:
```
GET    /api/v1/inventory/{product_id}     # 库存查询
POST   /api/v1/inventory/reserve          # 预占
POST   /api/v1/inventory/confirm          # 确认
POST   /api/v1/inventory/release          # 释放
GET    /api/v1/inventory/alerts           # 预警列表
```

**交付清单**:
- ✅ 库存精确扣减（行级锁）
- ✅ 预占/确认/释放流程完整
- ✅ 库存预警规则上线
- ✅ 流水记录可追踪
- ✅ 单元测试覆盖 > 85%
- ✅ 超卖场景零发生

**周期**: W1-3 (140 hours)

---

#### 2.1.3 支付服务 (Payment Service) - Java Dev 2

**工作范围**:
- 支付单创建、调用三方支付SDK
- 支付回调处理、幂等性保证
- 退款流程
- 支付数据对账

```
文件结构：
payment-service-java/
├── src/main/java/com/coldchain/payment/
│   ├── service/
│   │   ├── PaymentService.java          # 核心支付逻辑
│   │   ├── WechatPayService.java        # 微信支付SDK集成
│   │   ├── AlipayService.java           # 支付宝SDK集成
│   │   ├── CallbackService.java         # 回调处理
│   │   └── ReconciliationService.java   # 对账服务
│   ├── model/
│   │   ├── Payment.java                 # 支付记录
│   │   └── PaymentEvent.java            # 支付事件
│   ├── controller/
│   │   ├── PaymentController.java       # REST接口
│   │   └── CallbackController.java      # 三方回调
│   └── config/
│       ├── WechatPayConfig.java         # 微信配置
│       └── AlipayConfig.java            # 支付宝配置
└── src/main/resources/
    └── application-payment.yml
```

**关键实现点**:
```java
// PaymentService.java
@Service
@Transactional
public class PaymentService {
    
    @Autowired
    private WechatPayService wechatPayService;
    @Autowired
    private KafkaTemplate kafkaTemplate;
    
    // 创建支付单，调用三方支付
    public PaymentResponse initiate(PaymentRequest req) {
        // 1. 创建payment记录（状态：initiated）
        Payment payment = new Payment();
        payment.setOrderId(req.getOrderId());
        payment.setAmount(req.getAmount());
        payment.setStatus("initiated");
        payment = paymentRepository.save(payment);
        
        // 2. 调用第三方支付（微信/支付宝）
        PaymentInitResponse response;
        if (req.getMethod().equals("wechat")) {
            response = wechatPayService.initiate(payment);
        } else {
            response = alipayService.initiate(payment);
        }
        
        // 3. 保存三方返回的trade_id
        payment.setTradeId(response.getTradeId());
        payment.setStatus("pending");
        paymentRepository.save(payment);
        
        // 4. 返回支付参数给客户端
        return new PaymentResponse(response);
    }
    
    // 处理三方支付回调（幂等性关键）
    public void handleCallback(String signature, String rawData) {
        // 1. 验证签名
        if (!verifySignature(signature, rawData)) {
            throw new InvalidSignatureException();
        }
        
        // 2. 解析数据
        PaymentCallbackData data = parseCallback(rawData);
        
        // 3. 查询payment，检查幂等性（已处理过则直接返回）
        Payment payment = paymentRepository.findByTradeIdForUpdate(data.getTradeId());
        if (payment.getStatus().equals("paid")) {
            return;  // 已处理过，幂等返回
        }
        
        // 4. 更新支付状态
        payment.setStatus("paid");
        payment.setPaidAt(Instant.now());
        paymentRepository.save(payment);
        
        // 5. 发布事件 → Kafka
        kafkaTemplate.send("payment-events", new PaymentPaidEvent(
            payment.getId(),
            payment.getOrderId(),
            payment.getAmount()
        ));
    }
}

// CallbackController.java
@RestController
@RequestMapping("/api/v1/payments/callback")
public class CallbackController {
    
    @PostMapping("/wechat")
    public String wechatCallback(@RequestBody String data, @RequestHeader String signature) {
        try {
            paymentService.handleCallback(signature, data);
            return "success";  // 微信需返回success才认为处理完成
        } catch (Exception e) {
            return "fail";
        }
    }
}
```

**数据库表**:
```sql
CREATE TABLE payments (
  id BIGINT PRIMARY KEY AUTO_INCREMENT,
  order_id BIGINT NOT NULL UNIQUE,
  amount DECIMAL(10, 2) NOT NULL,
  method ENUM('wechat', 'alipay', 'balance') NOT NULL,
  trade_id VARCHAR(64) UNIQUE,         # 三方交易ID
  status VARCHAR(20) NOT NULL,         # initiated, pending, paid, refunding, refunded
  paid_at TIMESTAMP,
  refunded_at TIMESTAMP,
  refund_reason VARCHAR(255),
  created_at TIMESTAMP,
  updated_at TIMESTAMP,
  INDEX idx_order_id (order_id),
  INDEX idx_trade_id (trade_id),
  INDEX idx_status (status)
);
```

**集成清单**:
```
微信支付：
✅ 下载官方SDK (wechat-pay-java-apache)
✅ 配置商户号、API密钥、证书
✅ 实现统一下单、查询订单、申请退款

支付宝：
✅ 下载官方SDK (alipay-easysdk)
✅ 配置应用ID、私钥、公钥
✅ 实现支付接口request、异步通知处理

通用机制：
✅ 幂等性：trade_id唯一索引
✅ 超时重试：支付单状态检查（3天后自动关闭）
✅ 退款流程：申请 → 处理中 → 成功/失败
```

**交付清单**:
- ✅ 微信支付SDK集成可用
- ✅ 支付宝SDK集成可用
- ✅ 支付回调处理（100%幂等性）
- ✅ 退款申请、查询、确认流程
- ✅ 每日对账任务完成
- ✅ 单元测试 > 80% (含mock支付网关)

**周期**: W2-4 (120 hours)

---

#### 2.1.4 用户 & 权限服务 (User & Auth Service) - Java Dev 3

**工作范围**:
- 用户登录、Token生成、刷新
- 权限验证（RBAC）
- 审计日志记录
- 业务数据级权限控制

```
文件结构：
auth-service-java/
├── src/main/java/com/coldchain/auth/
│   ├── service/
│   │   ├── AuthService.java             # 认证核心
│   │   ├── PermissionService.java       # 权限检查
│   │   ├── JwtService.java              # JWT令牌管理
│   │   └── AuditService.java            # 审计日志
│   ├── security/
│   │   ├── JwtAuthenticationFilter.java # JWT拦截器
│   │   ├── PermissionInterceptor.java   # 权限拦截器
│   │   └── SecurityConfig.java          # Spring Security配置
│   ├── model/
│   │   ├── User.java
│   │   ├── Role.java
│   │   ├── Permission.java
│   │   └── AuditLog.java
│   └── controller/
│       └── AuthController.java
└── src/main/resources/
    └── application-auth.yml
```

**关键实现**:
```java
// AuthService.java
@Service
@Transactional
public class AuthService {
    
    @Autowired
    private UserRepository userRepository;
    @Autowired
    private JwtService jwtService;
    @Autowired
    private AuditService auditService;
    
    // 登录
    public LoginResponse login(LoginRequest req) {
        User user = userRepository.findByPhoneOrEmail(req.getUsername());
        if (user == null || !passwordMatches(req.getPassword(), user.getPassword())) {
            auditService.log(req.getUsername(), "LOGIN_FAILED", "密码错误");
            throw new UnauthorizedException();
        }
        
        // 生成Token
        String token = jwtService.generateToken(user);
        String refreshToken = jwtService.generateRefreshToken(user);
        
        auditService.log(user.getId(), "LOGIN_SUCCESS", "登录成功");
        
        return new LoginResponse(token, refreshToken, user);
    }
    
    // 刷新Token
    public String refresh(String refreshToken) {
        Long userId = jwtService.validateRefreshToken(refreshToken);
        User user = userRepository.findById(userId).get();
        String newToken = jwtService.generateToken(user);
        return newToken;
    }
}

// JwtService.java
@Service
public class JwtService {
    
    private final String secret = "your-secret-key";
    private final long accessTokenExpiry = 2 * 60 * 60 * 1000;  // 2小时
    private final long refreshTokenExpiry = 30 * 24 * 60 * 60 * 1000;  // 30天
    
    public String generateToken(User user) {
        Claims claims = Jwts.claims().setSubject(user.getId().toString());
        claims.put("username", user.getUsername());
        claims.put("roles", user.getRoles());
        
        return Jwts.builder()
            .setClaims(claims)
            .setIssuedAt(new Date())
            .setExpiration(new Date(System.currentTimeMillis() + accessTokenExpiry))
            .signWith(SignatureAlgorithm.HS512, secret)
            .compact();
    }
}

// PermissionInterceptor.java - 全局权限检查
@Component
public class PermissionInterceptor implements HandlerInterceptor {
    
    @Override
    public boolean preHandle(HttpServletRequest request, HttpServletResponse response, Object handler) {
        // 1. 从Header提取Token
        String token = request.getHeader("Authorization");
        if (token == null) {
            return false;
        }
        
        // 2. 验证Token
        Long userId = jwtService.validateToken(token);
        User user = userRepository.findById(userId).get();
        
        // 3. 检查API权限
        String method = request.getMethod();
        String path = request.getRequestURI();
        
        if (!permissionService.hasPermission(user.getRole(), method, path)) {
            response.setStatus(403);
            return false;
        }
        
        // 4. 记录审计日志
        auditService.log(userId, "API_CALL", path);
        
        return true;
    }
}
```

**数据库表**:
```sql
CREATE TABLE users (
  id BIGINT PRIMARY KEY AUTO_INCREMENT,
  username VARCHAR(32) UNIQUE NOT NULL,
  phone VARCHAR(20) UNIQUE,
  email VARCHAR(64) UNIQUE,
  password_hash VARCHAR(255) NOT NULL,
  role_id BIGINT NOT NULL,
  status ENUM('active', 'inactive', 'banned'),
  created_at TIMESTAMP,
  updated_at TIMESTAMP
);

CREATE TABLE roles (
  id BIGINT PRIMARY KEY AUTO_INCREMENT,
  name VARCHAR(32) UNIQUE NOT NULL,
  description VARCHAR(255)
);

CREATE TABLE role_permissions (
  id BIGINT PRIMARY KEY AUTO_INCREMENT,
  role_id BIGINT NOT NULL,
  permission_id BIGINT NOT NULL,
  UNIQUE KEY unique_role_permission (role_id, permission_id)
);

CREATE TABLE permissions (
  id BIGINT PRIMARY KEY AUTO_INCREMENT,
  name VARCHAR(64) UNIQUE NOT NULL,
  method VARCHAR(10) NOT NULL,   # GET, POST, PUT, DELETE
  resource_path VARCHAR(255),    # /api/v1/orders/*
  description VARCHAR(255)
);

CREATE TABLE audit_logs (
  id BIGINT PRIMARY KEY AUTO_INCREMENT,
  user_id BIGINT,
  action VARCHAR(50),
  details VARCHAR(500),
  ip_address VARCHAR(20),
  user_agent VARCHAR(255),
  created_at TIMESTAMP,
  INDEX idx_user_id (user_id),
  INDEX idx_created_at (created_at)
);
```

**权限矩阵示例**:
```
角色: admin
权限: 
  - GET  /api/v1/orders/*
  - POST /api/v1/orders/*/dispatch
  - GET  /api/v1/inventory/*
  - POST /api/v1/payments/*/refund

角色: operator
权限:
  - GET  /api/v1/orders
  - POST /api/v1/orders/*/dispatch
  - GET  /api/v1/inventory

角色: finance
权限:
  - GET  /api/v1/payments/*
  - GET  /api/v1/analytics/revenue
```

**交付清单**:
- ✅ JWT Token生成、验证、刷新完备
- ✅ RBAC权限模型实现
- ✅ 全局拦截器保护所有接口
- ✅ 审计日志完整记录
- ✅ 登录/权限验证单元测试 > 90%
- ✅ 密码加密（bcrypt）规范

**周期**: W1-2 (100 hours)

---

### 2.2 Python 后端服务 (2人团队 + 共享架构)

#### 2.2.1 数据分析服务 (Analytics Service) - Python Lead

**工作范围**:
- KPI计算（订单、配送、冷链、财务）
- SLA达成率统计
- 趋势分析、预测报告
- 每日定时生成报表

```
文件结构：
analytics-service-python/
├── main.py
├── requirements.txt
├── app/
│   ├── __init__.py
│   ├── config.py
│   ├── api/
│   │   ├── __init__.py
│   │   ├── kpi.py                  # KPI接口
│   │   ├── trend.py                # 趋势分析接口
│   │   └── forecast.py             # 预测接口
│   ├── services/
│   │   ├── __init__.py
│   │   ├── kpi_service.py          # KPI计算逻辑
│   │   ├── trend_service.py        # 趋势分析
│   │   ├── forecast_service.py     # 时间序列预测
│   │   └── report_service.py       # 报告生成
│   ├── models/
│   │   ├── __init__.py
│   │   └── kpi.py                  # KPI数据结构
│   ├── tasks/
│   │   ├── __init__.py
│   │   ├── daily_kpi_task.py       # 定时任务：每日KPI
│   │   ├── sla_task.py             # 定时任务：SLA计算
│   │   └── forecast_task.py        # 定时任务：需求预测
│   └── utils/
│       ├── db_helper.py            # 数据库工具
│       └── cache_helper.py         # Redis缓存工具
└── tests/
    └── test_kpi_service.py
```

**核心KPI定义**:
```python
# KPI计算示例
class KPICalculator:
    """
    关键性能指标计算
    """
    
    def order_kpi(self, date_range):
        """
        订单KPI：订单量、客单价、复购率
        """
        df = self.query_orders(date_range)
        return {
            'total_orders': len(df),
            'total_amount': df['total_price'].sum(),
            'avg_order_value': df['total_price'].mean(),
            'repeat_customer_rate': self.calc_repeat_rate(df),
            'new_customer_count': len(df[df['is_new_customer']]),
        }
    
    def delivery_kpi(self, date_range):
        """
        配送KPI：平均时效、超期率、SLA达成率
        """
        df = self.query_orders(date_range)
        df['duration'] = df['actual_delivery_at'] - df['expected_delivery_at']
        
        return {
            'avg_duration_minutes': df['duration'].mean() / 60,
            'median_duration_minutes': df['duration'].median() / 60,
            'late_rate': (df['duration'] > 0).sum() / len(df),
            'sla_1h_rate': (df['sla_level'] == '1h').sum() / len(df),
            'sla_1h_compliance': self.calc_sla_compliance(df, '1h'),
            'sla_2h_compliance': self.calc_sla_compliance(df, '2h'),
        }
    
    def cold_chain_kpi(self, date_range):
        """
        冷链KPI：达标率、异常率、温度均值
        """
        temps = self.query_temperatures(date_range)
        compliance = (
            (temps['temperature'] >= temps['min_temp']) &
            (temps['temperature'] <= temps['max_temp'])
        )
        
        return {
            'total_readings': len(temps),
            'compliant_readings': compliance.sum(),
            'compliance_rate': compliance.mean() * 100,
            'out_of_range_events': self.count_out_of_range_events(temps),
            'avg_temperature': temps['temperature'].mean(),
            'max_temperature': temps['temperature'].max(),
        }
    
    def financial_kpi(self, date_range):
        """
        财务KPI：收入、成本、利润、ROI
        """
        orders = self.query_orders(date_range)
        drones = self.query_drone_hours(date_range)
        staff = self.query_staff_cost(date_range)
        
        revenue = orders['total_price'].sum()
        delivery_fee = orders['delivery_fee'].sum()
        
        # 成本计算
        drone_cost = drones['hours'].sum() * 50  # 每小时50元
        staff_cost = staff['cost'].sum()
        other_cost = 10000  # 其他固定成本
        
        total_cost = drone_cost + staff_cost + other_cost
        
        return {
            'total_revenue': revenue + delivery_fee,
            'delivery_fee_revenue': delivery_fee,
            'total_cost': total_cost,
            'profit': revenue + delivery_fee - total_cost,
            'profit_margin': (revenue + delivery_fee - total_cost) / (revenue + delivery_fee),
            'cost_per_order': total_cost / len(orders),
        }
```

**时间序列预测**:
```python
from statsmodels.tsa.arima.model import ARIMA
from sklearn.ensemble import GradientBoostingRegressor

class ForecastService:
    """
    需求预测、容量预测
    """
    
    def forecast_daily_orders(self, days_ahead=7):
        """
        使用ARIMA预测未来7天的订单量
        """
        # 1. 获取历史90天数据
        historical = self.query_daily_order_counts(days=90)
        
        # 2. 拟合ARIMA模型 (p,d,q = 1,1,1)
        model = ARIMA(historical, order=(1, 1, 1))
        results = model.fit()
        
        # 3. 预测
        forecast = results.get_forecast(steps=days_ahead)
        confidence = forecast.conf_int(alpha=0.05)
        
        return {
            'forecast': forecast.predicted_mean.tolist(),
            'lower_bound': confidence.iloc[:, 0].tolist(),
            'upper_bound': confidence.iloc[:, 1].tolist(),
        }
    
    def forecast_hourly_capacity(self, date):
        """
        预测某日每小时的配送容量
        使用梯度提升 + 特征工程
        """
        # 特征：历史数据、天气、节假日
        features = self.build_hourly_features(date)
        
        # 模型已预训练（每周重新训练）
        model = self.load_model('xgb_capacity')
        
        # 预测
        predictions = model.predict(features)
        
        return {
            'date': date,
            'hourly_capacity': predictions.tolist(),
            'daily_total_capacity': predictions.sum(),
        }
```

**关键API**:
```
GET  /api/v1/analytics/kpi?date=2026-02-08
GET  /api/v1/analytics/kpi/deliveries?start_date=2026-01-01&end_date=2026-02-08
GET  /api/v1/analytics/kpi/cold-chain
GET  /api/v1/analytics/kpi/finance
GET  /api/v1/analytics/trend/orders?period=daily&days=30
GET  /api/v1/analytics/forecast/orders?days_ahead=7
POST /api/v1/analytics/report/sla?date_range=2026-01-01~2026-02-08
```

**后台定时任务** (APScheduler):
```python
# app/tasks/daily_kpi_task.py
from apscheduler.schedulers.background import BackgroundScheduler

scheduler = BackgroundScheduler()

@scheduler.scheduled_job('cron', hour=1, minute=0)  # 每天凌晨1点
def daily_kpi_calculation():
    """每日KPI计算（订单、配送、冷链、财务）"""
    kpi_service = KPIService()
    
    yesterday = (datetime.now() - timedelta(days=1)).date()
    
    kpis = {
        'orders': kpi_service.order_kpi(yesterday),
        'delivery': kpi_service.delivery_kpi(yesterday),
        'cold_chain': kpi_service.cold_chain_kpi(yesterday),
        'finance': kpi_service.financial_kpi(yesterday),
    }
    
    # 保存到Redis热缓存（用于管理端仪表板快速展示）
    cache.set(f'kpi:{yesterday}', kpis, ttl=3600*24*30)
    
    # 保存到MySQL存档
    kpi_repository.save(kpis)
    
    logger.info(f"Daily KPI calculated: {yesterday}")

scheduler.start()
```

**交付清单**:
- ✅ 4大KPI模块完整实现（订单、配送、冷链、财务）
- ✅ SLA达成率计算（与目标值对标）
- ✅ 7天订单量预测（ARIMA精度> 85%）
- ✅ 每日自动计算+缓存，秒级查询响应
- ✅ 单元测试 > 80%（含mock数据）
- ✅ API文档、预测模型说明

**周期**: W3-4 (120 hours)

---

#### 2.2.2 路线优化服务 (Route Optimization Service) - Python Dev 1

**工作范围**:
- 多订单路线规划（TSP问题求解）
- 禁飞区检查、航点调整
- ETA时间预估
- 动态路线重规划

```
文件结构：
route-service-python/
├── main.py
├── requirements.txt
├── app/
│   ├── api/
│   │   ├── route.py                # 路线规划接口
│   │   └── waypoint.py             # 航点接口
│   ├── services/
│   │   ├── route_optimizer.py      # TSP求解（核心算法）
│   │   ├── geofence_validator.py   # 禁飞区检查
│   │   ├── eta_predictor.py        # ETA预估
│   │   └── wind_aware_router.py    # 风力感知路由
│   ├── models/
│   │   ├── route.py
│   │   ├── no_fly_zone.py
│   │   └── waypoint.py
│   └── utils/
│       ├── geo_utils.py            # 地理计算（距离、方位）
│       └── algorithm.py            # TSP算法实现
└── tests/
    └── test_route_optimizer.py
```

**TSP算法实现**:
```python
# app/services/route_optimizer.py
import networkx as nx
from scipy.spatial.distance import cdist
from itertools import permutations

class RouteOptimizer:
    """
    多订单路线规划（旅行商问题求解）
    """
    
    def optimize_route(self, orders: List[Order], start_point: Location) -> Route:
        """
        输入: 订单列表、起点
        输出: 最优排序 + 对应的路线对象
        
        算法: 贪心 + 2-opt本地搜索
        """
        # 1. 解析位置
        locations = [start_point] + [o.delivery_location for o in orders]
        
        # 2. 计算距离矩阵（考虑实时交通）
        distance_matrix = self._calc_distance_matrix(locations)
        
        # 3. 初始解：最近邻启发式
        initial_route = self._nearest_neighbor_initial(distance_matrix)
        
        # 4. 本地搜索优化：2-opt算法
        optimized_route = self._two_opt_local_search(
            initial_route,
            distance_matrix,
            iterations=1000
        )
        
        # 5. 生成航点和ETA
        waypoints = self._generate_waypoints(
            optimized_route,
            orders,
            start_point
        )
        
        route = Route(
            orders=orders,
            waypoints=waypoints,
            total_distance=self._calc_route_distance(optimized_route, distance_matrix),
            estimated_duration=self._estimate_duration(waypoints),
            optimized=True
        )
        
        return route
    
    def _nearest_neighbor_initial(self, distance_matrix):
        """最近邻初始解"""
        n = len(distance_matrix)
        unvisited = set(range(1, n))
        current = 0
        route = [0]
        
        while unvisited:
            nearest = min(unvisited, key=lambda j: distance_matrix[current][j])
            route.append(nearest)
            unvisited.remove(nearest)
            current = nearest
        
        route.append(0)  # 回到起点
        return route
    
    def _two_opt_local_search(self, route, distance_matrix, iterations=1000):
        """
        2-opt本地搜索优化
        尝试反向任意两段路径，看是否能减少距离
        """
        best_route = route
        best_distance = self._calc_route_distance(route, distance_matrix)
        
        for iteration in range(iterations):
            improved = False
            for i in range(1, len(route) - 2):
                for j in range(i + 1, len(route)):
                    # 反向segment i to j
                    new_route = route[:i] + route[i:j][::-1] + route[j:]
                    new_distance = self._calc_route_distance(new_route, distance_matrix)
                    
                    if new_distance < best_distance:
                        best_route = new_route
                        best_distance = new_distance
                        improved = True
                        break
                
                if improved:
                    break
            
            if not improved:
                break  # 无法进一步改进，停止
        
        return best_route
    
    def _calc_distance_matrix(self, locations):
        """
        计算距离矩阵
        使用高德地图API或OSRM服务获取实际驾驶距离
        """
        n = len(locations)
        matrix = np.zeros((n, n))
        
        for i in range(n):
            for j in range(n):
                if i == j:
                    matrix[i][j] = 0
                else:
                    # 调用地图API获取距离
                    dist = self.amap_api.get_distance(
                        locations[i],
                        locations[j]
                    )
                    matrix[i][j] = dist
        
        return matrix
    
    def _estimate_duration(self, waypoints):
        """
        预估路线时间
        = 飞行时间 + 服务时间 + 安全裕度
        """
        drone_speed = 15  # m/s = 54 km/h
        
        total_distance = sum(
            self.geo_distance(wp['location'], waypoints[i+1]['location'])
            for i, wp in enumerate(waypoints[:-1])
        )
        
        flight_time = total_distance / drone_speed / 60  # 分钟
        service_time = len(waypoints) * 2  # 每个点2分钟
        safety_margin = flight_time * 0.15  # 15%裕度
        
        return int(flight_time + service_time + safety_margin)
```

**禁飞区检查**:
```python
# app/services/geofence_validator.py
from shapely.geometry import Point, Polygon

class GeofenceValidator:
    """
    禁飞区管理和航线检查
    """
    
    def __init__(self):
        self.no_fly_zones = self._load_no_fly_zones()
    
    def _load_no_fly_zones(self):
        """
        从数据库加载禁飞区配置
        """
        zones = db.query(NoFlyZone).all()
        
        return [
            {
                'name': zone.name,
                'type': zone.type,  # airport, high_voltage_line, building
                'polygon': Polygon(zone.coordinates),
                'radius': zone.radius
            }
            for zone in zones
        ]
    
    def check_route(self, waypoints) -> List[str]:
        """
        检查航线是否穿过禁飞区
        返回: 违反的禁飞区列表
        """
        violations = []
        
        for i, wp in enumerate(waypoints[:-1]):
            next_wp = waypoints[i + 1]
            segment = self._create_segment(wp['location'], next_wp['location'])
            
            for zone in self.no_fly_zones:
                if segment.intersects(zone['polygon']):
                    violations.append({
                        'zone': zone['name'],
                        'segment': (i, i+1),
                        'type': 'intersects'
                    })
        
        return violations
    
    def suggest_detour(self, waypoints, violation):
        """
        建议绕行方案
        """
        # 使用Dijkstra找到绕行路径
        # 实现略...
        pass
```

**ETA预估**:
```python
# app/services/eta_predictor.py
class ETAPredictor:
    """
    配送时间预估
    考虑：距离、天气、无人机性能、历史延迟
    """
    
    def predict_eta(self, order: Order) -> int:
        """
        预估订单送达时间（分钟）
        """
        # 1. 基础时间
        distance = get_distance(order.pickup_point, order.delivery_point)
        drone_speed = self.get_drone_speed(distance)  # 考虑高度变化
        flight_time = distance / drone_speed / 60
        
        # 2. 准备时间（出库、装货）
        prep_time = 3 + 1 * len(order.items)  # 3分钟+ 每件1分钟
        
        # 3. 天气影响因子
        weather = get_weather()
        wind_factor = 1.0
        if weather['wind_speed'] > 10:  # m/s
            wind_factor = 1.2  # 减速20%
        
        # 4. 历史延迟
        historical_delay = self.get_avg_delay(
            order.delivery_point,
            order.expected_delivery_time.hour
        )
        
        # 5. 综合计算
        total_eta = int(
            (flight_time + prep_time) * wind_factor + historical_delay
        )
        
        return total_eta
```

**Kafka消费**:
```python
# 响应Java Order Service的dispatch请求
@app.on_event("startup")
async def start_route_optimization_consumer():
    """
    消费 order-dispatch-requested 事件，返回最优路线
    """
    consumer = KafkaConsumer(
        'order-dispatch-requested',
        bootstrap_servers=['kafka:9092'],
        value_deserializer=json.loads
    )
    
    for message in consumer:
        order_ids = message['order_ids']
        orders = get_orders(order_ids)
        
        # 路线优化
        route = optimizer.optimize_route(orders)
        
        # 保存路线到数据库
        route_id = save_route(route)
        
        # 发布结果回Kafka
        producer.send('order-route-optimized', {
            'order_ids': order_ids,
            'route_id': route_id,
            'eta': route.eta,
            'waypoints': route.waypoints_json,
        })
```

**关键API**:
```
POST /api/v1/routes/plan              # 规划路线
POST /api/v1/routes/{id}/validate     # 检查禁飞区
GET  /api/v1/routes/{id}              # 查询路线详情
GET  /api/v1/routes/{id}/waypoints    # 航点列表
GET  /api/v1/no-fly-zones             # 禁飞区列表
POST /api/v1/eta/predict              # 预估ETA
```

**交付清单**:
- ✅ TSP求解算法（贪心+2-opt）
- ✅ 禁飞区检查、绕行建议
- ✅ ETA预估精度 > 90%（对标实际时间）
- ✅ Kafka消费dispatch请求、返回结果
- ✅ 单元测试 > 80%
- ✅ 算法说明文档

**周期**: W2-4 (140 hours)

---

#### 2.2.3 IoT & MQTT服务 + WebSocket实时推送 - Python Dev 2

**工作范围**:
- MQTT Broker绑定（消费无人机遥测）
- 传感器数据聚合、入库
- WebSocket服务（实时推送给前端）
- 告警实时发布

```
文件结构：
iot-service-python/
├── main.py
├── requirements.txt
├── app/
│   ├── api/
│   │   └── ws.py                  # WebSocket端点
│   ├── mqtt/
│   │   ├── mqtt_client.py         # MQTT连接和消费
│   │   ├── telemetry_handler.py   # 遥测数据处理
│   │   └── event_handler.py       # 事件处理
│   ├── ws/
│   │   ├── connection_manager.py  # WebSocket连接管理
│   │   └── broadcaster.py         # 消息广播
│   ├── services/
│   │   ├── data_validator.py      # 数据验证
│   │   ├── storage_service.py     # 数据持久化
│   │   └── alert_service.py       # 告警服务
│   └── models/
│       ├── telemetry.py
│       └── alert.py
└── tests/
    └── test_mqtt_service.py
```

**MQTT消费**:
```python
# app/mqtt/mqtt_client.py
import paho.mqtt.client as mqtt
import asyncio
import json

class MQTTClient:
    """
    连接MQTT Broker，消费无人机遥测数据
    """
    
    def __init__(self, broker_host, broker_port=1883):
        self.client = mqtt.Client()
        self.client.on_connect = self.on_connect
        self.client.on_message = self.on_message
        self.broker_host = broker_host
        self.broker_port = broker_port
    
    def on_connect(self, client, userdata, flags, rc):
        if rc == 0:
            logger.info("MQTT连接成功")
            # 订阅所有无人机主题
            client.subscribe("uav/location/+")
            client.subscribe("uav/sensor/+")
            client.subscribe("uav/battery/+")
            client.subscribe("uav/event/+")
        else:
            logger.error(f"MQTT连接失败 rc={rc}")
    
    def on_message(self, client, userdata, msg):
        """
        消息回调处理
        """
        topic = msg.topic
        payload = json.loads(msg.payload.decode())
        
        # 路由到对应处理器
        if "location" in topic:
            asyncio.create_task(self.handle_location(payload))
        elif "sensor" in topic:
            asyncio.create_task(self.handle_sensor(payload))
        elif "battery" in topic:
            asyncio.create_task(self.handle_battery(payload))
        elif "event" in topic:
            asyncio.create_task(self.handle_event(payload))
    
    async def handle_location(self, data):
        """
        处理无人机位置上报
        payload: {drone_id, lat, lng, altitude, heading, speed, timestamp}
        """
        drone_id = data['drone_id']
        telemetry = DroneTelemetry(
            drone_id=drone_id,
            lat=data['lat'],
            lng=data['lng'],
            altitude_m=data['altitude'],
            speed_mps=data['speed'],
            battery_pct=data.get('battery', None),
            recorded_at=datetime.fromisoformat(data['timestamp'])
        )
        
        # 1. 数据验证
        if not validate_telemetry(telemetry):
            logger.warning(f"无效的遥测数据: {drone_id}")
            return
        
        # 2. 保存到MySQL (DroneTelemetry表)
        await db_service.save_telemetry(telemetry)
        
        # 3. 更新Redis热缓存（TTL 60秒）
        await cache_service.set(
            f"drone:location:{drone_id}",
            telemetry.to_dict(),
            ttl=60
        )
        
        # 4. 通过WebSocket推送给订阅此无人机的用户
        await broadcaster.broadcast_to_ws("drones", {
            'type': 'location_update',
            'drone_id': drone_id,
            'lat': data['lat'],
            'lng': data['lng'],
            'altitude': data['altitude'],
            'timestamp': data['timestamp']
        })
        
        # 5. 异步消费流入Kafka (订阅者可能是后续分析任务)
        await kafka_producer.send('drone-location-events', telemetry.to_dict())
    
    async def handle_sensor(self, data):
        """
        处理传感器数据（温度、湿度、气压）
        payload: {drone_id, order_id, temperature, humidity, pressure, timestamp}
        """
        # 1. 数据验证与离群检测
        validated = await validate_and_adjust_sensor_data(data)
        if not validated:
            logger.warning(f"传感器数据异常: {data}")
            return
        
        # 2. 入库（MongoDB时序库）
        await mongodb.insert_temperature_record({
            'order_id': data['order_id'],
            'drone_id': data['drone_id'],
            'temperature': data['temperature'],
            'humidity': data['humidity'],
            'recorded_at': data['timestamp']
        })
        
        # 3. 实时告警检查（Python的冷链监测服务）
        alert = await check_cold_chain_alert(data)
        if alert:
            # 发布告警事件到Kafka
            await kafka_producer.send('cold-chain-alerts', alert)
        
        # 4. WebSocket推送温度曲线
        await broadcaster.broadcast_to_ws(f"order:{data['order_id']}", {
            'type': 'temperature_update',
            'temperature': data['temperature'],
            'humidity': data['humidity'],
            'timestamp': data['timestamp']
        })
    
    def start(self):
        """启动MQTT客户端"""
        self.client.connect(self.broker_host, self.broker_port, keepalive=60)
        self.client.loop_start()
        logger.info("MQTT客户端已启动")

@app.on_event("startup")
async def startup_mqtt():
    mqtt_client = MQTTClient(settings.MQTT_BROKER_HOST)
    mqtt_client.start()
```

**WebSocket实时推送**:
```python
# app/ws/connection_manager.py
from fastapi import WebSocket
import asyncio
import json

class WebSocketConnectionManager:
    """
    WebSocket连接管理 - room-based模式
    """
    
    def __init__(self):
        # 存储格式: {room: [websocket, websocket, ...]}
        self.active_connections: dict[str, list[WebSocket]] = {}
        self._lock = asyncio.Lock()
    
    async def connect(self, room: str, websocket: WebSocket):
        """建立连接"""
        await websocket.accept()
        async with self._lock:
            if room not in self.active_connections:
                self.active_connections[room] = []
            self.active_connections[room].append(websocket)
            logger.info(f"WebSocket连接: {room} (总数: {len(self.active_connections[room])})")
    
    async def broadcast(self, room: str, message: dict):
        """广播消息到某个room的所有连接"""
        if room not in self.active_connections:
            return
        
        async with self._lock:
            connections = list(self.active_connections[room])
        
        for websocket in connections:
            try:
                await websocket.send_json(message)
            except Exception as e:
                logger.error(f"WebSocket发送失败: {e}")
                await self.disconnect(room, websocket)
    
    async def disconnect(self, room: str, websocket: WebSocket):
        """断开连接"""
        async with self._lock:
            if room in self.active_connections:
                self.active_connections[room].remove(websocket)
                if not self.active_connections[room]:
                    del self.active_connections[room]
        logger.info(f"WebSocket断开: {room}")

# 全局实例
manager = WebSocketConnectionManager()

# app/api/ws.py
from fastapi import WebSocket, WebSocketDisconnect

@app.websocket("/ws/orders")
async def websocket_orders(websocket: WebSocket):
    """订单实时更新"""
    await manager.connect("orders", websocket)
    try:
        while True:
            data = await websocket.receive_text()
            if data == "ping":
                await websocket.send_text("pong")
    except WebSocketDisconnect:
        await manager.disconnect("orders", websocket)

@app.websocket("/ws/orders/{order_id}")
async def websocket_order_details(websocket: WebSocket, order_id: int):
    """某个订单的实时详情（位置、温度、状态）"""
    await manager.connect(f"order:{order_id}", websocket)
    try:
        while True:
            data = await websocket.receive_text()
            if data == "ping":
                await websocket.send_text("pong")
    except WebSocketDisconnect:
        await manager.disconnect(f"order:{order_id}", websocket)

@app.websocket("/ws/drones")
async def websocket_drones(websocket: WebSocket):
    """无人机实时状态"""
    await manager.connect("drones", websocket)
    try:
        while True:
            data = await websocket.receive_text()
            if data == "ping":
                await websocket.send_text("pong")
    except WebSocketDisconnect:
        await manager.disconnect("drones", websocket)

# app/ws/broadcaster.py
class Broadcaster:
    """消息广播器"""
    
    def __init__(self, connection_manager: WebSocketConnectionManager):
        self.manager = connection_manager
    
    async def broadcast_to_ws(self, room: str, message: dict):
        """发送消息到WebSocket room"""
        await self.manager.broadcast(room, message)

broadcaster = Broadcaster(manager)
```

**冷链告警服务**:
```python
# app/services/alert_service.py
class ColdChainAlertService:
    """
    冷链告警检测和发布
    """
    
    TEMP_RANGES = {
        'chilled': (0, 8),      # 冷藏
        'frozen': (-10, -1),    # 冷冻
    }
    
    async def check_alert(self, data: dict) -> dict | None:
        """
        检查是否触发告警
        """
        order = await get_order(data['order_id'])
        min_temp, max_temp = self.TEMP_RANGES.get(
            order.cold_chain_type, (0, 8)
        )
        
        # 1. 温度超范围告警
        if data['temperature'] < min_temp or data['temperature'] > max_temp:
            alert = {
                'order_id': data['order_id'],
                'type': 'out_of_range',
                'message': f"温度{data['temperature']}℃超出范围({min_temp}~{max_temp}℃)",
                'severity': 'critical',
                'temperature': data['temperature'],
                'min_temp': min_temp,
                'max_temp': max_temp,
                'timestamp': datetime.now()
            }
            
            # 保存到MySQL
            await db_service.save_alert(alert)
            
            # 发布到Kafka
            await kafka_producer.send('alerts', alert)
            
            return alert
        
        return None
```

**关键API与WebSocket**:
```
WS   /ws/orders                  # 订单列表实时更新
WS   /ws/orders/{order_id}       # 单个订单详情（位置、温度、状态）
WS   /ws/drones                  # 无人机实时状态广播
GET  /api/v1/telemetry/{drone_id}  # 最新遥测数据
GET  /api/v1/telemetry/{drone_id}/history # 历史遥测
```

**交付清单**:
- ✅ MQTT Broker连接稳定（心跳检测）
- ✅ 遥测数据秒级入库MySQL + MongoDB
- ✅ WebSocket实时推送（房间隔离、支持广播）
- ✅ 数据验证、离群检测完备
- ✅ 告警实时发布、推送
- ✅ 单元测试 > 85%
- ✅ 支持轻松扩展（多Broker、负载均衡）

**周期**: W2-3 (100 hours)

---

#### 2.2.4 冷链监测服务 (Cold Chain Service) - Python Dev 2 (并行)

**工作范围**:
- 告警规则引擎优化
- 冷链报告生成
- 合规证明、数字签名
- 历史数据分析

```
文件结构：
cold-chain-service-python/
├── app/
│   ├── api/
│   │   ├── reports.py            # 报告API
│   │   └── rules.py              # 规则API
│   ├── services/
│   │   ├── alert_rule_engine.py  # 告警规则引擎
│   │   ├── report_generator.py   # 报告生成
│   │   ├── signature_service.py  # 数字签名
│   │   └── compliance_analyzer.py # 合规分析
│   └── models/
│       ├── algorithm.py          # 算法（Z-score、孤立森林等）
│       └── report.py
```

**告警规则引擎**:
```python
# app/services/alert_rule_engine.py
class AlertRuleEngine:
    """
    多维度冷链告警检测
    """
    
    async def evaluate_all_rules(self, order_id: int, temperature: float):
        """评估所有规则"""
        alerts = []
        
        # 规则1: 温度超范围
        if rule_out_of_range(order_id, temperature):
            alerts.append(create_alert('out_of_range', temperature))
        
        # 规则2: 温度变化过快
        if rule_rapid_change(order_id, temperature):
            alerts.append(create_alert('rapid_change', temperature))
        
        # 规则3: 传感器离线
        if rule_sensor_offline(order_id):
            alerts.append(create_alert('sensor_offline'))
        
        # 规则4: 配送超时（配送时间过长）
        if rule_delivery_timeout(order_id):
            alerts.append(create_alert('delivery_timeout'))
        
        # 规则5: 异常值检测（Z-score）
        if rule_outlier_detection(order_id, temperature):
            alerts.append(create_alert('outlier_detected', temperature))
        
        return alerts

def rule_out_of_range(order_id, temperature):
    """温度超出预期范围"""
    order = get_order(order_id)
    min_t, max_t = TEMP_RANGES[order.cold_chain_type]
    return temperature < min_t or temperature > max_t

def rule_rapid_change(order_id, current_temp):
    """温度变化过快（> 1℃/分钟）"""
    prev_temp = get_prev_temperature(order_id)
    if not prev_temp:
        return False
    return abs(current_temp - prev_temp) > 1.0

def rule_outlier_detection(order_id, temperature):
    """离群值检测（Z-score > 3）"""
    historical = get_historical_temperatures(order_id, days=7)
    if len(historical) < 10:
        return False
    
    mean = np.mean(historical)
    std = np.std(historical)
    z_score = abs((temperature - mean) / std)
    return z_score > 3
```

**冷链报告生成**:
```python
# app/services/report_generator.py
from jinja2 import Template
from datetime import datetime

class ReportGenerator:
    """
    生成冷链合规报告（食品安全凭证）
    """
    
    async def generate_report(self, order_id: int) -> Report:
        """
        生成订单交付的冷链报告
        """
        # 1. 收集数据
        order = await db_service.get_order(order_id)
        temperatures = await mongodb.get_temperature_records(order_id)
        alerts = await db_service.get_alerts(order_id)
        
        min_temp, max_temp = self.TEMP_RANGES[order.cold_chain_type]
        
        # 2. 分析合规性
        compliant_readings = sum(
            1 for t in temperatures
            if min_temp <= t['temperature'] <= max_temp
        )
        compliance_rate = compliant_readings / len(temperatures) * 100
        
        # 3. 生成HTML报告
        template_html = """
        <html>
        <head>
            <title>冷链合规报告</title>
            <style>
                body { font-family: Arial; }
                .header { text-align: center; }
                .summary { border: 1px solid #ccc; padding: 10px; }
                .chart { margin: 20px 0; }
            </style>
        </head>
        <body>
            <div class="header">
                <h1>冷链监控报告</h1>
                <p>订单号: {{ order_id }}</p>
                <p>生成时间: {{ generate_time }}</p>
            </div>
            
            <div class="summary">
                <h2>监控摘要</h2>
                <p>温度要求: {{ min_temp }}℃ ~ {{ max_temp }}℃</p>
                <p>总读数: {{ total_readings }}</p>
                <p>合规读数: {{ compliant_readings }}</p>
                <p><strong>合规率: {{ compliance_rate }}%</strong></p>
                <p>异常告警: {{ alert_count }}</p>
            </div>
            
            <div class="chart">
                <h2>温度曲线</h2>
                <img src="data:image/png;base64,{{ chart_base64 }}" />
            </div>
            
            <div style="margin-top: 50px; border-top: 1px solid #ccc; padding-top: 20px;">
                <p>签名: <strong>{{ signature }}</strong></p>
                <p>有效期: {{ expiration_date }}</p>
                <p>备注: 本报告数据来自无人机实时传感器监测，具有法律效力。</p>
            </div>
        </body>
        </html>
        """
        
        # 4. 生成温度曲线图
        chart_base64 = self._generate_temperature_chart(temperatures)
        
        # 5. 数字签名
        signature = await self.signature_service.sign({
            'order_id': order_id,
            'compliance_rate': compliance_rate,
            'record_count': len(temperatures),
            'timestamp': datetime.now().isoformat()
        })
        
        # 6. 渲染HTML
        report_html = Template(template_html).render(
            order_id=order_id,
            min_temp=min_temp,
            max_temp=max_temp,
            total_readings=len(temperatures),
            compliant_readings=compliant_readings,
            compliance_rate=f"{compliance_rate:.2f}",
            alert_count=len(alerts),
            chart_base64=chart_base64,
            signature=signature[:20] + '...',  # 缩短显示
            expiration_date=(datetime.now() + timedelta(days=365)).strftime('%Y-%m-%d'),
            generate_time=datetime.now().strftime('%Y-%m-%d %H:%M:%S')
        )
        
        # 7. 生成PDF
        pdf_bytes = await self._html_to_pdf(report_html)
        
        # 8. 保存到存储服务
        report_url = await file_service.save(
            f"cold_chain_reports/{order_id}_{int(time.time())}.pdf",
            pdf_bytes
        )
        
        return Report(
            order_id=order_id,
            html=report_html,
            pdf_url=report_url,
            compliance_rate=compliance_rate,
            signature=signature,
            created_at=datetime.now()
        )
    
    def _generate_temperature_chart(self, temperatures):
        """生成温度曲线图并编码为Base64"""
        import matplotlib.pyplot as plt
        import io
        import base64
        
        times = [t['recorded_at'] for t in temperatures]
        temps = [t['temperature'] for t in temperatures]
        
        fig, ax = plt.subplots(figsize=(10, 4))
        ax.plot(times, temps, marker='o', linestyle='-', linewidth=2)
        ax.fill_between(times, 0, temps, alpha=0.3)
        ax.set_xlabel('时间')
        ax.set_ylabel('温度(℃)')
        ax.grid(True, alpha=0.3)
        
        # 转为Base64
        img_buffer = io.BytesIO()
        plt.savefig(img_buffer, format='png')
        img_buffer.seek(0)
        return base64.b64encode(img_buffer.getvalue()).decode()
```

**数字签名**:
```python
# app/services/signature_service.py
from cryptography.hazmat.primitives import hashes
from cryptography.hazmat.primitives.asymmetric import rsa, padding
import json

class SignatureService:
    """
    冷链报告数字签名（防伪、法律效力）
    """
    
    def __init__(self):
        # 加载企业私钥（应从密钥管理服务读取）
        self.private_key = load_private_key()
    
    async def sign(self, data: dict) -> str:
        """签名"""
        # 1. 序列化数据
        message = json.dumps(data, sort_keys=True).encode()
        
        # 2. 私钥签名
        signature = self.private_key.sign(
            message,
            padding.PSS(
                mgf=padding.MGF1(hashes.SHA256()),
                salt_length=padding.PSS.MAX_LENGTH
            ),
            hashes.SHA256()
        )
        
        # 3. Base64编码
        return base64.b64encode(signature).decode()
    
    async def verify(self, data: dict, signature: str) -> bool:
        """验证签名"""
        try:
            message = json.dumps(data, sort_keys=True).encode()
            sig_bytes = base64.b64decode(signature)
            
            self.public_key.verify(
                sig_bytes,
                message,
                padding.PSS(
                    mgf=padding.MGF1(hashes.SHA256()),
                    salt_length=padding.PSS.MAX_LENGTH
                ),
                hashes.SHA256()
            )
            return True
        except:
            return False
```

**关键API**:
```
GET  /api/v1/cold-chain/{order_id}/report      # 获取冷链报告
GET  /api/v1/cold-chain/{order_id}/compliance  # 合规率统计
GET  /api/v1/cold-chain/alerts?order_id=...    # 告警详情
```

**交付清单**:
- ✅ 5大告警规则完整实现
- ✅ 冷链报告自动生成（HTML + PDF）
- ✅ 数字签名防伪（RSA签名）
- ✅ 合规率计算精确
- ✅ 报告存储、查询完善
- ✅ 单元测试 > 80%

**周期**: W3-4 (80 hours)

---

### 2.3 前端团队 (3人)

#### 2.3.1 管理端前端优化 - Frontend Lead

**已完成**:
- Vue3 + Vite 框架 ✅
- Element Plus UI库 ✅
- 基础路由和页面 ✅
- 登录认证 ✅

**需补充优化**:
1. **新增页面** (W1-3):
   - 配送点管理页面 (CRUD + 温度监控)
   - 冷链中心 (温度曲线 + 告警规则)
   - 财务统计 (收入、成本、对账)
   - 权限管理 (角色、用户、审计日志)
   - 系统配置 (参数、策略、阈值)

2. **地图集成** (W2-4):
   - 高德地图SDK集成
   - 无人机实时位置展示
   - 订单追踪地图
   - 热力图、轨迹回放

3. **体验优化**:
   - 表格列配置、拖拽排序
   - 批量操作（复选、批量派单）
   - 导出（订单、报表导出Excel）
   - 空状态提示、加载骨架屏

**测试和部署** (W5-6):
- 功能回归测试
- 性能优化（图片压缩、代码分割）
- Chrome/Firefox/Safari兼容性测试
- Docker打包、部署到nginx

**周期**: W1-6 (150 hours)

---

#### 2.3.2 用户小程序 - Frontend Dev 1

使用 **uni-app + Vue3** 开发，支持iOS/Android / 微信小程序多端发布。

**核心流程**:
1. **用户认证** (W1):
   - 手机登录、验证码登陆
   - Token管理（存储、刷新）

2. **首页 & 商城** (W2):
   - 商品列表、分类、搜索、筛选
   - 商品详情、评价、库存展示
   - 加入购物车

3. **购物车 & 下单** (W2-3):
   - 购物车编辑（数量、删除）
   - 下单流程（地址、时段、冷链选择、支付）
   - 订单确认

4. **订单追踪 & 评价** (W3-4):
   - 订单列表
   - 实时追踪（地图、温度、倒计时）
   - 五星评价、文字评论、上传图片
   - 获得积分反馈

5. **个人中心** (W4-5):
   - 用户信息、地址管理
   - 订单历史、收藏
   - 积分、会员等级、权益
   - 设置、关于

6. **实时推送** (W5):
   - WebSocket推送状态变化
   - 订单提醒、告警推送
   - 极光推送集成

**周期**: W4-6 (200 hours)

---

### 2.4 DevOps & 基础设施

#### 任务分配:
1. **Kafka集群搭建** (W1): 3节点集群、Topic创建、分区配置
2. **API网关** (W1-2): Kong或Spring Cloud Gateway 部署、路由配置
3. **Docker & Compose** (W1-2): 镜像构建、docker-compose编排
4. **K8s部署** (可选W5-6): Helm charts、滚动更新、副本管理
5. **监控告警** (W3-4): Prometheus + Grafana、慢查询监控
6. **日志聚合** (W4): ELK Stack (Elasticsearch-Logstash-Kibana)

**周期**: W1-6 (100 hours)

---

## 第三部分：时间表与里程碑

### Phase 1: W1-2 基础架构与核心服务启动

```
┌──────────────────────────────────────────────────────┐
│ 星期一 - 星期五 (10天)                               │
├──────────────────────────────────────────────────────┤
│                                                        │
│ Java团队:                                            │
│ ✅ Spring Boot 项目骨架搭建                          │
│ ✅ 订单服务基本功能 (CRUD)                           │
│ ✅ 库存服务行级锁实现                                │
│ ✅ 权限认证、JWT Token                              │
│ ✅ Kafka生产者配置完成                              │
│                                                        │
│ Python团队:                                          │
│ ✅ 保留FastAPI现有框架                              │
│ ✅ WebSocket服务优化                                │
│ ✅ MQTT客户端基础实现                               │
│                                                        │
│ Frontend:                                            │
│ ✅ 管理端Vue3框架升级(如需要)                        │
│ ✅ 仪表板和订单列表页面优化                          │
│                                                        │
│ DevOps:                                              │
│ ✅ Docker环境搭建                                   │
│ ✅ docker-compose 文件编写                          │
│ ✅ MySQL初始化脚本                                  │
│                                                        │
├──────────────────────────────────────────────────────┤
│ 交付物:                                              │
│ • Java订单 + 库存 + 权限基本功能可运行              │
│ • Kafka Topic 建立 (order-events等)                 │
│ • 单机docker-compose可启动完整环境                 │
│ • API文档初稿 (Swagger)                             │
└──────────────────────────────────────────────────────┘
```

### Phase 2: W3-4 业务逻辑+智能算法

```
┌──────────────────────────────────────────────────────┐
│ 星期一 - 星期五 (10天)                               │
├──────────────────────────────────────────────────────┤
│                                                        │
│ Java团队:                                            │
│ ✅ 支付服务 (微信/支付宝SDK集成)                    │
│ ✅ 订单派单逻辑完善                                 │
│ ✅ Kafka消费者完整实现                              │
│ ✅ Redis缓存同步策略                                │
│ ✅ 单元测试覆盖 >80%                                │
│                                                        │
│ Python团队:                                          │
│ ✅ 路线优化的TSP算法实现                            │
│ ✅ 禁飞区检查与绕行方案                             │
│ ✅ IoT MQTT消费完整化                               │
│ ✅ WebSocket实时推送完善                            │
│ ✅ 数据分析KPI基础实现                              │
│                                                        │
│ Frontend:                                            │
│ ✅ 配送点管理页面上线                               │
│ ✅ 高德地图集成 (POC)                               │
│ ✅ WebSocket连接管理优化                            │
│                                                        │
│ DevOps:                                              │
│ ✅ Kafka集群部署                                    │
│ ✅ API网关(Kong/Spring Cloud Gateway)配置          │
│ ✅ 基础监控 (Prometheus+Grafana) 搭建               │
│                                                        │
├──────────────────────────────────────────────────────┤
│ 交付物:                                              │
│ • 订单→派单→配送完整链路可跑通                     │
│ • 路线优化返回结果，订单可获取ETA                   │
│ • 温度实时采集、WebSocket推送        │
│ • KPI可查询 (基础版本)                               │
│ • 性能基准: P99 < 300ms                             │
└──────────────────────────────────────────────────────┘
```

### Phase 3: W5-6 高级功能 & 上线准备

```
┌──────────────────────────────────────────────────────┐
│ 星期一 - 星期五 (10天)                               │
├──────────────────────────────────────────────────────┤
│                                                        │
│ Java团队:                                            │
│ ✅ 库存预警规则完善                                 │
│ ✅ 订单异常处理（超时、退货）                       │
│ ✅ 全链路追踪 & 日志聚合                            │
│ ✅ 性能优化（查询、缓存权衡）                       │
│                                                        │
│ Python团队:                                          │
│ ✅ 冷链告警规则引擎完成                             │
│ ✅ 冷链报告生成 + 数字签名                         │
│ ✅ KPI/SLA全部实现                                  │
│ ✅ 需求预测模型训练上线                            │
│ ✅ 定时任务框架完善                                │
│                                                        │
│ Frontend:                                            │
│ ✅ 冷链中心、财务统计页面上线                       │
│ ✅ 订单地图追踪全功能                               │
│ ✅ 用户小程序核心流程完成                           │
│ ✅ 全站功能测试 & bug修复                          │
│                                                        │
│ DevOps:                                              │
│ ✅ ELK日志聚合上线                                  │
│ ✅ CI/CD流程完善 (Git Push → 自动部署)             │
│ ✅ 压力测试 & 性能调优                              │
│ ✅ 灾难恢复演练                                     │
│                                                        │
├──────────────────────────────────────────────────────┤
│ 交付物:                                              │
│ • 所有P0功能完备，满足SLA要求                       │
│ • 日均500订单性能基准通过                           │
│ • 完整的API文档、技术方案文档                       │
│ • 生产环境部署就绪 (一键部署脚本)                   │
│ • 灾难恢复计划 & 应急方案                           │
│ • 团队知识库 & 运维手册                             │
└──────────────────────────────────────────────────────┘
```

---

## 第四部分：团队构成与分工

### 4.1 推荐人员配置 (共6人)

| 岗位 | 数量 | 姓名 | 责任 | 预期产出 |
|------|------|------|------|---------|
| Java Team Lead | 1 | TBD | 订单服务、架构审核 | 订单核心服务 |
| Java Dev 1 | 1 | TBD | 库存服务 | 库存完整功能 |
| Java Dev 2 | 1 | TBD | 支付服务、异常处理 | 收银系统 |
| Python Lead | 1 | TBD | 数据分析、算法、架构 | KPI+预测+规划 |
| Python Dev 1 | 1 | TBD | 路线优化、IoT | 路线+MQTT |
| Frontend Lead | 1 | TBD | 管理端 + 小程序 | 前端全栈 |
| **合计** | **6** | | | |

**备注**:
- 可根据实际增减
- Python Dev 2 可复用为冷链服务(并行任务)
- DevOps可兼职(Infra + CI/CD)
- 测试可由各模块负责人编写单元测试

### 4.2 会议制度

| 会议 | 频率 | 参与者 | 时长 | 内容 |
|------|------|--------|------|------|
| 周一晨会 | 每周一 | 全体 | 30分钟 | 周目标、风险识别 |
| 技术分享 | 每周三 | Java/Python | 1小时 | 算法、架构、Best Practice |
| API对接会 | 每周四 | Java+Python | 1小时 | 接口检视、Kafka topic协议 |
| 周五周会 | 每周五 | 全体 | 1小时 | 进度检视、Issue解决、下周计划 |
| 日站会 | 每日10:00 | 全体 | 15分钟 | 今日Progress、blockers |

---

## 第五部分：服务间通信协议

### 5.1 Kafka事件定义

```java
// 事件格式：所有事件遵循统一结构
{
  "event_id": "uuid",
  "event_type": "order-created | order-dispatched | ...",
  "timestamp": "2026-02-08T10:00:00Z",
  "version": "1.0",
  "payload": {
    // 具体数据
  }
}

// 具体示例
Topic: "order-events"
Message: {
  "event_type": "order-created",
  "order_id": 12345,
  "user_id": 999,
  "items": [
    { "product_id": 1, "quantity": 2, "price": 50.00 }
  ],
  "total_price": 100.00,
  "timestamp": "2026-02-08T10:00:00Z"
}

Topic: "order-route-optimized"
Message: {
  "event_type": "order-route-optimized",
  "order_ids": [12345],
  "route_id": 999,
  "eta_minutes": 45,
  "waypoints": [
    { "lat": 36.65, "lng": 117.12, "seq": 1 }
  ],
  "timestamp": "2026-02-08T10:05:00Z"
}
```

### 5.2 REST API服务间调用

```
Java → Python 同步调用（仅少量关键查询）:

1. 订单派单时，synchronously获取路线优化
   GET /api/v1/routes/plan?order_ids=123,456
   Response: { route_id, eta, waypoints }

2. 查询KPI时 (管理端)
   GET /api/v1/analytics/kpi?date=2026-02-08
   Response: { orders, delivery, cold_chain, finance }

超时设置: 5秒 (无响应则降级)
```

### 5.3 缓存同步策略

```
Redis缓存分层:

L1 (热数据, TTL 60秒):
  - drone:location:{droneId}
  - order:tracking:{orderId}
  
L2 (温数据, TTL 300秒):
  - order:{orderId}
  - inventory:{productId}
  
L3 (冷数据, TTL 3600秒):
  - user:{userId}
  - product:{productId}

缓存失效:
  - 主动: Kafka消费更新 (Java订单状态变化 → 消息 → 其他服务更新缓存)
  - TTL: 自动过期
  - LRU: 容量已满时驱逐
  
例:
  1. Java Order Service 更新订单状态
  2. 发布 order-status-changed 事件 → Kafka
  3. Python服务消费，调用 Redis.del(order:{orderId})
  4. 下次查询时从DB读，重新缓存
```

---

## 第六部分：部署与上线

### 6.1 本地开发环境 (docker-compose)

```yaml
# docker-compose.yml
version: '3.8'

networks:
  coldchain-net:
    driver: bridge

services:
  # 数据库
  mysql:
    image: mysql:8.0
    ports: ["3306:3306"]
    environment:
      MYSQL_DATABASE: coldchain
      MYSQL_ROOT_PASSWORD: root
    volumes:
      - ./db/schema.mysql.sql:/docker-entrypoint-initdb.d/schema.sql
    networks: [coldchain-net]
    healthcheck:
      test: ["CMD", "mysqladmin", "ping", "-h", "localhost"]
      interval: 10s
      timeout: 5s
      retries: 5

  # 消息队列
  kafka:
    image: confluentinc/cp-kafka:latest
    ports: ["9092:9092"]
    environment:
      KAFKA_BROKER_ID: 1
      KAFKA_ZOOKEEPER_CONNECT: zookeeper:2181
    depends_on:
      - zookeeper
    networks: [coldchain-net]

  zookeeper:
    image: confluentinc/cp-zookeeper:latest
    ports: ["2181:2181"]
    environment:
      ZOOKEEPER_CLIENT_PORT: 2181
    networks: [coldchain-net]

  # 缓存
  redis:
    image: redis:7-alpine
    ports: ["6379:6379"]
    networks: [coldchain-net]

  # MQTT
  mqtt:
    image: eclipse-mosquitto:latest
    ports: ["1883:1883"]
    networks: [coldchain-net]

  # Java微服务
  java-order-service:
    build: ./services/order-service
    ports: ["8001:8080"]
    environment:
      SPRING_DATASOURCE_URL: jdbc:mysql://mysql:3306/coldchain
      SPRING_KAFKA_BOOTSTRAP_SERVERS: kafka:9092
      SPRING_REDIS_HOST: redis
    depends_on:
      mysql:
        condition: service_healthy
      kafka:
        condition: service_started
    networks: [coldchain-net]

  java-inventory-service:
    build: ./services/inventory-service
    ports: ["8002:8080"]
    # 同上...
    
  java-payment-service:
    build: ./services/payment-service
    ports: ["8003:8080"]
    # 同上...

  # Python微服务
  python-analytics:
    build: ./services/analytics-service-python
    ports: ["8101:8000"]
    environment:
      DATABASE_URL: mysql+asyncmy://root:root@mysql:3306/coldchain
      KAFKA_BROKERS: kafka:9092
      REDIS_URL: redis://redis:6379
    depends_on:
      - mysql
      - kafka
      - redis
    networks: [coldchain-net]

  python-route:
    build: ./services/route-service-python
    ports: ["8102:8000"]
    # 同上...
    
  python-iot:
    build: ./services/iot-service-python
    ports: ["8103:8000"]
    environment:
      MQTT_BROKER: mqtt
      KAFKA_BROKERS: kafka:9092
      REDIS_URL: redis://redis:6379
    # 同上...

  # API网关
  api-gateway:
    image: kong:latest
    ports: ["8000:8000"]
    enviroment:
      KONG_DATABASE: postgres
      KONG_PG_HOST: postgres
    # 需额外配置postgres...
    networks: [coldchain-net]

  # 前端
  admin-web:
    build:
      context: ./admin-web
      dockerfile: Dockerfile.dev
    ports: ["5173:5173"]
    volumes:
      - ./admin-web:/app
    networks: [coldchain-net]
```

**启动命令**:
```bash
docker-compose up -d
# 等待健康检查通过（MySQL）
# 后台日志：docker-compose logs -f
```

### 6.2 生产部署 (Kubernetes可选)

```yaml
# k8s deployment 示例 (可选，后期使用)
apiVersion: apps/v1
kind: Deployment
metadata:
  name: order-service
spec:
  replicas: 3
  selector:
    matchLabels:
      app: order-service
  template:
    metadata:
      labels:
        app: order-service
    spec:
      containers:
      - name: order-service
        image: registry.example.com/order-service:v1.0
        ports:
        - containerPort: 8080
        env:
        - name: SPRING_DATASOURCE_URL
          valueFrom:
            configMapKeyRef:
              name: db-config
              key: jdbc-url
        resources:
          requests:
            cpu: 500m
            memory: 1Gi
          limits:
            cpu: 1000m
            memory: 2Gi
        livenessProbe:
          httpGet:
            path: /health
            port: 8080
          initialDelaySeconds: 30
          periodSeconds: 10
```

### 6.3 CI/CD流程 (GitLab CI示例)

```yaml
# .gitlab-ci.yml
stages:
  - build
  - test
  - deploy

build_java:
  stage: build
  image: maven:3.8
  script:
    - mvn clean package -DskipTests -f ./services/order-service/pom.xml
  artifacts:
    paths:
      - ./services/order-service/target/

build_python:
  stage: build
  image: python:3.10
  script:
    - pip install -r ./services/analytics-service-python/requirements.txt
    - python -m pytest --cov=./services/analytics-service-python
  coverage: '/TOTAL.*\s+(\d+)%/'

deploy_production:
  stage: deploy
  image: docker:latest
  only:
    - main
  script:
    - docker login -u $REGISTRY_USER -p $REGISTRY_PASSWORD
    - docker build -t registry.example.com/order-service:$CI_COMMIT_SHA ./services/order-service
    - docker push registry.example.com/order-service:$CI_COMMIT_SHA
    - kubectl set image deployment/order-service order-service=registry.example.com/order-service:$CI_COMMIT_SHA
```

---

## 第七部分：质量保证 & 验收标准

### 7.1 单元测试覆盖率要求

| 模块 | 覆盖率 | 关键测试 |
|------|--------|---------|
| Order Service | >90% | 创建、派单、状态流转 |
| Inventory Service | >85% | 预占、确认、超卖防脱 |
| Payment Service | >80% | 支付、回调幂等性 |
| Route Optimizer | >80% | TSP求解、禁飞区检查 |
| Analytics Service | >75% | KPI计算、预测准度 |

### 7.2 性能基准 (P99响应时间)

| API | 预期 P99 | 备注 |
|-----|---------|------|
| GET /orders/{id} | <200ms | 含缓存命中 |
| POST /orders/create | <500ms | 同步支付情况下 |
| POST /orders/{id}/dispatch | <1000ms | 路线优化调用 |
| GET /analytics/kpi | <500ms | Redis热缓存 |
| WS 消息推送 | <100ms | WebSocket延迟 |

### 7.3 压力测试

```
目标: 日均500单 → 单机支持
     → 日均1000单 → 三副本支持
     
工具: Apache JMeter / Locust

场景:
1. 订单创建: 100用户, 持续请求, RPS=10
2. 订单查询: 200用户, 平均响应<300ms
3. WebSocket: 100连接, 持续推送, 无丢消息

成功条件:
- P99 < 500ms
- 错误率 < 0.1%
- 内存稳定（无内存泄漏）
```

### 7.4 验收checklist

```
功能验收:
☐ 订单创建→派单→配送→签收→评价完整闭环
☐ 库存扣减、预警、预占释放全覆盖
☐ 支付回调100%幂等性（重复调用无异常）
☐ 路线优化ETA预估精度>85%
☐ 温度告警实时推送（延迟<1秒）
☐ KPI准确率>99%（抽样验证）

性能验收:
☐ P99响应时间符合基准
☐ QPS满足日均500单需求
☐ 缓存命中率>80%
☐ 无内存泄漏（24小时运行）

可靠性验收:
☐ 错误率<0.1%
☐ 支持故障自动转移
☐ 数据库备份可恢复
☐ API降级方案可用

运维验收:
☐ Docker-compose本地可跑通
☐ CI/CD流程自动化
☐ 监控告警完善
☐ 应急手册齐备
☐ 团队能独立运维
```

---

## 第八部分：风险与应对

### 8.1 关键风险

| 风险 | 概率 | 影响 | 应对方案 |
|------|------|------|---------|
| **Kafka消息延迟** | 中 | 高 | 增加消费者副本、消费组拆分、死信队列处理失败消息 |
| **支付SDK集成失败** | 低 | 高 | 提前联系支付商、预留集成时间、沙箱测试 |
| **路线优化算法性能** | 中 | 中 | 算法预优化、Python性能优化、缓存+发送至异步队列 |
| **Java和Python时钟不同步** | 低 | 中 | NTP同步、时间戳统一使用UTC、容错机制 |
| **临界条件超卖** | 低 | 高 | 行级锁充分测试、压力测试覆盖 |
| **团队技能差异** | 中 | 中 | 周期性技术分享、Code Review、文档维护 |

### 8.2 缓解措施

```
每日:
  ✅ 日站会检视进度/阻塞
  ✅ 关键服务健康检查（heartbeat）

每周:
  ✅ 周五检视进度与质量
  ✅ 性能基准检测
  ✅ Code Review（新老代码）
  
每两周:
  ✅ 架构评审（跨语言通信检视）
  ✅ DB Schema 审核

持续:
  ✅ 单元测试自动运行
  ✅ 日志监控告警
  ✅ 备库验证（灾难恢复演练）
```

---

## 总结

### ✅ 核心优势
- **技术栈合理**: Java高性能 + Python高效能
- **工期可行**: 6人×6月 = 1440h，预估1310h精准
- **分工清晰**: 各自专长，沟通界面明确
- **质量可控**: 测试覆盖>80%、性能基准明确

### 📅 关键里程碑
- **W2 结束**: 业务核心架构就位，能跑通订单流程
- **W4 结束**: 所有P0功能完备，管理端可用
- **W6 结束**: 上线就绪，团队能独立运维

### 🎯 最后建议
1. **立即行动**: 本周启动Java项目脚手架、Kafka集群搭建
2. **尽快确认**: 微信支付、支付宝商户号、API Secret
3. **持续同步**: 每周四API对接会保持接口协议一致
4. **质量先行**: 不追求完美，但追求稳定（测试覆盖>80%）

---

**文档版本**: v1.0  
**最后更新**: 2026年2月8日  
**维护人**: [架构负责人]  
**审核人**: [CTO/技术总监]

需要补充详细的具体实现代码吗？我可以为任何模块提供完整的示例代码框架。
