package com.example.library;

import com.example.library.dao.BookDAO;
import com.example.library.model.Book;
import com.example.library.model.Page;
import com.example.library.model.SortField;
import com.example.library.model.SortOrder;
import com.example.library.service.BookService;
import com.example.library.util.DBInit;
import com.example.library.util.DBUtil;
import org.junit.BeforeClass;
import org.junit.Test;

import java.text.SimpleDateFormat;
import java.util.Date;
import java.util.List;

import static org.junit.Assert.*;

/**
 * 图书管理系统测试类
 * 包含CRUD测试、分页测试、排序测试、边界测试和异常测试
 */
public class BookTest {
    private static BookService bookService;
    private static boolean isDatabaseAvailable;

    /**
     * 测试初始化方法
     * 在所有测试方法执行前执行
     */
    @BeforeClass
    public static void init() {
        isDatabaseAvailable = DBUtil.isConnectionAvailable();
        if (isDatabaseAvailable) {
            DBInit.resetDatabase();
            bookService = new BookService();
        } else {
            System.out.println("数据库连接不可用，跳过所有测试");
        }
    }

    // ==================== CRUD测试 ====================

    /**
     * 测试添加图书功能
     */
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

    /**
     * 测试添加图书时的异常情况
     */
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
        
        assertThrows(IllegalArgumentException.class, () -> {
            Book book = new Book();
            book.setTitle(createLongString(256));
            book.setAuthor("作者");
            book.setCategory("分类");
            bookService.addBook(book);
        });
        
        assertThrows(IllegalArgumentException.class, () -> {
            Book book = new Book();
            book.setTitle("书名");
            book.setAuthor(createLongString(256));
            book.setCategory("分类");
            bookService.addBook(book);
        });
        
