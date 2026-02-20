package com.lacc.inventoryservice.domain;

import com.baomidou.mybatisplus.annotation.FieldFill;
import com.baomidou.mybatisplus.annotation.IdType;
import com.baomidou.mybatisplus.annotation.TableField;
import com.baomidou.mybatisplus.annotation.TableId;
import com.baomidou.mybatisplus.annotation.TableName;
import lombok.*;
import java.time.LocalDateTime;

@TableName("products")
@Getter
@Setter
@NoArgsConstructor
@AllArgsConstructor
@Builder
public class Product {

    @TableId(type = IdType.AUTO)
    private Long id;

    private String name;

    private String category;

    private Double price;

    private Integer stock;

    @TableField("cold_chain_type")
    private String coldChainType;

    @Builder.Default
    private Double rating = 0.0;

    @Builder.Default
    private Integer sales = 0;

    private String description;

    @TableField("image_url")
    private String imageUrl;

    @TableField("promotion_price")
    private Double promotionPrice;

    @TableField("is_promotion")
    private Boolean isPromotion;

    @TableField(value = "created_at", fill = FieldFill.INSERT)
    private LocalDateTime createdAt;

    @TableField(value = "updated_at", fill = FieldFill.INSERT_UPDATE)
    private LocalDateTime updatedAt;
}
