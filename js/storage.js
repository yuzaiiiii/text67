const storageKey = 'passwordManagerData';

function getAllPasswords() {
    const data = localStorage.getItem(storageKey);
    return data ? JSON.parse(data) : [];
}

function savePasswords(passwords) {
    localStorage.setItem(storageKey, JSON.stringify(passwords));
}

function addPassword(passwordData) {
    const passwords = getAllPasswords();
    const newPassword = {
        id: Date.now().toString(),
        ...passwordData,
        createdAt: new Date().toISOString(),
        updatedAt: new Date().toISOString()
    };
    passwords.push(newPassword);
    savePasswords(passwords);
    return newPassword;
}

function deletePassword(id) {
    const passwords = getAllPasswords();
    const filteredPasswords = passwords.filter(p => p.id !== id);
    savePasswords(filteredPasswords);
}

function searchPasswords(query) {
    const passwords = getAllPasswords();
    if (!query.trim()) {
        return passwords;
    }
    const lowerQuery = query.toLowerCase();
    return passwords.filter(p => 
        p.siteName.toLowerCase().includes(lowerQuery) ||
        (p.siteUrl && p.siteUrl.toLowerCase().includes(lowerQuery)) ||
        p.username.toLowerCase().includes(lowerQuery) ||
        (p.notes && p.notes.toLowerCase().includes(lowerQuery))
    );
}
