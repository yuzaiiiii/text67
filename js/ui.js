/**
 * UI渲染模块
 * 负责页面元素的渲染和DOM操作，包含性能优化
 * @module ui
 */

/** @type {number|null} 时间格式化定时器ID */
let timeFormatTimer = null;

/** @type {number} 时间格式化更新间隔（毫秒） */
const TIME_FORMAT_INTERVAL = 60000;

/**
 * 格式化时间戳为可读字符串
 * @param {number} timestamp - 时间戳
 * @returns {string} 格式化后的时间字符串
 */
function formatTime(timestamp) {
    const date = new Date(timestamp);
    const now = new Date();
    const diffMs = now - timestamp;
    const diffMins = Math.floor(diffMs / 60000);
    const diffHours = Math.floor(diffMs / 3600000);
    const diffDays = Math.floor(diffMs / 86400000);

    if (diffMins < 1) {
        return '刚刚';
    } else if (diffMins < 60) {
        return `${diffMins}分钟前`;
    } else if (diffHours < 24) {
        return `${diffHours}小时前`;
    } else if (diffDays < 7) {
        return `${diffDays}天前`;
    } else {
        return date.toLocaleDateString('zh-CN', {
            month: 'short',
            day: 'numeric'
        });
    }
}

/**
 * 创建任务项HTML元素
 * @param {Object} task - 任务对象
 * @param {string} task.id - 任务ID
 * @param {string} task.text - 任务内容
 * @param {boolean} task.completed - 是否完成
 * @param {number} task.createdAt - 创建时间戳
 * @returns {HTMLElement} 任务项元素
 */
export function createTaskElement(task) {
    const li = document.createElement('li');
    li.className = `task-item ${task.completed ? 'completed' : ''}`;
    li.dataset.taskId = task.id;
    li.dataset.createdAt = task.createdAt;

    li.innerHTML = `
        <label class="task-checkbox">
            <input type="checkbox" ${task.completed ? 'checked' : ''}>
            <span class="checkbox-custom"></span>
        </label>
        <span class="task-text">${escapeHtml(task.text)}</span>
        <span class="task-time">${formatTime(task.createdAt)}</span>
        <button class="delete-btn" type="button">删除</button>
    `;

    return li;
}

/**
 * 转义HTML特殊字符
 * @param {string} text - 原始文本
 * @returns {string} 转义后的文本
 */
function escapeHtml(text) {
    const div = document.createElement('div');
    div.textContent = text;
    return div.innerHTML;
}

/**
 * 渲染任务列表
 * @param {HTMLElement} container - 任务列表容器
 * @param {Array} tasks - 任务数组
 * @param {HTMLElement} emptyState - 空状态元素
 */
export function renderTaskList(container, tasks, emptyState) {
    const fragment = document.createDocumentFragment();

    if (tasks.length === 0) {
        container.innerHTML = '';
        emptyState.style.display = 'block';
        stopTimeFormatUpdate();
        return;
    }

    emptyState.style.display = 'none';

    tasks.forEach(task => {
        const taskElement = createTaskElement(task);
        fragment.appendChild(taskElement);
    });

    container.innerHTML = '';
    container.appendChild(fragment);

    startTimeFormatUpdate(container);
}

/**
 * 启动时间格式化定时更新
 * @param {HTMLElement} container - 任务列表容器
 */
function startTimeFormatUpdate(container) {
    stopTimeFormatUpdate();
    
    timeFormatTimer = setInterval(() => {
        const taskItems = container.querySelectorAll('.task-item');
        taskItems.forEach(item => {
            const createdAt = parseInt(item.dataset.createdAt, 10);
            const timeEl = item.querySelector('.task-time');
            if (timeEl && createdAt) {
                timeEl.textContent = formatTime(createdAt);
            }
        });
    }, TIME_FORMAT_INTERVAL);
}

/**
 * 停止时间格式化定时更新
 */
function stopTimeFormatUpdate() {
    if (timeFormatTimer !== null) {
        clearInterval(timeFormatTimer);
        timeFormatTimer = null;
    }
}

/**
 * 更新统计信息显示
 * @param {Object} stats - 统计信息
 * @param {number} stats.total - 总任务数
 * @param {number} stats.pending - 待完成任务数
 * @param {number} stats.completed - 已完成任务数
 */
export function updateStats(stats) {
    const totalEl = document.getElementById('totalCount');
    const pendingEl = document.getElementById('pendingCount');
    const completedEl = document.getElementById('completedCount');

    if (totalEl) totalEl.textContent = stats.total;
    if (pendingEl) pendingEl.textContent = stats.pending;
    if (completedEl) completedEl.textContent = stats.completed;
}

/**
 * 更新筛选按钮状态
 * @param {string} activeFilter - 当前激活的筛选条件
 */
export function updateFilterButtons(activeFilter) {
    const buttons = document.querySelectorAll('.filter-btn');
    buttons.forEach(btn => {
        if (btn.dataset.filter === activeFilter) {
            btn.classList.add('active');
        } else {
            btn.classList.remove('active');
        }
    });
}

/**
 * 清空输入框
 * @param {HTMLInputElement} input - 输入框元素
 */
export function clearInput(input) {
    input.value = '';
    input.focus();
}

/**
 * 显示提示消息
 * @param {string} message - 消息内容
 * @param {string} type - 消息类型 ('success', 'error', 'info')
 */
export function showToast(message, type = 'info') {
    const existingToast = document.querySelector('.toast');
    if (existingToast) {
        existingToast.remove();
    }

    const toast = document.createElement('div');
    toast.className = `toast toast-${type}`;
    toast.textContent = message;

    const styles = `
        position: fixed;
        top: 20px;
        left: 50%;
        transform: translateX(-50%);
        padding: 12px 24px;
        border-radius: 8px;
        font-size: 0.9rem;
        font-weight: 500;
        z-index: 1000;
        animation: slideIn 0.3s ease;
        box-shadow: 0 4px 12px rgba(0, 0, 0, 0.15);
    `;

    const typeStyles = {
        success: 'background: #22c55e; color: white;',
        error: 'background: #ef4444; color: white;',
        info: 'background: #6366f1; color: white;'
    };

    toast.style.cssText = styles + (typeStyles[type] || typeStyles.info);
    document.body.appendChild(toast);

    const removeTimer = setTimeout(() => {
        toast.style.animation = 'fadeOut 0.3s ease forwards';
        setTimeout(() => {
            if (toast.parentNode) {
                toast.remove();
            }
        }, 300);
    }, 2000);

    toast.dataset.timerId = removeTimer;
}

/**
 * 获取DOM元素引用
 * @returns {Object} 包含所有关键DOM元素的对象
 */
export function getDOMElements() {
    return {
        addTaskForm: document.getElementById('addTaskForm'),
        taskInput: document.getElementById('taskInput'),
        taskList: document.getElementById('taskList'),
        emptyState: document.getElementById('emptyState'),
        clearCompletedBtn: document.getElementById('clearCompletedBtn'),
        filterButtonsContainer: document.getElementById('filterButtonsContainer')
    };
}

/**
 * 清理资源（定时器等）
 */
export function cleanup() {
    stopTimeFormatUpdate();
    
    const toasts = document.querySelectorAll('.toast');
    toasts.forEach(toast => {
        if (toast.dataset.timerId) {
            clearTimeout(parseInt(toast.dataset.timerId, 10));
        }
        toast.remove();
    });
}
