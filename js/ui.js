function showToast(message, type = 'success') {
    const existingToast = document.querySelector('.toast');
    if (existingToast) {
        existingToast.remove();
    }

    const toast = document.createElement('div');
    toast.className = `toast ${type}`;
    toast.textContent = message;
    document.body.appendChild(toast);

    setTimeout(() => {
        toast.classList.add('show');
    }, 10);

    setTimeout(() => {
        toast.classList.remove('show');
        setTimeout(() => toast.remove(), 300);
    }, 3000);
}

function renderPasswordList(passwords) {
    const listContainer = document.getElementById('passwordList');

    if (passwords.length === 0) {
        listContainer.innerHTML = `
            <div class="empty-state">
                <p>暂无密码记录</p>
                <p class="empty-hint">添加您的第一条密码记录吧！</p>
            </div>
        `;
        return;
    }

    const sortedPasswords = [...passwords].sort((a, b) => 
        new Date(b.createdAt) - new Date(a.createdAt)
    );

    listContainer.innerHTML = sortedPasswords.map(password => createPasswordItemHTML(password)).join('');

    bindPasswordItemEvents();
}

function createPasswordItemHTML(password) {
    const siteUrlHtml = password.siteUrl 
        ? `<a href="${password.siteUrl}" target="_blank" class="site-url">${password.siteUrl}</a>` 
        : '';

    const notesHtml = password.notes 
        ? `<div class="notes-section">
                <span class="info-label">备注：</span>
                <span class="info-value">${escapeHtml(password.notes)}</span>
           </div>` 
        : '';

    return `
        <div class="password-item" data-id="${password.id}">
            <div class="password-item-header">
                <div class="site-info">
                    <h3>${escapeHtml(password.siteName)}</h3>
                    ${siteUrlHtml}
                </div>
                <button class="delete-btn" data-id="${password.id}">删除</button>
            </div>
            <div class="password-item-body">
                <div class="info-row">
                    <span class="info-label">用户名：</span>
                    <span class="info-value">${escapeHtml(password.username)}</span>
                </div>
                <div class="password-row">
                    <span class="info-label">密码：</span>
                    <span class="password-value masked" data-password="${escapeHtml(password.password)}">••••••••</span>
                    <button class="toggle-password-btn" data-id="${password.id}">👁️</button>
                </div>
                ${notesHtml}
            </div>
        </div>
    `;
}

function escapeHtml(text) {
    const div = document.createElement('div');
    div.textContent = text;
    return div.innerHTML;
}

function bindPasswordItemEvents() {
    document.querySelectorAll('.delete-btn').forEach(btn => {
        btn.addEventListener('click', (e) => {
            const id = e.target.dataset.id;
            if (confirm('确定要删除这条密码记录吗？')) {
                deletePassword(id);
                const searchQuery = document.getElementById('searchInput').value;
                const passwords = searchPasswords(searchQuery);
                renderPasswordList(passwords);
                showToast('密码记录已删除');
            }
        });
    });

    document.querySelectorAll('.toggle-password-btn').forEach(btn => {
        btn.addEventListener('click', (e) => {
            const button = e.target;
            const passwordItem = button.closest('.password-item');
            const passwordValue = passwordItem.querySelector('.password-value');
            
            if (passwordValue.classList.contains('masked')) {
                passwordValue.textContent = passwordValue.dataset.password;
                passwordValue.classList.remove('masked');
                button.textContent = '🙈';
            } else {
                passwordValue.textContent = '••••••••';
                passwordValue.classList.add('masked');
                button.textContent = '👁️';
            }
        });
    });
}

function clearAddForm() {
    document.getElementById('siteName').value = '';
    document.getElementById('siteUrl').value = '';
    document.getElementById('username').value = '';
    document.getElementById('password').value = '';
    document.getElementById('notes').value = '';
}
