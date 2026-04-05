/**
 * 本地存储管理模块
 */

/**
 * 从本地存储获取任务列表
 * @returns {Array} 任务列表
 */
function getTodosFromStorage() {
    const todos = localStorage.getItem('todos');
    return todos ? JSON.parse(todos) : [];
}

/**
 * 保存任务列表到本地存储
 * @param {Array} todos 任务列表
 */
function saveTodosToStorage(todos) {
    localStorage.setItem('todos', JSON.stringify(todos));
}
