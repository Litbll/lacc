package com.lacc.orderservice.domain;

import com.baomidou.mybatisplus.annotation.FieldFill;
import com.baomidou.mybatisplus.annotation.IdType;
import com.baomidou.mybatisplus.annotation.TableField;
import com.baomidou.mybatisplus.annotation.TableId;
import com.baomidou.mybatisplus.annotation.TableName;
import lombok.*;
import java.time.LocalDateTime;
import java.util.ArrayList;
import java.util.List;

@TableName("orders")
@Getter
@Setter
@NoArgsConstructor
@AllArgsConstructor
@Builder
public class Order {

    @TableId(type = IdType.AUTO)
    private Long id;

    @TableField("order_no")
    private String orderNo;

    @TableField("user_id")
    private Long userId;

    @TableField("appointment_slot_id")
    private Long appointmentSlotId;

    @TableField("drone_id")
    private Long droneId;

    @TableField("origin_delivery_point_id")
    private Long originDeliveryPointId;

    @TableField("status")
    private OrderStatus status;

    @TableField("cold_chain_type")
    private String coldChainType;

    @TableField("payment_method")
    private String paymentMethod;

    @TableField("delivery_fee")
    private Double deliveryFee;

    @TableField("total_price")
    private Double totalPrice;

    private String notes;

    @TableField("eta_at")
    private LocalDateTime etaAt;

    @TableField("ship_name")
    private String shipName;

    @TableField("ship_phone")
    private String shipPhone;

    @TableField("ship_city")
    private String shipCity;

    @TableField("ship_district")
    private String shipDistrict;

    @TableField("ship_detail")
    private String shipDetail;

    @TableField("ship_lat")
    private Double shipLat;

    @TableField("ship_lng")
    private Double shipLng;

    @TableField(exist = false)
    @Builder.Default
    private List<OrderItem> items = new ArrayList<>();

    @TableField(value = "created_at", fill = FieldFill.INSERT)
    private LocalDateTime createdAt;

    @TableField(value = "updated_at", fill = FieldFill.INSERT_UPDATE)
    private LocalDateTime updatedAt;

    public void addItem(OrderItem item) {
        items.add(item);
    }
}
