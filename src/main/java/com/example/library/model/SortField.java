package com.example.library.model;

/**
 * 图书排序字段枚举类
 * 定义可用于排序的图书字段，防止SQL注入
 */
public enum SortField {
    ID("id", "图书ID"),
    TITLE("title", "书名"),
    AUTHOR("author", "作者"),
    CATEGORY("category", "分类"),
    PRICE("price", "价格"),
    STOCK("stock", "库存"),
    PUBLISH_DATE("publish_date", "出版日期"),
    CREATED_AT("created_at", "创建时间"),
    UPDATED_AT("updated_at", "更新时间");

    private final String fieldName;
    private final String description;

    SortField(String fieldName, String description) {
        this.fieldName = fieldName;
        this.description = description;
    }

    public String getFieldName() {
        return fieldName;
    }

    public String getDescription() {
        return description;
    }

    public static SortField fromFieldName(String fieldName) {
        if (fieldName == null || fieldName.trim().isEmpty()) {
            return ID;
        }
        
        String lowerFieldName = fieldName.trim().toLowerCase();
        for (SortField sortField : values()) {
            if (sortField.fieldName.equals(lowerFieldName)) {
                return sortField;
            }
        }
        return ID;
    }

    public static SortField getDefault() {
        return ID;
    }
}
