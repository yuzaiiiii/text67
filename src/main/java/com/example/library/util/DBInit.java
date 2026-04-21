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

public class DBInit {
    private static final String SCHEMA_FILE = "schema.sql";
    private static final String DATA_FILE = "data.sql";

    private DBInit() {
    }

    public static void init() {
        initSchema();
        initData();
    }

    public static void initSchema() {
        List<String> sqlStatements = readSqlFile(SCHEMA_FILE);
        executeSqlStatements(sqlStatements);
        System.out.println("数据库表结构初始化完成！");
    }

    public static void initData() {
        List<String> sqlStatements = readSqlFile(DATA_FILE);
        executeSqlStatements(sqlStatements);
        System.out.println("测试数据初始化完成！");
    }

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
                if (line.isEmpty() || line.startsWith("--") || line.startsWith("/*")) {
                    continue;
                }
                sb.append(line);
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
