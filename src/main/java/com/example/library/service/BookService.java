package com.example.library.service;

import com.example.library.dao.BookDAO;
import com.example.library.model.Book;
import com.example.library.model.Page;
import com.example.library.model.SortField;
import com.example.library.model.SortOrder;

import java.util.List;

/**
 * 图书服务层
 * 提供图书的业务逻辑处理，包括增删改查、分页查询、条件搜索等
 * 负责参数验证和异常处理
 */
public class BookService {
    
    private final BookDAO bookDAO = new BookDAO();

    /**
     * 添加新图书
     * 
     * @param book 图书对象，不能为null
     * @throws IllegalArgumentException 当book为null时抛出
     * @throws BookDAO.DAOException 当数据库操作失败时抛出
     */
    public void addBook(Book book) {
        if (book == null) {
            throw new IllegalArgumentException("图书对象不能为null");
        }
        bookDAO.addBook(book);
    }

    /**
     * 根据ID查询图书
     * 
     * @param id 图书ID，必须大于0
     * @return 图书对象，如果不存在返回null
     * @throws IllegalArgumentException 当id <= 0时抛出
     * @throws BookDAO.DAOException 当数据库操作失败时抛出
     */
    public Book getBookById(int id) {
        if (id <= 0) {
            throw new IllegalArgumentException("图书ID必须大于0");
        }
        return bookDAO.getBookById(id);
    }

    /**
     * 查询所有图书
     * 默认按ID升序排列
     * 
     * @return 图书列表
     * @throws BookDAO.DAOException 当数据库操作失败时抛出
     */
    public List<Book> getAllBooks() {
        return bookDAO.getAllBooks();
    }

    /**
     * 查询所有图书并按指定方式排序
     * 
     * @param sortField 排序字段
     * @param sortOrder 排序方向
     * @return 排序后的图书列表
     * @throws BookDAO.DAOException 当数据库操作失败时抛出
     */
    public List<Book> getAllBooks(SortField sortField, SortOrder sortOrder) {
        return bookDAO.getAllBooks(sortField, sortOrder);
    }

    /**
     * 统计所有图书数量
     * 
     * @return 图书总数
     * @throws BookDAO.DAOException 当数据库操作失败时抛出
     */
    public long countAllBooks() {
        return bookDAO.countAllBooks();
    }

    /**
     * 分页查询图书
     * 默认按ID升序排列
     * 页码从1开始，为0或负数时自动修正为1
     * 
     * @param pageNum 页码（从1开始）
     * @param pageSize 每页记录数
     * @return 分页结果对象
     * @throws BookDAO.DAOException 当数据库操作失败时抛出
     */
    public Page<Book> getBooksByPage(int pageNum, int pageSize) {
        if (pageNum <= 0) {
            pageNum = 1;
        }
        if (pageSize <= 0) {
            pageSize = 10;
        }
        return bookDAO.getBooksByPage(pageNum, pageSize);
    }

    /**
     * 分页查询图书（支持排序）
     * 使用枚举类保证排序字段和方向的安全性，防止SQL注入
     * 页码从1开始，为0或负数时自动修正为1
     * 
     * @param pageNum 页码（从1开始）
     * @param pageSize 每页记录数
     * @param sortField 排序字段
     * @param sortOrder 排序方向
     * @return 分页结果对象
     * @throws BookDAO.DAOException 当数据库操作失败时抛出
     */
    public Page<Book> getBooksByPage(int pageNum, int pageSize, SortField sortField, SortOrder sortOrder) {
        if (pageNum <= 0) {
            pageNum = 1;
        }
        if (pageSize <= 0) {
            pageSize = 10;
        }
        return bookDAO.getBooksByPage(pageNum, pageSize, sortField, sortOrder);
    }

    /**
     * 更新图书信息
     * 
     * @param book 图书对象，不能为null，且ID必须大于0
     * @throws IllegalArgumentException 当book为null或ID <= 0时抛出
     * @throws BookDAO.DAOException 当数据库操作失败时抛出
     */
    public void updateBook(Book book) {
        if (book == null) {
            throw new IllegalArgumentException("图书对象不能为null");
        }
        if (book.getId() <= 0) {
            throw new IllegalArgumentException("图书ID必须大于0");
        }
        bookDAO.updateBook(book);
    }

