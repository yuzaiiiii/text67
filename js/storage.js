/**
 * 本地存储模块
 * 负责与 localStorage 进行数据交互
 * @module storage
 */

const STORAGE_KEY = 'todoListData';

/**
 * 从本地存储获取所有任务数据
 * @returns {Array} 任务数组，如果没有数据则返回空数组
 */
export function getTasks() {
    try {
        const data = localStorage.getItem(STORAGE_KEY);
        return data ? JSON.parse(data) : [];
    } catch (error) {
        console.error('读取本地存储失败:', error);
        return [];
    }
}

/**
 * 保存任务数据到本地存储
 * @param {Array} tasks - 任务数组
 * @returns {boolean} 是否保存成功
 */
export function saveTasks(tasks) {
    try {
        localStorage.setItem(STORAGE_KEY, JSON.stringify(tasks));
        return true;
    } catch (error) {
        console.error('保存到本地存储失败:', error);
        return false;
    }
}

/**
 * 清空本地存储中的所有任务数据
 * @returns {boolean} 是否清空成功
 */
export function clearTasks() {
    try {
        localStorage.removeItem(STORAGE_KEY);
        return true;
    } catch (error) {
        console.error('清空本地存储失败:', error);
        return false;
    }
}

/**
 * 检查浏览器是否支持 localStorage
 * @returns {boolean} 是否支持
 */
export function isStorageAvailable() {
    try {
        const testKey = '__storage_test__';
        localStorage.setItem(testKey, testKey);
        localStorage.removeItem(testKey);
        return true;
    } catch (error) {
        return false;
    }
}
