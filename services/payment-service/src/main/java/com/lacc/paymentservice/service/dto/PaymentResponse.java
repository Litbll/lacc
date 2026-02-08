package com.lacc.paymentservice.service.dto;

import java.time.LocalDateTime;

public record PaymentResponse(
    int id,
    int orderId,
    double amount,
    String method,
    String status,
    String idempotencyKey,
    LocalDateTime createdAt
) {}
