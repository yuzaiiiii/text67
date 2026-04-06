const storageManager = {
    storageKey: 'passwordManagerData',
    
    savePasswords(passwords) {
        try {
            const data = JSON.stringify(passwords);
            localStorage.setItem(this.storageKey, data);
            return true;
        } catch (error) {
            console.error('保存密码失败:', error);
            return false;
        }
    },
    
    getPasswords() {
        try {
            const data = localStorage.getItem(this.storageKey);
            return data ? JSON.parse(data) : [];
        } catch (error) {
            console.error('读取密码失败:', error);
            return [];
        }
    },
    
    addPassword(password) {
        const passwords = this.getPasswords();
        passwords.push(password);
        return this.savePasswords(passwords);
    },
    
    deletePassword(id) {
        const passwords = this.getPasswords();
        const updatedPasswords = passwords.filter(password => password.id !== id);
        return this.savePasswords(updatedPasswords);
    }
};