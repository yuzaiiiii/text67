package com.example.library.dao;

import com.example.library.model.Book;
import com.example.library.model.Page;
import com.example.library.model.SortField;
import com.example.library.model.SortOrder;
import com.example.library.util.DBUtil;

import java.sql.*;
import java.util.ArrayList;
import java.util.List;

/**
 * 图书数据访问层
 * 提供图书的增删改查、分页查询、条件搜索等数据库操作
 * 使用PreparedStatement防止SQL注入
 * 使用try-with-resources自动关闭资源
 */
public class BookDAO {

    private static final String SQL_INSERT_BOOK = 
        "INSERT INTO books (title, author, category, isbn, publisher, publish_date, price, stock, description) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)";
    
    private static final String SQL_SELECT_BY_ID = 
        "SELECT * FROM books WHERE id = ?";
    
    private static final String SQL_SELECT_ALL = 
        "SELECT * FROM books";
    
    private static final String SQL_COUNT_ALL = 
        "SELECT COUNT(*) FROM books";
    
    private static final String SQL_UPDATE_BOOK = 
        "UPDATE books SET title = ?, author = ?, category = ?, isbn = ?, publisher = ?, publish_date = ?, price = ?, stock = ?, description = ? WHERE id = ?";
    
    private static final String SQL_DELETE_BOOK = 
        "DELETE FROM books WHERE id = ?";

    /**
     * 添加新图书
     * 插入成功后，会将生成的ID设置到Book对象中
     * 
     * @param book 图书对象，不能为null，且必填字段不能为null
     * @throws IllegalArgumentException 当book为null或必填字段为null时抛出
     * @throws DAOException 当数据库操作失败时抛出
     */
    public void addBook(Book book) {
        validateBook(book);
        
        try (Connection conn = DBUtil.getConnection();
             PreparedStatement pstmt = conn.prepareStatement(SQL_INSERT_BOOK, Statement.RETURN_GENERATED_KEYS)) {
            
            setBookParameters(pstmt, book);
            int affectedRows = pstmt.executeUpdate();
            
            if (affectedRows == 0) {
                throw new DAOException("添加图书失败，没有行被影响");
            }
            
            try (ResultSet generatedKeys = pstmt.getGeneratedKeys()) {
                if (generatedKeys.next()) {
                    book.setId(generatedKeys.getInt(1));
                }
            }
        } catch (SQLException e) {
            throw new DAOException("添加图书失败: " + e.getMessage(), e);
        }
    }

    /**
     * 根据ID查询图书
     * 
     * @param id 图书ID，必须大于0
     * @return 图书对象，如果不存在返回null
     * @throws IllegalArgumentException 当id <= 0时抛出
     * @throws DAOException 当数据库操作失败时抛出
     */
    public Book getBookById(int id) {
        if (id <= 0) {
            throw new IllegalArgumentException("图书ID必须大于0");
        }
        
        try (Connection conn = DBUtil.getConnection();
             PreparedStatement pstmt = conn.prepareStatement(SQL_SELECT_BY_ID)) {
            
            pstmt.setInt(1, id);
            
            try (ResultSet rs = pstmt.executeQuery()) {
                if (rs.next()) {
                    return mapResultSetToBook(rs);
                }
            }
        } catch (SQLException e) {
            throw new DAOException("根据ID查询图书失败: " + e.getMessage(), e);
        }
        return null;
    }

    /**
     * 查询所有图书
     * 默认按ID升序排列
     * 
     * @return 图书列表，不会返回null
     * @throws DAOException 当数据库操作失败时抛出
     */
    public List<Book> getAllBooks() {
        return getAllBooks(SortField.getDefault(), SortOrder.getDefault());
    }

