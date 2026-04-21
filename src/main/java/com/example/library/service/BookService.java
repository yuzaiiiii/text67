package com.example.library.service;

import com.example.library.dao.BookDAO;
import com.example.library.model.Book;
import com.example.library.model.Page;

import java.util.List;

public class BookService {
    private final BookDAO bookDAO = new BookDAO();

    public void addBook(Book book) {
        if (book == null) {
            throw new IllegalArgumentException("图书对象不能为null");
        }
        bookDAO.addBook(book);
    }

    public Book getBookById(int id) {
        if (id <= 0) {
            throw new IllegalArgumentException("图书ID必须大于0");
        }
        return bookDAO.getBookById(id);
    }

    public List<Book> getAllBooks() {
        return bookDAO.getAllBooks();
    }

    public long countAllBooks() {
        return bookDAO.countAllBooks();
    }

    public Page<Book> getBooksByPage(int pageNum, int pageSize) {
        if (pageNum <= 0) {
            pageNum = 1;
        }
        if (pageSize <= 0) {
            pageSize = 10;
        }
        return bookDAO.getBooksByPage(pageNum, pageSize);
    }

    public void updateBook(Book book) {
        if (book == null) {
            throw new IllegalArgumentException("图书对象不能为null");
        }
        if (book.getId() <= 0) {
            throw new IllegalArgumentException("图书ID必须大于0");
        }
        bookDAO.updateBook(book);
    }

    public void deleteBook(int id) {
        if (id <= 0) {
            throw new IllegalArgumentException("图书ID必须大于0");
        }
        bookDAO.deleteBook(id);
    }

    public List<Book> searchBooks(String title, String author, String category) {
        return bookDAO.searchBooks(
            trimToNull(title), 
            trimToNull(author), 
            trimToNull(category)
        );
    }

    public long countSearchBooks(String title, String author, String category) {
        return bookDAO.countSearchBooks(
            trimToNull(title), 
            trimToNull(author), 
            trimToNull(category)
        );
    }

    public Page<Book> searchBooksByPage(String title, String author, String category, int pageNum, int pageSize) {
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

    private String trimToNull(String str) {
        if (str == null) {
            return null;
        }
        String trimmed = str.trim();
        return trimmed.isEmpty() ? null : trimmed;
    }
}
