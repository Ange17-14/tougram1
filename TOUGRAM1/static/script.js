async function api(url, data = null) {
    const opts = { headers: { 'Content-Type': 'application/json' } };
    if (data) { opts.method = 'POST'; opts.body = JSON.stringify(data); }
    const res = await fetch(url, opts);
    return await res.json();
}

async function login() {
    const u = document.getElementById('login').value;
    const p = document.getElementById('pass').value;
    const res = await api('/login', { username: u, password: p });
    if (res.message) location.reload();
    else alert('Неверный логин или пароль');
}

async function register() {
    const u = prompt("Придумай логин");
    const p = prompt("Придумай пароль");
    if (u && p) await api('/register', { username: u, password: p });
    alert("Готово! Теперь войдите");
}

async function createPost() {
    const text = document.getElementById('postText').value.trim();
    if (!text) return;
    await api('/post', { content: text });
    document.getElementById('postText').value = '';
    loadFeed();
}

async function loadFeed() {
    const posts = await api('/posts');
    const feed = document.getElementById('feed');
    feed.innerHTML = posts.map(p => `
        <div class="post">
            <strong>${p.username}</strong>
            <small>${new Date(p.timestamp).toLocaleString('ru')}</small>
            <p>${p.content.replace(/\n/g, '<br>')}</p>
        </div>
    `).join('');
}

async function loadOnlineFriends() {
    const friends = await api('/friends/list');
    const container = document.getElementById('online-friends');
    const select = document.getElementById('chat-select');
    select.innerHTML = '<option value="">— выбери друга —</option>';
    container.innerHTML = '';
    friends.forEach(f => {
        container.innerHTML += `<div class="friend">${f.username}</div>`;
        select.innerHTML += `<option value="${f.id}">${f.username}</option>`;
    });
}

function openChat(userId) {
    selectedChatUser = userId;
    loadChat();
}

async function loadChat() {
    if (!selectedChatUser) return;
    const msgs = await api(`/msg/with/${selectedChatUser}`);
    const box = document.getElementById('chat-box');
    box.innerHTML = msgs.map(m => `<div class="message ${m.mine ? 'mine' : 'other'}">${m.text}</div>`).join('');
    box.scrollTop = box.scrollHeight;
}

async function sendMessage() {
    const input = document.getElementById('message-input');
    const text = input.value.trim();
    if (!text || !selectedChatUser) return;
    await api('/msg/send', { to: selectedChatUser, text });
    input.value = '';
    loadChat();
}

let selectedChatUser = null;
if (typeof CURRENT_USER_ID !== 'undefined' && CURRENT_USER_ID) {
    loadFeed();
    loadOnlineFriends();
    setInterval(() => { loadFeed(); loadOnlineFriends(); }, 8000);
}