    /**
     * 查询所有图书并按指定方式排序
     * 
     * @param sortField 排序字段，为null时使用默认字段
     * @param sortOrder 排序方向，为null时使用默认方向
     * @return 排序后的图书列表，不会返回null
     * @throws DAOException 当数据库操作失败时抛出
     */
    public List<Book> getAllBooks(SortField sortField, SortOrder sortOrder) {
        List<Book> books = new ArrayList<>();
        
        SortField actualSortField = sortField != null ? sortField : SortField.getDefault();
        SortOrder actualSortOrder = sortOrder != null ? sortOrder : SortOrder.getDefault();
        
        String sql = SQL_SELECT_ALL + " ORDER BY " + actualSortField.getFieldName() + " " + actualSortOrder.getOrder();
        
        try (Connection conn = DBUtil.getConnection();
             Statement stmt = conn.createStatement();
             ResultSet rs = stmt.executeQuery(sql)) {
            
            while (rs.next()) {
                books.add(mapResultSetToBook(rs));
            }
        } catch (SQLException e) {
            throw new DAOException("查询所有图书失败: " + e.getMessage(), e);
        }
        return books;
    }

    /**
     * 统计所有图书数量
     * 
     * @return 图书总数
     * @throws DAOException 当数据库操作失败时抛出
     */
    public long countAllBooks() {
        try (Connection conn = DBUtil.getConnection();
             Statement stmt = conn.createStatement();
             ResultSet rs = stmt.executeQuery(SQL_COUNT_ALL)) {
            
            if (rs.next()) {
                return rs.getLong(1);
            }
        } catch (SQLException e) {
            throw new DAOException("统计图书数量失败: " + e.getMessage(), e);
        }
        return 0;
    }

    /**
     * 分页查询图书
     * 默认按ID升序排列
     * 
     * @param pageNum 页码（从1开始），为0或负数时自动修正为1
     * @param pageSize 每页记录数，必须大于0且不超过最大限制
     * @return 分页结果对象，包含当前页数据和分页信息
     * @throws DAOException 当数据库操作失败时抛出
     */
    public Page<Book> getBooksByPage(int pageNum, int pageSize) {
        return getBooksByPage(pageNum, pageSize, SortField.getDefault(), SortOrder.getDefault());
    }

    /**
     * 分页查询图书（支持排序）
     * 使用枚举类保证排序字段和方向的安全性，防止SQL注入
     * 
     * @param pageNum 页码（从1开始），为0或负数时自动修正为1
     * @param pageSize 每页记录数，必须大于0且不超过最大限制
     * @param sortField 排序字段，为null时使用默认字段
     * @param sortOrder 排序方向，为null时使用默认方向
     * @return 分页结果对象，包含当前页数据和分页信息
     * @throws DAOException 当数据库操作失败时抛出
     */
    public Page<Book> getBooksByPage(int pageNum, int pageSize, SortField sortField, SortOrder sortOrder) {
        Page<Book> page = new Page<>(pageNum, pageSize, sortField, sortOrder);
        long total = countAllBooks();
        page.setTotal(total);
        
        if (total == 0) {
            page.setData(new ArrayList<>());
            return page;
        }
        
        List<Book> books = new ArrayList<>();
        
        String sql = SQL_SELECT_ALL + " ORDER BY " + page.getOrderByClause() + " LIMIT ?, ?";
        
        try (Connection conn = DBUtil.getConnection();
             PreparedStatement pstmt = conn.prepareStatement(sql)) {
            
            pstmt.setInt(1, page.getStartRow());
            pstmt.setInt(2, page.getPageSize());
            
            try (ResultSet rs = pstmt.executeQuery()) {
                while (rs.next()) {
                    books.add(mapResultSetToBook(rs));
                }
            }
        } catch (SQLException e) {
            throw new DAOException("分页查询图书失败: " + e.getMessage(), e);
        }
        
        page.setData(books);
        return page;
    }

