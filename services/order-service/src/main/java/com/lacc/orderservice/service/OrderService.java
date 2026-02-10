package com.lacc.orderservice.service;

import com.lacc.orderservice.domain.Order;
import com.lacc.orderservice.domain.OrderItem;
import com.lacc.orderservice.domain.OrderStatus;
import com.lacc.orderservice.dto.OrderDto;
import com.baomidou.mybatisplus.core.conditions.query.LambdaQueryWrapper;
import com.lacc.orderservice.mapper.OrderItemMapper;
import com.lacc.orderservice.mapper.OrderMapper;
import lombok.RequiredArgsConstructor;
import org.springframework.stereotype.Service;
import org.springframework.transaction.annotation.Transactional;
import java.time.LocalDateTime;
import java.time.format.DateTimeFormatter;
import java.util.List;
import java.util.UUID;
import java.util.stream.Collectors;

@Service
@RequiredArgsConstructor
public class OrderService {

  private final OrderMapper orderMapper;
  private final OrderItemMapper orderItemMapper;

  @Transactional
  public OrderDto.OrderResponse createOrder(OrderDto.CreateOrderRequest request) {
    String orderNo = generateOrderNo();

    double totalPrice = request.getItems().stream()
        .mapToDouble(item -> item.getUnitPrice() * item.getQuantity())
        .sum();
    totalPrice += request.getDeliveryFee() != null ? request.getDeliveryFee() : 0.0;

    Order order = Order.builder()
        .orderNo(orderNo)
        .userId(request.getUserId())
        .appointmentSlotId(request.getAppointmentSlotId())
        .originDeliveryPointId(request.getOriginDeliveryPointId())
        .status(OrderStatus.PENDING_PAYMENT)
        .coldChainType(request.getColdChainType())
        .paymentMethod(request.getPaymentMethod())
        .deliveryFee(request.getDeliveryFee() != null ? request.getDeliveryFee() : 0.0)
        .totalPrice(totalPrice)
        .notes(request.getNotes())
        .shipName(request.getShipName())
        .shipPhone(request.getShipPhone())
        .shipCity(request.getShipCity())
        .shipDistrict(request.getShipDistrict())
        .shipDetail(request.getShipDetail())
        .shipLat(request.getShipLat())
        .shipLng(request.getShipLng())
        .build();

    orderMapper.insert(order);

    List<OrderItem> items = request.getItems().stream()
        .map(itemReq -> OrderItem.builder()
            .orderId(order.getId())
            .productId(itemReq.getProductId())
            .name(itemReq.getName())
            .quantity(itemReq.getQuantity())
            .unitPrice(itemReq.getUnitPrice())
            .totalPrice(itemReq.getUnitPrice() * itemReq.getQuantity())
            .coldChainType(itemReq.getColdChainType())
            .build())
        .collect(Collectors.toList());

    for (OrderItem item : items) {
      orderItemMapper.insert(item);
    }

    order.setItems(items);
    return toOrderResponse(order, items);
  }

  public List<OrderDto.OrderResponse> getOrdersByUser(Long userId) {
    List<Order> orders = orderMapper.selectList(
        new LambdaQueryWrapper<Order>().eq(Order::getUserId, userId)
    );
    return orders.stream()
        .map(order -> toOrderResponse(order, loadItems(order.getId())))
        .collect(Collectors.toList());
  }

  public OrderDto.OrderResponse getOrderByNo(String orderNo) {
    Order order = orderMapper.selectOne(
        new LambdaQueryWrapper<Order>().eq(Order::getOrderNo, orderNo)
    );
    if (order == null) {
      throw new RuntimeException("Order not found");
    }
    return toOrderResponse(order, loadItems(order.getId()));
  }

  private String generateOrderNo() {
    return LocalDateTime.now().format(DateTimeFormatter.ofPattern("yyyyMMddHHmmss"))
        + UUID.randomUUID().toString().substring(0, 8).toUpperCase();
  }

  private List<OrderItem> loadItems(Long orderId) {
    return orderItemMapper.selectList(
        new LambdaQueryWrapper<OrderItem>().eq(OrderItem::getOrderId, orderId)
    );
  }

  private OrderDto.OrderResponse toOrderResponse(Order order, List<OrderItem> items) {
    return OrderDto.OrderResponse.builder()
        .id(order.getId())
        .orderNo(order.getOrderNo())
        .status(order.getStatus().name())
        .totalPrice(order.getTotalPrice())
        .createdAt(order.getCreatedAt())
        .items(items.stream()
            .map(item -> OrderDto.OrderItemResponse.builder()
                .productId(item.getProductId())
                .name(item.getName())
                .quantity(item.getQuantity())
                .unitPrice(item.getUnitPrice())
                .totalPrice(item.getTotalPrice())
                .build())
            .collect(Collectors.toList()))
        .build();
  }
}
