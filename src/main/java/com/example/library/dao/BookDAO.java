package com.example.library.dao;

import com.example.library.model.Book;
import com.example.library.util.DBUtil;

import java.sql.*;
import java.util.ArrayList;
import java.util.List;

public class BookDAO {
    // 添加图书
    public void addBook(Book book) {
        Connection connection = null;
        PreparedStatement preparedStatement = null;

        try {
            connection = DBUtil.getConnection();
            String sql = "INSERT INTO books (title, author, category, isbn, publisher, publish_date, price, stock, description) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)";
            preparedStatement = connection.prepareStatement(sql);
            preparedStatement.setString(1, book.getTitle());
            preparedStatement.setString(2, book.getAuthor());
            preparedStatement.setString(3, book.getCategory());
            preparedStatement.setString(4, book.getIsbn());
            preparedStatement.setString(5, book.getPublisher());
            preparedStatement.setDate(6, book.getPublishDate() != null ? new java.sql.Date(book.getPublishDate().getTime()) : null);
            preparedStatement.setDouble(7, book.getPrice());
            preparedStatement.setInt(8, book.getStock());
            preparedStatement.setString(9, book.getDescription());
            preparedStatement.executeUpdate();
        } catch (SQLException e) {
            e.printStackTrace();
        } finally {
            if (preparedStatement != null) {
                try {
                    preparedStatement.close();
                } catch (SQLException e) {
                    e.printStackTrace();
                }
            }
            DBUtil.closeConnection(connection);
        }
    }

    // 根据ID查询图书
    public Book getBookById(int id) {
        Connection connection = null;
        PreparedStatement preparedStatement = null;
        ResultSet resultSet = null;
        Book book = null;

        try {
            connection = DBUtil.getConnection();
            String sql = "SELECT * FROM books WHERE id = ?";
            preparedStatement = connection.prepareStatement(sql);
            preparedStatement.setInt(1, id);
            resultSet = preparedStatement.executeQuery();
            if (resultSet.next()) {
                book = new Book();
                book.setId(resultSet.getInt("id"));
                book.setTitle(resultSet.getString("title"));
                book.setAuthor(resultSet.getString("author"));
                book.setCategory(resultSet.getString("category"));
                book.setIsbn(resultSet.getString("isbn"));
                book.setPublisher(resultSet.getString("publisher"));
                book.setPublishDate(resultSet.getDate("publish_date"));
                book.setPrice(resultSet.getDouble("price"));
                book.setStock(resultSet.getInt("stock"));
                book.setDescription(resultSet.getString("description"));
            }
        } catch (SQLException e) {
            e.printStackTrace();
        } finally {
            if (resultSet != null) {
                try {
                    resultSet.close();
                } catch (SQLException e) {
                    e.printStackTrace();
                }
            }
            if (preparedStatement != null) {
                try {
                    preparedStatement.close();
                } catch (SQLException e) {
                    e.printStackTrace();
                }
            }
            DBUtil.closeConnection(connection);
        }
        return book;
    }

    // 查询所有图书
    public List<Book> getAllBooks() {
        Connection connection = null;
        Statement statement = null;
        ResultSet resultSet = null;
        List<Book> books = new ArrayList<>();

        try {
            connection = DBUtil.getConnection();
            statement = connection.createStatement();
            String sql = "SELECT * FROM books";
            resultSet = statement.executeQuery(sql);
            while (resultSet.next()) {
                Book book = new Book();
                book.setId(resultSet.getInt("id"));
                book.setTitle(resultSet.getString("title"));
                book.setAuthor(resultSet.getString("author"));
                book.setCategory(resultSet.getString("category"));
                book.setIsbn(resultSet.getString("isbn"));
                book.setPublisher(resultSet.getString("publisher"));
                book.setPublishDate(resultSet.getDate("publish_date"));
                book.setPrice(resultSet.getDouble("price"));
                book.setStock(resultSet.getInt("stock"));
                book.setDescription(resultSet.getString("description"));
                books.add(book);
            }
        } catch (SQLException e) {
            e.printStackTrace();
        } finally {
            if (resultSet != null) {
                try {
                    resultSet.close();
                } catch (SQLException e) {
                    e.printStackTrace();
                }
            }
            if (statement != null) {
                try {
                    statement.close();
                } catch (SQLException e) {
                    e.printStackTrace();
                }
            }
            DBUtil.closeConnection(connection);
        }
        return books;
    }