    /**
     * 更新图书信息
     * 根据ID更新图书的所有字段
     * 
     * @param book 图书对象，不能为null，且ID必须大于0
     * @throws IllegalArgumentException 当book为null或ID <= 0时抛出
     * @throws DAOException 当数据库操作失败时抛出
     */
    public void updateBook(Book book) {
        if (book == null) {
            throw new IllegalArgumentException("图书对象不能为null");
        }
        if (book.getId() <= 0) {
            throw new IllegalArgumentException("图书ID必须大于0");
        }
        validateBook(book);
        
        try (Connection conn = DBUtil.getConnection();
             PreparedStatement pstmt = conn.prepareStatement(SQL_UPDATE_BOOK)) {
            
            setBookParameters(pstmt, book);
            pstmt.setInt(10, book.getId());
            
            int affectedRows = pstmt.executeUpdate();
            if (affectedRows == 0) {
                throw new DAOException("更新图书失败，没有找到对应的图书ID: " + book.getId());
            }
        } catch (SQLException e) {
            throw new DAOException("更新图书失败: " + e.getMessage(), e);
        }
    }

    /**
     * 根据ID删除图书
     * 
     * @param id 图书ID，必须大于0
     * @throws IllegalArgumentException 当id <= 0时抛出
     * @throws DAOException 当数据库操作失败时抛出
     */
    public void deleteBook(int id) {
        if (id <= 0) {
            throw new IllegalArgumentException("图书ID必须大于0");
        }
        
        try (Connection conn = DBUtil.getConnection();
             PreparedStatement pstmt = conn.prepareStatement(SQL_DELETE_BOOK)) {
            
            pstmt.setInt(1, id);
            int affectedRows = pstmt.executeUpdate();
            
            if (affectedRows == 0) {
                throw new DAOException("删除图书失败，没有找到对应的图书ID: " + id);
            }
        } catch (SQLException e) {
            throw new DAOException("删除图书失败: " + e.getMessage(), e);
        }
    }

    /**
     * 统计符合搜索条件的图书数量
     * 
     * @param title 书名关键字，为null或空字符串时不筛选
     * @param author 作者关键字，为null或空字符串时不筛选
     * @param category 分类关键字，为null或空字符串时不筛选
     * @return 符合条件的图书数量
     * @throws DAOException 当数据库操作失败时抛出
     */
    public long countSearchBooks(String title, String author, String category) {
        StringBuilder sql = new StringBuilder("SELECT COUNT(*) FROM books WHERE 1=1");
        List<Object> params = buildSearchConditions(sql, title, author, category);
        
        try (Connection conn = DBUtil.getConnection();
             PreparedStatement pstmt = conn.prepareStatement(sql.toString())) {
            
            setParameters(pstmt, params);
            
            try (ResultSet rs = pstmt.executeQuery()) {
                if (rs.next()) {
                    return rs.getLong(1);
                }
            }
        } catch (SQLException e) {
            throw new DAOException("统计搜索结果失败: " + e.getMessage(), e);
        }
        return 0;
    }

    /**
     * 条件搜索并分页查询图书
     * 默认按ID升序排列
     * 
     * @param title 书名关键字，为null或空字符串时不筛选
     * @param author 作者关键字，为null或空字符串时不筛选
     * @param category 分类关键字，为null或空字符串时不筛选
     * @param pageNum 页码（从1开始）
     * @param pageSize 每页记录数
     * @return 分页结果对象
     * @throws DAOException 当数据库操作失败时抛出
     */
    public Page<Book> searchBooksByPage(String title, String author, String category, int pageNum, int pageSize) {
        return searchBooksByPage(title, author, category, pageNum, pageSize, 
                SortField.getDefault(), SortOrder.getDefault());
    }

