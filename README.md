# 图书管理系统

一个基于Java和MySQL开发的图书管理系统，支持图书的增删改查、条件筛选和分页查询功能。

## 技术栈

- **Java 11** - 开发语言
- **Maven** - 项目构建工具
- **MySQL 8.0+** - 数据库
- **JUnit 4** - 单元测试
- **MySQL Connector/J 8.0.28** - JDBC驱动

## 项目结构

```
library-management/
├── pom.xml                              # Maven配置文件
├── README.md                            # 项目说明文档
├── src/
│   ├── main/
│   │   ├── java/
│   │   │   └── com/
│   │   │       └── example/
│   │   │           └── library/
│   │   │               ├── model/
│   │   │               │   ├── Book.java          # 图书实体类
│   │   │               │   └── Page.java          # 分页实体类
│   │   │               ├── dao/
│   │   │               │   └── BookDAO.java       # 数据访问层
│   │   │               ├── service/
│   │   │               │   └── BookService.java   # 业务逻辑层
│   │   │               └── util/
│   │   │                   ├── ConfigUtil.java     # 配置文件读取工具
│   │   │                   ├── DBUtil.java         # 数据库连接工具
│   │   │                   └── DBInit.java         # 数据库初始化工具
│   │   └── resources/
│   │       ├── db.properties          # 数据库配置文件
│   │       ├── schema.sql             # 数据库表结构
│   │       └── data.sql               # 测试数据
│   └── test/
│       └── java/
│           └── com/
│               └── example/
│                   └── library/
│                       └── BookTest.java            # 单元测试
└── target/                              # 编译输出目录
```

## 快速开始

### 1. 环境准备

确保你的环境满足以下要求：
- JDK 11+
- Maven 3.6+
- MySQL 8.0+

### 2. 数据库配置

#### 2.1 创建数据库

在MySQL中执行以下SQL创建数据库：

```sql
CREATE DATABASE IF NOT EXISTS library 
DEFAULT CHARACTER SET utf8mb4 
DEFAULT COLLATE utf8mb4_unicode_ci;
```

#### 2.2 修改配置文件

修改 `src/main/resources/db.properties` 文件，根据你的MySQL实际配置进行调整：

```properties
# 数据库连接配置
db.url=jdbc:mysql://localhost:3306/library?useSSL=false&serverTimezone=UTC&allowPublicKeyRetrieval=true
db.username=root
db.password=123456
db.driver=com.mysql.cj.jdbc.Driver

# 分页配置
pagination.default.page.size=10
pagination.max.page.size=100
```

### 3. 编译项目

```bash
cd text
mvn clean compile
```

### 4. 初始化数据库

运行以下代码初始化数据库表结构和测试数据：

```java
import com.example.library.util.DBInit;

public class Main {
    public static void main(String[] args) {
        // 初始化数据库（表结构 + 测试数据）
        DBInit.init();
        
        // 或者单独初始化
        // DBInit.initSchema();  // 只创建表结构
        // DBInit.initData();    // 只插入测试数据
        
        // 重置数据库（删除表后重新创建）
        // DBInit.resetDatabase();
    }
}
```

### 5. 运行测试

```bash
mvn test
```

## 核心功能

### 1. 图书管理

#### 添加图书

```java
BookService bookService = new BookService();

Book book = new Book();
book.setTitle("Java编程思想");
book.setAuthor("Bruce Eckel");
book.setCategory("编程");
book.setIsbn("9787111213826");
book.setPublisher("机械工业出版社");
book.setPublishDate(new Date());
book.setPrice(108.00);
book.setStock(50);
book.setDescription("Java经典入门书籍");

bookService.addBook(book);
System.out.println("新增图书ID: " + book.getId());
```

#### 查询图书

```java
// 根据ID查询
Book book = bookService.getBookById(1);

// 查询所有图书
List<Book> allBooks = bookService.getAllBooks();

// 统计图书数量
long total = bookService.countAllBooks();
```

#### 更新图书

```java
Book book = bookService.getBookById(1);
book.setTitle("Java编程思想（第4版）");
book.setPrice(99.00);
bookService.updateBook(book);
```

#### 删除图书

```java
bookService.deleteBook(1);
```

### 2. 条件筛选

```java
// 按书名搜索
List<Book> books = bookService.searchBooks("Java", null, null);

// 按作者搜索
List<Book> books = bookService.searchBooks(null, "Horstmann", null);

// 按分类搜索
List<Book> books = bookService.searchBooks(null, null, "编程");

// 组合搜索
List<Book> books = bookService.searchBooks("Java", "Horstmann", "编程");

// 统计搜索结果数量
long count = bookService.countSearchBooks("Java", null, null);
```

### 3. 分页查询

#### 普通分页查询

```java
// 查询第1页，每页5条
Page<Book> page = bookService.getBooksByPage(1, 5);

// 获取分页信息
System.out.println("当前页: " + page.getPageNum());
System.out.println("每页大小: " + page.getPageSize());
System.out.println("总记录数: " + page.getTotal());
System.out.println("总页数: " + page.getPages());
System.out.println("是否第一页: " + page.isFirstPage());
System.out.println("是否最后一页: " + page.isLastPage());
System.out.println("有上一页: " + page.hasPrevious());
System.out.println("有下一页: " + page.hasNext());

// 获取当前页数据
List<Book> books = page.getData();
for (Book book : books) {
    System.out.println(book.getTitle());
}
```

