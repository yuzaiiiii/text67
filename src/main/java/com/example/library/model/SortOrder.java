package com.example.library.model;

/**
 * 排序方向枚举类
 * 定义排序方向：升序(ASC)或降序(DESC)
 */
public enum SortOrder {
    ASC("ASC", "升序"),
    DESC("DESC", "降序");

    private final String order;
    private final String description;

    SortOrder(String order, String description) {
        this.order = order;
        this.description = description;
    }

    public String getOrder() {
        return order;
    }

    public String getDescription() {
        return description;
    }

    public static SortOrder fromOrder(String order) {
        if (order == null || order.trim().isEmpty()) {
            return ASC;
        }
        
        String upperOrder = order.trim().toUpperCase();
        if ("DESC".equals(upperOrder) || "DESCENDING".equals(upperOrder)) {
            return DESC;
        }
        return ASC;
    }

    public static SortOrder getDefault() {
        return ASC;
    }
}
