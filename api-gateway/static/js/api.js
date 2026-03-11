const API_BASE = '/api';

async function apiCall(method, path, data = null) {
    const url = `${API_BASE}/${path}`;
    const options = {
        method: method.toUpperCase(),
        headers: { 'Content-Type': 'application/json' },
    };
    if (data && ['POST', 'PUT', 'PATCH'].includes(options.method)) {
        options.body = JSON.stringify(data);
    }
    const resp = await fetch(url, options);
    if (resp.status === 204) return null;
    const json = await resp.json().catch(() => null);
    if (!resp.ok) {
        throw { status: resp.status, data: json };
    }
    return json;
}

function getCustomerId() {
    return localStorage.getItem('customer_id');
}

function setCustomerId(id) {
    localStorage.setItem('customer_id', id);
}

function getCustomerName() {
    return localStorage.getItem('customer_name') || '';
}

function setCustomerName(name) {
    localStorage.setItem('customer_name', name);
}

function requireCustomer() {
    const id = getCustomerId();
    if (!id) {
        window.location.href = '/static/register.html';
        return null;
    }
    return id;
}

function showAlert(container, message, type = 'success') {
    const div = document.createElement('div');
    div.className = `alert alert-${type}`;
    div.textContent = message;
    container.prepend(div);
    setTimeout(() => div.remove(), 4000);
}

function formatPrice(price) {
    return new Intl.NumberFormat('vi-VN').format(price) + 'đ';
}