    // 更新图书信息
    public void updateBook(Book book) {
        Connection connection = null;
        PreparedStatement preparedStatement = null;

        try {
            connection = DBUtil.getConnection();
            String sql = "UPDATE books SET title = ?, author = ?, category = ?, isbn = ?, publisher = ?, publish_date = ?, price = ?, stock = ?, description = ? WHERE id = ?";
            preparedStatement = connection.prepareStatement(sql);
            preparedStatement.setString(1, book.getTitle());
            preparedStatement.setString(2, book.getAuthor());
            preparedStatement.setString(3, book.getCategory());
            preparedStatement.setString(4, book.getIsbn());
            preparedStatement.setString(5, book.getPublisher());
            preparedStatement.setDate(6, book.getPublishDate() != null ? new java.sql.Date(book.getPublishDate().getTime()) : null);
            preparedStatement.setDouble(7, book.getPrice());
            preparedStatement.setInt(8, book.getStock());
            preparedStatement.setString(9, book.getDescription());
            preparedStatement.setInt(10, book.getId());
            preparedStatement.executeUpdate();
        } catch (SQLException e) {
            e.printStackTrace();
        } finally {
            if (preparedStatement != null) {
                try {
                    preparedStatement.close();
                } catch (SQLException e) {
                    e.printStackTrace();
                }
            }
            DBUtil.closeConnection(connection);
        }
    }

    // 删除图书
    public void deleteBook(int id) {
        Connection connection = null;
        PreparedStatement preparedStatement = null;

        try {
            connection = DBUtil.getConnection();
            String sql = "DELETE FROM books WHERE id = ?";
            preparedStatement = connection.prepareStatement(sql);
            preparedStatement.setInt(1, id);
            preparedStatement.executeUpdate();
        } catch (SQLException e) {
            e.printStackTrace();
        } finally {
            if (preparedStatement != null) {
                try {
                    preparedStatement.close();
                } catch (SQLException e) {
                    e.printStackTrace();
                }
            }
            DBUtil.closeConnection(connection);
        }
    }

    // 按条件筛选图书
    public List<Book> searchBooks(String title, String author, String category) {
        Connection connection = null;
        PreparedStatement preparedStatement = null;
        ResultSet resultSet = null;
        List<Book> books = new ArrayList<>();

        try {
            connection = DBUtil.getConnection();
            StringBuilder sql = new StringBuilder("SELECT * FROM books WHERE 1=1");
            List<Object> params = new ArrayList<>();

            if (title != null && !title.isEmpty()) {
                sql.append(" AND title LIKE ?");
                params.add("%" + title + "%");
            }
            if (author != null && !author.isEmpty()) {
                sql.append(" AND author LIKE ?");
                params.add("%" + author + "%");
            }
            if (category != null && !category.isEmpty()) {
                sql.append(" AND category LIKE ?");
                params.add("%" + category + "%");
            }

            preparedStatement = connection.prepareStatement(sql.toString());
            for (int i = 0; i < params.size(); i++) {
                preparedStatement.setObject(i + 1, params.get(i));
            }

            resultSet = preparedStatement.executeQuery();
            while (resultSet.next()) {
                Book book = new Book();
                book.setId(resultSet.getInt("id"));
                book.setTitle(resultSet.getString("title"));
                book.setAuthor(resultSet.getString("author"));
                book.setCategory(resultSet.getString("category"));
                book.setIsbn(resultSet.getString("isbn"));
                book.setPublisher(resultSet.getString("publisher"));
                book.setPublishDate(resultSet.getDate("publish_date"));
                book.setPrice(resultSet.getDouble("price"));
                book.setStock(resultSet.getInt("stock"));
                book.setDescription(resultSet.getString("description"));
                books.add(book);
            }
        } catch (SQLException e) {
            e.printStackTrace();
        } finally {
            if (resultSet != null) {
                try {
                    resultSet.close();
                } catch (SQLException e) {
                    e.printStackTrace();
                }
            }
            if (preparedStatement != null) {
                try {
                    preparedStatement.close();
                } catch (SQLException e) {
                    e.printStackTrace();
                }
            }
            DBUtil.closeConnection(connection);
        }
        return books;
    }
}