/**
 * 主脚本文件，处理DOM操作和事件
 */

// 初始化TodoManager
const todoManager = new TodoManager();

// DOM元素
const todoInput = document.getElementById('todo-input');
const addTodoBtn = document.getElementById('add-todo');
const todoList = document.getElementById('todo-list');
const clearCompletedBtn = document.getElementById('clear-completed');
const searchInput = document.getElementById('search-input');
const prioritySelect = document.getElementById('priority-select');
const todoCount = document.getElementById('todo-count');
const completedCount = document.getElementById('completed-count');

/**
 * 渲染任务列表
 * @param {Array} todos 任务列表
 */
function renderTodos(todos = null) {
    const tasksToRender = todos || todoManager.getTodos();
    todoList.innerHTML = '';

    tasksToRender.forEach(todo => {
        const li = document.createElement('li');
        li.className = `todo-item ${todo.completed ? 'completed' : ''} priority-${todo.priority}`;
        li.innerHTML = `
            <input type="checkbox" ${todo.completed ? 'checked' : ''} data-id="${todo.id}">
            <span class="todo-text">${todo.text}</span>
            <button class="edit-btn" data-id="${todo.id}">编辑</button>
            <button class="delete-btn" data-id="${todo.id}">删除</button>
        `;
        todoList.appendChild(li);
    });

    // 更新统计信息
    updateStats();
    // 绑定事件
    bindTodoEvents();
}

/**
 * 绑定任务事件
 */
function bindTodoEvents() {
    // 绑定复选框事件
    const checkboxes = todoList.querySelectorAll('input[type="checkbox"]');
    checkboxes.forEach(checkbox => {
        checkbox.addEventListener('change', function() {
            const id = parseInt(this.dataset.id);
            todoManager.toggleTodo(id);
            renderTodos();
        });
    });

    // 绑定删除按钮事件
    const deleteBtns = todoList.querySelectorAll('.delete-btn');
    deleteBtns.forEach(btn => {
        btn.addEventListener('click', function() {
            const id = parseInt(this.dataset.id);
            todoManager.deleteTodo(id);
            renderTodos();
        });
    });

    // 绑定编辑按钮事件
    const editBtns = todoList.querySelectorAll('.edit-btn');
    editBtns.forEach(btn => {
        btn.addEventListener('click', function() {
            const id = parseInt(this.dataset.id);
            const li = this.closest('.todo-item');
            const todoText = li.querySelector('.todo-text');
            const currentText = todoText.textContent;

            // 创建编辑输入框
            const editInput = document.createElement('input');
            editInput.type = 'text';
            editInput.className = 'edit-input';
            editInput.value = currentText;

            // 替换文本为输入框
            li.replaceChild(editInput, todoText);
            editInput.focus();

            // 处理编辑完成
            editInput.addEventListener('keypress', function(e) {
                if (e.key === 'Enter') {
                    const newText = editInput.value;
                    todoManager.editTodo(id, newText);
                    renderTodos();
                }
            });

            // 处理编辑取消
            editInput.addEventListener('blur', function() {
                renderTodos();
            });
        });
    });
}

/**
 * 更新统计信息
 */
function updateStats() {
    const stats = todoManager.getStats();
    todoCount.textContent = stats.total;
    completedCount.textContent = stats.completed;
}

/**
 * 添加任务事件
 */
function handleAddTodo() {
    const text = todoInput.value;
    const priority = prioritySelect.value;
    todoManager.addTodo(text, priority);
    todoInput.value = '';
    prioritySelect.value = 'medium';
    renderTodos();
}

/**
 * 清空已完成任务事件
 */
function handleClearCompleted() {
    todoManager.clearCompleted();
    renderTodos();
}

/**
 * 搜索任务事件
 */
function handleSearch() {
    const query = searchInput.value;
    const filteredTodos = todoManager.searchTodos(query);
    renderTodos(filteredTodos);
}

// 绑定事件
addTodoBtn.addEventListener('click', handleAddTodo);
todoInput.addEventListener('keypress', function(e) {
    if (e.key === 'Enter') {
        handleAddTodo();
    }
});
clearCompletedBtn.addEventListener('click', handleClearCompleted);
searchInput.addEventListener('input', handleSearch);

// 初始化渲染
renderTodos();
