/**
 * 本地存储工具模块
 * 提供任务数据的持久化存储功能
 */

const STORAGE_KEY = 'todoList_tasks';

/**
 * 从本地存储获取所有任务
 * @returns {Array} 任务数组
 */
export function getTasksFromStorage() {
    try {
        const stored = localStorage.getItem(STORAGE_KEY);
        return stored ? JSON.parse(stored) : [];
    } catch (error) {
        console.error('读取本地存储失败:', error);
        return [];
    }
}

/**
 * 保存任务数组到本地存储
 * @param {Array} tasks - 任务数组
 */
export function saveTasksToStorage(tasks) {
    try {
        localStorage.setItem(STORAGE_KEY, JSON.stringify(tasks));
    } catch (error) {
        console.error('保存到本地存储失败:', error);
    }
}

/**
 * 生成唯一的任务ID
 * @returns {string} 唯一ID
 */
export function generateTaskId() {
    return Date.now().toString(36) + Math.random().toString(36).substr(2);
}

/**
 * 清空所有已完成的任务（从本地存储中移除）
 * @returns {Array} 过滤后的任务数组（仅保留未完成的）
 */
export function clearCompletedTasksFromStorage() {
    const tasks = getTasksFromStorage();
    const pendingTasks = tasks.filter(task => !task.completed);
    saveTasksToStorage(pendingTasks);
    return pendingTasks;
}
