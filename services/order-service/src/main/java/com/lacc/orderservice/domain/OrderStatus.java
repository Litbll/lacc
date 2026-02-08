package com.lacc.orderservice.domain;

public enum OrderStatus {
    PENDING_PAYMENT,
    PAID,
    DISPATCHING,
    DISPATCHED,
    DELIVERING,
    DELIVERED,
    CANCELLED,
    REFUNDED
}
