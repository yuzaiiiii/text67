package com.example.library.util;

import java.io.BufferedReader;
import java.io.IOException;
import java.io.InputStream;
import java.io.InputStreamReader;
import java.sql.Connection;
import java.sql.SQLException;
import java.sql.Statement;
import java.util.ArrayList;
import java.util.List;

/**
 * 数据库初始化工具类
 * 用于执行schema.sql和data.sql文件初始化数据库表结构和测试数据
 * 支持初始化、重置数据库操作
 */
public class DBInit {
    private static final String SCHEMA_FILE = "schema.sql";
    private static final String DATA_FILE = "data.sql";

    /**
     * 私有构造函数，防止实例化
     */
    private DBInit() {
    }

    /**
     * 完整初始化数据库
     * 依次执行表结构初始化和测试数据初始化
     */
    public static void init() {
        initSchema();
        initData();
    }

    /**
     * 初始化数据库表结构
     * 执行schema.sql文件中的SQL语句
     */
    public static void initSchema() {
        List<String> sqlStatements = readSqlFile(SCHEMA_FILE);
        executeSqlStatements(sqlStatements);
        System.out.println("数据库表结构初始化完成！");
    }

    /**
     * 初始化测试数据
     * 执行data.sql文件中的SQL语句
     */
    public static void initData() {
        List<String> sqlStatements = readSqlFile(DATA_FILE);
        executeSqlStatements(sqlStatements);
        System.out.println("测试数据初始化完成！");
    }

    /**
     * 从classpath读取SQL文件
     * 自动忽略空行和注释（以--或/*开头的行）
     * 按分号(;)分割SQL语句
     * 
     * @param fileName SQL文件名
     * @return SQL语句列表
     */
    private static List<String> readSqlFile(String fileName) {
        List<String> statements = new ArrayList<>();
        
        try (InputStream inputStream = DBInit.class.getClassLoader().getResourceAsStream(fileName);
             BufferedReader reader = new BufferedReader(new InputStreamReader(inputStream, "UTF-8"))) {
            
            if (inputStream == null) {
                System.err.println("警告: 找不到SQL文件: " + fileName);
                return statements;
            }

            StringBuilder sb = new StringBuilder();
            String line;
            while ((line = reader.readLine()) != null) {
                line = line.trim();
                // 忽略空行和注释行
                if (line.isEmpty() || line.startsWith("--") || line.startsWith("/*")) {
                    continue;
                }
                sb.append(line);
                // 以分号结尾表示一条SQL语句结束
                if (line.endsWith(";")) {
                    statements.add(sb.toString().substring(0, sb.length() - 1));
                    sb.setLength(0);
                }
            }
        } catch (IOException e) {
            System.err.println("读取SQL文件失败: " + fileName + ", " + e.getMessage());
        }
        return statements;
    }

    /**
     * 批量执行SQL语句
     * 对于"已存在"或"重复条目"错误进行忽略处理
     * 
     * @param statements SQL语句列表
     */
    private static void executeSqlStatements(List<String> statements) {
        if (statements.isEmpty()) {
            return;
        }

        try (Connection conn = DBUtil.getConnection();
             Statement stmt = conn.createStatement()) {
            
            for (String sql : statements) {
                try {
                    stmt.executeUpdate(sql);
                } catch (SQLException e) {
                    // 忽略已存在的表或重复数据错误
                    if (!e.getMessage().contains("already exists") && 
                        !e.getMessage().contains("Duplicate entry")) {
                        System.err.println("执行SQL语句失败: " + sql);
                        System.err.println("错误信息: " + e.getMessage());
                    }
                }
            }
        } catch (SQLException e) {
            System.err.println("执行SQL语句失败: " + e.getMessage());
        }
    }

    /**
     * 重置数据库
     * 删除现有表后重新创建并填充测试数据
     * 用于测试环境的数据重置
     */
    public static void resetDatabase() {
        try (Connection conn = DBUtil.getConnection();
             Statement stmt = conn.createStatement()) {
            
            stmt.executeUpdate("DROP TABLE IF EXISTS books");
            System.out.println("已删除现有表");
            
            initSchema();
            initData();
            System.out.println("数据库重置完成！");
        } catch (SQLException e) {
            System.err.println("重置数据库失败: " + e.getMessage());
        }
    }
}
