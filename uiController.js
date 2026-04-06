const uiController = {
    init() {
        this.setupEventListeners();
        this.renderPasswordList();
    },
    
    setupEventListeners() {
        const addForm = document.getElementById('addPasswordForm');
        addForm.addEventListener('submit', (e) => {
            e.preventDefault();
            this.handleAddPassword();
        });
    },
    
    handleAddPassword() {
        const siteName = document.getElementById('siteName').value;
        const username = document.getElementById('username').value;
        const password = document.getElementById('password').value;
        
        if (siteName && username && password) {
            const success = passwordManager.addPassword(siteName, username, password);
            if (success) {
                this.clearForm();
                this.renderPasswordList();
            } else {
                alert('添加密码失败，请重试');
            }
        }
    },
    
    clearForm() {
        document.getElementById('siteName').value = '';
        document.getElementById('username').value = '';
        document.getElementById('password').value = '';
    },
    
    renderPasswordList() {
        const passwordItemsContainer = document.getElementById('passwordItems');
        const passwords = passwordManager.getAllPasswords();
        
        if (passwords.length === 0) {
            passwordItemsContainer.innerHTML = '<div class="no-passwords">暂无密码条目</div>';
            return;
        }
        
        passwordItemsContainer.innerHTML = '';
        
        passwords.forEach(password => {
            const passwordItem = this.createPasswordItem(password);
            passwordItemsContainer.appendChild(passwordItem);
        });
    },
    
    createPasswordItem(password) {
        const div = document.createElement('div');
        div.className = 'password-item';
        div.dataset.id = password.id;
        
        div.innerHTML = `
            <div class="password-info">
                <h3>${password.siteName}</h3>
                <p>用户名: ${password.username}</p>
                <p>密码: <span class="password-value">${this.getMaskedPassword(password.password)}</span></p>
            </div>
            <div class="password-actions">
                <button class="toggle-password">显示</button>
                <button class="delete-password">删除</button>
            </div>
        `;
        
        const toggleButton = div.querySelector('.toggle-password');
        const passwordValue = div.querySelector('.password-value');
        let isVisible = false;
        
        toggleButton.addEventListener('click', () => {
            isVisible = !isVisible;
            passwordValue.textContent = isVisible ? password.password : this.getMaskedPassword(password.password);
            toggleButton.textContent = isVisible ? '隐藏' : '显示';
        });
        
        const deleteButton = div.querySelector('.delete-password');
        deleteButton.addEventListener('click', () => {
            if (confirm('确定要删除这个密码吗？')) {
                passwordManager.deletePassword(password.id);
                this.renderPasswordList();
            }
        });
        
        return div;
    },
    
    getMaskedPassword(password) {
        return '*'.repeat(password.length);
    }
};

// 页面加载完成后初始化
window.addEventListener('DOMContentLoaded', () => {
    uiController.init();
});