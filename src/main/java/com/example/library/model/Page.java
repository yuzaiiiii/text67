package com.example.library.model;

import com.example.library.util.ConfigUtil;

import java.util.Collections;
import java.util.List;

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

    public Page() {
        this.pageNum = 1;
        this.pageSize = config.getDefaultPageSize();
    }

    public Page(int pageNum, int pageSize) {
        this.pageNum = Math.max(1, pageNum);
        this.pageSize = Math.max(1, Math.min(pageSize, config.getMaxPageSize()));
    }

    public void setData(List<T> data) {
        this.data = data == null ? Collections.emptyList() : data;
    }

    public List<T> getData() {
        return data;
    }

    public int getPageNum() {
        return pageNum;
    }

    public void setPageNum(int pageNum) {
        this.pageNum = Math.max(1, pageNum);
        calculatePageInfo();
    }

    public int getPageSize() {
        return pageSize;
    }

    public void setPageSize(int pageSize) {
        this.pageSize = Math.max(1, Math.min(pageSize, config.getMaxPageSize()));
        calculatePageInfo();
    }

    public long getTotal() {
        return total;
    }

    public void setTotal(long total) {
        this.total = Math.max(0, total);
        calculatePageInfo();
    }

    public int getPages() {
        return pages;
    }

    public int getStartRow() {
        return startRow;
    }

    public int getEndRow() {
        return endRow;
    }

    public boolean hasPrevious() {
        return hasPrevious;
    }

    public boolean hasNext() {
        return hasNext;
    }

    public boolean isFirstPage() {
        return isFirstPage;
    }

    public boolean isLastPage() {
        return isLastPage;
    }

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

    @Override
    public String toString() {
        return "Page{" +
                "dataSize=" + (data != null ? data.size() : 0) +
                ", pageNum=" + pageNum +
                ", pageSize=" + pageSize +
                ", total=" + total +
                ", pages=" + pages +
                ", hasPrevious=" + hasPrevious +
                ", hasNext=" + hasNext +
                '}';
    }
}
