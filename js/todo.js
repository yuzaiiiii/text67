/**
 * 任务数据模型模块
 * 负责任务数据的管理和操作，包含内存缓存优化
 * @module todo
 */

import * as storage from './storage.js';

/**
 * @typedef {Object} Task
 * @property {string} id - 任务唯一标识符
 * @property {string} text - 任务内容
 * @property {boolean} completed - 是否完成
 * @property {number} createdAt - 创建时间戳
 * @property {number|null} completedAt - 完成时间戳
 */

/** @type {Task[]|null} 内存缓存，减少localStorage读写 */
let cachedTasks = null;

/**
 * 生成唯一任务ID
 * @returns {string} 唯一ID
 */
function generateId() {
    return Date.now().toString(36) + Math.random().toString(36).substr(2);
}

/**
 * 从存储加载数据到内存缓存
 * @returns {Task[]} 任务数组
 */
function loadFromStorage() {
    if (cachedTasks === null) {
        cachedTasks = storage.getTasks();
    }
    return cachedTasks;
}

/**
 * 保存内存缓存到存储
 * @returns {boolean} 是否保存成功
 */
function saveToStorage() {
    if (cachedTasks !== null) {
        return storage.saveTasks(cachedTasks);
    }
    return false;
}

/**
 * 清除内存缓存（用于测试或重置）
 */
export function clearCache() {
    cachedTasks = null;
}

/**
 * 创建新任务
 * @param {string} text - 任务内容
 * @returns {Task} 新任务对象
 */
export function createTask(text) {
    return {
        id: generateId(),
        text: text.trim(),
        completed: false,
        createdAt: Date.now(),
        completedAt: null
    };
}

/**
 * 获取所有任务
 * @returns {Task[]} 任务数组
 */
export function getAllTasks() {
    return loadFromStorage();
}

/**
 * 根据ID获取任务
 * @param {string} taskId - 任务ID
 * @returns {Task|null} 任务对象，未找到返回null
 */
export function getTaskById(taskId) {
    const tasks = loadFromStorage();
    return tasks.find(task => task.id === taskId) || null;
}

/**
 * 添加新任务
 * @param {string} text - 任务内容
 * @returns {Task|null} 添加成功返回任务对象，失败返回null
 */
export function addTask(text) {
    if (!text || !text.trim()) {
        return null;
    }

    const tasks = loadFromStorage();
    const newTask = createTask(text);
    tasks.unshift(newTask);
    
    if (saveToStorage()) {
        return newTask;
    }
    return null;
}

/**
 * 批量添加任务（用于测试数据生成）
 * @param {string[]} texts - 任务内容数组
 * @returns {Task[]} 添加成功的任务数组
 */
export function addTasksBatch(texts) {
    if (!texts || !Array.isArray(texts) || texts.length === 0) {
        return [];
    }

    const tasks = loadFromStorage();
    const addedTasks = [];

    for (const text of texts) {
        if (text && text.trim()) {
            const newTask = createTask(text);
            tasks.unshift(newTask);
            addedTasks.push(newTask);
        }
    }

    if (saveToStorage()) {
        return addedTasks;
    }
    return [];
}

/**
 * 删除任务
 * @param {string} taskId - 任务ID
 * @returns {boolean} 是否删除成功
 */
export function deleteTask(taskId) {
    const tasks = loadFromStorage();
    const index = tasks.findIndex(task => task.id === taskId);
    
    if (index === -1) {
        return false;
    }
    
    tasks.splice(index, 1);
    return saveToStorage();
}

/**
 * 切换任务完成状态
 * @param {string} taskId - 任务ID
 * @returns {Task|null} 更新后的任务对象，失败返回null
 */
export function toggleTask(taskId) {
    const tasks = loadFromStorage();
    const task = tasks.find(t => t.id === taskId);
    
    if (!task) {
        return null;
    }
    
    task.completed = !task.completed;
    task.completedAt = task.completed ? Date.now() : null;
    
    if (saveToStorage()) {
        return task;
    }
    return null;
}

/**
 * 清空所有已完成的任务
 * @returns {number} 被删除的任务数量
 */
export function clearCompletedTasks() {
    const tasks = loadFromStorage();
    const completedCount = tasks.filter(task => task.completed).length;
    const remainingTasks = tasks.filter(task => !task.completed);
    
    cachedTasks = remainingTasks;
    
    if (saveToStorage()) {
        return completedCount;
    }
    return 0;
}

/**
 * 清空所有任务（用于测试）
 * @returns {boolean} 是否清空成功
 */
export function clearAllTasks() {
    cachedTasks = [];
    return storage.clearTasks();
}

/**
 * 获取任务统计信息
 * @returns {Object} 统计信息
 * @property {number} total - 总任务数
 * @property {number} pending - 待完成任务数
 * @property {number} completed - 已完成任务数
 */
export function getTaskStats() {
    const tasks = loadFromStorage();
    const total = tasks.length;
    const completed = tasks.filter(task => task.completed).length;
    const pending = total - completed;
    
    return { total, pending, completed };
}

/**
 * 根据筛选条件获取任务
 * @param {string} filter - 筛选条件 ('all', 'pending', 'completed')
 * @returns {Task[]} 筛选后的任务数组
 */
export function getFilteredTasks(filter) {
    const tasks = loadFromStorage();
    
    switch (filter) {
        case 'pending':
            return tasks.filter(task => !task.completed);
        case 'completed':
            return tasks.filter(task => task.completed);
        default:
            return tasks;
    }
}
