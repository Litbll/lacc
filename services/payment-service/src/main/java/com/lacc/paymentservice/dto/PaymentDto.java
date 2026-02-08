package com.lacc.paymentservice.dto;

import lombok.*;

public class PaymentDto {

    @Data
    @NoArgsConstructor
    @AllArgsConstructor
    @Builder
    public static class PaymentRequest {
        private Long orderId;
        private Double amount;
        private String method;
        private String idempotencyKey;
    }

    @Data
    @NoArgsConstructor
    @AllArgsConstructor
    @Builder
    public static class PaymentResponse {
        private Long id;
        private Long orderId;
        private String status;
        private String transactionId;
    }
}
