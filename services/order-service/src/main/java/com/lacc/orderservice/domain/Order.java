package com.lacc.orderservice.domain;

import jakarta.persistence.*;
import lombok.*;
import java.time.LocalDateTime;
import java.util.ArrayList;
import java.util.List;

@Entity
@Table(name = "orders")
@Getter
@Setter
@NoArgsConstructor
@AllArgsConstructor
@Builder
public class Order {

    @Id
    @GeneratedValue(strategy = GenerationType.IDENTITY)
    private Long id;

    @Column(name = "order_no", unique = true, nullable = false)
    private String orderNo;

    @Column(name = "user_id", nullable = false)
    private Long userId;

    @Column(name = "appointment_slot_id")
    private Long appointmentSlotId;

    @Column(name = "drone_id")
    private Long droneId;

    @Column(name = "origin_delivery_point_id")
    private Long originDeliveryPointId;

    @Enumerated(EnumType.STRING)
    @Column(nullable = false)
    private OrderStatus status;

    @Column(name = "cold_chain_type", nullable = false)
    private String coldChainType;

    @Column(name = "payment_method", nullable = false)
    private String paymentMethod;

    @Column(name = "delivery_fee", nullable = false)
    private Double deliveryFee;

    @Column(name = "total_price", nullable = false)
    private Double totalPrice;

    private String notes;

    @Column(name = "eta_at")
    private LocalDateTime etaAt;

    @Column(name = "ship_name", nullable = false)
    private String shipName;

    @Column(name = "ship_phone", nullable = false)
    private String shipPhone;

    @Column(name = "ship_city", nullable = false)
    private String shipCity;

    @Column(name = "ship_district", nullable = false)
    private String shipDistrict;

    @Column(name = "ship_detail", nullable = false)
    private String shipDetail;

    @Column(name = "ship_lat", nullable = false)
    private Double shipLat;

    @Column(name = "ship_lng", nullable = false)
    private Double shipLng;

    @OneToMany(mappedBy = "order", cascade = CascadeType.ALL, orphanRemoval = true)
    @Builder.Default
    private List<OrderItem> items = new ArrayList<>();

    @Column(name = "created_at", nullable = false, updatable = false)
    private LocalDateTime createdAt;

    @Column(name = "updated_at", nullable = false)
    private LocalDateTime updatedAt;

    @PrePersist
    protected void onCreate() {
        createdAt = LocalDateTime.now();
        updatedAt = LocalDateTime.now();
    }

    @PreUpdate
    protected void onUpdate() {
        updatedAt = LocalDateTime.now();
    }

    public void addItem(OrderItem item) {
        items.add(item);
        item.setOrder(this);
    }
}
