package com.lacc.orderservice.service;

import com.lacc.orderservice.domain.Order;
import com.lacc.orderservice.domain.OrderItem;
import com.lacc.orderservice.domain.OrderStatus;
import com.lacc.orderservice.dto.OrderDto;
import com.lacc.orderservice.repository.OrderRepository;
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

  private final OrderRepository orderRepository;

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

    for (OrderDto.OrderItemRequest itemReq : request.getItems()) {
      OrderItem item = OrderItem.builder()
          .productId(itemReq.getProductId())
          .name(itemReq.getName())
          .quantity(itemReq.getQuantity())
          .unitPrice(itemReq.getUnitPrice())
          .totalPrice(itemReq.getUnitPrice() * itemReq.getQuantity())
          .coldChainType(itemReq.getColdChainType())
          .build();
      order.addItem(item);
    }

    order = orderRepository.save(order);
    return toOrderResponse(order);
  }

  public List<OrderDto.OrderResponse> getOrdersByUser(Long userId) {
    return orderRepository.findByUserId(userId).stream()
        .map(this::toOrderResponse)
        .collect(Collectors.toList());
  }

  public OrderDto.OrderResponse getOrderByNo(String orderNo) {
    Order order = orderRepository.findByOrderNo(orderNo)
        .orElseThrow(() -> new RuntimeException("Order not found"));
    return toOrderResponse(order);
  }

  private String generateOrderNo() {
    return LocalDateTime.now().format(DateTimeFormatter.ofPattern("yyyyMMddHHmmss"))
        + UUID.randomUUID().toString().substring(0, 8).toUpperCase();
  }

  private OrderDto.OrderResponse toOrderResponse(Order order) {
    return OrderDto.OrderResponse.builder()
        .id(order.getId())
        .orderNo(order.getOrderNo())
        .status(order.getStatus().name())
        .totalPrice(order.getTotalPrice())
        .createdAt(order.getCreatedAt())
        .items(order.getItems().stream()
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
