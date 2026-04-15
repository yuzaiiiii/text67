/**
 * 性能测试工具模块
 * 用于生成测试数据和性能基准测试
 * @module testUtils
 */

import * as todo from './todo.js';

/**
 * 预设的测试任务内容模板
 */
const taskTemplates = [
    '完成项目文档编写',
    '代码审查和优化',
    '学习新技术栈',
    '团队周会准备',
    '用户反馈分析',
    'Bug修复和测试',
    '性能优化任务',
    '数据库设计评审',
    'API接口开发',
    '单元测试编写',
    '代码重构计划',
    '安全审计检查',
    '部署脚本更新',
    '监控告警配置',
    '日志分析报告',
    '用户体验优化',
    '移动端适配',
    '国际化支持',
    '缓存策略优化',
    '并发处理改进'
];

/**
 * 生成随机任务内容
 * @param {number} index - 任务索引
 * @returns {string} 任务内容
 */
function generateTaskText(index) {
    const template = taskTemplates[index % taskTemplates.length];
    const randomNum = Math.floor(Math.random() * 1000);
    return `${template} #${index + 1} (ID: ${randomNum})`;
}

/**
 * 批量生成测试任务
 * @param {number} count - 任务数量
 * @returns {Promise<Object>} 性能测试结果
 */
export async function generateTestTasks(count) {
    const startTime = performance.now();
    
    const tasks = [];
    for (let i = 0; i < count; i++) {
        tasks.push(generateTaskText(i));
    }
    
    const addedTasks = todo.addTasksBatch(tasks);
    
    const endTime = performance.now();
    const duration = endTime - startTime;
    
    return {
        success: addedTasks.length === count,
        addedCount: addedTasks.length,
        duration: duration.toFixed(2),
        tasksPerSecond: ((count / duration) * 1000).toFixed(2)
    };
}

/**
 * 清空所有测试数据
 * @returns {boolean} 是否成功
 */
export function clearAllTestData() {
    return todo.clearAllTasks();
}

/**
 * 运行性能基准测试
 * @param {number[]} testSizes - 测试数据量数组
 * @returns {Promise<Object[]>} 测试结果数组
 */
export async function runBenchmark(testSizes = [10, 100, 500, 1000]) {
    const results = [];
    
    for (const size of testSizes) {
        clearAllTestData();
        
        await new Promise(resolve => setTimeout(resolve, 100));
        
        const result = await generateTestTasks(size);
        results.push({
            size,
            ...result
        });
        
        await new Promise(resolve => setTimeout(resolve, 200));
    }
    
    clearAllTestData();
    
    return results;
}

/**
 * 格式化基准测试结果为表格
 * @param {Object[]} results - 测试结果数组
 * @returns {string} 格式化的表格字符串
 */
export function formatBenchmarkResults(results) {
    let output = '\n========== 性能基准测试结果 ==========\n\n';
    output += '| 数据量 | 成功数 | 耗时(ms) | 任务/秒 |\n';
    output += '|--------|--------|----------|----------|\n';
    
    for (const r of results) {
        const status = r.success ? '✓' : '✗';
        output += `| ${String(r.size).padEnd(6)} | ${status} ${String(r.addedCount).padEnd(4)} | ${String(r.duration).padEnd(8)} | ${String(r.tasksPerSecond).padEnd(8)} |\n`;
    }
    
    output += '\n========================================\n';
    return output;
}

/**
 * 在控制台运行快速测试
 * 使用方法: 在浏览器控制台输入 window.runQuickTest()
 */
export function exposeTestFunctions() {
    window.generateTestTasks = generateTestTasks;
    window.clearAllTestData = clearAllTestData;
    window.runBenchmark = async () => {
        const results = await runBenchmark();
        console.log(formatBenchmarkResults(results));
        return results;
    };
    window.runQuickTest = async (count = 100) => {
        console.log(`开始生成 ${count} 个测试任务...`);
        const result = await generateTestTasks(count);
        console.log(`完成! 耗时: ${result.duration}ms, 速度: ${result.tasksPerSecond} 任务/秒`);
        return result;
    };
}
