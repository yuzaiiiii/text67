package com.example.library.model;

import com.example.library.util.ConfigUtil;

import java.util.Collections;
import java.util.List;

/**
 * 分页查询结果封装类
 * 包含分页信息、排序信息和当前页数据
 * 
 * @param <T> 泛型参数，表示每页数据的类型
 */
public class Page<T> {
    private static final ConfigUtil config = ConfigUtil.getInstance();
    
    private List<T> data;
    private int pageNum;
    private int pageSize;
    private long total;
    private int pages;
    private int startRow;
    private int endRow;
    private boolean hasPrevious;
    private boolean hasNext;
    private boolean isFirstPage;
    private boolean isLastPage;
    
    private SortField sortField;
    private SortOrder sortOrder;

    /**
     * 默认构造函数
     * 使用默认页码1，默认页大小从配置文件读取
     */
    public Page() {
        this.pageNum = 1;
        this.pageSize = config.getDefaultPageSize();
        this.sortField = SortField.getDefault();
        this.sortOrder = SortOrder.getDefault();
    }

    /**
     * 带页码和页大小的构造函数
     * 页码从1开始，如果传入0或负数，自动修正为1
     * 页大小不能超过配置的最大值
     * 
     * @param pageNum 页码（从1开始）
     * @param pageSize 每页记录数
     */
    public Page(int pageNum, int pageSize) {
        this.pageNum = Math.max(1, pageNum);
        this.pageSize = Math.max(1, Math.min(pageSize, config.getMaxPageSize()));
        this.sortField = SortField.getDefault();
        this.sortOrder = SortOrder.getDefault();
    }

    /**
     * 完整的构造函数
     * 
     * @param pageNum 页码（从1开始）
     * @param pageSize 每页记录数
     * @param sortField 排序字段
     * @param sortOrder 排序方向
     */
    public Page(int pageNum, int pageSize, SortField sortField, SortOrder sortOrder) {
        this.pageNum = Math.max(1, pageNum);
        this.pageSize = Math.max(1, Math.min(pageSize, config.getMaxPageSize()));
        this.sortField = sortField != null ? sortField : SortField.getDefault();
        this.sortOrder = sortOrder != null ? sortOrder : SortOrder.getDefault();
    }

    /**
     * 设置当前页数据列表
     * 如果传入null，自动设置为空列表
     * 
     * @param data 数据列表
     */
    public void setData(List<T> data) {
        this.data = data == null ? Collections.emptyList() : data;
    }

    /**
     * 获取当前页数据列表
     * 
     * @return 数据列表，不会返回null
     */
    public List<T> getData() {
        return data;
    }

    /**
     * 获取当前页码
     * 
     * @return 当前页码，从1开始
     */
    public int getPageNum() {
        return pageNum;
    }

    /**
     * 设置当前页码
     * 如果传入0或负数，自动修正为1
     * 
     * @param pageNum 页码
     */
    public void setPageNum(int pageNum) {
        this.pageNum = Math.max(1, pageNum);
        calculatePageInfo();
    }

    /**
     * 获取每页记录数
     * 
     * @return 每页记录数
     */
    public int getPageSize() {
        return pageSize;
    }

    /**
     * 设置每页记录数
     * 不能小于1，不能超过配置的最大值
     * 
     * @param pageSize 每页记录数
     */
    public void setPageSize(int pageSize) {
        this.pageSize = Math.max(1, Math.min(pageSize, config.getMaxPageSize()));
        calculatePageInfo();
    }

    /**
     * 获取总记录数
     * 
     * @return 总记录数
     */
    public long getTotal() {
        return total;
    }

    /**
     * 设置总记录数
     * 同时触发分页信息的重新计算
     * 
     * @param total 总记录数
     */
    public void setTotal(long total) {
        this.total = Math.max(0, total);
        calculatePageInfo();
    }

    /**
     * 获取总页数
     * 
     * @return 总页数
     */
    public int getPages() {
        return pages;
    }

    /**
     * 获取当前页起始行（用于LIMIT子句）
     * 
     * @return 起始行索引，从0开始
     */
    public int getStartRow() {
        return startRow;
    }

    /**
     * 获取当前页结束行
     * 
     * @return 结束行索引
     */
    public int getEndRow() {
        return endRow;
    }

    /**
     * 判断是否有上一页
     * 
     * @return true表示有上一页，false表示当前是第一页
     */
    public boolean hasPrevious() {
        return hasPrevious;
    }

    /**
     * 判断是否有下一页
     * 
     * @return true表示有下一页，false表示当前是最后一页
     */
    public boolean hasNext() {
        return hasNext;
    }

    /**
     * 判断是否是第一页
     * 
     * @return true表示是第一页
     */
    public boolean isFirstPage() {
        return isFirstPage;
    }

    /**
     * 判断是否是最后一页
     * 
     * @return true表示是最后一页
     */
    public boolean isLastPage() {
        return isLastPage;
    }

    /**
     * 获取排序字段
     * 
     * @return 排序字段枚举
     */
    public SortField getSortField() {
        return sortField;
    }

    /**
     * 设置排序字段
     * 
     * @param sortField 排序字段枚举
     */
    public void setSortField(SortField sortField) {
        this.sortField = sortField != null ? sortField : SortField.getDefault();
    }

    /**
     * 获取排序方向
     * 
     * @return 排序方向枚举
     */
    public SortOrder getSortOrder() {
        return sortOrder;
    }

    /**
     * 设置排序方向
     * 
     * @param sortOrder 排序方向枚举
     */
    public void setSortOrder(SortOrder sortOrder) {
        this.sortOrder = sortOrder != null ? sortOrder : SortOrder.getDefault();
    }

    /**
     * 计算分页信息
     * 根据总记录数、页码、页大小计算总页数、起始行、结束行、导航标志等
     */
    private void calculatePageInfo() {
        if (pageSize <= 0) {
            pageSize = config.getDefaultPageSize();
        }
        
        this.pages = total > 0 ? (int) Math.ceil((double) total / pageSize) : 0;
        this.startRow = (pageNum - 1) * pageSize;
        this.endRow = startRow + (data != null ? data.size() : 0);
        
        this.hasPrevious = pageNum > 1;
        this.hasNext = pageNum < pages;
        this.isFirstPage = pageNum == 1;
        this.isLastPage = pageNum >= pages;
    }

    /**
     * 获取用于SQL的ORDER BY子句
     * 格式：fieldName ASC/DESC
     * 
     * @return 安全的ORDER BY子句，使用枚举保证没有SQL注入风险
     */
    public String getOrderByClause() {
        return sortField.getFieldName() + " " + sortOrder.getOrder();
    }

    @Override
    public String toString() {
        return "Page{" +
                "dataSize=" + (data != null ? data.size() : 0) +
                ", pageNum=" + pageNum +
                ", pageSize=" + pageSize +
                ", total=" + total +
                ", pages=" + pages +
                ", sortField=" + sortField +
                ", sortOrder=" + sortOrder +
                ", hasPrevious=" + hasPrevious +
                ", hasNext=" + hasNext +
                '}';
    }
}
