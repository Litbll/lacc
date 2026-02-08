package com.lacc.orderservice.dto;

import lombok.*;
import java.time.LocalDateTime;
import java.util.List;

public class OrderDto {

    @Data
    @NoArgsConstructor
    @AllArgsConstructor
    @Builder
    public static class CreateOrderRequest {
        private Long userId;
        private Long appointmentSlotId;
        private Long originDeliveryPointId;
        private String coldChainType;
        private String paymentMethod;
        private String notes;
        private Double deliveryFee;
        private String shipName;
        private String shipPhone;
        private String shipCity;
        private String shipDistrict;
        private String shipDetail;
        private Double shipLat;
        private Double shipLng;
        private List<OrderItemRequest> items;
    }

    @Data
    @NoArgsConstructor
    @AllArgsConstructor
    @Builder
    public static class OrderItemRequest {
        private Long productId;
        private String name;
        private Integer quantity;
        private Double unitPrice;
        private String coldChainType;
    }

    @Data
    @NoArgsConstructor
    @AllArgsConstructor
    @Builder
    public static class OrderResponse {
        private Long id;
        private String orderNo;
        private String status;
        private Double totalPrice;
        private LocalDateTime createdAt;
        private List<OrderItemResponse> items;
    }

    @Data
    @NoArgsConstructor
    @AllArgsConstructor
    @Builder
    public static class OrderItemResponse {
        private Long productId;
        private String name;
        private Integer quantity;
        private Double unitPrice;
        private Double totalPrice;
    }
}
