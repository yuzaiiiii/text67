# 图书管理系统

一个基于Java和MySQL开发的图书管理系统，支持图书的增删改查、条件筛选、分页查询和排序功能。

---

## 目录

- [技术栈](#技术栈)
- [项目结构](#项目结构)
- [快速开始](#快速开始)
- [核心功能](#核心功能)
- [API文档](#api文档)
- [部署指南](#部署指南)
- [常见问题排查](#常见问题排查)
- [测试数据](#测试数据)
- [代码优化说明](#代码优化说明)

---

## 技术栈

| 技术 | 版本 | 说明 |
|------|------|------|
| Java | 11+ | 开发语言 |
| Maven | 3.6+ | 项目构建工具 |
| MySQL | 8.0+ | 数据库 |
| JUnit | 4 | 单元测试 |
| MySQL Connector/J | 8.0.28 | JDBC驱动 |

---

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
│   │   │               ├── model/       # 数据模型层
│   │   │               │   ├── Book.java          # 图书实体类
│   │   │               │   ├── Page.java          # 分页结果类
│   │   │               │   ├── SortField.java     # 排序字段枚举
│   │   │               │   └── SortOrder.java     # 排序方向枚举
│   │   │               ├── dao/         # 数据访问层
│   │   │               │   └── BookDAO.java       # 图书数据访问类
│   │   │               ├── service/     # 业务逻辑层
│   │   │               │   └── BookService.java   # 图书业务逻辑类
│   │   │               └── util/        # 工具类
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
│                       └── BookTest.java            # 单元测试类
└── target/                              # 编译输出目录
```

---

## 快速开始

### 1. 环境准备

确保你的环境满足以下要求：

- **JDK 11+**：`java -version`
- **Maven 3.6+**：`mvn -version`
- **MySQL 8.0+**：`mysql --version`

### 2. 数据库配置

#### 2.1 创建数据库

登录MySQL并执行以下SQL：

```sql
-- 创建数据库
CREATE DATABASE IF NOT EXISTS library 
DEFAULT CHARACTER SET utf8mb4 
DEFAULT COLLATE utf8mb4_unicode_ci;

-- 创建用户（可选）
CREATE USER IF NOT EXISTS 'library'@'localhost' IDENTIFIED BY '123456';
GRANT ALL PRIVILEGES ON library.* TO 'library'@'localhost';
FLUSH PRIVILEGES;
```

#### 2.2 修改配置文件

编辑 `src/main/resources/db.properties`：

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

方式一：通过代码初始化

```java
import com.example.library.util.DBInit;

public class Main {
    public static void main(String[] args) {
        // 初始化数据库（表结构 + 测试数据）
        DBInit.init();
        
        // 或重置数据库（删除后重建）
        // DBInit.resetDatabase();
    }
}
```

方式二：通过MySQL命令行执行SQL

```bash
# 执行表结构
mysql -u root -p library < src/main/resources/schema.sql

# 执行测试数据
mysql -u root -p library < src/main/resources/data.sql
```

### 5. 运行测试

```bash
mvn test
```

---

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

// 查询所有图书（默认按ID升序）
List<Book> allBooks = bookService.getAllBooks();

// 查询所有图书（指定排序）
List<Book> booksByPrice = bookService.getAllBooks(SortField.PRICE, SortOrder.DESC);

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

### 2. 条件搜索

```java
// 按书名搜索
List<Book> books = bookService.searchBooks("Java", null, null);

// 按作者搜索
List<Book> books = bookService.searchBooks(null, "Horstmann", null);

// 按分类搜索
List<Book> books = bookService.searchBooks(null, null, "编程");

// 组合搜索
List<Book> books = bookService.searchBooks("Java", "Horstmann", "编程");

// 带排序的搜索
List<Book> books = bookService.searchBooks(
    "Java", null, null, 
    SortField.PRICE, SortOrder.DESC
);

// 统计搜索结果数量
long count = bookService.countSearchBooks("Java", null, null);
```

### 3. 分页查询

#### 基本分页

```java
// 查询第1页，每页10条
Page<Book> page = bookService.getBooksByPage(1, 10);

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
```

#### 带排序的分页

```java
// 按价格降序排列，查询第1页，每页10条
Page<Book> page = bookService.getBooksByPage(
    1, 10, 
    SortField.PRICE, SortOrder.DESC
);
```

#### 带条件的分页搜索

```java
// 搜索书名包含"Java"的图书，按价格降序，第1页，每页10条
Page<Book> page = bookService.searchBooksByPage(
    "Java", null, null, 
    1, 10, 
    SortField.PRICE, SortOrder.DESC
);
```

### 4. 排序功能

#### 排序字段枚举

| 枚举值 | 数据库字段 | 说明 |
|--------|-----------|------|
| `SortField.ID` | id | 图书ID |
| `SortField.TITLE` | title | 书名 |
| `SortField.AUTHOR` | author | 作者 |
| `SortField.CATEGORY` | category | 分类 |
| `SortField.PRICE` | price | 价格 |
| `SortField.STOCK` | stock | 库存 |
| `SortField.PUBLISH_DATE` | publish_date | 出版日期 |
| `SortField.CREATED_AT` | created_at | 创建时间 |
| `SortField.UPDATED_AT` | updated_at | 更新时间 |

#### 排序方向枚举

| 枚举值 | 说明 |
|--------|------|
| `SortOrder.ASC` | 升序（默认） |
| `SortOrder.DESC` | 降序 |

---

## API文档

### BookService 类

图书服务类，提供所有图书相关的业务逻辑操作。

#### addBook(Book book)

添加新图书。

| 参数 | 类型 | 必填 | 说明 |
|------|------|------|------|
| book | Book | 是 | 图书对象，必填字段不能为null |

**异常：**
- `IllegalArgumentException` - 当book为null或必填字段验证失败时
- `BookDAO.DAOException` - 当数据库操作失败时

#### getBookById(int id)

根据ID查询图书。

| 参数 | 类型 | 必填 | 说明 |
|------|------|------|------|
| id | int | 是 | 图书ID，必须大于0 |

**返回值：** `Book` - 图书对象，不存在返回null

**异常：**
- `IllegalArgumentException` - 当id <= 0时
- `BookDAO.DAOException` - 当数据库操作失败时

#### getAllBooks()

查询所有图书，默认按ID升序排列。

**返回值：** `List<Book>` - 图书列表

#### getAllBooks(SortField sortField, SortOrder sortOrder)

查询所有图书并按指定方式排序。

| 参数 | 类型 | 必填 | 说明 |
|------|------|------|------|
| sortField | SortField | 是 | 排序字段 |
| sortOrder | SortOrder | 是 | 排序方向 |

**返回值：** `List<Book>` - 排序后的图书列表

#### countAllBooks()

统计所有图书数量。

**返回值：** `long` - 图书总数

#### getBooksByPage(int pageNum, int pageSize)

分页查询图书，默认按ID升序排列。

| 参数 | 类型 | 必填 | 说明 |
|------|------|------|------|
| pageNum | int | 是 | 页码，从1开始；0或负数自动修正为1 |
| pageSize | int | 是 | 每页记录数，不能超过100 |

**返回值：** `Page<Book>` - 分页结果对象

#### getBooksByPage(int pageNum, int pageSize, SortField sortField, SortOrder sortOrder)

分页查询图书（支持排序）。

| 参数 | 类型 | 必填 | 说明 |
|------|------|------|------|
| pageNum | int | 是 | 页码 |
| pageSize | int | 是 | 每页记录数 |
| sortField | SortField | 是 | 排序字段 |
| sortOrder | SortOrder | 是 | 排序方向 |

**返回值：** `Page<Book>` - 分页结果对象

#### updateBook(Book book)

更新图书信息。

| 参数 | 类型 | 必填 | 说明 |
|------|------|------|------|
| book | Book | 是 | 图书对象，ID必须大于0 |

**异常：**
- `IllegalArgumentException` - 当book为null或ID <= 0时
- `BookDAO.DAOException` - 当数据库操作失败时

#### deleteBook(int id)

根据ID删除图书。

| 参数 | 类型 | 必填 | 说明 |
|------|------|------|------|
| id | int | 是 | 图书ID，必须大于0 |

**异常：**
- `IllegalArgumentException` - 当id <= 0时
- `BookDAO.DAOException` - 当数据库操作失败时

#### searchBooks(String title, String author, String category)

条件搜索图书（不分页），默认按ID升序排列。

| 参数 | 类型 | 必填 | 说明 |
|------|------|------|------|
| title | String | 否 | 书名关键字，为null或空字符串不筛选 |
| author | String | 否 | 作者关键字，为null或空字符串不筛选 |
| category | String | 否 | 分类关键字，为null或空字符串不筛选 |

**返回值：** `List<Book>` - 符合条件的图书列表

#### searchBooks(String title, String author, String category, SortField sortField, SortOrder sortOrder)

条件搜索图书（不分页，支持排序）。

| 参数 | 类型 | 必填 | 说明 |
|------|------|------|------|
| title | String | 否 | 书名关键字 |
| author | String | 否 | 作者关键字 |
| category | String | 否 | 分类关键字 |
| sortField | SortField | 是 | 排序字段 |
| sortOrder | SortOrder | 是 | 排序方向 |

**返回值：** `List<Book>` - 排序后的符合条件的图书列表

#### countSearchBooks(String title, String author, String category)

统计符合搜索条件的图书数量。

| 参数 | 类型 | 必填 | 说明 |
|------|------|------|------|
| title | String | 否 | 书名关键字 |
| author | String | 否 | 作者关键字 |
| category | String | 否 | 分类关键字 |

**返回值：** `long` - 符合条件的图书数量

#### searchBooksByPage(String title, String author, String category, int pageNum, int pageSize)

条件搜索并分页查询图书，默认按ID升序排列。

| 参数 | 类型 | 必填 | 说明 |
|------|------|------|------|
| title | String | 否 | 书名关键字 |
| author | String | 否 | 作者关键字 |
| category | String | 否 | 分类关键字 |
| pageNum | int | 是 | 页码 |
| pageSize | int | 是 | 每页记录数 |

**返回值：** `Page<Book>` - 分页结果对象

#### searchBooksByPage(String title, String author, String category, int pageNum, int pageSize, SortField sortField, SortOrder sortOrder)

条件搜索并分页查询图书（支持排序）。

| 参数 | 类型 | 必填 | 说明 |
|------|------|------|------|
| title | String | 否 | 书名关键字 |
| author | String | 否 | 作者关键字 |
| category | String | 否 | 分类关键字 |
| pageNum | int | 是 | 页码 |
| pageSize | int | 是 | 每页记录数 |
| sortField | SortField | 是 | 排序字段 |
| sortOrder | SortOrder | 是 | 排序方向 |

**返回值：** `Page<Book>` - 分页结果对象

---

## 部署指南

### 1. 开发环境部署

参考 [快速开始](#快速开始) 章节。

### 2. 生产环境部署

#### 2.1 打包项目

```bash
mvn clean package
```

打包后在 `target` 目录下生成 `library-management-1.0-SNAPSHOT.jar`。

#### 2.2 准备生产环境配置

创建生产环境配置文件 `config/db.properties`：

```properties
db.url=jdbc:mysql://prod-db-host:3306/library?useSSL=false&serverTimezone=UTC&allowPublicKeyRetrieval=true
db.username=prod_user
db.password=YourStrongPassword123!
db.driver=com.mysql.cj.jdbc.Driver

pagination.default.page.size=20
pagination.max.page.size=200
```

#### 2.3 创建数据库用户

```sql
CREATE USER 'library_prod'@'%' IDENTIFIED BY 'YourStrongPassword123!';
GRANT SELECT, INSERT, UPDATE, DELETE ON library.* TO 'library_prod'@'%';
FLUSH PRIVILEGES;
```

#### 2.4 运行应用

```bash
java -cp "target/library-management-1.0-SNAPSHOT.jar:lib/*" com.example.library.Main
```

### 3. Docker部署（可选）

创建 `Dockerfile`：

```dockerfile
FROM openjdk:11-jre-slim

WORKDIR /app

COPY target/library-management-1.0-SNAPSHOT.jar app.jar
COPY config/ config/

ENTRYPOINT ["java", "-jar", "app.jar"]
```

创建 `docker-compose.yml`：

```yaml
version: '3.8'

services:
  mysql:
    image: mysql:8.0
    container_name: library-mysql
    environment:
      MYSQL_ROOT_PASSWORD: root123
      MYSQL_DATABASE: library
      MYSQL_USER: library
      MYSQL_PASSWORD: library123
    ports:
      - "3306:3306"
    volumes:
      - mysql_data:/var/lib/mysql
      - ./src/main/resources/schema.sql:/docker-entrypoint-initdb.d/1-schema.sql
      - ./src/main/resources/data.sql:/docker-entrypoint-initdb.d/2-data.sql
    healthcheck:
      test: ["CMD", "mysqladmin", "ping", "-h", "localhost"]
      interval: 10s
      timeout: 5s
      retries: 5

  app:
    build: .
    container_name: library-app
    depends_on:
      mysql:
        condition: service_healthy
    environment:
      DB_URL: jdbc:mysql://mysql:3306/library?useSSL=false&serverTimezone=UTC
      DB_USER: library
      DB_PASSWORD: library123

volumes:
  mysql_data:
```

运行：

```bash
docker-compose up -d
```

---

## 常见问题排查

### 1. 数据库连接问题

#### 问题：`Communications link failure`

**可能原因：**
- MySQL服务未启动
- 防火墙阻止了连接
- 连接地址或端口错误

**解决方案：**

1. 检查MySQL服务状态
   ```bash
   # Windows
   net start MySQL80
   
   # Linux
   sudo systemctl status mysql
   ```

2. 检查连接配置
   ```properties
   # 确保主机和端口正确
   db.url=jdbc:mysql://localhost:3306/library
   ```

3. 测试网络连通性
   ```bash
   telnet localhost 3306
   # 或
   nc -zv localhost 3306
   ```

#### 问题：`Access denied for user 'root'@'localhost'`

**可能原因：**
- 用户名或密码错误
- 用户没有访问权限

**解决方案：**

1. 验证用户名和密码
   ```bash
   mysql -u root -p
   ```

2. 检查用户权限
   ```sql
   SELECT user, host FROM mysql.user;
   SHOW GRANTS FOR 'root'@'localhost';
   ```

### 2. 时区问题

#### 问题：`The server time zone value 'ÖÐ¹ú±ê×¼Ê±¼ä' is unrecognized`

**解决方案：**

在连接URL中添加时区参数：

```properties
db.url=jdbc:mysql://localhost:3306/library?useSSL=false&serverTimezone=UTC
```

或使用中国时区：

```properties
db.url=jdbc:mysql://localhost:3306/library?useSSL=false&serverTimezone=Asia/Shanghai
```

### 3. 分页查询问题

#### 问题：页码超出范围

**说明：** 系统已处理边界情况：
- 页码 <= 0：自动修正为1
- 页码 > 总页数：返回空数据列表
- 页大小 <= 0：使用默认值（10）
- 页大小 > 最大值：使用最大值（100）

#### 问题：排序字段无效

**说明：** 系统使用枚举类 `SortField` 限制可排序的字段，无效的字段名会被自动转换为默认字段（ID）。

### 4. 中文乱码问题

#### 问题：数据库中中文显示乱码

**解决方案：**

1. 确保数据库使用utf8mb4字符集
   ```sql
   SHOW CREATE DATABASE library;
   ```

2. 建库时指定字符集
   ```sql
   CREATE DATABASE library DEFAULT CHARACTER SET utf8mb4 DEFAULT COLLATE utf8mb4_unicode_ci;
   ```

3. 在连接URL中添加字符集参数
   ```properties
   db.url=jdbc:mysql://localhost:3306/library?useSSL=false&serverTimezone=UTC&characterEncoding=utf8
   ```

### 5. 测试运行问题

#### 问题：测试全部跳过

**原因：** 数据库连接不可用，`DBUtil.isConnectionAvailable()` 返回false

**解决方案：** 确保MySQL服务已启动且配置正确

---

## 测试数据

系统包含15条测试数据：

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

---

## 代码优化说明

### 1. 减少硬编码

| 优化项 | 说明 |
|--------|------|
| 配置文件分离 | 数据库连接信息、分页配置移至 `db.properties` |
| SQL语句外置 | 表结构和测试数据移至 `schema.sql` 和 `data.sql` |
| 常量定义 | SQL语句使用常量定义，避免字符串拼接 |
| 枚举类型 | 排序字段和方向使用枚举，限制合法取值 |

### 2. 安全性增强

| 优化项 | 说明 |
|--------|------|
| PreparedStatement | 所有动态参数使用PreparedStatement，防止SQL注入 |
| 参数验证 | Service层和DAO层双重验证：非空、长度、范围 |
| 异常处理 | 定义专用DAOException，异常链传递，详细错误信息 |
| try-with-resources | 自动关闭Connection、Statement、ResultSet，防止资源泄漏 |
| 排序枚举 | 使用SortField和SortOrder枚举，防止非法排序字段导致的SQL注入 |

### 3. 性能优化

| 优化项 | 说明 |
|--------|------|
| 分页查询 | 使用LIMIT分页，避免一次性加载所有数据 |
| 数据库索引 | 为title、author、category字段添加索引 |
| 连接管理 | 确保资源正确释放，使用try-with-resources |
| 单例模式 | ConfigUtil使用双重检查锁定实现线程安全单例 |

### 4. 代码规范

| 优化项 | 说明 |
|--------|------|
| 分层架构 | Model/DAO/Service三层清晰分离 |
| 统一编码 | 使用UTF-8处理SQL文件 |
| 完整注释 | 类注释、方法注释、关键代码块注释 |
| 边界处理 | 页码从1开始，负数和0自动修正 |

---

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

---

## 许可证

本项目仅供学习参考。
