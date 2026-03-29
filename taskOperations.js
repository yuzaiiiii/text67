/**
 * 任务操作模块，提供任务的核心操作功能
 * @module taskOperations
 */

import { getTasks, saveTasks, generateTaskId } from './storage.js';

/**
 * 添加新任务
 * @param {string} taskText - 任务内容文本
 * @returns {Object} 新创建的任务对象
 */
export function addTask(taskText) {
    const tasks = getTasks();
    const newTask = {
        id: generateTaskId(),
        text: taskText.trim(),
        completed: false,
        createdAt: new Date().toISOString()
    };
    
    tasks.push(newTask);
    saveTasks(tasks);
    return newTask;
}

/**
 * 删除指定ID的任务
 * @param {string} taskId - 要删除的任务ID
 * @returns {boolean} 是否成功删除
 */
export function deleteTask(taskId) {
    const tasks = getTasks();
    const taskIndex = tasks.findIndex(task => task.id === taskId);
    
    if (taskIndex === -1) return false;
    
    tasks.splice(taskIndex, 1);
    saveTasks(tasks);
    return true;
}

/**
 * 切换任务的完成状态
 * @param {string} taskId - 要切换状态的任务ID
 * @returns {Object|null} 更新后的任务对象，如果未找到则返回null
 */
export function toggleTaskCompletion(taskId) {
    const tasks = getTasks();
    const task = tasks.find(task => task.id === taskId);
    
    if (!task) return null;
    
    task.completed = !task.completed;
    saveTasks(tasks);
    return task;
}

/**
 * 清空所有已完成的任务
 * @returns {number} 被删除的已完成任务数量
 */
export function clearCompletedTasks() {
    const tasks = getTasks();
    const initialLength = tasks.length;
    const remainingTasks = tasks.filter(task => !task.completed);
    
    saveTasks(remainingTasks);
    return initialLength - remainingTasks.length;
}

/**
 * 获取任务统计信息
 * @returns {Object} 包含总任务数和已完成任务数的统计对象
 */
export function getTaskStats() {
    const tasks = getTasks();
    const total = tasks.length;
    const completed = tasks.filter(task => task.completed).length;
    
    return { total, completed };
}