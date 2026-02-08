package com.lacc.paymentservice.service;

import com.lacc.paymentservice.domain.Payment;
import com.lacc.paymentservice.dto.PaymentDto;
import com.lacc.paymentservice.repository.PaymentRepository;
import lombok.RequiredArgsConstructor;
import org.springframework.http.HttpStatus;
import org.springframework.stereotype.Service;
import org.springframework.transaction.annotation.Transactional;
import org.springframework.web.server.ResponseStatusException;

import java.util.Optional;
import java.util.UUID;

@Service
@RequiredArgsConstructor
public class PaymentService {

  private final PaymentRepository paymentRepository;

  @Transactional
  public PaymentDto.PaymentResponse processPayment(PaymentDto.PaymentRequest request) {
    // Idempotency check
    if (request.getIdempotencyKey() != null) {
      Optional<Payment> existing = paymentRepository.findByIdempotencyKey(request.getIdempotencyKey());
      if (existing.isPresent()) {
        return toResponse(existing.get());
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

    payment = paymentRepository.save(payment);

    // In Phase 3, we would emit a Kafka event here to notify Order Service

    return toResponse(payment);
  }

  public PaymentDto.PaymentResponse getPaymentByOrder(Long orderId) {
    Payment payment = paymentRepository.findByOrderId(orderId)
        .orElseThrow(() -> new ResponseStatusException(HttpStatus.NOT_FOUND, "Payment not found"));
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
