package com.lacc.inventoryservice.dto;

import lombok.*;

public class InventoryDto {

    @Data
    @NoArgsConstructor
    @AllArgsConstructor
    @Builder
    public static class StockDeductRequest {
        private Integer deliveryPointId;
        private Long productId;
        private Integer quantity;
        private Long sourceOrderId;
        private Long operatorId;
    }

    @Data
    @NoArgsConstructor
    @AllArgsConstructor
    @Builder
    public static class InboundRequest {
        private Integer deliveryPointId;
        private Long productId;
        private Integer quantity;
        private String remarks;
        private Long operatorId;
    }

    @Data
    @NoArgsConstructor
    @AllArgsConstructor
    @Builder
    public static class OutboundRequest {
        private Integer deliveryPointId;
        private Long productId;
        private Integer quantity;
        private Long sourceOrderId;
        private String remarks;
        private Long operatorId;
    }

    @Data
    @NoArgsConstructor
    @AllArgsConstructor
    @Builder
    public static class ReserveRequest {
        private Integer deliveryPointId;
        private Long productId;
        private Integer quantity;
        private Long sourceOrderId;
    }

    @Data
    @NoArgsConstructor
    @AllArgsConstructor
    @Builder
    public static class ReleaseRequest {
        private Integer deliveryPointId;
        private Long productId;
        private Integer quantity;
        private Long sourceOrderId;
    }

    @Data
    @NoArgsConstructor
    @AllArgsConstructor
    @Builder
    public static class AdjustRequest {
        private Integer deliveryPointId;
        private Long productId;
        private Integer adjustQuantity;
        private String remarks;
        private Long operatorId;
    }

    @Data
    @NoArgsConstructor
    @AllArgsConstructor
    @Builder
    public static class FlowResponse {
        private Long id;
        private Integer deliveryPointId;
        private Long productId;
        private String flowType;
        private Integer quantity;
        private Long sourceOrderId;
        private String remarks;
        private Long operatorId;
        private java.time.LocalDateTime createdAt;
    }

    @Data
    @NoArgsConstructor
    @AllArgsConstructor
    @Builder
    public static class InventoryResponse {
        private Long productId;
        private String productName;
        private Integer onHand;
        private Integer reserved;
        private Integer available;
    }

    @Data
    @NoArgsConstructor
    @AllArgsConstructor
    @Builder
    public static class ProductResponse {
        private Long id;
        private String name;
        private String category;
        private Double price;
        private Integer stock;
        private String coldChainType;
        private Double promotionPrice;
        private Boolean isPromotion;
    }

    @Data
    @NoArgsConstructor
    @AllArgsConstructor
    @Builder
    public static class ProductCategoryResponse {
        private String code;
        private String name;
    }
}
