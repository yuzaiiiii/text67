package com.example.library.util;

import java.sql.Connection;
import java.sql.DriverManager;
import java.sql.SQLException;

/**
 * 数据库连接工具类
 * 提供数据库连接的获取、关闭和连接可用性检查
 * 使用ConfigUtil读取配置文件中的数据库连接信息
 */
public class DBUtil {
    private static final ConfigUtil config = ConfigUtil.getInstance();

    /**
     * 静态初始化块
     * 在类加载时加载数据库驱动
     * 如果驱动加载失败，抛出运行时异常
     */
    static {
        try {
            Class.forName(config.getDbDriver());
        } catch (ClassNotFoundException e) {
            System.err.println("数据库驱动加载失败: " + e.getMessage());
            throw new RuntimeException("数据库驱动加载失败", e);
        }
    }

    /**
     * 私有构造函数，防止实例化
     */
    private DBUtil() {
    }

    /**
     * 获取数据库连接
     * 使用配置文件中的连接信息
     * 
     * @return 数据库连接对象
     * @throws SQLException 当连接获取失败时抛出
     */
    public static Connection getConnection() throws SQLException {
        String url = config.getDbUrl();
        String username = config.getDbUsername();
        String password = config.getDbPassword();
        
        try {
            return DriverManager.getConnection(url, username, password);
        } catch (SQLException e) {
            System.err.println("数据库连接失败: " + e.getMessage());
            throw e;
        }
    }

    /**
     * 关闭数据库连接
     * 如果连接为null或已关闭，不执行任何操作
     * 
     * @param connection 数据库连接对象
     */
    public static void closeConnection(Connection connection) {
        if (connection != null) {
            try {
                if (!connection.isClosed()) {
                    connection.close();
                }
            } catch (SQLException e) {
                System.err.println("关闭数据库连接失败: " + e.getMessage());
            }
        }
    }

    /**
     * 检查数据库连接是否可用
     * 用于测试数据库连接状态
     * 
     * @return true表示连接可用，false表示连接不可用
     */
    public static boolean isConnectionAvailable() {
        try (Connection connection = getConnection()) {
            return connection != null && !connection.isClosed();
        } catch (SQLException e) {
            System.err.println("数据库连接不可用: " + e.getMessage());
            return false;
        }
    }
}
