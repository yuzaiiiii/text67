/**
 * 任务管理模块
 */

/**
 * 任务类
 * @param {string} text 任务文本
 * @param {boolean} completed 是否完成
 * @param {string} priority 任务优先级
 */
class Todo {
    constructor(text, completed = false, priority = 'medium') {
        this.id = Date.now();
        this.text = text;
        this.completed = completed;
        this.priority = priority;
    }
}

/**
 * 任务管理类
 */
class TodoManager {
    constructor() {
        this.todos = getTodosFromStorage();
    }

    /**
     * 添加任务
     * @param {string} text 任务文本
     * @param {string} priority 任务优先级
     */
    addTodo(text, priority = 'medium') {
        if (text.trim() === '') return;
        const todo = new Todo(text, false, priority);
        this.todos.push(todo);
        this.saveTodos();
        return todo;
    }

    /**
     * 删除任务
     * @param {number} id 任务ID
     */
    deleteTodo(id) {
        this.todos = this.todos.filter(todo => todo.id !== id);
        this.saveTodos();
    }

    /**
     * 切换任务完成状态
     * @param {number} id 任务ID
     */
    toggleTodo(id) {
        this.todos = this.todos.map(todo => {
            if (todo.id === id) {
                return { ...todo, completed: !todo.completed };
            }
            return todo;
        });
        this.saveTodos();
    }

    /**
     * 编辑任务
     * @param {number} id 任务ID
     * @param {string} text 新的任务文本
     */
    editTodo(id, text) {
        if (text.trim() === '') return;
        this.todos = this.todos.map(todo => {
            if (todo.id === id) {
                return { ...todo, text: text.trim() };
            }
            return todo;
        });
        this.saveTodos();
    }

    /**
     * 清空已完成任务
     */
    clearCompleted() {
        this.todos = this.todos.filter(todo => !todo.completed);
        this.saveTodos();
    }

    /**
     * 保存任务到本地存储
     */
    saveTodos() {
        saveTodosToStorage(this.todos);
    }

    /**
     * 获取所有任务
     * @returns {Array} 任务列表
     */
    getTodos() {
        return this.todos;
    }

    /**
     * 搜索任务
     * @param {string} query 搜索关键词
     * @returns {Array} 搜索结果
     */
    searchTodos(query) {
        if (!query.trim()) return this.todos;
        const lowerQuery = query.toLowerCase();
        return this.todos.filter(todo => 
            todo.text.toLowerCase().includes(lowerQuery)
        );
    }

    /**
     * 获取任务统计信息
     * @returns {Object} 统计信息
     */
    getStats() {
        const total = this.todos.length;
        const completed = this.todos.filter(todo => todo.completed).length;
        return { total, completed };
    }
}
