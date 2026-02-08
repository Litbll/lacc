package com.lacc.paymentservice.service.dto;

import jakarta.validation.constraints.Min;
import jakarta.validation.constraints.NotBlank;
import jakarta.validation.constraints.NotNull;

public record PayRequest(
    @Min(1) int orderId,
    @NotNull Double amount,
    @NotBlank String method,
    String idempotencyKey
) {}