#### 带条件的分页查询

```java
// 搜索书名包含"Java"的图书，第1页，每页10条
Page<Book> page = bookService.searchBooksByPage("Java", null, null, 1, 10);

System.out.println("搜索结果总数: " + page.getTotal());
List<Book> books = page.getData();
```

## 数据库表结构

```sql
CREATE TABLE books (
    id INT AUTO_INCREMENT PRIMARY KEY,
    title VARCHAR(255) NOT NULL,
    author VARCHAR(255) NOT NULL,
    category VARCHAR(100) NOT NULL,
    isbn VARCHAR(13) UNIQUE,
    publisher VARCHAR(255),
    publish_date DATE,
    price DECIMAL(10,2),
    stock INT DEFAULT 0,
    description TEXT,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP
);

CREATE INDEX idx_books_title ON books(title);
CREATE INDEX idx_books_author ON books(author);
CREATE INDEX idx_books_category ON books(category);
```

## 测试数据

系统初始化时会自动插入15条测试数据，包含以下图书：

| ID | 书名 | 作者 | 分类 | 价格 | 库存 |
|----|------|------|------|------|------|
| 1 | Java核心技术 卷I | Cay S. Horstmann | 编程 | 129.00 | 50 |
| 2 | Java核心技术 卷II | Cay S. Horstmann | 编程 | 139.00 | 45 |
| 3 | 深入理解计算机系统 | Randal E. Bryant | 计算机科学 | 139.00 | 30 |
| 4 | 算法导论 | Thomas H. Cormen | 算法 | 128.00 | 40 |
| 5 | 设计模式：可复用面向对象软件的基础 | Erich Gamma | 设计模式 | 49.00 | 35 |
| 6 | Effective Java | Joshua Bloch | 编程 | 89.00 | 55 |
| 7 | JavaScript高级程序设计 | Nicholas C. Zakas | 前端 | 129.00 | 40 |
| 8 | Python编程：从入门到实践 | Eric Matthes | 编程 | 89.00 | 60 |
| 9 | C++ Primer | Stanley B. Lippman | 编程 | 128.00 | 30 |
| 10 | 数据结构与算法分析 | Mark Allen Weiss | 算法 | 79.00 | 45 |
| 11 | 网络是怎样连接的 | 户根勤 | 计算机网络 | 49.00 | 50 |
| 12 | MySQL必知必会 | Ben Forta | 数据库 | 39.00 | 55 |
| 13 | Redis设计与实现 | 黄健宏 | 数据库 | 79.00 | 35 |
| 14 | 深入理解Java虚拟机 | 周志明 | JVM | 79.00 | 40 |
| 15 | Spring实战 | Craig Walls | Java框架 | 89.00 | 45 |

## 代码优化说明

### 1. 减少硬编码

- 数据库连接信息移至 `db.properties` 配置文件
- SQL语句提取为常量或外部SQL文件
- 分页配置可通过配置文件调整

### 2. 安全性增强

- 使用 `PreparedStatement` 防止SQL注入
- 参数验证：对输入参数进行非空、长度、范围校验
- 异常处理：定义专用 `DAOException` 异常类
- 使用 try-with-resources 自动关闭资源

### 3. 性能优化

- 分页查询：避免一次性加载大量数据
- 数据库索引：为常用查询字段添加索引
- 连接管理：确保资源正确释放

### 4. 代码规范

- 单例模式：`ConfigUtil` 使用双重检查锁定实现单例
- 分层架构：Model/DAO/Service 清晰分层
- 统一编码：使用UTF-8编码处理SQL文件
- 参数校验：Service层和DAO层双重校验

## 异常处理

### 异常类型

1. **IllegalArgumentException** - 非法参数异常
   - 图书ID <= 0
   - 书名为空或超出长度限制
   - 价格或库存为负数

2. **BookDAO.DAOException** - 数据访问异常
   - 数据库操作失败
   - 记录不存在
   - SQL执行错误

### 异常示例

```java
try {
    Book book = bookService.getBookById(-1);  // 会抛出IllegalArgumentException
} catch (IllegalArgumentException e) {
    System.out.println("参数错误: " + e.getMessage());
}

try {
    Book book = bookService.getBookById(999999);  // 会抛出DAOException
} catch (BookDAO.DAOException e) {
    System.out.println("查询失败: " + e.getMessage());
}
```

## 单元测试

项目包含完整的单元测试，覆盖以下场景：

- 新增图书（正常/异常情况）
- 查询图书（按ID/全部）
- 更新图书
- 删除图书
- 条件搜索
- 分页查询
- 分页导航
- 异常处理

运行测试：
```bash
mvn test
```

## 注意事项

1. **数据库连接**：确保MySQL服务已启动，并且配置文件中的连接信息正确
2. **字符编码**：建议数据库使用 `utf8mb4` 字符集
3. **时区配置**：JDBC连接字符串中已配置 `serverTimezone=UTC`
4. **分页大小**：最大页大小限制为100，防止一次性加载过多数据

## 许可证

本项目仅供学习参考。
