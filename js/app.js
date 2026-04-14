/**
 * 主应用模块
 * 负责应用初始化和事件处理
 * @module app
 */

import * as todo from './todo.js';
import * as ui from './ui.js';
import * as storage from './storage.js';

/**
 * @typedef {Object} AppState
 * @property {string} currentFilter - 当前筛选条件
 * @property {Object} elements - DOM元素引用
 */

/** @type {AppState} */
const appState = {
    currentFilter: 'all',
    elements: null
};

/**
 * 初始化应用
 */
function init() {
    if (!storage.isStorageAvailable()) {
        ui.showToast('您的浏览器不支持本地存储，数据将无法保存', 'error');
    }

    appState.elements = ui.getDOMElements();
    bindEvents();
    renderFull();
}

/**
 * 绑定事件监听器
 */
function bindEvents() {
    const { addTaskForm, taskList, clearCompletedBtn, filterButtons } = appState.elements;

    addTaskForm.addEventListener('submit', handleAddTask);
    taskList.addEventListener('change', handleToggleTask);
    taskList.addEventListener('click', handleDeleteTask);
    clearCompletedBtn.addEventListener('click', handleClearCompleted);

    filterButtons.forEach(btn => {
        btn.addEventListener('click', () => handleFilterChange(btn.dataset.filter));
    });
}

/**
 * 渲染统计信息
 */
function renderStats() {
    const stats = todo.getTaskStats();
    ui.updateStats(stats);
}

/**
 * 渲染任务列表
 */
function renderTaskList() {
    const { taskList, emptyState } = appState.elements;
    const tasks = todo.getFilteredTasks(appState.currentFilter);
    ui.renderTaskList(taskList, tasks, emptyState);
}

/**
 * 完整渲染（统计 + 任务列表）
 * 用于数据发生结构性变化时（新增、删除、清空）
 */
function renderFull() {
    renderStats();
    renderTaskList();
}

/**
 * 处理添加任务
 * @param {Event} event - 表单提交事件
 */
function handleAddTask(event) {
    event.preventDefault();
    
    const { taskInput } = appState.elements;
    const text = taskInput.value.trim();

    if (!text) {
        ui.showToast('请输入任务内容', 'error');
        taskInput.focus();
        return;
    }

    const newTask = todo.addTask(text);
    
    if (newTask) {
        ui.clearInput(taskInput);
        renderFull();
        ui.showToast('任务添加成功', 'success');
    } else {
        ui.showToast('添加任务失败', 'error');
    }
}

/**
 * 处理切换任务完成状态
 * @param {Event} event - 复选框变化事件
 */
function handleToggleTask(event) {
    const checkbox = event.target;
    if (checkbox.type !== 'checkbox') return;

    const taskItem = checkbox.closest('.task-item');
    if (!taskItem) return;

    const taskId = taskItem.dataset.taskId;
    const updatedTask = todo.toggleTask(taskId);

    if (updatedTask) {
        renderStats();
        
        if (appState.currentFilter === 'all') {
            updateSingleTaskItem(taskItem, updatedTask);
        } else {
            renderTaskList();
        }

        if (updatedTask.completed) {
            ui.showToast('任务已完成 ✓', 'success');
        }
    }
}

/**
 * 更新单个任务项的UI状态
 * @param {HTMLElement} taskItem - 任务项元素
 * @param {Object} task - 更新后的任务对象
 */
function updateSingleTaskItem(taskItem, task) {
    if (task.completed) {
        taskItem.classList.add('completed');
    } else {
        taskItem.classList.remove('completed');
    }
}

/**
 * 处理删除任务
 * @param {Event} event - 点击事件
 */
function handleDeleteTask(event) {
    const deleteBtn = event.target.closest('.delete-btn');
    if (!deleteBtn) return;

    const taskItem = deleteBtn.closest('.task-item');
    if (!taskItem) return;

    const taskId = taskItem.dataset.taskId;
    
    taskItem.classList.add('removing');
    
    setTimeout(() => {
        const success = todo.deleteTask(taskId);
        if (success) {
            renderFull();
            ui.showToast('任务已删除', 'info');
        } else {
            ui.showToast('删除任务失败', 'error');
            taskItem.classList.remove('removing');
        }
    }, 300);
}

/**
 * 处理清空已完成任务
 */
function handleClearCompleted() {
    const stats = todo.getTaskStats();
    
    if (stats.completed === 0) {
        ui.showToast('没有已完成的任务', 'info');
        return;
    }

    const deletedCount = todo.clearCompletedTasks();
    
    if (deletedCount > 0) {
        renderFull();
        ui.showToast(`已清空 ${deletedCount} 个已完成任务`, 'success');
    }
}

/**
 * 处理筛选条件变化
 * @param {string} filter - 新的筛选条件
 */
function handleFilterChange(filter) {
    if (filter === appState.currentFilter) return;

    appState.currentFilter = filter;
    ui.updateFilterButtons(filter);
    renderTaskList();
}

/**
 * 页面加载完成后初始化应用
 */
if (document.readyState === 'loading') {
    document.addEventListener('DOMContentLoaded', init);
} else {
    init();
}
