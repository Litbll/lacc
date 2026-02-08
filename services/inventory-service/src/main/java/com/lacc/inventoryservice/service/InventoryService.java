package com.lacc.inventoryservice.service;

import com.lacc.inventoryservice.domain.DeliveryPointInventory;
import com.lacc.inventoryservice.domain.Product;
import com.lacc.inventoryservice.dto.InventoryDto;
import com.lacc.inventoryservice.repository.InventoryRepository;
import com.lacc.inventoryservice.repository.ProductRepository;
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

    private final ProductRepository productRepository;
    private final InventoryRepository inventoryRepository;

    public List<InventoryDto.ProductResponse> getAllProducts() {
        return productRepository.findAll().stream()
                .map(this::toProductResponse)
                .collect(Collectors.toList());
    }

    public List<InventoryDto.ProductResponse> getProductsByCategory(String category) {
        return productRepository.findByCategory(category).stream()
                .map(this::toProductResponse)
                .collect(Collectors.toList());
    }

    public InventoryDto.ProductResponse getProductDetails(Long id) {
        Product product = productRepository.findById(id)
                .orElseThrow(() -> new ResponseStatusException(HttpStatus.NOT_FOUND, "Product not found"));
        return toProductResponse(product);
    }

    @Transactional
    public void deductStock(InventoryDto.StockDeductRequest request) {
        DeliveryPointInventory inventory = inventoryRepository.findByDeliveryPointIdAndProductId(
                request.getDeliveryPointId(), request.getProductId())
                .orElseThrow(() -> new ResponseStatusException(HttpStatus.NOT_FOUND, "Inventory record not found"));

        if (inventory.getAvailable() < request.getQuantity()) {
            throw new ResponseStatusException(HttpStatus.BAD_REQUEST, "Insufficient stock at delivery point");
        }

        inventory.setOnHand(inventory.getOnHand() - request.getQuantity());
        inventoryRepository.save(inventory);
        
        // Also update global product stock
        Product product = inventory.getProduct();
        product.setStock(product.getStock() - request.getQuantity());
        productRepository.save(product);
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
