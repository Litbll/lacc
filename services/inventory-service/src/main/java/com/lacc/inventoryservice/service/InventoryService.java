package com.lacc.inventoryservice.service;

import com.lacc.inventoryservice.domain.DeliveryPoint;
import com.lacc.inventoryservice.domain.DeliveryPointInventory;
import com.lacc.inventoryservice.domain.InventoryFlow;
import com.lacc.inventoryservice.domain.Product;
import com.lacc.inventoryservice.domain.ProductCategory;
import com.lacc.inventoryservice.dto.InventoryDto;
import com.baomidou.mybatisplus.core.conditions.query.LambdaQueryWrapper;
import com.baomidou.mybatisplus.core.metadata.IPage;
import com.baomidou.mybatisplus.extension.plugins.pagination.Page;
import com.lacc.inventoryservice.mapper.DeliveryPointMapper;
import com.lacc.inventoryservice.mapper.InventoryFlowMapper;
import com.lacc.inventoryservice.mapper.InventoryMapper;
import com.lacc.inventoryservice.mapper.ProductCategoryMapper;
import com.lacc.inventoryservice.mapper.ProductMapper;
import lombok.RequiredArgsConstructor;
import org.springframework.http.HttpStatus;
import org.springframework.stereotype.Service;
import org.springframework.transaction.annotation.Transactional;
import org.springframework.web.server.ResponseStatusException;

import java.util.List;
import java.util.Map;
import java.util.stream.Collectors;

@Service
@RequiredArgsConstructor
public class InventoryService {

    private final ProductMapper productMapper;
    private final InventoryMapper inventoryMapper;
    private final InventoryFlowMapper flowMapper;
    private final ProductCategoryMapper categoryMapper;
    private final DeliveryPointMapper deliveryPointMapper;

    private static final Map<String, double[]> COLD_CHAIN_TEMP_RANGES = Map.of(
            "frozen", new double[] { -25, -15 },
            "chilled", new double[] { 0, 8 },
            "ambient", new double[] { 15, 30 },
            "controlled", new double[] { 2, 15 });

    public List<InventoryDto.ProductResponse> getAllProducts() {
        return productMapper.selectList(null).stream()
                .map(this::toProductResponse)
                .collect(Collectors.toList());
    }

    public List<InventoryDto.ProductResponse> getProductsByCategory(String category) {
        return productMapper.selectList(
                new LambdaQueryWrapper<Product>().eq(Product::getCategory, category)).stream()
                .map(this::toProductResponse)
                .collect(Collectors.toList());
    }

