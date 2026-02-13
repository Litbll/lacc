package com.lacc.inventoryservice.domain;

import com.baomidou.mybatisplus.annotation.FieldFill;
import com.baomidou.mybatisplus.annotation.IdType;
import com.baomidou.mybatisplus.annotation.TableField;
import com.baomidou.mybatisplus.annotation.TableId;
import com.baomidou.mybatisplus.annotation.TableName;
import lombok.*;
import java.time.LocalDateTime;

@TableName("inventory_flows")
@Getter
@Setter
@NoArgsConstructor
@AllArgsConstructor
@Builder
public class InventoryFlow {

    @TableId(type = IdType.AUTO)
    private Long id;

    @TableField("delivery_point_id")
    private Integer deliveryPointId;

    @TableField("product_id")
    private Long productId;

    @TableField("flow_type")
    private String flowType;

    private Integer quantity;

    @TableField("source_order_id")
    private Long sourceOrderId;

    @TableField("operator_id")
    private Long operatorId;

    private String remarks;

    @TableField(value = "created_at", fill = FieldFill.INSERT)
    private LocalDateTime createdAt;
}
