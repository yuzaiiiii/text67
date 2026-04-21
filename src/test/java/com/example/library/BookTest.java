package com.example.library;

import com.example.library.model.Book;
import com.example.library.service.BookService;
import com.example.library.util.DBInit;
import com.example.library.util.DBUtil;
import org.junit.BeforeClass;
import org.junit.Test;

import java.util.Date;
import java.util.List;

import static org.junit.Assert.*;

public class BookTest {
    private static BookService bookService;
    private static boolean isDatabaseAvailable;

    @BeforeClass
    public static void init() {
        // 检查数据库连接
        isDatabaseAvailable = DBUtil.isConnectionAvailable();
        if (isDatabaseAvailable) {
            // 初始化数据库
            DBInit.init();
            bookService = new BookService();
        } else {
            System.out.println("数据库连接不可用，跳过测试");
        }
    }

    @Test
    public void testAddBook() {
        if (!isDatabaseAvailable) {
            System.out.println("数据库连接不可用，跳过testAddBook测试");
            return;
        }
        // 创建新图书
        Book book = new Book();
        book.setTitle("测试图书");
        book.setAuthor("测试作者");
        book.setCategory("测试分类");
        book.setIsbn("9787111111111");
        book.setPublisher("测试出版社");
        book.setPublishDate(new Date());
        book.setPrice(59.99);
        book.setStock(10);
        book.setDescription("测试图书描述");

        // 添加图书
        bookService.addBook(book);

        // 查询所有图书，验证新图书是否添加成功
        List<Book> books = bookService.getAllBooks();
        boolean found = false;
        for (Book b : books) {
            if (b.getIsbn().equals("9787111111111")) {
                found = true;
                break;
            }
        }
        assertTrue("图书添加失败", found);
    }

    @Test
    public void testGetBookById() {
        if (!isDatabaseAvailable) {
            System.out.println("数据库连接不可用，跳过testGetBookById测试");
            return;
        }
        // 查询ID为1的图书
        Book book = bookService.getBookById(1);
        assertNotNull("图书查询失败", book);
        assertEquals("图书ID不匹配", 1, book.getId());
    }

    @Test
    public void testUpdateBook() {
        if (!isDatabaseAvailable) {
            System.out.println("数据库连接不可用，跳过testUpdateBook测试");
            return;
        }
        // 查询ID为1的图书
        Book book = bookService.getBookById(1);
        assertNotNull("图书查询失败", book);

        // 修改图书信息
        String oldTitle = book.getTitle();
        book.setTitle(oldTitle + "(更新)");
        bookService.updateBook(book);

        // 重新查询图书，验证更新是否成功
        Book updatedBook = bookService.getBookById(1);
        assertNotNull("图书更新失败", updatedBook);
        assertEquals("图书标题更新失败", oldTitle + "(更新)", updatedBook.getTitle());

        // 恢复原标题
        updatedBook.setTitle(oldTitle);
        bookService.updateBook(updatedBook);
    }

    @Test
    public void testDeleteBook() {
        if (!isDatabaseAvailable) {
            System.out.println("数据库连接不可用，跳过testDeleteBook测试");
            return;
        }
        // 创建新图书用于测试删除
        Book book = new Book();
        book.setTitle("待删除图书");
        book.setAuthor("测试作者");
        book.setCategory("测试分类");
        book.setIsbn("9787111111112");
        book.setPublisher("测试出版社");
        book.setPublishDate(new Date());
        book.setPrice(29.99);
        book.setStock(5);
        book.setDescription("待删除图书描述");

        // 添加图书
        bookService.addBook(book);

        // 查询所有图书，找到新添加的图书ID
        List<Book> books = bookService.getAllBooks();
        int bookId = -1;
        for (Book b : books) {
            if (b.getIsbn().equals("9787111111112")) {
                bookId = b.getId();
                break;
            }
        }
        assertNotEquals("图书添加失败", -1, bookId);

        // 删除图书
        bookService.deleteBook(bookId);

        // 验证图书是否删除成功
        Book deletedBook = bookService.getBookById(bookId);
        assertNull("图书删除失败", deletedBook);
    }

    @Test
    public void testSearchBooks() {
        if (!isDatabaseAvailable) {
            System.out.println("数据库连接不可用，跳过testSearchBooks测试");
            return;
        }
        // 按书名搜索
        List<Book> booksByTitle = bookService.searchBooks("Java", null, null);
        assertFalse("按书名搜索失败", booksByTitle.isEmpty());

        // 按作者搜索
        List<Book> booksByAuthor = bookService.searchBooks(null, "Horstmann", null);
        assertFalse("按作者搜索失败", booksByAuthor.isEmpty());

        // 按分类搜索
        List<Book> booksByCategory = bookService.searchBooks(null, null, "编程");
        assertFalse("按分类搜索失败", booksByCategory.isEmpty());

        // 组合搜索
        List<Book> booksByCombination = bookService.searchBooks("Java", "Horstmann", "编程");
        assertFalse("组合搜索失败", booksByCombination.isEmpty());
    }
}