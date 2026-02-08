package com.lacc.paymentservice.api;

import com.lacc.paymentservice.dto.PaymentDto;
import com.lacc.paymentservice.service.PaymentService;
import lombok.RequiredArgsConstructor;
import org.springframework.http.ResponseEntity;
import org.springframework.web.bind.annotation.*;

@RestController
@RequestMapping("/api/v1/payments")
@RequiredArgsConstructor
public class PaymentController {

  private final PaymentService paymentService;

  @PostMapping
  public ResponseEntity<PaymentDto.PaymentResponse> processPayment(@RequestBody PaymentDto.PaymentRequest request) {
    return ResponseEntity.ok(paymentService.processPayment(request));
  }

  @GetMapping("/order/{orderId}")
  public ResponseEntity<PaymentDto.PaymentResponse> getPayment(@PathVariable Long orderId) {
    return ResponseEntity.ok(paymentService.getPaymentByOrder(orderId));
  }
}
