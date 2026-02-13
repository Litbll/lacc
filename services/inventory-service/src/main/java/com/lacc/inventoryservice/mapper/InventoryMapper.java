package com.lacc.inventoryservice.mapper;

import com.baomidou.mybatisplus.core.mapper.BaseMapper;
import com.lacc.inventoryservice.domain.DeliveryPointInventory;
import org.apache.ibatis.annotations.Param;
import org.apache.ibatis.annotations.Select;

public interface InventoryMapper extends BaseMapper<DeliveryPointInventory> {

    @Select("SELECT * FROM delivery_point_inventory WHERE delivery_point_id = #{pointId} AND product_id = #{productId} FOR UPDATE")
    DeliveryPointInventory selectForUpdate(@Param("pointId") Integer pointId, @Param("productId") Long productId);
}
