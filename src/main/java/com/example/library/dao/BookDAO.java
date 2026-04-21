package com.example.library.dao;

import com.example.library.model.Book;
import com.example.library.model.Page;
import com.example.library.util.DBUtil;

import java.sql.*;
import java.util.ArrayList;
import java.util.List;

public class BookDAO {

    private static final String SQL_INSERT_BOOK = 
        "INSERT INTO books (title, author, category, isbn, publisher, publish_date, price, stock, description) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)";
    
    private static final String SQL_SELECT_BY_ID = 
        "SELECT * FROM books WHERE id = ?";
    
    private static final String SQL_SELECT_ALL = 
        "SELECT * FROM books ORDER BY id";
    
    private static final String SQL_COUNT_ALL = 
        "SELECT COUNT(*) FROM books";
    
    private static final String SQL_UPDATE_BOOK = 
        "UPDATE books SET title = ?, author = ?, category = ?, isbn = ?, publisher = ?, publish_date = ?, price = ?, stock = ?, description = ? WHERE id = ?";
    
    private static final String SQL_DELETE_BOOK = 
        "DELETE FROM books WHERE id = ?";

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

    public List<Book> getAllBooks() {
        List<Book> books = new ArrayList<>();
        
        try (Connection conn = DBUtil.getConnection();
             Statement stmt = conn.createStatement();
             ResultSet rs = stmt.executeQuery(SQL_SELECT_ALL)) {
            
            while (rs.next()) {
                books.add(mapResultSetToBook(rs));
            }
        } catch (SQLException e) {
            throw new DAOException("查询所有图书失败: " + e.getMessage(), e);
        }
        return books;
    }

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

    public Page<Book> getBooksByPage(int pageNum, int pageSize) {
        Page<Book> page = new Page<>(pageNum, pageSize);
        long total = countAllBooks();
        page.setTotal(total);
        
        if (total == 0) {
            page.setData(new ArrayList<>());
            return page;
        }
        
        List<Book> books = new ArrayList<>();
        String sql = SQL_SELECT_ALL + " LIMIT ?, ?";
        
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

    public Page<Book> searchBooksByPage(String title, String author, String category, int pageNum, int pageSize) {
        Page<Book> page = new Page<>(pageNum, pageSize);
        long total = countSearchBooks(title, author, category);
        page.setTotal(total);
        
        if (total == 0) {
            page.setData(new ArrayList<>());
            return page;
        }
        
        StringBuilder sql = new StringBuilder("SELECT * FROM books WHERE 1=1");
        List<Object> params = buildSearchConditions(sql, title, author, category);
        sql.append(" ORDER BY id LIMIT ?, ?");
        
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

    public List<Book> searchBooks(String title, String author, String category) {
        StringBuilder sql = new StringBuilder("SELECT * FROM books WHERE 1=1");
        List<Object> params = buildSearchConditions(sql, title, author, category);
        sql.append(" ORDER BY id");
        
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

    private void setParameters(PreparedStatement pstmt, List<Object> params) throws SQLException {
        for (int i = 0; i < params.size(); i++) {
            pstmt.setObject(i + 1, params.get(i));
        }
    }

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

    public static class DAOException extends RuntimeException {
        public DAOException(String message) {
            super(message);
        }

        public DAOException(String message, Throwable cause) {
            super(message, cause);
        }
    }
}
