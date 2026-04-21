package com.example.library;

import com.example.library.dao.BookDAO;
import com.example.library.model.Book;
import com.example.library.model.Page;
import com.example.library.service.BookService;
import com.example.library.util.DBInit;
import com.example.library.util.DBUtil;
import org.junit.BeforeClass;
import org.junit.Test;

import java.text.SimpleDateFormat;
import java.util.Date;
import java.util.List;

import static org.junit.Assert.*;

public class BookTest {
    private static BookService bookService;
    private static boolean isDatabaseAvailable;

    @BeforeClass
    public static void init() {
        isDatabaseAvailable = DBUtil.isConnectionAvailable();
        if (isDatabaseAvailable) {
            DBInit.init();
            bookService = new BookService();
        } else {
            System.out.println("数据库连接不可用，跳过所有测试");
        }
    }

    @Test
    public void testAddBook() {
        if (!isDatabaseAvailable) {
            System.out.println("数据库连接不可用，跳过testAddBook测试");
            return;
        }
        
        Book book = createTestBook("测试图书-新增", "测试作者", "测试分类");
        
        bookService.addBook(book);
        assertTrue("图书ID应该大于0", book.getId() > 0);
        
        Book foundBook = bookService.getBookById(book.getId());
        assertNotNull("应该能查询到新增的图书", foundBook);
        assertEquals("书名应该匹配", "测试图书-新增", foundBook.getTitle());
    }

    @Test
    public void testAddBookWithInvalidData() {
        if (!isDatabaseAvailable) {
            System.out.println("数据库连接不可用，跳过testAddBookWithInvalidData测试");
            return;
        }
        
        assertThrows(IllegalArgumentException.class, () -> {
            bookService.addBook(null);
        });
        
        assertThrows(IllegalArgumentException.class, () -> {
            Book book = new Book();
            book.setTitle(null);
            book.setAuthor("作者");
            book.setCategory("分类");
            bookService.addBook(book);
        });
        
        assertThrows(IllegalArgumentException.class, () -> {
            Book book = new Book();
            book.setTitle("书名");
            book.setAuthor("   ");
            book.setCategory("分类");
            bookService.addBook(book);
        });
        
        assertThrows(IllegalArgumentException.class, () -> {
            Book book = new Book();
            book.setTitle("书名");
            book.setAuthor("作者");
            book.setCategory("分类");
            book.setPrice(-100);
            bookService.addBook(book);
        });
        
        assertThrows(IllegalArgumentException.class, () -> {
            Book book = new Book();
            book.setTitle("书名");
            book.setAuthor("作者");
            book.setCategory("分类");
            book.setStock(-10);
            bookService.addBook(book);
        });
    }

    @Test
    public void testGetBookById() {
        if (!isDatabaseAvailable) {
            System.out.println("数据库连接不可用，跳过testGetBookById测试");
            return;
        }
        
        long total = bookService.countAllBooks();
        assertTrue("应该至少有1本图书", total >= 1);
        
        Book book = bookService.getBookById(1);
        assertNotNull("应该能查询到ID为1的图书", book);
        assertEquals("图书ID应该为1", 1, book.getId());
    }

    @Test
    public void testGetBookByIdWithInvalidId() {
        if (!isDatabaseAvailable) {
            System.out.println("数据库连接不可用，跳过testGetBookByIdWithInvalidId测试");
            return;
        }
        
        assertThrows(IllegalArgumentException.class, () -> {
            bookService.getBookById(0);
        });
        
        assertThrows(IllegalArgumentException.class, () -> {
            bookService.getBookById(-1);
        });
        
        assertThrows(BookDAO.DAOException.class, () -> {
            bookService.getBookById(999999);
        });
    }

    @Test
    public void testUpdateBook() {
        if (!isDatabaseAvailable) {
            System.out.println("数据库连接不可用，跳过testUpdateBook测试");
            return;
        }
        
        Book book = createTestBook("待更新图书", "原作者", "原分类");
        bookService.addBook(book);
        
        book.setTitle("已更新图书");
        book.setAuthor("新作者");
        book.setCategory("新分类");
        book.setPrice(99.99);
        bookService.updateBook(book);
        
        Book updatedBook = bookService.getBookById(book.getId());
        assertEquals("书名应该已更新", "已更新图书", updatedBook.getTitle());
        assertEquals("作者应该已更新", "新作者", updatedBook.getAuthor());
        assertEquals("分类应该已更新", "新分类", updatedBook.getCategory());
        assertEquals("价格应该已更新", 99.99, updatedBook.getPrice(), 0.01);
    }

