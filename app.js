/**
 * TODO List 应用主入口
 * 整合所有模块，处理UI交互和事件监听
 */

import { 
    initTasks, 
    getFilteredTasks, 
    addTask, 
    deleteTask, 
    toggleTaskCompletion, 
    clearCompletedTasks, 
    setFilter, 
    getCurrentFilter, 
    getTaskStats 
} from './taskManager.js';

/**
 * DOM 元素引用
 */
const elements = {
    addTaskForm: document.getElementById('addTaskForm'),
    taskInput: document.getElementById('taskInput'),
    taskList: document.getElementById('taskList'),
    clearCompletedBtn: document.getElementById('clearCompletedBtn'),
    filterBtns: document.querySelectorAll('.filter-btn'),
    totalCount: document.getElementById('totalCount'),
    completedCount: document.getElementById('completedCount'),
    pendingCount: document.getElementById('pendingCount')
};

/**
 * 渲染任务列表
 */
function renderTaskList() {
    const tasks = getFilteredTasks();
    
    if (tasks.length === 0) {
        renderEmptyState();
        return;
    }
    
    elements.taskList.innerHTML = tasks.map(task => `
        <li class="task-item ${task.completed ? 'completed' : ''}" data-id="${task.id}">
            <input 
                type="checkbox" 
                class="task-checkbox" 
                ${task.completed ? 'checked' : ''}
                data-id="${task.id}"
            >
            <span class="task-text">${escapeHtml(task.text)}</span>
            <button class="task-delete" data-id="${task.id}">删除</button>
        </li>
    `).join('');
    
    addTaskEventListeners();
}

/**
 * 渲染空状态
 */
function renderEmptyState() {
    const currentFilter = getCurrentFilter();
    let message = '';
    
    switch (currentFilter) {
        case 'pending':
            message = '太棒了！没有待完成的任务 🎉';
            break;
        case 'completed':
            message = '还没有已完成的任务，加油！💪';
            break;
        default:
            message = '还没有任务，添加一个吧！✨';
    }
    
    elements.taskList.innerHTML = `
        <li class="empty-state">
            <div class="empty-state-icon">📋</div>
            <div class="empty-state-text">${message}</div>
        </li>
    `;
}

/**
 * 更新任务统计信息
 */
function updateTaskStats() {
    const stats = getTaskStats();
    elements.totalCount.textContent = stats.total;
    elements.completedCount.textContent = stats.completed;
    elements.pendingCount.textContent = stats.pending;
}

/**
 * 处理添加任务表单提交
 * @param {Event} event - 表单提交事件
 */
function handleAddTask(event) {
    event.preventDefault();
    
    const taskText = elements.taskInput.value.trim();
    
    if (!taskText) {
        elements.taskInput.focus();
        return;
    }
    
    addTask(taskText);
    elements.taskInput.value = '';
    elements.taskInput.focus();
    
    renderTaskList();
    updateTaskStats();
}

/**
 * 处理任务复选框点击
 * @param {Event} event - 点击事件
 */
function handleCheckboxClick(event) {
    if (event.target.classList.contains('task-checkbox')) {
        const taskId = event.target.dataset.id;
        toggleTaskCompletion(taskId);
        renderTaskList();
        updateTaskStats();
    }
}

/**
 * 处理删除按钮点击
 * @param {Event} event - 点击事件
 */
function handleDeleteClick(event) {
    if (event.target.classList.contains('task-delete')) {
        const taskId = event.target.dataset.id;
        deleteTask(taskId);
        renderTaskList();
        updateTaskStats();
    }
}

/**
 * 处理清空已完成按钮点击
 */
function handleClearCompleted() {
    clearCompletedTasks();
    renderTaskList();
    updateTaskStats();
}

/**
 * 处理过滤器按钮点击
 * @param {Event} event - 点击事件
 */
function handleFilterClick(event) {
    if (event.target.classList.contains('filter-btn')) {
        const filter = event.target.dataset.filter;
        setFilter(filter);
        
        elements.filterBtns.forEach(btn => {
            btn.classList.remove('active');
        });
        event.target.classList.add('active');
        
        renderTaskList();
    }
}

/**
 * 为任务列表添加事件监听器
 */
function addTaskEventListeners() {
    elements.taskList.removeEventListener('click', handleCheckboxClick);
    elements.taskList.removeEventListener('click', handleDeleteClick);
    elements.taskList.addEventListener('click', handleCheckboxClick);
    elements.taskList.addEventListener('click', handleDeleteClick);
}

/**
 * HTML 转义，防止XSS攻击
 * @param {string} text - 要转义的文本
 * @returns {string} 转义后的文本
 */
function escapeHtml(text) {
    const div = document.createElement('div');
    div.textContent = text;
    return div.innerHTML;
}

/**
 * 初始化应用
 */
function initApp() {
    initTasks();
    renderTaskList();
    updateTaskStats();
    
    elements.addTaskForm.addEventListener('submit', handleAddTask);
    elements.clearCompletedBtn.addEventListener('click', handleClearCompleted);
    
    elements.filterBtns.forEach(btn => {
        btn.addEventListener('click', handleFilterClick);
    });
    
    elements.taskInput.focus();
}

/**
 * 页面加载完成后初始化应用
 */
document.addEventListener('DOMContentLoaded', initApp);
