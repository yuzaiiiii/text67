/**
 * 主应用程序模块，整合所有功能并处理DOM交互
 * @module main
 */

import { getTasks } from './storage.js';
import { addTask, deleteTask, toggleTaskCompletion, clearCompletedTasks, getTaskStats } from './taskOperations.js';

/**
 * DOM元素引用
 */
const taskInput = document.getElementById('taskInput');
const addTaskBtn = document.getElementById('addTaskBtn');
const taskList = document.getElementById('taskList');
const clearCompletedBtn = document.getElementById('clearCompletedBtn');
const totalTasksSpan = document.getElementById('totalTasks');
const completedTasksSpan = document.getElementById('completedTasks');

/**
 * 初始化应用程序
 */
function initApp() {
    renderTasks();
    updateStats();
    attachEventListeners();
}

/**
 * 渲染任务列表
 */
function renderTasks() {
    const tasks = getTasks();
    taskList.innerHTML = '';
    
    tasks.forEach(task => {
        const taskElement = createTaskElement(task);
        taskList.appendChild(taskElement);
    });
}

/**
 * 创建单个任务的DOM元素
 * @param {Object} task - 任务对象
 * @returns {HTMLLIElement} 任务元素
 */
function createTaskElement(task) {
    const li = document.createElement('li');
    li.className = `task-item ${task.completed ? 'completed' : ''}`;
    li.dataset.id = task.id;
    
    const checkbox = document.createElement('input');
    checkbox.type = 'checkbox';
    checkbox.className = 'task-checkbox';
    checkbox.checked = task.completed;
    
    const taskText = document.createElement('span');
    taskText.className = 'task-text';
    taskText.textContent = task.text;
    
    const deleteBtn = document.createElement('button');
    deleteBtn.className = 'delete-btn';
    deleteBtn.textContent = '删除';
    
    li.appendChild(checkbox);
    li.appendChild(taskText);
    li.appendChild(deleteBtn);
    
    return li;
}

/**
 * 更新任务统计信息
 */
function updateStats() {
    const stats = getTaskStats();
    totalTasksSpan.textContent = `总计: ${stats.total} 个任务`;
    completedTasksSpan.textContent = `已完成: ${stats.completed} 个`;
}

/**
 * 处理添加任务事件
 */
function handleAddTask() {
    const taskText = taskInput.value.trim();
    
    if (!taskText) {
        alert('请输入任务内容！');
        return;
    }
    
    addTask(taskText);
    taskInput.value = '';
    renderTasks();
    updateStats();
}

/**
 * 处理任务列表点击事件（事件委托）
 * @param {Event} event - 点击事件对象
 */
function handleTaskListClick(event) {
    const target = event.target;
    const taskItem = target.closest('.task-item');
    
    if (!taskItem) return;
    
    const taskId = taskItem.dataset.id;
    
    // 点击复选框切换完成状态
    if (target.classList.contains('task-checkbox')) {
        toggleTaskCompletion(taskId);
        taskItem.classList.toggle('completed');
        updateStats();
    }
    
    // 点击删除按钮删除任务
    if (target.classList.contains('delete-btn')) {
        if (confirm('确定要删除这个任务吗？')) {
            deleteTask(taskId);
            renderTasks();
            updateStats();
        }
    }
}

/**
 * 处理清空已完成任务事件
 */
function handleClearCompleted() {
    const deletedCount = clearCompletedTasks();
    
    if (deletedCount > 0) {
        alert(`已清除 ${deletedCount} 个已完成任务`);
        renderTasks();
        updateStats();
    } else {
        alert('没有已完成的任务需要清除');
    }
}

/**
 * 处理回车键添加任务
 * @param {KeyboardEvent} event - 键盘事件对象
 */
function handleKeyPress(event) {
    if (event.key === 'Enter') {
        handleAddTask();
    }
}

/**
 * 绑定所有事件监听器
 */
function attachEventListeners() {
    addTaskBtn.addEventListener('click', handleAddTask);
    taskList.addEventListener('click', handleTaskListClick);
    clearCompletedBtn.addEventListener('click', handleClearCompleted);
    taskInput.addEventListener('keypress', handleKeyPress);
}

// 页面加载完成后初始化应用
document.addEventListener('DOMContentLoaded', initApp);