    /**
     * 条件搜索并分页查询图书（支持排序）
     * 使用枚举类保证排序字段和方向的安全性，防止SQL注入
     * 
     * @param title 书名关键字，为null或空字符串时不筛选
     * @param author 作者关键字，为null或空字符串时不筛选
     * @param category 分类关键字，为null或空字符串时不筛选
     * @param pageNum 页码（从1开始）
     * @param pageSize 每页记录数
     * @param sortField 排序字段
     * @param sortOrder 排序方向
     * @return 分页结果对象
     * @throws DAOException 当数据库操作失败时抛出
     */
    public Page<Book> searchBooksByPage(String title, String author, String category, 
            int pageNum, int pageSize, SortField sortField, SortOrder sortOrder) {
        
        Page<Book> page = new Page<>(pageNum, pageSize, sortField, sortOrder);
        long total = countSearchBooks(title, author, category);
        page.setTotal(total);
        
        if (total == 0) {
            page.setData(new ArrayList<>());
            return page;
        }
        
        StringBuilder sql = new StringBuilder("SELECT * FROM books WHERE 1=1");
        List<Object> params = buildSearchConditions(sql, title, author, category);
        sql.append(" ORDER BY ").append(page.getOrderByClause()).append(" LIMIT ?, ?");
        
        List<Book> books = new ArrayList<>();
        
        try (Connection conn = DBUtil.getConnection();
             PreparedStatement pstmt = conn.prepareStatement(sql.toString())) {
            
            setParameters(pstmt, params);
            pstmt.setInt(params.size() + 1, page.getStartRow());
            pstmt.setInt(params.size() + 2, page.getPageSize());
            
            try (ResultSet rs = pstmt.executeQuery()) {
                while (rs.next()) {
                    books.add(mapResultSetToBook(rs));
                }
            }
        } catch (SQLException e) {
            throw new DAOException("分页搜索图书失败: " + e.getMessage(), e);
        }
        
        page.setData(books);
        return page;
    }

