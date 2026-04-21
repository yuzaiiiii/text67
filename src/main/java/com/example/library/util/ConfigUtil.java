package com.example.library.util;

import java.io.IOException;
import java.io.InputStream;
import java.util.Properties;

/**
 * 配置文件读取工具类
 * 使用双重检查锁定实现单例模式
 * 用于读取db.properties配置文件中的数据库连接和分页配置
 */
public class ConfigUtil {
    private static final Properties properties = new Properties();
    private static volatile ConfigUtil instance;

    /**
     * 私有构造函数
     * 在实例化时加载配置文件
     */
    private ConfigUtil() {
        loadProperties();
    }

    /**
     * 获取ConfigUtil单例实例
     * 使用双重检查锁定确保线程安全
     * 
     * @return ConfigUtil实例
     */
    public static ConfigUtil getInstance() {
        if (instance == null) {
            synchronized (ConfigUtil.class) {
                if (instance == null) {
                    instance = new ConfigUtil();
                }
            }
        }
        return instance;
    }

    /**
     * 从classpath加载db.properties配置文件
     * 如果文件不存在或读取失败，记录错误日志
     */
    private void loadProperties() {
        try (InputStream inputStream = ConfigUtil.class.getClassLoader().getResourceAsStream("db.properties")) {
            if (inputStream == null) {
                System.err.println("无法找到配置文件: db.properties");
                return;
            }
            properties.load(inputStream);
        } catch (IOException e) {
            System.err.println("加载配置文件失败: " + e.getMessage());
        }
    }

    /**
     * 根据key获取配置值
     * 
     * @param key 配置项的key
     * @return 配置值，如果不存在返回null
     */
    public String getProperty(String key) {
        return properties.getProperty(key);
    }

    /**
     * 根据key获取配置值，如果不存在返回默认值
     * 
     * @param key 配置项的key
     * @param defaultValue 默认值
     * @return 配置值或默认值
     */
    public String getProperty(String key, String defaultValue) {
        return properties.getProperty(key, defaultValue);
    }

    /**
     * 获取整数类型的配置值
     * 如果配置不存在或解析失败，返回默认值
     * 
     * @param key 配置项的key
     * @param defaultValue 默认值
     * @return 解析后的整数值或默认值
     */
    public int getIntProperty(String key, int defaultValue) {
        String value = properties.getProperty(key);
        if (value == null) {
            return defaultValue;
        }
        try {
            return Integer.parseInt(value.trim());
        } catch (NumberFormatException e) {
            return defaultValue;
        }
    }

    /**
     * 获取数据库连接URL
     * 
     * @return 数据库连接URL
     */
    public String getDbUrl() {
        return getProperty("db.url", "jdbc:mysql://localhost:3306/library?useSSL=false&serverTimezone=UTC");
    }

    /**
     * 获取数据库用户名
     * 
     * @return 数据库用户名
     */
    public String getDbUsername() {
        return getProperty("db.username", "root");
    }

    /**
     * 获取数据库密码
     * 
     * @return 数据库密码
     */
    public String getDbPassword() {
        return getProperty("db.password", "");
    }

    /**
     * 获取数据库驱动类名
     * 
     * @return 驱动类名
     */
    public String getDbDriver() {
        return getProperty("db.driver", "com.mysql.cj.jdbc.Driver");
    }

    /**
     * 获取默认每页记录数
     * 
     * @return 默认页大小
     */
    public int getDefaultPageSize() {
        return getIntProperty("pagination.default.page.size", 10);
    }

    /**
     * 获取最大每页记录数
     * 用于防止一次性查询过多数据
     * 
     * @return 最大页大小
     */
    public int getMaxPageSize() {
        return getIntProperty("pagination.max.page.size", 100);
    }
}
