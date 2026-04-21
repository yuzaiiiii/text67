package com.example.library.service;

import com.example.library.dao.BookDAO;
import com.example.library.model.Book;

import java.util.List;

public class BookService {
    private BookDAO bookDAO = new BookDAO();

    // 添加图书
    public void addBook(Book book) {
        bookDAO.addBook(book);
    }

    // 根据ID查询图书
    public Book getBookById(int id) {
        return bookDAO.getBookById(id);
    }

    // 查询所有图书
    public List<Book> getAllBooks() {
        return bookDAO.getAllBooks();
    }

    // 更新图书信息
    public void updateBook(Book book) {
        bookDAO.updateBook(book);
    }

    // 删除图书
    public void deleteBook(int id) {
        bookDAO.deleteBook(id);
    }

    // 按条件筛选图书
    public List<Book> searchBooks(String title, String author, String category) {
        return bookDAO.searchBooks(title, author, category);
    }
}