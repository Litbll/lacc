package com.lacc.inventoryservice.domain;

import com.baomidou.mybatisplus.annotation.FieldFill;
import com.baomidou.mybatisplus.annotation.IdType;
import com.baomidou.mybatisplus.annotation.TableField;
import com.baomidou.mybatisplus.annotation.TableId;
import com.baomidou.mybatisplus.annotation.TableName;
import lombok.*;
import java.time.LocalDateTime;

@TableName("delivery_point_inventory")
@Getter
@Setter
@NoArgsConstructor
@AllArgsConstructor
@Builder
public class DeliveryPointInventory {

    @TableId(type = IdType.AUTO)
    private Long id;

    @TableField("delivery_point_id")
    private Integer deliveryPointId;

    @TableField("product_id")
    private Long productId;

    @Builder.Default
    @TableField("on_hand")
    private Integer onHand = 0;

    @Builder.Default
    @TableField("reserved")
    private Integer reserved = 0;

    @Builder.Default
    @com.baomidou.mybatisplus.annotation.Version
    private Integer version = 0;

    @TableField(value = "created_at", fill = FieldFill.INSERT)
    private LocalDateTime createdAt;

    @TableField(value = "updated_at", fill = FieldFill.INSERT_UPDATE)
    private LocalDateTime updatedAt;

    public int getAvailable() {
        return onHand - reserved;
    }
}