    public List<InventoryDto.ProductResponse> getPromotionalProducts() {
        return productMapper.selectList(
                new LambdaQueryWrapper<Product>().eq(Product::getIsPromotion, true)).stream()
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
    public void inbound(InventoryDto.InboundRequest request) {

        validateColdChainCompatibility(request.getDeliveryPointId(), request.getProductId());

        DeliveryPointInventory inventory = getOrCreateInventory(request.getDeliveryPointId(), request.getProductId());

        inventory.setOnHand(inventory.getOnHand() + request.getQuantity());
        inventoryMapper.updateById(inventory);

        recordFlow(request.getDeliveryPointId(), request.getProductId(), "inbound",
                request.getQuantity(), null, request.getOperatorId(), request.getRemarks());

        syncGlobalStock(request.getProductId());
    }

    @Transactional
    public void outbound(InventoryDto.OutboundRequest request) {
        DeliveryPointInventory inventory = lockInventory(request.getDeliveryPointId(), request.getProductId());

        if (inventory.getAvailable() < request.getQuantity()) {
            throw new ResponseStatusException(HttpStatus.BAD_REQUEST, "Insufficient available stock");
        }

        inventory.setOnHand(inventory.getOnHand() - request.getQuantity());
        inventoryMapper.updateById(inventory);

        recordFlow(request.getDeliveryPointId(), request.getProductId(), "outbound",
                request.getQuantity(), request.getSourceOrderId(), request.getOperatorId(), request.getRemarks());

        syncGlobalStock(request.getProductId());
    }

    @Transactional
    public void reserve(InventoryDto.ReserveRequest request) {
        DeliveryPointInventory inventory = lockInventory(request.getDeliveryPointId(), request.getProductId());

        if (inventory.getAvailable() < request.getQuantity()) {
            throw new ResponseStatusException(HttpStatus.BAD_REQUEST, "Insufficient available stock to reserve");
        }

        inventory.setReserved(inventory.getReserved() + request.getQuantity());
        inventoryMapper.updateById(inventory);

        recordFlow(request.getDeliveryPointId(), request.getProductId(), "reserve",
                request.getQuantity(), request.getSourceOrderId(), null, "Order reserved");
    }

    @Transactional
    public void release(InventoryDto.ReleaseRequest request) {
        DeliveryPointInventory inventory = lockInventory(request.getDeliveryPointId(), request.getProductId());

        int releaseQty = Math.min(inventory.getReserved(), request.getQuantity());
        inventory.setReserved(inventory.getReserved() - releaseQty);
        inventoryMapper.updateById(inventory);

        recordFlow(request.getDeliveryPointId(), request.getProductId(), "release",
                releaseQty, request.getSourceOrderId(), null, "Order released");
    }

    @Transactional
    public void adjust(InventoryDto.AdjustRequest request) {
        DeliveryPointInventory inventory = lockInventory(request.getDeliveryPointId(), request.getProductId());

        int diff = request.getAdjustQuantity() - inventory.getOnHand();
        inventory.setOnHand(request.getAdjustQuantity());
        inventoryMapper.updateById(inventory);

        recordFlow(request.getDeliveryPointId(), request.getProductId(), "adjust",
                diff, null, request.getOperatorId(), request.getRemarks());

        syncGlobalStock(request.getProductId());
    }

    @Transactional
    public void deductStock(InventoryDto.StockDeductRequest request) {

        DeliveryPointInventory inventory = lockInventory(request.getDeliveryPointId(), request.getProductId());

        if (inventory.getAvailable() < request.getQuantity()) {
            throw new ResponseStatusException(HttpStatus.BAD_REQUEST, "Insufficient available stock");
        }

        inventory.setOnHand(inventory.getOnHand() - request.getQuantity());
        inventoryMapper.updateById(inventory);

        recordFlow(request.getDeliveryPointId(), request.getProductId(), "outbound",
                request.getQuantity(), request.getSourceOrderId(), request.getOperatorId(), "Direct deduction");

        syncGlobalStock(request.getProductId());
    }

    public List<InventoryDto.ProductCategoryResponse> getCategories() {
        return categoryMapper
                .selectList(new LambdaQueryWrapper<ProductCategory>().eq(ProductCategory::getIsActive, true))
                .stream()
                .map(c -> new InventoryDto.ProductCategoryResponse(c.getCode(), c.getName()))
                .collect(Collectors.toList());
    }

    public Integer getTotalStock(Long productId) {
        return inventoryMapper
                .selectList(new LambdaQueryWrapper<DeliveryPointInventory>().eq(DeliveryPointInventory::getProductId,
                        productId))
                .stream()
                .mapToInt(DeliveryPointInventory::getAvailable)
                .sum();
    }

    public List<InventoryDto.InventoryResponse> getInventoryByPoint(Integer deliveryPointId) {
        List<DeliveryPointInventory> list = inventoryMapper.selectList(
                new LambdaQueryWrapper<DeliveryPointInventory>()
                        .eq(DeliveryPointInventory::getDeliveryPointId, deliveryPointId));
        return list.stream().map(inv -> {
            Product product = productMapper.selectById(inv.getProductId());
            return InventoryDto.InventoryResponse.builder()
                    .productId(inv.getProductId())
                    .productName(product != null ? product.getName() : "Unknown")
                    .onHand(inv.getOnHand())
                    .reserved(inv.getReserved())
                    .available(inv.getAvailable())
                    .build();
        }).collect(Collectors.toList());
    }

    public IPage<InventoryDto.FlowResponse> getFlows(Integer deliveryPointId, Long productId,
            int page, int size) {
        LambdaQueryWrapper<InventoryFlow> wrapper = new LambdaQueryWrapper<>();
        if (deliveryPointId != null) {
            wrapper.eq(InventoryFlow::getDeliveryPointId, deliveryPointId);
        }
        if (productId != null) {
            wrapper.eq(InventoryFlow::getProductId, productId);
        }
        wrapper.orderByDesc(InventoryFlow::getCreatedAt);

        Page<InventoryFlow> pageObj = new Page<>(page, size);
        IPage<InventoryFlow> result = flowMapper.selectPage(pageObj, wrapper);

        return result.convert(flow -> InventoryDto.FlowResponse.builder()
                .id(flow.getId())
                .deliveryPointId(flow.getDeliveryPointId())
                .productId(flow.getProductId())
                .flowType(flow.getFlowType())
                .quantity(flow.getQuantity())
                .sourceOrderId(flow.getSourceOrderId())
                .remarks(flow.getRemarks())
                .operatorId(flow.getOperatorId())
                .createdAt(flow.getCreatedAt())
                .build());
    }

    private DeliveryPointInventory lockInventory(Integer pointId, Long productId) {
        DeliveryPointInventory inventory = inventoryMapper.selectForUpdate(pointId, productId);
        if (inventory == null) {
            throw new ResponseStatusException(HttpStatus.NOT_FOUND,
                    "Inventory record not found for this point and product");
        }
        return inventory;
    }

    private DeliveryPointInventory getOrCreateInventory(Integer pointId, Long productId) {
        DeliveryPointInventory inventory = inventoryMapper.selectForUpdate(pointId, productId);
        if (inventory == null) {
            inventory = DeliveryPointInventory.builder()
                    .deliveryPointId(pointId)
                    .productId(productId)
                    .onHand(0)
                    .reserved(0)
                    .build();
            inventoryMapper.insert(inventory);

            inventory = inventoryMapper.selectForUpdate(pointId, productId);
        }
        return inventory;
    }

    private void recordFlow(Integer pointId, Long productId, String type, Integer qty, Long orderId, Long operatorId,
            String remarks) {
        InventoryFlow flow = InventoryFlow.builder()
                .deliveryPointId(pointId)
                .productId(productId)
                .flowType(type)
                .quantity(qty)
                .sourceOrderId(orderId)
                .operatorId(operatorId)
                .remarks(remarks)
                .build();
        flowMapper.insert(flow);
    }

    private void validateColdChainCompatibility(Integer deliveryPointId, Long productId) {
        Product product = productMapper.selectById(productId);
        if (product == null) {
            throw new ResponseStatusException(HttpStatus.NOT_FOUND, "Product not found");
        }
        DeliveryPoint point = deliveryPointMapper.selectById(deliveryPointId);
        if (point == null) {
            throw new ResponseStatusException(HttpStatus.NOT_FOUND, "Delivery point not found");
        }

        String coldChainType = product.getColdChainType();
        if (coldChainType == null || !COLD_CHAIN_TEMP_RANGES.containsKey(coldChainType)) {
            return;
        }

        double[] required = COLD_CHAIN_TEMP_RANGES.get(coldChainType);
        double pointMin = point.getTemperatureMin();
        double pointMax = point.getTemperatureMax();

        if (pointMax < required[0] || pointMin > required[1]) {
            throw new ResponseStatusException(HttpStatus.BAD_REQUEST,
                    String.format("冷链类型不兼容：商品要求 %s (%.0f~%.0f°C)，配送点温区 %.0f~%.0f°C",
                            coldChainType, required[0], required[1], pointMin, pointMax));
        }
    }

    private void syncGlobalStock(Long productId) {
        Product product = productMapper.selectById(productId);
        if (product != null) {
            product.setStock(getTotalStock(productId));
            productMapper.updateById(product);
        }
    }

    private InventoryDto.ProductResponse toProductResponse(Product product) {
        return InventoryDto.ProductResponse.builder()
                .id(product.getId())
                .name(product.getName())
                .category(product.getCategory())
                .price(product.getPrice())
                .stock(getTotalStock(product.getId()))
                .coldChainType(product.getColdChainType())
                .promotionPrice(product.getPromotionPrice())
                .isPromotion(product.getIsPromotion())
                .build();
    }
}
