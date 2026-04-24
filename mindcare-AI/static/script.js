async function sendMessage() {
  const input = document.getElementById('message');
  const text = input.value.trim();
  if (!text) return;

  const chat = document.getElementById('chatbox');

  // user message
  chat.innerHTML += `<div class="msg user">${text}</div>`;
  input.value = '';

  // typing indicator
  const typing = document.createElement('div');
  typing.className = 'msg bot';
  typing.innerText = 'Typing...';
  chat.appendChild(typing);

  chat.scrollTop = chat.scrollHeight;

  const res = await fetch('/chat', {
    method: 'POST',
    headers: {'Content-Type': 'application/json'},
    body: JSON.stringify({ message: text })
  });

  const data = await res.json();

  typing.remove();

  // bot message
  chat.innerHTML += `<div class="msg bot">${data.reply}<br><small>${data.mood}</small></div>`;

  chat.scrollTop = chat.scrollHeight;
}

// press Enter to send
document.addEventListener("keydown", function(e) {
  if (e.key === "Enter") {
    sendMessage();
  }
});