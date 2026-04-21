package com.example.library.model;

import java.util.Date;

/**
 * 图书实体类
 * 表示数据库中books表的一条记录
 * 包含图书的所有属性字段
 */
public class Book {
    private int id;
    private String title;
    private String author;
    private String category;
    private String isbn;
    private String publisher;
    private Date publishDate;
    private double price;
    private int stock;
    private String description;

    /**
     * 获取图书ID
     * @return 图书ID
     */
    public int getId() {
        return id;
    }

    /**
     * 设置图书ID
     * @param id 图书ID
     */
    public void setId(int id) {
        this.id = id;
    }

    /**
     * 获取书名
     * @return 书名
     */
    public String getTitle() {
        return title;
    }

    /**
     * 设置书名
     * @param title 书名，不能为空，最大长度255
     */
    public void setTitle(String title) {
        this.title = title;
    }

    /**
     * 获取作者
     * @return 作者
     */
    public String getAuthor() {
        return author;
    }

    /**
     * 设置作者
     * @param author 作者，不能为空，最大长度255
     */
    public void setAuthor(String author) {
        this.author = author;
    }

    /**
     * 获取分类
     * @return 分类
     */
    public String getCategory() {
        return category;
    }

    /**
     * 设置分类
     * @param category 分类，不能为空，最大长度100
     */
    public void setCategory(String category) {
        this.category = category;
    }

    /**
     * 获取ISBN
     * @return ISBN号
     */
    public String getIsbn() {
        return isbn;
    }

    /**
     * 设置ISBN
     * @param isbn ISBN号，最大长度13，唯一
     */
    public void setIsbn(String isbn) {
        this.isbn = isbn;
    }

    /**
     * 获取出版社
     * @return 出版社
     */
    public String getPublisher() {
        return publisher;
    }

    /**
     * 设置出版社
     * @param publisher 出版社
     */
    public void setPublisher(String publisher) {
        this.publisher = publisher;
    }

    /**
     * 获取出版日期
     * @return 出版日期
     */
    public Date getPublishDate() {
        return publishDate;
    }

    /**
     * 设置出版日期
     * @param publishDate 出版日期
     */
    public void setPublishDate(Date publishDate) {
        this.publishDate = publishDate;
    }

    /**
     * 获取价格
     * @return 价格
     */
    public double getPrice() {
        return price;
    }

    /**
     * 设置价格
     * @param price 价格，不能为负数
     */
    public void setPrice(double price) {
        this.price = price;
    }

    /**
     * 获取库存
     * @return 库存数量
     */
    public int getStock() {
        return stock;
    }

    /**
     * 设置库存
     * @param stock 库存数量，不能为负数
     */
    public void setStock(int stock) {
        this.stock = stock;
    }

    /**
     * 获取描述
     * @return 图书描述
     */
    public String getDescription() {
        return description;
    }

    /**
     * 设置描述
     * @param description 图书描述
     */
    public void setDescription(String description) {
        this.description = description;
    }

    /**
     * 重写toString方法，用于调试和日志输出
     * @return 图书对象的字符串表示
     */
    @Override
    public String toString() {
        return "Book{" +
                "id=" + id +
                ", title='" + title + '\'' +
                ", author='" + author + '\'' +
                ", category='" + category + '\'' +
                ", isbn='" + isbn + '\'' +
                ", publisher='" + publisher + '\'' +
                ", publishDate=" + publishDate +
                ", price=" + price +
                ", stock=" + stock +
                ", description='" + description + '\'' +
                '}';
    }
}