        assertThrows(IllegalArgumentException.class, () -> {
            Book book = new Book();
            book.setTitle("书名");
            book.setAuthor("作者");
            book.setCategory(createLongString(101));
            bookService.addBook(book);
        });
    }

    /**
     * 测试根据ID查询图书
     */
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

    /**
     * 测试根据ID查询图书的异常情况
     */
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
        
        assertThrows(IllegalArgumentException.class, () -> {
            bookService.getBookById(Integer.MIN_VALUE);
        });
    }

    /**
     * 测试更新图书
     */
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

    /**
     * 测试更新图书的异常情况
     */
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
            book.setId(-1);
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

    /**
     * 测试删除图书
     */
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

    /**
     * 测试删除图书的异常情况
     */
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
        
        assertThrows(IllegalArgumentException.class, () -> {
            bookService.deleteBook(Integer.MIN_VALUE);
        });
    }

    /**
     * 测试条件搜索
     */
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

    /**
     * 测试空条件搜索
     */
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
        
        List<Book> spaceBooks = bookService.searchBooks("   ", "   ", "   ");
        assertEquals("空格条件应该返回所有图书", bookService.countAllBooks(), spaceBooks.size());
    }

    // ==================== 分页测试 ====================

    /**
     * 测试基本分页查询
     */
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

    /**
     * 测试分页边界情况
     */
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
        
        Page<Book> pageWithMinValue = bookService.getBooksByPage(Integer.MIN_VALUE, 5);
        assertEquals("最小整数页码应该默认使用第1页", 1, pageWithMinValue.getPageNum());
        
        Page<Book> pageWithZeroSize = bookService.getBooksByPage(1, 0);
        assertEquals("无效页大小应该使用默认值", 10, pageWithZeroSize.getPageSize());
        
        Page<Book> pageWithNegativeSize = bookService.getBooksByPage(1, -5);
        assertEquals("负数页大小应该使用默认值", 10, pageWithNegativeSize.getPageSize());
    }

    /**
     * 测试超界页码
     */
    @Test
    public void testGetBooksByPageExceedingTotalPages() {
        if (!isDatabaseAvailable) {
            System.out.println("数据库连接不可用，跳过testGetBooksByPageExceedingTotalPages测试");
            return;
        }
        
        long total = bookService.countAllBooks();
        int pageSize = 5;
        int totalPages = (int) Math.ceil((double) total / pageSize);
        
        Page<Book> lastPage = bookService.getBooksByPage(totalPages, pageSize);
        assertTrue("最后一页应该是最后一页", lastPage.isLastPage());
        assertFalse("最后一页不应该有下一页", lastPage.hasNext());
        assertTrue("最后一页应该有上一页", lastPage.hasPrevious());
        assertFalse("最后一页不应该是第一页", lastPage.isFirstPage());
        
        Page<Book> beyondLastPage = bookService.getBooksByPage(totalPages + 1, pageSize);
        assertEquals("超界页码应该正常返回", totalPages + 1, beyondLastPage.getPageNum());
        assertTrue("超界页码的data应该为空", beyondLastPage.getData().isEmpty());
        assertTrue("超界页码应该是最后一页", beyondLastPage.isLastPage());
        assertFalse("超界页码不应该有下一页", beyondLastPage.hasNext());
    }

    /**
     * 测试大页大小
     */
    @Test
    public void testGetBooksByPageWithLargePageSize() {
        if (!isDatabaseAvailable) {
            System.out.println("数据库连接不可用，跳过testGetBooksByPageWithLargePageSize测试");
            return;
        }
        
        long total = bookService.countAllBooks();
        
        Page<Book> largePage = bookService.getBooksByPage(1, 1000);
        assertEquals("每页大小应该被限制为最大值", 100, largePage.getPageSize());
        assertEquals("数据数量应该等于总数", total, largePage.getData().size());
        assertTrue("应该是最后一页", largePage.isLastPage());
    }

    // ==================== 排序测试 ====================

    /**
     * 测试按字段排序
     */
    @Test
    public void testGetBooksByPageWithSorting() {
        if (!isDatabaseAvailable) {
            System.out.println("数据库连接不可用，跳过testGetBooksByPageWithSorting测试");
            return;
        }
        
        Page<Book> pageByIdAsc = bookService.getBooksByPage(1, 10, SortField.ID, SortOrder.ASC);
        List<Book> booksByIdAsc = pageByIdAsc.getData();
        assertFalse("应该有数据", booksByIdAsc.isEmpty());
        for (int i = 1; i < booksByIdAsc.size(); i++) {
            assertTrue("ID应该升序排列", 
                booksByIdAsc.get(i-1).getId() <= booksByIdAsc.get(i).getId());
        }
        
        Page<Book> pageByIdDesc = bookService.getBooksByPage(1, 10, SortField.ID, SortOrder.DESC);
        List<Book> booksByIdDesc = pageByIdDesc.getData();
        for (int i = 1; i < booksByIdDesc.size(); i++) {
            assertTrue("ID应该降序排列", 
                booksByIdDesc.get(i-1).getId() >= booksByIdDesc.get(i).getId());
        }
        
        Page<Book> pageByPriceAsc = bookService.getBooksByPage(1, 10, SortField.PRICE, SortOrder.ASC);
        List<Book> booksByPriceAsc = pageByPriceAsc.getData();
        for (int i = 1; i < booksByPriceAsc.size(); i++) {
            assertTrue("价格应该升序排列", 
                booksByPriceAsc.get(i-1).getPrice() <= booksByPriceAsc.get(i).getPrice());
        }
        
        Page<Book> pageByPriceDesc = bookService.getBooksByPage(1, 10, SortField.PRICE, SortOrder.DESC);
        List<Book> booksByPriceDesc = pageByPriceDesc.getData();
        for (int i = 1; i < booksByPriceDesc.size(); i++) {
            assertTrue("价格应该降序排列", 
                booksByPriceDesc.get(i-1).getPrice() >= booksByPriceDesc.get(i).getPrice());
        }
    }

    /**
     * 测试搜索+分页+排序
     */
    @Test
    public void testSearchBooksByPageWithSorting() {
        if (!isDatabaseAvailable) {
            System.out.println("数据库连接不可用，跳过testSearchBooksByPageWithSorting测试");
            return;
        }
        
        Page<Book> page = bookService.searchBooksByPage(
            "编程", null, null, 
            1, 10, 
            SortField.PRICE, SortOrder.DESC
        );
        
        assertTrue("搜索结果应该有数据", page.getData().size() > 0);
        
        List<Book> books = page.getData();
        for (int i = 1; i < books.size(); i++) {
            assertTrue("价格应该降序排列", 
                books.get(i-1).getPrice() >= books.get(i).getPrice());
        }
    }

    /**
     * 测试排序字段枚举
     */
    @Test
    public void testSortFieldEnum() {
        assertEquals("默认排序字段应该是ID", SortField.ID, SortField.getDefault());
        assertEquals("ID字段名应该是id", "id", SortField.ID.getFieldName());
        assertEquals("TITLE字段名应该是title", "title", SortField.TITLE.getFieldName());
        assertEquals("PRICE字段名应该是price", "price", SortField.PRICE.getFieldName());
        
        assertEquals("从字段名转换应该正确", SortField.ID, SortField.fromFieldName("id"));
        assertEquals("从字段名转换应该正确", SortField.TITLE, SortField.fromFieldName("title"));
        assertEquals("无效字段名应该返回默认", SortField.getDefault(), SortField.fromFieldName("invalid"));
        assertEquals("null应该返回默认", SortField.getDefault(), SortField.fromFieldName(null));
    }

    /**
     * 测试排序方向枚举
     */
    @Test
    public void testSortOrderEnum() {
        assertEquals("默认排序方向应该是ASC", SortOrder.ASC, SortOrder.getDefault());
        assertEquals("ASC应该是升序", "ASC", SortOrder.ASC.getOrder());
        assertEquals("DESC应该是降序", "DESC", SortOrder.DESC.getOrder());
        
        assertEquals("从字符串转换应该正确", SortOrder.ASC, SortOrder.fromOrder("asc"));
        assertEquals("从字符串转换应该正确", SortOrder.ASC, SortOrder.fromOrder("ASC"));
        assertEquals("从字符串转换应该正确", SortOrder.DESC, SortOrder.fromOrder("desc"));
        assertEquals("从字符串转换应该正确", SortOrder.DESC, SortOrder.fromOrder("DESC"));
        assertEquals("无效值应该返回默认", SortOrder.getDefault(), SortOrder.fromOrder("invalid"));
        assertEquals("null应该返回默认", SortOrder.getDefault(), SortOrder.fromOrder(null));
    }

    // ==================== 分页导航测试 ====================

    /**
     * 测试分页导航
     */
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

    // ==================== 统计测试 ====================

    /**
     * 测试统计所有图书数量
     */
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

    /**
     * 测试统计搜索结果数量
     */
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

    // ==================== 空数据测试 ====================

    /**
     * 测试空数据集的分页
     */
    @Test
    public void testEmptyDataPagination() {
        Page<Book> emptyPage = new Page<>();
        emptyPage.setTotal(0);
        emptyPage.setData(null);
        
        assertEquals("空数据总页数应该为0", 0, emptyPage.getPages());
        assertTrue("空数据应该是第一页", emptyPage.isFirstPage());
        assertTrue("空数据应该是最后一页", emptyPage.isLastPage());
        assertFalse("空数据不应该有上一页", emptyPage.hasPrevious());
        assertFalse("空数据不应该有下一页", emptyPage.hasNext());
        assertNotNull("data不应该为null", emptyPage.getData());
        assertTrue("data应该是空列表", emptyPage.getData().isEmpty());
    }

    /**
     * 创建测试图书对象
     * 
     * @param title 书名
     * @param author 作者
     * @param category 分类
     * @return 图书对象
     */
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

    /**
     * 创建指定长度的字符串
     * 用于测试长度限制
     * 
     * @param length 字符串长度
     * @return 指定长度的字符串
     */
    private String createLongString(int length) {
        StringBuilder sb = new StringBuilder(length);
        for (int i = 0; i < length; i++) {
            sb.append('a');
        }
        return sb.toString();
    }
}