    /**
     * 条件搜索图书（不分页）
     * 默认按ID升序排列
     * 
     * @param title 书名关键字
     * @param author 作者关键字
     * @param category 分类关键字
     * @return 符合条件的图书列表
     * @throws DAOException 当数据库操作失败时抛出
     */
    public List<Book> searchBooks(String title, String author, String category) {
        return searchBooks(title, author, category, SortField.getDefault(), SortOrder.getDefault());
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
     * @throws DAOException 当数据库操作失败时抛出
     */
    public List<Book> searchBooks(String title, String author, String category, 
            SortField sortField, SortOrder sortOrder) {
        
        SortField actualSortField = sortField != null ? sortField : SortField.getDefault();
        SortOrder actualSortOrder = sortOrder != null ? sortOrder : SortOrder.getDefault();
        
        StringBuilder sql = new StringBuilder("SELECT * FROM books WHERE 1=1");
        List<Object> params = buildSearchConditions(sql, title, author, category);
        sql.append(" ORDER BY ").append(actualSortField.getFieldName()).append(" ").append(actualSortOrder.getOrder());
        
        List<Book> books = new ArrayList<>();
        
        try (Connection conn = DBUtil.getConnection();
             PreparedStatement pstmt = conn.prepareStatement(sql.toString())) {
            
            setParameters(pstmt, params);
            
            try (ResultSet rs = pstmt.executeQuery()) {
                while (rs.next()) {
                    books.add(mapResultSetToBook(rs));
                }
            }
        } catch (SQLException e) {
            throw new DAOException("搜索图书失败: " + e.getMessage(), e);
        }
        return books;
    }

    /**
     * 构建搜索条件
     * 根据传入的关键字，动态构建SQL的WHERE子句
     * 
     * @param sql StringBuilder对象，用于拼接SQL
     * @param title 书名关键字
     * @param author 作者关键字
     * @param category 分类关键字
     * @return 参数列表，用于PreparedStatement的参数绑定
     */
    private List<Object> buildSearchConditions(StringBuilder sql, String title, String author, String category) {
        List<Object> params = new ArrayList<>();
        
        if (title != null && !title.trim().isEmpty()) {
            sql.append(" AND title LIKE ?");
            params.add("%" + title.trim() + "%");
        }
        if (author != null && !author.trim().isEmpty()) {
            sql.append(" AND author LIKE ?");
            params.add("%" + author.trim() + "%");
        }
        if (category != null && !category.trim().isEmpty()) {
            sql.append(" AND category LIKE ?");
            params.add("%" + category.trim() + "%");
        }
        
        return params;
    }

    /**
     * 批量设置PreparedStatement的参数
     * 
     * @param pstmt PreparedStatement对象
     * @param params 参数列表
     * @throws SQLException 当参数绑定失败时抛出
     */
    private void setParameters(PreparedStatement pstmt, List<Object> params) throws SQLException {
        for (int i = 0; i < params.size(); i++) {
            pstmt.setObject(i + 1, params.get(i));
        }
    }

    /**
     * 验证图书对象的必填字段
     * 检查内容包括：非空、长度限制、数值范围
     * 
     * @param book 图书对象
     * @throws IllegalArgumentException 当验证失败时抛出
     */
    private void validateBook(Book book) {
        if (book == null) {
            throw new IllegalArgumentException("图书对象不能为null");
        }
        if (book.getTitle() == null || book.getTitle().trim().isEmpty()) {
            throw new IllegalArgumentException("书名不能为空");
        }
        if (book.getTitle().length() > 255) {
            throw new IllegalArgumentException("书名长度不能超过255个字符");
        }
        if (book.getAuthor() == null || book.getAuthor().trim().isEmpty()) {
            throw new IllegalArgumentException("作者不能为空");
        }
        if (book.getAuthor().length() > 255) {
            throw new IllegalArgumentException("作者长度不能超过255个字符");
        }
        if (book.getCategory() == null || book.getCategory().trim().isEmpty()) {
            throw new IllegalArgumentException("分类不能为空");
        }
        if (book.getCategory().length() > 100) {
            throw new IllegalArgumentException("分类长度不能超过100个字符");
        }
        if (book.getPrice() < 0) {
            throw new IllegalArgumentException("价格不能为负数");
        }
        if (book.getStock() < 0) {
            throw new IllegalArgumentException("库存不能为负数");
        }
    }

    /**
     * 设置图书参数到PreparedStatement
     * 
     * @param pstmt PreparedStatement对象
     * @param book 图书对象
     * @throws SQLException 当参数绑定失败时抛出
     */
    private void setBookParameters(PreparedStatement pstmt, Book book) throws SQLException {
        pstmt.setString(1, book.getTitle().trim());
        pstmt.setString(2, book.getAuthor().trim());
        pstmt.setString(3, book.getCategory().trim());
        pstmt.setString(4, book.getIsbn() != null ? book.getIsbn().trim() : null);
        pstmt.setString(5, book.getPublisher() != null ? book.getPublisher().trim() : null);
        pstmt.setDate(6, book.getPublishDate() != null ? new java.sql.Date(book.getPublishDate().getTime()) : null);
        pstmt.setDouble(7, book.getPrice());
        pstmt.setInt(8, book.getStock());
        pstmt.setString(9, book.getDescription() != null ? book.getDescription().trim() : null);
    }

    /**
     * 将ResultSet映射为Book对象
     * 
     * @param rs 结果集对象
     * @return 映射后的Book对象
     * @throws SQLException 当读取结果集失败时抛出
     */
    private Book mapResultSetToBook(ResultSet rs) throws SQLException {
        Book book = new Book();
        book.setId(rs.getInt("id"));
        book.setTitle(rs.getString("title"));
        book.setAuthor(rs.getString("author"));
        book.setCategory(rs.getString("category"));
        book.setIsbn(rs.getString("isbn"));
        book.setPublisher(rs.getString("publisher"));
        book.setPublishDate(rs.getDate("publish_date"));
        book.setPrice(rs.getDouble("price"));
        book.setStock(rs.getInt("stock"));
        book.setDescription(rs.getString("description"));
        return book;
    }

    /**
     * 数据访问异常类
     * 用于封装数据库操作相关的异常
     */
    public static class DAOException extends RuntimeException {
        
        private static final long serialVersionUID = 1L;

        public DAOException(String message) {
            super(message);
        }

        public DAOException(String message, Throwable cause) {
            super(message, cause);
        }
    }
}
