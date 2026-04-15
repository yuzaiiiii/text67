/**
 * 主应用模块
 * 负责应用初始化、事件处理和资源管理
 * @module app
 */

import * as todo from './todo.js';
import * as ui from './ui.js';
import * as storage from './storage.js';
import * as testUtils from './testUtils.js';

/**
 * @typedef {Object} AppState
 * @property {string} currentFilter - 当前筛选条件
 * @property {Object} elements - DOM元素引用
 * @property {Map} eventBindings - 事件绑定记录（用于清理）
 * @property {number|null} deleteTimer - 删除动画定时器ID
 */

/** @type {AppState} */
const appState = {
    currentFilter: 'all',
    elements: null,
    eventBindings: new Map(),
    deleteTimer: null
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
    
    testUtils.exposeTestFunctions();
    
    window.addEventListener('beforeunload', handleBeforeUnload);
}

/**
 * 绑定事件监听器（使用事件委托优化）
 */
function bindEvents() {
    const { addTaskForm, taskList, clearCompletedBtn, filterButtonsContainer } = appState.elements;

    bindEvent(addTaskForm, 'submit', handleAddTask);
    bindEvent(taskList, 'change', handleTaskListChange);
    bindEvent(taskList, 'click', handleTaskListClick);
    bindEvent(clearCompletedBtn, 'click', handleClearCompleted);
    bindEvent(filterButtonsContainer, 'click', handleFilterClick);
}

/**
 * 绑定事件并记录到eventBindings
 * @param {HTMLElement} element - DOM元素
 * @param {string} eventType - 事件类型
 * @param {Function} handler - 事件处理函数
 */
function bindEvent(element, eventType, handler) {
    if (!element) return;
    
    element.addEventListener(eventType, handler);
    
    const key = `${eventType}-${handler.name}`;
    appState.eventBindings.set(key, { element, eventType, handler });
}

/**
 * 解绑所有记录的事件
 */
function unbindAllEvents() {
    appState.eventBindings.forEach(({ element, eventType, handler }) => {
        if (element) {
            element.removeEventListener(eventType, handler);
        }
    });
    appState.eventBindings.clear();
}

/**
 * 处理任务列表的change事件（事件委托）
 * @param {Event} event - 事件对象
 */
function handleTaskListChange(event) {
    const checkbox = event.target;
    if (checkbox.type === 'checkbox') {
        handleToggleTask(checkbox);
    }
}

/**
 * 处理任务列表的click事件（事件委托）
 * @param {Event} event - 事件对象
 */
function handleTaskListClick(event) {
    const deleteBtn = event.target.closest('.delete-btn');
    if (deleteBtn) {
        handleDeleteTask(deleteBtn);
    }
}

/**
 * 处理筛选按钮点击（事件委托）
 * @param {Event} event - 事件对象
 */
function handleFilterClick(event) {
    const filterBtn = event.target.closest('.filter-btn');
    if (filterBtn && filterBtn.dataset.filter) {
        handleFilterChange(filterBtn.dataset.filter);
    }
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
 * @param {HTMLInputElement} checkbox - 复选框元素
 */
function handleToggleTask(checkbox) {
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
 * @param {HTMLElement} deleteBtn - 删除按钮元素
 */
function handleDeleteTask(deleteBtn) {
    const taskItem = deleteBtn.closest('.task-item');
    if (!taskItem) return;

    const taskId = taskItem.dataset.taskId;
    
    if (appState.deleteTimer !== null) {
        clearTimeout(appState.deleteTimer);
    }
    
    taskItem.classList.add('removing');
    
    appState.deleteTimer = setTimeout(() => {
        const success = todo.deleteTask(taskId);
        appState.deleteTimer = null;
        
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
 * 处理页面卸载前的清理
 * @param {Event} event - beforeunload事件
 */
function handleBeforeUnload(event) {
    cleanup();
}

/**
 * 清理所有资源
 */
function cleanup() {
    if (appState.deleteTimer !== null) {
        clearTimeout(appState.deleteTimer);
        appState.deleteTimer = null;
    }

    unbindAllEvents();

    ui.cleanup();

    window.removeEventListener('beforeunload', handleBeforeUnload);
}

/**
 * 页面加载完成后初始化应用
 */
if (document.readyState === 'loading') {
    document.addEventListener('DOMContentLoaded', init);
} else {
    init();
}
