const passwordManager = {
    generateId() {
        return Date.now().toString() + Math.random().toString(36).substr(2, 9);
    },
    
    addPassword(siteName, username, password) {
        const newPassword = {
            id: this.generateId(),
            siteName: siteName,
            username: username,
            password: password,
            createdAt: new Date().toISOString()
        };
        
        return storageManager.addPassword(newPassword);
    },
    
    deletePassword(id) {
        return storageManager.deletePassword(id);
    },
    
    getAllPasswords() {
        return storageManager.getPasswords();
    }
};