package com.lacc.paymentservice.service;

import com.lacc.paymentservice.domain.Payment;
import com.lacc.paymentservice.dto.PaymentDto;
import com.baomidou.mybatisplus.core.conditions.query.LambdaQueryWrapper;
import com.lacc.paymentservice.mapper.PaymentMapper;
import lombok.RequiredArgsConstructor;
import org.springframework.http.HttpStatus;
import org.springframework.stereotype.Service;
import org.springframework.transaction.annotation.Transactional;
import org.springframework.web.server.ResponseStatusException;

import java.util.UUID;

@Service
@RequiredArgsConstructor
public class PaymentService {

  private final PaymentMapper paymentMapper;

  @Transactional
  public PaymentDto.PaymentResponse processPayment(PaymentDto.PaymentRequest request) {
    // Idempotency check
    if (request.getIdempotencyKey() != null) {
      Payment existing = paymentMapper.selectOne(
          new LambdaQueryWrapper<Payment>().eq(Payment::getIdempotencyKey, request.getIdempotencyKey())
      );
      if (existing != null) {
        return toResponse(existing);
      }
    }

    // Mock payment processing logic
    // In a real system, we'd call a third-party API (Alipay, Wechat, etc.)

    Payment payment = Payment.builder()
        .orderId(request.getOrderId())
        .amount(request.getAmount())
        .method(request.getMethod())
        .status("COMPLETED")
        .idempotencyKey(request.getIdempotencyKey())
        .build();

    paymentMapper.insert(payment);

    // In Phase 3, we would emit a Kafka event here to notify Order Service

    return toResponse(payment);
  }

  public PaymentDto.PaymentResponse getPaymentByOrder(Long orderId) {
    Payment payment = paymentMapper.selectOne(
        new LambdaQueryWrapper<Payment>().eq(Payment::getOrderId, orderId)
    );
    if (payment == null) {
      throw new ResponseStatusException(HttpStatus.NOT_FOUND, "Payment not found");
    }
    return toResponse(payment);
  }

  private PaymentDto.PaymentResponse toResponse(Payment payment) {
    return PaymentDto.PaymentResponse.builder()
        .id(payment.getId())
        .orderId(payment.getOrderId())
        .status(payment.getStatus())
        .transactionId(payment.getIdempotencyKey() != null ? payment.getIdempotencyKey() : UUID.randomUUID().toString())
        .build();
  }
}