    /**
     * 根据ID删除图书
     * 
     * @param id 图书ID，必须大于0
     * @throws IllegalArgumentException 当id <= 0时抛出
     * @throws BookDAO.DAOException 当数据库操作失败时抛出
     */
    public void deleteBook(int id) {
        if (id <= 0) {
            throw new IllegalArgumentException("图书ID必须大于0");
        }
        bookDAO.deleteBook(id);
    }

    /**
     * 条件搜索图书（不分页）
     * 默认按ID升序排列
     * 
     * @param title 书名关键字，为null或空字符串时不筛选
     * @param author 作者关键字，为null或空字符串时不筛选
     * @param category 分类关键字，为null或空字符串时不筛选
     * @return 符合条件的图书列表
     * @throws BookDAO.DAOException 当数据库操作失败时抛出
     */
    public List<Book> searchBooks(String title, String author, String category) {
        return bookDAO.searchBooks(
            trimToNull(title), 
            trimToNull(author), 
            trimToNull(category)
        );
    }

    /**
     * 条件搜索图书（不分页，支持排序）
     * 
     * @param title 书名关键字
     * @param author 作者关键字
     * @param category 分类关键字
     * @param sortField 排序字段
     * @param sortOrder 排序方向
     * @return 排序后的符合条件的图书列表
     * @throws BookDAO.DAOException 当数据库操作失败时抛出
     */
    public List<Book> searchBooks(String title, String author, String category, 
            SortField sortField, SortOrder sortOrder) {
        return bookDAO.searchBooks(
            trimToNull(title), 
            trimToNull(author), 
            trimToNull(category),
            sortField,
            sortOrder
        );
    }

    /**
     * 统计符合搜索条件的图书数量
     * 
     * @param title 书名关键字
     * @param author 作者关键字
     * @param category 分类关键字
     * @return 符合条件的图书数量
     * @throws BookDAO.DAOException 当数据库操作失败时抛出
     */
    public long countSearchBooks(String title, String author, String category) {
        return bookDAO.countSearchBooks(
            trimToNull(title), 
            trimToNull(author), 
            trimToNull(category)
        );
    }

    /**
     * 条件搜索并分页查询图书
     * 默认按ID升序排列
     * 
     * @param title 书名关键字
     * @param author 作者关键字
     * @param category 分类关键字
     * @param pageNum 页码（从1开始）
     * @param pageSize 每页记录数
     * @return 分页结果对象
     * @throws BookDAO.DAOException 当数据库操作失败时抛出
     */
    public Page<Book> searchBooksByPage(String title, String author, String category, 
            int pageNum, int pageSize) {
        if (pageNum <= 0) {
            pageNum = 1;
        }
        if (pageSize <= 0) {
            pageSize = 10;
        }
        return bookDAO.searchBooksByPage(
            trimToNull(title), 
            trimToNull(author), 
            trimToNull(category),
            pageNum,
            pageSize
        );
    }

    /**
     * 条件搜索并分页查询图书（支持排序）
     * 使用枚举类保证排序字段和方向的安全性，防止SQL注入
     * 
     * @param title 书名关键字
     * @param author 作者关键字
     * @param category 分类关键字
     * @param pageNum 页码（从1开始）
     * @param pageSize 每页记录数
     * @param sortField 排序字段
     * @param sortOrder 排序方向
     * @return 分页结果对象
     * @throws BookDAO.DAOException 当数据库操作失败时抛出
     */
    public Page<Book> searchBooksByPage(String title, String author, String category, 
            int pageNum, int pageSize, SortField sortField, SortOrder sortOrder) {
        if (pageNum <= 0) {
            pageNum = 1;
        }
        if (pageSize <= 0) {
            pageSize = 10;
        }
        return bookDAO.searchBooksByPage(
            trimToNull(title), 
            trimToNull(author), 
            trimToNull(category),
            pageNum,
            pageSize,
            sortField,
            sortOrder
        );
    }

    /**
     * 辅助方法：将字符串修剪为null
     * 如果字符串为null或修剪后为空，返回null
     * 
     * @param str 输入字符串
     * @return 修剪后的字符串或null
     */
    private String trimToNull(String str) {
        if (str == null) {
            return null;
        }
        String trimmed = str.trim();
        return trimmed.isEmpty() ? null : trimmed;
    }
}
