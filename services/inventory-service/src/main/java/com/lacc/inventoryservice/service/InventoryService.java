package com.lacc.inventoryservice.service;

import com.lacc.inventoryservice.domain.DeliveryPointInventory;
import com.lacc.inventoryservice.domain.Product;
import com.lacc.inventoryservice.dto.InventoryDto;
import com.baomidou.mybatisplus.core.conditions.query.LambdaQueryWrapper;
import com.lacc.inventoryservice.mapper.InventoryMapper;
import com.lacc.inventoryservice.mapper.ProductMapper;
import lombok.RequiredArgsConstructor;
import org.springframework.http.HttpStatus;
import org.springframework.stereotype.Service;
import org.springframework.transaction.annotation.Transactional;
import org.springframework.web.server.ResponseStatusException;

import java.util.List;
import java.util.stream.Collectors;

@Service
@RequiredArgsConstructor
public class InventoryService {

    private final ProductMapper productMapper;
    private final InventoryMapper inventoryMapper;

    public List<InventoryDto.ProductResponse> getAllProducts() {
        return productMapper.selectList(null).stream()
                .map(this::toProductResponse)
                .collect(Collectors.toList());
    }

    public List<InventoryDto.ProductResponse> getProductsByCategory(String category) {
        return productMapper.selectList(
                new LambdaQueryWrapper<Product>().eq(Product::getCategory, category)
        ).stream()
                .map(this::toProductResponse)
                .collect(Collectors.toList());
    }

    public InventoryDto.ProductResponse getProductDetails(Long id) {
        Product product = productMapper.selectById(id);
        if (product == null) {
            throw new ResponseStatusException(HttpStatus.NOT_FOUND, "Product not found");
        }
        return toProductResponse(product);
    }

    @Transactional
    public void deductStock(InventoryDto.StockDeductRequest request) {
        DeliveryPointInventory inventory = inventoryMapper.selectOne(
                new LambdaQueryWrapper<DeliveryPointInventory>()
                        .eq(DeliveryPointInventory::getDeliveryPointId, request.getDeliveryPointId())
                        .eq(DeliveryPointInventory::getProductId, request.getProductId())
        );
        if (inventory == null) {
            throw new ResponseStatusException(HttpStatus.NOT_FOUND, "Inventory record not found");
        }

        if (inventory.getAvailable() < request.getQuantity()) {
            throw new ResponseStatusException(HttpStatus.BAD_REQUEST, "Insufficient stock at delivery point");
        }

        inventory.setOnHand(inventory.getOnHand() - request.getQuantity());
        inventoryMapper.updateById(inventory);
        
        // Also update global product stock
        Product product = productMapper.selectById(request.getProductId());
        if (product == null) {
            throw new ResponseStatusException(HttpStatus.NOT_FOUND, "Product not found");
        }
        product.setStock(product.getStock() - request.getQuantity());
        productMapper.updateById(product);
    }

    private InventoryDto.ProductResponse toProductResponse(Product product) {
        return InventoryDto.ProductResponse.builder()
                .id(product.getId())
                .name(product.getName())
                .category(product.getCategory())
                .price(product.getPrice())
                .stock(product.getStock())
                .coldChainType(product.getColdChainType())
                .build();
    }
}
