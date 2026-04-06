function initApp() {
    bindEvents();
    loadInitialData();
}

function bindEvents() {
    const addForm = document.getElementById('addForm');
    addForm.addEventListener('submit', handleAddFormSubmit);

    const togglePasswordBtn = document.getElementById('togglePassword');
    togglePasswordBtn.addEventListener('click', handleTogglePasswordVisibility);

    const searchInput = document.getElementById('searchInput');
    searchInput.addEventListener('input', handleSearch);
}

function handleAddFormSubmit(e) {
    e.preventDefault();

    const formData = {
        siteName: document.getElementById('siteName').value,
        siteUrl: document.getElementById('siteUrl').value,
        username: document.getElementById('username').value,
        password: document.getElementById('password').value,
        notes: document.getElementById('notes').value
    };

    const validation = validateFormData(formData);
    if (!validation.valid) {
        showToast(validation.message, 'error');
        return;
    }

    addPassword(formData);
    clearAddForm();
    const searchQuery = document.getElementById('searchInput').value;
    const passwords = searchPasswords(searchQuery);
    renderPasswordList(passwords);
    showToast('密码记录添加成功！');
}

function handleTogglePasswordVisibility() {
    const passwordInput = document.getElementById('password');
    const toggleBtn = document.getElementById('togglePassword');

    if (passwordInput.type === 'password') {
        passwordInput.type = 'text';
        toggleBtn.textContent = '🙈';
    } else {
        passwordInput.type = 'password';
        toggleBtn.textContent = '👁️';
    }
}

function handleSearch(e) {
    const query = e.target.value;
    const passwords = searchPasswords(query);
    renderPasswordList(passwords);
}

function loadInitialData() {
    const passwords = getAllPasswords();
    renderPasswordList(passwords);
}

document.addEventListener('DOMContentLoaded', initApp);