    @Test
    public void testUpdateBookWithInvalidData() {
        if (!isDatabaseAvailable) {
            System.out.println("数据库连接不可用，跳过testUpdateBookWithInvalidData测试");
            return;
        }
        
        assertThrows(IllegalArgumentException.class, () -> {
            bookService.updateBook(null);
        });
        
        assertThrows(IllegalArgumentException.class, () -> {
            Book book = new Book();
            book.setId(0);
            bookService.updateBook(book);
        });
        
        assertThrows(IllegalArgumentException.class, () -> {
            Book book = new Book();
            book.setId(1);
            book.setTitle("   ");
            book.setAuthor("作者");
            book.setCategory("分类");
            bookService.updateBook(book);
        });
    }

    @Test
    public void testDeleteBook() {
        if (!isDatabaseAvailable) {
            System.out.println("数据库连接不可用，跳过testDeleteBook测试");
            return;
        }
        
        Book book = createTestBook("待删除图书", "测试作者", "测试分类");
        bookService.addBook(book);
        int bookId = book.getId();
        
        Book foundBook = bookService.getBookById(bookId);
        assertNotNull("删除前应该能找到图书", foundBook);
        
        bookService.deleteBook(bookId);
        
        assertThrows(BookDAO.DAOException.class, () -> {
            bookService.getBookById(bookId);
        });
    }

    @Test
    public void testDeleteBookWithInvalidId() {
        if (!isDatabaseAvailable) {
            System.out.println("数据库连接不可用，跳过testDeleteBookWithInvalidId测试");
            return;
        }
        
        assertThrows(IllegalArgumentException.class, () -> {
            bookService.deleteBook(0);
        });
        
        assertThrows(IllegalArgumentException.class, () -> {
            bookService.deleteBook(-1);
        });
        
        assertThrows(BookDAO.DAOException.class, () -> {
            bookService.deleteBook(999999);
        });
    }

    @Test
    public void testSearchBooks() {
        if (!isDatabaseAvailable) {
            System.out.println("数据库连接不可用，跳过testSearchBooks测试");
            return;
        }
        
        List<Book> booksByTitle = bookService.searchBooks("Java", null, null);
        assertFalse("按书名搜索应该有结果", booksByTitle.isEmpty());
        
        List<Book> booksByAuthor = bookService.searchBooks(null, "Horstmann", null);
        assertFalse("按作者搜索应该有结果", booksByAuthor.isEmpty());
        
        List<Book> booksByCategory = bookService.searchBooks(null, null, "编程");
        assertFalse("按分类搜索应该有结果", booksByCategory.isEmpty());
        
        List<Book> booksByCombination = bookService.searchBooks("Java", "Horstmann", "编程");
        assertFalse("组合搜索应该有结果", booksByCombination.isEmpty());
    }

    @Test
    public void testSearchBooksWithEmptyConditions() {
        if (!isDatabaseAvailable) {
            System.out.println("数据库连接不可用，跳过testSearchBooksWithEmptyConditions测试");
            return;
        }
        
        List<Book> allBooks = bookService.searchBooks("", "", "");
        assertEquals("空条件应该返回所有图书", bookService.countAllBooks(), allBooks.size());
        
        List<Book> nullBooks = bookService.searchBooks(null, null, null);
        assertEquals("null条件应该返回所有图书", bookService.countAllBooks(), nullBooks.size());
    }

    @Test
    public void testGetBooksByPage() {
        if (!isDatabaseAvailable) {
            System.out.println("数据库连接不可用，跳过testGetBooksByPage测试");
            return;
        }
        
        long total = bookService.countAllBooks();
        assertTrue("应该有足够的测试数据", total >= 5);
        
        Page<Book> page1 = bookService.getBooksByPage(1, 5);
        assertEquals("第1页应该正确", 1, page1.getPageNum());
        assertEquals("每页大小应该正确", 5, page1.getPageSize());
        assertEquals("总数应该正确", total, page1.getTotal());
        assertTrue("应该是第一页", page1.isFirstPage());
        assertFalse("不应该有上一页", page1.hasPrevious());
        
        if (total > 5) {
            assertTrue("应该有下一页", page1.hasNext());
            assertFalse("不应该是最后一页", page1.isLastPage());
        }
        
        assertEquals("数据数量应该等于每页大小", 5, page1.getData().size());
    }

