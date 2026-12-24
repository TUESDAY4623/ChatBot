const chatBox = document.getElementById('chat-box');
const userInput = document.getElementById('user-input');

// Universe theme particle animation
window.onload = function() {
  const canvas = document.getElementById('particles');
  if (!canvas) return;
  const ctx = canvas.getContext('2d');
  let w = window.innerWidth;
  let h = window.innerHeight;
  canvas.width = w;
  canvas.height = h;
  let particles = [];
  const colors = [
    '#e0e6f6', // white star
    '#43cea2', // teal nebula
    '#1a2980', // deep blue
    '#f7c873', // yellow star
    '#b388ff', // purple
    '#fff',    // bright white
    '#ff6bcb', // pink
    '#2c5364'  // dark blue
  ];
  for (let i = 0; i < 70; i++) {
    const isStar = Math.random() > 0.5;
    particles.push({
      x: Math.random() * w,
      y: Math.random() * h,
      r: isStar ? (1.1 + Math.random() * 1.7) : (2.5 + Math.random() * 3.5),
      d: Math.random() * 1.5 + 0.5,
      color: colors[Math.floor(Math.random() * colors.length)],
      alpha: isStar ? (0.5 + Math.random() * 0.5) : (0.13 + Math.random() * 0.18),
      dx: (Math.random() - 0.5) * 0.4,
      dy: (Math.random() - 0.5) * 0.4,
      twinkle: isStar && Math.random() > 0.7 ? true : false,
      blur: !isStar && Math.random() > 0.6 ? 8 + Math.random() * 10 : 0
    });
  }
  function draw() {
    ctx.clearRect(0, 0, w, h);
    for (let p of particles) {
      ctx.save();
      ctx.beginPath();
      ctx.arc(p.x, p.y, p.r, 0, 2 * Math.PI);
      ctx.fillStyle = p.color;
      ctx.globalAlpha = p.alpha;
      if (p.blur) ctx.shadowBlur = p.blur;
      ctx.shadowColor = p.color;
      ctx.fill();
      ctx.globalAlpha = 1;
      ctx.restore();
      // Twinkle effect
      if (p.twinkle && Math.random() > 0.96) {
        p.alpha = 0.2 + Math.random() * 0.8;
      }
    }
    update();
    requestAnimationFrame(draw);
  }
  function update() {
    for (let p of particles) {
      p.x += p.dx;
      p.y += p.dy;
      if (p.x < 0 || p.x > w) p.dx *= -1;
      if (p.y < 0 || p.y > h) p.dy *= -1;
    }
  }
  window.addEventListener('resize', () => {
    w = window.innerWidth;
    h = window.innerHeight;
    canvas.width = w;
    canvas.height = h;
  });
  draw();
};

function addMessage(text, sender) {
  const msg = document.createElement('div');
  msg.className = 'message ' + sender;

  // Avatar emoji
  const avatar = document.createElement('div');
  avatar.className = 'avatar';
  avatar.innerText = sender === 'user' ? '🧑' : '👽';

  // Bubble
  const bubble = document.createElement('div');
  bubble.className = 'bubble';
  bubble.innerText = text;

  if (sender === 'user') {
    msg.appendChild(bubble);
    msg.appendChild(avatar);
  } else {
    msg.appendChild(avatar);
    msg.appendChild(bubble);
  }

  chatBox.appendChild(msg);
  chatBox.scrollTop = chatBox.scrollHeight;
}

let conversationHistory = [];
let pending = false;

function sendMessage() {
  const text = userInput.value.trim();
  if (!text || pending) return;
  pending = true;
  addMessage(text, 'user');
  userInput.value = '';
  addMessage('Typing...', 'bot');
  fetch('/chat', {
    method: 'POST',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify({ message: text, history: conversationHistory })
  })
  .then(res => res.json().then(data => ({ ok: res.ok, data })))
  .then(({ ok, data }) => {
    if (ok && data.response) {
      chatBox.removeChild(chatBox.lastChild);
      conversationHistory.push({ role: 'user', content: text });
      conversationHistory.push({ role: 'assistant', content: data.response });
      if (conversationHistory.length > 24) conversationHistory = conversationHistory.slice(-24);
      typeBotMessage(data.response);
    } else {
      typeBotMessage('Error: ' + (data.error || 'server unavailable'));
    }
  })
  .catch(() => {
    typeBotMessage('Cannot reach the backend. Start it with: python app.py');
  })
  .finally(() => { pending = false; });
}

function typeBotMessage(text) {
  let i = 0;
  let current = '';
  function type() {
    current += text[i];
    if (i === 0) addMessage('', 'bot');
    chatBox.lastChild.querySelector('.bubble').innerText = current + '_';
    i++;
    if (i < text.length) {
      setTimeout(type, 18 + Math.random() * 30);
    } else {
      chatBox.lastChild.querySelector('.bubble').innerText = text;
    }
  }
  type();
}

userInput.addEventListener('keydown', function(e) {
  if (e.key === 'Enter') sendMessage();
}); 