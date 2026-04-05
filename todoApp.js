/**
 * 应用入口模块
 * 负责初始化和事件绑定
 */

/**
 * 初始化应用
 */
function initApp() {
    bindEvents();
    renderTasks();
    updateStats();
}

/**
 * 绑定事件监听器
 */
function bindEvents() {
    const addBtn = document.getElementById('addBtn');
    const taskInput = document.getElementById('taskInput');
    const clearCompletedBtn = document.getElementById('clearCompletedBtn');

    addBtn.addEventListener('click', handleAddTask);
    taskInput.addEventListener('keypress', (e) => {
        if (e.key === 'Enter') {
            handleAddTask();
        }
    });
    clearCompletedBtn.addEventListener('click', handleClearCompleted);
}

/**
 * 处理添加任务
 */
function handleAddTask() {
    const taskInput = document.getElementById('taskInput');
    const text = taskInput.value.trim();

    if (text) {
        addTask(text);
        clearInput();
        renderTasks();
        updateStats();
    }
}

/**
 * 处理清空已完成任务
 */
function handleClearCompleted() {
    if (confirm('确定要清空所有已完成的任务吗？')) {
        clearCompletedTasks();
        renderTasks();
        updateStats();
    }
}

document.addEventListener('DOMContentLoaded', initApp);
