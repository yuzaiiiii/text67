/**
 * 本地存储模块，负责管理任务数据的持久化存储
 * @module storage
 */

const STORAGE_KEY = 'todoListTasks';

/**
 * 从本地存储中获取所有任务
 * @returns {Array} 任务数组，每个任务包含id、text、completed属性
 */
export function getTasks() {
    const tasksJson = localStorage.getItem(STORAGE_KEY);
    return tasksJson ? JSON.parse(tasksJson) : [];
}

/**
 * 将任务数组保存到本地存储
 * @param {Array} tasks - 要保存的任务数组
 */
export function saveTasks(tasks) {
    localStorage.setItem(STORAGE_KEY, JSON.stringify(tasks));
}

/**
 * 生成唯一的任务ID
 * @returns {string} 唯一的任务ID
 */
export function generateTaskId() {
    return Date.now().toString(36) + Math.random().toString(36).substr(2);
}