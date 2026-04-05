/**
 * UI操作模块
 * 负责页面元素的渲染和交互
 */

/**
 * 创建任务列表项DOM元素
 * @param {Object} task - 任务对象
 * @returns {HTMLElement} 任务列表项元素
 */
function createTaskElement(task) {
    const li = document.createElement('li');
    li.className = 'task-item';
    if (task.completed) {
        li.classList.add('completed');
    }
    li.dataset.id = task.id;

    const checkbox = document.createElement('input');
    checkbox.type = 'checkbox';
    checkbox.className = 'task-checkbox';
    checkbox.checked = task.completed;
    checkbox.addEventListener('change', () => {
        toggleTaskCompletion(task.id);
        renderTasks();
        updateStats();
    });

    const span = document.createElement('span');
    span.className = 'task-text';
    span.textContent = task.text;

    const deleteBtn = document.createElement('button');
    deleteBtn.className = 'delete-btn';
    deleteBtn.textContent = '删除';
    deleteBtn.addEventListener('click', () => {
        deleteTask(task.id);
        renderTasks();
        updateStats();
    });

    li.appendChild(checkbox);
    li.appendChild(span);
    li.appendChild(deleteBtn);

    return li;
}

/**
 * 渲染任务列表
 */
function renderTasks() {
    const taskList = document.getElementById('taskList');
    const emptyState = document.getElementById('emptyState');
    const tasks = getTasksFromStorage();

    taskList.innerHTML = '';

    if (tasks.length === 0) {
        emptyState.style.display = 'block';
    } else {
        emptyState.style.display = 'none';
        tasks.forEach(task => {
            const taskElement = createTaskElement(task);
            taskList.appendChild(taskElement);
        });
    }
}

/**
 * 更新统计信息显示
 */
function updateStats() {
    const stats = getTaskStats();
    const statsText = document.getElementById('statsText');
    const clearBtn = document.getElementById('clearCompletedBtn');

    statsText.textContent = `总计: ${stats.total} | 已完成: ${stats.completed}`;
    clearBtn.style.display = stats.completed > 0 ? 'inline-block' : 'none';
}

/**
 * 清空输入框
 */
function clearInput() {
    const input = document.getElementById('taskInput');
    input.value = '';
    input.focus();
}
