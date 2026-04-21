package com.example.library.util;

import java.io.IOException;
import java.io.InputStream;
import java.util.Properties;

public class ConfigUtil {
    private static final Properties properties = new Properties();
    private static volatile ConfigUtil instance;

    private ConfigUtil() {
        loadProperties();
    }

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

    public String getProperty(String key) {
        return properties.getProperty(key);
    }

    public String getProperty(String key, String defaultValue) {
        return properties.getProperty(key, defaultValue);
    }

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

    public String getDbUrl() {
        return getProperty("db.url", "jdbc:mysql://localhost:3306/library?useSSL=false&serverTimezone=UTC");
    }

    public String getDbUsername() {
        return getProperty("db.username", "root");
    }

    public String getDbPassword() {
        return getProperty("db.password", "");
    }

    public String getDbDriver() {
        return getProperty("db.driver", "com.mysql.cj.jdbc.Driver");
    }

    public int getDefaultPageSize() {
        return getIntProperty("pagination.default.page.size", 10);
    }

    public int getMaxPageSize() {
        return getIntProperty("pagination.max.page.size", 100);
    }
}
