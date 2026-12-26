console.log('script loaded');
async function makeRequest(url, method, headers, body) {
    method = method || 'GET';

    if (!headers) {
        headers = {};
    }

    if (body) {
        body = JSON.stringify(body);
    }

    const response = await fetch(url, {method, headers, body});
    let data = null;

    if (response.status !== 204) {
        data = await response.json();
    }

    if (response.ok) {
        return data;
    }

    const error = new Error(data && data.error ? data.error : response.statusText);
    throw error;
}

function getHeaders() {
    const headers = {'Content-Type': 'application/json'};
    const token = localStorage.getItem('apiToken');

    if (token) {
        headers.Authorization = `Token ${token}`;
    }

    return headers;
}

function addUserToPage(data, form) {
    const list = document.getElementById('allowed-users-list');
    document.getElementById('empty-users')?.remove();

    const user = document.createElement('span');
    user.className = 'allowed-user';
    user.dataset.userId = data.id;

    const name = document.createElement('span');
    name.textContent = data.username;

    const button = document.createElement('button');
    button.type = 'button';
    button.className = 'remove-user';
    button.dataset.url = `${form.dataset.url}${data.id}/`;
    button.textContent = 'Удалить';

    user.append(name, button);
    list.append(user);
}

async function onSubmit(event) {
    event.preventDefault();
    console.log('submit');
    console.log('url:', event.currentTarget.dataset.url);
    console.log('token:', localStorage.getItem('apiToken'));
    const form = event.currentTarget;
    const input = form.querySelector('[name="username"]');
    const error = document.getElementById('allowed-user-error');

    try {
        const data = await makeRequest(form.dataset.url, 'POST', getHeaders(), {username: input.value.trim()});
        addUserToPage(data, form);
        form.reset();
        error.textContent = '';
    } catch (error) {
        document.getElementById('allowed-user-error').textContent = error.message;
    }
}

async function deleteUser(event) {
    if (!event.target.classList.contains('remove-user')) {
        return;
    }

    const button = event.target;

    try {
        await makeRequest(button.dataset.url, 'DELETE', getHeaders());
        button.closest('.allowed-user').remove();
    } catch (error) {
        document.getElementById('allowed-user-error').textContent = error.message;
    }
}

function onLoad() {
    const form = document.getElementById('allowed-user-form');
    const list = document.getElementById('allowed-users-list');
    console.log('form:', form);
    if (!form || !list) {
        return;
    }

    form.addEventListener('submit', onSubmit);
    list.addEventListener('click', deleteUser);
}

window.addEventListener('load', onLoad);