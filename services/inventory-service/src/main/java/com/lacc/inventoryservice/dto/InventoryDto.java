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