    @Test
    public void testGetBooksByPageWithInvalidPageNum() {
        if (!isDatabaseAvailable) {
            System.out.println("数据库连接不可用，跳过testGetBooksByPageWithInvalidPageNum测试");
            return;
        }
        
        Page<Book> pageWithZero = bookService.getBooksByPage(0, 5);
        assertEquals("无效页码应该默认使用第1页", 1, pageWithZero.getPageNum());
        
        Page<Book> pageWithNegative = bookService.getBooksByPage(-1, 5);
        assertEquals("负数页码应该默认使用第1页", 1, pageWithNegative.getPageNum());
        
        Page<Book> pageWithZeroSize = bookService.getBooksByPage(1, 0);
        assertEquals("无效页大小应该使用默认值", 10, pageWithZeroSize.getPageSize());
        
        Page<Book> pageWithNegativeSize = bookService.getBooksByPage(1, -5);
        assertEquals("负数页大小应该使用默认值", 10, pageWithNegativeSize.getPageSize());
    }

    @Test
    public void testSearchBooksByPage() {
        if (!isDatabaseAvailable) {
            System.out.println("数据库连接不可用，跳过testSearchBooksByPage测试");
            return;
        }
        
        Page<Book> page = bookService.searchBooksByPage("Java", null, null, 1, 5);
        
        assertTrue("搜索结果应该有数据", page.getTotal() > 0);
        assertEquals("页码应该正确", 1, page.getPageNum());
        assertEquals("每页大小应该正确", 5, page.getPageSize());
        assertNotNull("数据列表不应为null", page.getData());
        
        for (Book book : page.getData()) {
            assertTrue("书名应该包含Java", book.getTitle().contains("Java"));
        }
    }

    @Test
    public void testPaginationNavigation() {
        if (!isDatabaseAvailable) {
            System.out.println("数据库连接不可用，跳过testPaginationNavigation测试");
            return;
        }
        
        long total = bookService.countAllBooks();
        int pageSize = 3;
        int totalPages = (int) Math.ceil((double) total / pageSize);
        
        if (totalPages < 2) {
            System.out.println("数据量不足，跳过分页导航测试");
            return;
        }
        
        Page<Book> page1 = bookService.getBooksByPage(1, pageSize);
        assertTrue("第1页应该是第一页", page1.isFirstPage());
        assertFalse("第1页不应该是最后一页", page1.isLastPage());
        assertFalse("第1页不应该有上一页", page1.hasPrevious());
        assertTrue("第1页应该有下一页", page1.hasNext());
        
        Page<Book> lastPage = bookService.getBooksByPage(totalPages, pageSize);
        assertFalse("最后一页不应该是第一页", lastPage.isFirstPage());
        assertTrue("最后一页应该是最后一页", lastPage.isLastPage());
        assertTrue("最后一页应该有上一页", lastPage.hasPrevious());
        assertFalse("最后一页不应该有下一页", lastPage.hasNext());
        
        if (totalPages >= 3) {
            Page<Book> middlePage = bookService.getBooksByPage(2, pageSize);
            assertFalse("中间页不应该是第一页", middlePage.isFirstPage());
            assertFalse("中间页不应该是最后一页", middlePage.isLastPage());
            assertTrue("中间页应该有上一页", middlePage.hasPrevious());
            assertTrue("中间页应该有下一页", middlePage.hasNext());
        }
    }

    @Test
    public void testCountAllBooks() {
        if (!isDatabaseAvailable) {
            System.out.println("数据库连接不可用，跳过testCountAllBooks测试");
            return;
        }
        
        long count = bookService.countAllBooks();
        assertTrue("图书数量应该大于0", count > 0);
        
        List<Book> allBooks = bookService.getAllBooks();
        assertEquals("countAllBooks应该和getAllBooks数量一致", allBooks.size(), count);
    }

    @Test
    public void testCountSearchBooks() {
        if (!isDatabaseAvailable) {
            System.out.println("数据库连接不可用，跳过testCountSearchBooks测试");
            return;
        }
        
        long searchCount = bookService.countSearchBooks("Java", null, null);
        List<Book> searchResults = bookService.searchBooks("Java", null, null);
        
        assertEquals("countSearchBooks应该和searchBooks数量一致", searchResults.size(), searchCount);
    }

    private Book createTestBook(String title, String author, String category) {
        Book book = new Book();
        book.setTitle(title);
        book.setAuthor(author);
        book.setCategory(category);
        book.setIsbn("978" + System.currentTimeMillis() % 1000000000);
        book.setPublisher("测试出版社");
        try {
            book.setPublishDate(new SimpleDateFormat("yyyy-MM-dd").parse("2024-01-01"));
        } catch (Exception e) {
            book.setPublishDate(new Date());
        }
        book.setPrice(59.99);
        book.setStock(10);
        book.setDescription("测试图书描述");
        return book;
    }
}
