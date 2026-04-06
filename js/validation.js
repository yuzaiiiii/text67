function validateSiteName(siteName) {
    if (!siteName || siteName.trim().length === 0) {
        return { valid: false, message: '网站/应用名称不能为空' };
    }
    if (siteName.trim().length > 100) {
        return { valid: false, message: '网站/应用名称不能超过100个字符' };
    }
    return { valid: true };
}

function validateSiteUrl(siteUrl) {
    if (!siteUrl || siteUrl.trim().length === 0) {
        return { valid: true };
    }
    try {
        new URL(siteUrl.trim());
        return { valid: true };
    } catch {
        return { valid: false, message: '请输入有效的URL地址' };
    }
}

function validateUsername(username) {
    if (!username || username.trim().length === 0) {
        return { valid: false, message: '用户名/邮箱不能为空' };
    }
    if (username.trim().length > 100) {
        return { valid: false, message: '用户名/邮箱不能超过100个字符' };
    }
    return { valid: true };
}

function validatePassword(password) {
    if (!password || password.length === 0) {
        return { valid: false, message: '密码不能为空' };
    }
    if (password.length < 4) {
        return { valid: false, message: '密码至少需要4个字符' };
    }
    if (password.length > 128) {
        return { valid: false, message: '密码不能超过128个字符' };
    }
    return { valid: true };
}

function validateNotes(notes) {
    if (!notes || notes.trim().length === 0) {
        return { valid: true };
    }
    if (notes.trim().length > 500) {
        return { valid: false, message: '备注不能超过500个字符' };
    }
    return { valid: true };
}

function validateFormData(formData) {
    const validations = [
        validateSiteName(formData.siteName),
        validateSiteUrl(formData.siteUrl),
        validateUsername(formData.username),
        validatePassword(formData.password),
        validateNotes(formData.notes)
    ];

    for (const validation of validations) {
        if (!validation.valid) {
            return validation;
        }
    }

    return { valid: true };
}
