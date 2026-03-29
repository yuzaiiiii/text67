/**
 * 任务管理核心模块
 * 处理任务的增删改查等核心业务逻辑
 */

import { getTasksFromStorage, saveTasksToStorage, generateTaskId } from './storage.js';

let tasks = [];
let currentFilter = 'all';

/**
 * 初始化任务列表
 */
export function initTasks() {
    tasks = getTasksFromStorage();
}

/**
 * 获取当前任务列表（根据过滤器过滤）
 * @returns {Array} 过滤后的任务数组
 */
export function getFilteredTasks() {
    switch (currentFilter) {
        case 'pending':
            return tasks.filter(task => !task.completed);
        case 'completed':
            return tasks.filter(task => task.completed);
        default:
            return tasks;
    }
}

/**
 * 添加新任务
 * @param {string} taskText - 任务内容
 * @returns {Object} 新创建的任务对象
 */
export function addTask(taskText) {
    const newTask = {
        id: generateTaskId(),
        text: taskText.trim(),
        completed: false,
        createdAt: new Date().toISOString()
    };
    
    tasks.unshift(newTask);
    saveTasksToStorage(tasks);
    return newTask;
}

/**
 * 删除任务
 * @param {string} taskId - 任务ID
 * @returns {boolean} 删除是否成功
 */
export function deleteTask(taskId) {
    const initialLength = tasks.length;
    tasks = tasks.filter(task => task.id !== taskId);
    saveTasksToStorage(tasks);
    return tasks.length < initialLength;
}

/**
 * 切换任务完成状态
 * @param {string} taskId - 任务ID
 * @returns {Object|null} 更新后的任务对象，未找到返回null
 */
export function toggleTaskCompletion(taskId) {
    const task = tasks.find(task => task.id === taskId);
    if (task) {
        task.completed = !task.completed;
        saveTasksToStorage(tasks);
        return task;
    }
    return null;
}

/**
 * 清空已完成的任务
 * @returns {Array} 剩余的任务数组
 */
export function clearCompletedTasks() {
    tasks = tasks.filter(task => !task.completed);
    saveTasksToStorage(tasks);
    return tasks;
}

/**
 * 设置当前过滤器
 * @param {string} filter - 过滤器类型 ('all', 'pending', 'completed')
 */
export function setFilter(filter) {
    currentFilter = filter;
}

/**
 * 获取当前过滤器
 * @returns {string} 当前过滤器
 */
export function getCurrentFilter() {
    return currentFilter;
}

/**
 * 获取任务统计信息
 * @returns {Object} 统计信息对象
 */
export function getTaskStats() {
    const total = tasks.length;
    const completed = tasks.filter(task => task.completed).length;
    const pending = total - completed;
    
    return { total, completed, pending };
}
