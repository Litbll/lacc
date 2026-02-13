package com.lacc.inventoryservice.domain;

import com.baomidou.mybatisplus.annotation.IdType;
import com.baomidou.mybatisplus.annotation.TableField;
import com.baomidou.mybatisplus.annotation.TableId;
import com.baomidou.mybatisplus.annotation.TableName;
import lombok.*;
import java.time.LocalDateTime;

@TableName("delivery_points")
@Getter
@Setter
@NoArgsConstructor
@AllArgsConstructor
@Builder
public class DeliveryPoint {

    @TableId(type = IdType.AUTO)
    private Integer id;

    private String name;

    private String address;

    private Double lat;

    private Double lng;

    private Integer capacity;

    @TableField("temperature_min")
    private Double temperatureMin;

    @TableField("temperature_max")
    private Double temperatureMax;

    private String status;

    @TableField("created_at")
    private LocalDateTime createdAt;

    @TableField("updated_at")
    private LocalDateTime updatedAt;
}
