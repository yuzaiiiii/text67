package com.example.library.util;

import java.sql.Connection;
import java.sql.SQLException;
import java.sql.Statement;

public class DBInit {
    public static void init() {
        Connection connection = null;
        Statement statement = null;

        try {
            connection = DBUtil.getConnection();
            statement = connection.createStatement();

            // 创建books表
            String createTableSQL = "CREATE TABLE IF NOT EXISTS books (" +
                    "id INT AUTO_INCREMENT PRIMARY KEY," +
                    "title VARCHAR(255) NOT NULL," +
                    "author VARCHAR(255) NOT NULL," +
                    "category VARCHAR(100) NOT NULL," +
                    "isbn VARCHAR(13) UNIQUE," +
                    "publisher VARCHAR(255)," +
                    "publish_date DATE," +
                    "price DECIMAL(10,2)," +
                    "stock INT DEFAULT 0," +
                    "description TEXT" +
                    ")";
            statement.executeUpdate(createTableSQL);

            // 初始化一些示例数据
            String insertDataSQL = "INSERT IGNORE INTO books (title, author, category, isbn, publisher, publish_date, price, stock, description) VALUES " +
                    "('Java核心技术', 'Cay S. Horstmann', '编程', '9787111641247', '机械工业出版社', '2020-01-01', 129.00, 50, 'Java经典教材')," +
                    "('深入理解计算机系统', 'Randal E. Bryant', '计算机科学', '9787111544937', '机械工业出版社', '2016-01-01', 139.00, 30, '计算机系统经典教材')," +
                    "('算法导论', 'Thomas H. Cormen', '算法', '9787111407010', '机械工业出版社', '2013-01-01', 128.00, 40, '算法经典教材')";
            statement.executeUpdate(insertDataSQL);

            System.out.println("数据库初始化完成！");
        } catch (SQLException e) {
            e.printStackTrace();
        } finally {
            if (statement != null) {
                try {
                    statement.close();
                } catch (SQLException e) {
                    e.printStackTrace();
                }
            }
            DBUtil.closeConnection(connection);
        }
    }
}