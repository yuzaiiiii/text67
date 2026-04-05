/**
 * 本地存储管理模块
 * 负责任务数据的持久化存储
 */

const STORAGE_KEY = 'todoList';

/**
 * 从本地存储获取任务列表
 * @returns {Array} 任务列表
 */
function getTasksFromStorage() {
    const stored = localStorage.getItem(STORAGE_KEY);
    return stored ? JSON.parse(stored) : [];
}

/**
 * 保存任务列表到本地存储
 * @param {Array} tasks - 任务列表
 */
function saveTasksToStorage(tasks) {
    localStorage.setItem(STORAGE_KEY, JSON.stringify(tasks));
}

/**
 * 生成唯一ID
 * @returns {string} 唯一ID
 */
function generateUniqueId() {
    return Date.now().toString(36) + Math.random().toString(36).substr(2);
}

/**
 * 添加任务
 * @param {string} text - 任务文本
 * @returns {Object} 新任务对象
 */
function addTask(text) {
    const tasks = getTasksFromStorage();
    const newTask = {
        id: generateUniqueId(),
        text: text.trim(),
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
 */
function deleteTask(taskId) {
    const tasks = getTasksFromStorage();
    const filteredTasks = tasks.filter(task => task.id !== taskId);
    saveTasksToStorage(filteredTasks);
}

/**
 * 切换任务完成状态
 * @param {string} taskId - 任务ID
 */
function toggleTaskCompletion(taskId) {
    const tasks = getTasksFromStorage();
    const task = tasks.find(t => t.id === taskId);
    if (task) {
        task.completed = !task.completed;
        saveTasksToStorage(tasks);
    }
}

/**
 * 清空所有已完成任务
 */
function clearCompletedTasks() {
    const tasks = getTasksFromStorage();
    const filteredTasks = tasks.filter(task => !task.completed);
    saveTasksToStorage(filteredTasks);
}

/**
 * 获取任务统计信息
 * @returns {Object} 统计信息
 */
function getTaskStats() {
    const tasks = getTasksFromStorage();
    const total = tasks.length;
    const completed = tasks.filter(task => task.completed).length;
    return { total, completed };
}
