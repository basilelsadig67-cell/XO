import random
import string
from flask import Flask, jsonify, render_template_string, request

app = Flask(__name__)

# السيرفر خفيف: يحفظ فقط قائمة الأحداث (حركات + جولات) والشات وعدد اللاعبين والمشاهدين
rooms = {}


def generate_room_code():
  while True:
    code = ''.join(random.choices(string.ascii_uppercase + string.digits, k=4))
    if code not in rooms:
      return code


HTML_TEMPLATE = """
<!DOCTYPE html>
<html lang="ar" dir="rtl">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>لعبة XO (3×4) + شات ومشاهدة</title>
    <style>
        * { box-sizing: border-box; font-family: system-ui, -apple-system, sans-serif; }
        body {
            background-color: #0d1117;
            color: #ffffff;
            display: flex;
            flex-direction: column;
            align-items: center;
            justify-content: center;
            min-height: 100vh;
            margin: 0;
            padding: 15px;
        }
        .card {
            background-color: #161b22;
            border: 1px solid #30363d;
            border-radius: 16px;
            padding: 25px;
            width: 100%;
            max-width: 420px;
            text-align: center;
            box-shadow: 0 10px 30px rgba(0,0,0,0.5);
        }
        h1 { color: #10b981; margin-top: 0; font-size: 24px; }
        button {
            background-color: #10b981;
            color: #000000;
            border: none;
            padding: 12px 20px;
            border-radius: 10px;
            font-size: 16px;
            font-weight: bold;
            cursor: pointer;
            width: 100%;
            margin-top: 10px;
            transition: 0.2s;
        }
        button:hover { background-color: #059669; }
        button.secondary {
            background-color: #21262d;
            color: #ffffff;
            border: 1px solid #30363d;
        }
        button.secondary:hover { background-color: #30363d; }
        input {
            width: 100%;
            padding: 12px;
            border-radius: 10px;
            border: 1px solid #30363d;
            background-color: #0d1117;
            color: #ffffff;
            font-size: 18px;
            text-align: center;
            text-transform: uppercase;
            margin-top: 10px;
            letter-spacing: 3px;
        }
        .scoreboard {
            display: flex;
            justify-content: space-between;
            background-color: #0d1117;
            padding: 12px 20px;
            border-radius: 12px;
            border: 1px solid #30363d;
            margin-bottom: 15px;
        }
        .score-box { display: flex; flex-direction: column; gap: 4px; }
        .score-label { font-size: 13px; color: #8b949e; }
        .score-val { font-size: 22px; font-weight: bold; }
        .x-color { color: #10b981; }
        .o-color { color: #ffffff; }
        .status {
            margin-bottom: 15px;
            font-size: 16px;
            font-weight: bold;
            padding: 8px;
            border-radius: 8px;
            background-color: #21262d;
        }
        .board {
            display: grid;
            grid-template-columns: repeat(4, 1fr);
            grid-template-rows: repeat(3, 1fr);
            gap: 10px;
            margin-bottom: 15px;
        }
        .cell {
            background-color: #0d1117;
            border: 2px solid #30363d;
            border-radius: 12px;
            aspect-ratio: 1 / 1;
            display: flex;
            align-items: center;
            justify-content: center;
            font-size: 32px;
            font-weight: bold;
            cursor: pointer;
            transition: 0.1s;
            user-select: none;
        }
        .cell:active { transform: scale(0.94); }
        .cell.readonly { cursor: default; }
        .cell.readonly:active { transform: none; }
        .cell.win {
            background-color: rgba(16, 185, 129, 0.25);
            border-color: #10b981;
        }
        .room-badge {
            display: inline-block;
            background: rgba(16, 185, 129, 0.15);
            color: #10b981;
            padding: 6px 14px;
            border-radius: 20px;
            font-size: 13px;
            margin-bottom: 12px;
            font-weight: bold;
        }
        .room-badge.spec {
            background: rgba(255, 255, 255, 0.1);
            color: #e6edf3;
            border: 1px solid #30363d;
        }
        /* الشات */
        .chat-section {
            margin-top: 20px;
            border-top: 1px solid #30363d;
            padding-top: 15px;
            text-align: right;
        }
        .chat-title {
            font-size: 14px;
            color: #8b949e;
            margin-bottom: 8px;
            display: flex;
            justify-content: space-between;
        }
        .chat-box {
            background-color: #0d1117;
            border: 1px solid #30363d;
            border-radius: 12px;
            height: 150px;
            overflow-y: auto;
            padding: 10px;
            display: flex;
            flex-direction: column;
            gap: 8px;
            margin-bottom: 10px;
        }
        .msg {
            padding: 6px 10px;
            border-radius: 10px;
            font-size: 14px;
            max-width: 85%;
            word-wrap: break-word;
            line-height: 1.4;
        }
        .msg.me {
            background-color: #10b981;
            color: #000000;
            align-self: flex-start;
            font-weight: 500;
        }
        .msg.other {
            background-color: #21262d;
            color: #ffffff;
            align-self: flex-end;
            border: 1px solid #30363d;
        }
        .msg.spec-msg {
            background-color: #1c2128;
            color: #8b949e;
            align-self: flex-end;
            border: 1px dashed #30363d;
        }
        .chat-input-row {
            display: flex;
            gap: 8px;
        }
        .chat-input-row input {
            margin-top: 0;
            font-size: 14px;
            text-align: right;
            text-transform: none;
            letter-spacing: 0;
            padding: 10px 12px;
            flex: 1;
        }
        .chat-input-row button {
            margin-top: 0;
            width: auto;
            padding: 10px 18px;
            font-size: 14px;
        }
        .hidden { display: none; }
        .error { color: #ef4444; font-size: 14px; margin-top: 8px; }
    </style>
</head>
<body>

<div class="card">
    <!-- القائمة الرئيسية -->
    <div id="menu-screen">
        <h1>لعبة XO (3 × 4)</h1>
        <p style="color:#8b949e; font-size:14px;">اللاعبان يلعبان، والثالث فأكثر في وضع المشاهدة</p>
        <button onclick="startLocalGame()">لعب نفرين (نفس الجهاز)</button>
        <button onclick="createRoom()">إنشاء غرفة أونلاين</button>
        <div style="margin: 15px 0; border-top: 1px solid #30363d;"></div>
        <input type="text" id="room-code-input" maxlength="4" placeholder="رمز الغرفة (مثال: A4F2)">
        <button class="secondary" onclick="joinRoom()">دخول إلى غرفة / مشاهدة</button>
        <div id="menu-error" class="error"></div>
    </div>

    <!-- شاشة اللعب -->
    <div id="game-screen" class="hidden">
        <div id="room-info" class="room-badge hidden"></div>
        
        <div class="scoreboard">
            <div class="score-box">
                <span class="score-label">اللاعب X</span>
                <span class="score-val x-color" id="score-x">0</span>
            </div>
            <div class="score-box">
                <span class="score-label">اللاعب O</span>
                <span class="score-val o-color" id="score-o">0</span>
            </div>
        </div>

        <div id="status-text" class="status">دور اللاعب X</div>

        <div class="board" id="board"></div>

        <button id="reset-btn" onclick="requestReset()">جولة جديدة</button>
        <button class="secondary" onclick="backToMenu()">رجوع للقائمة الرئيسية</button>

        <!-- قسم الشات تحت اللعبة -->
        <div id="chat-section" class="chat-section hidden">
            <div class="chat-title">
                <span>💬 الدردشة</span>
                <span id="spectator-count">المشاهدون: 0</span>
            </div>
            <div class="chat-box" id="chat-box"></div>
            <div class="chat-input-row">
                <input type="text" id="chat-input" placeholder="اكتب رسالة..." onkeypress="if(event.key==='Enter') sendMessage()">
                <button onclick="sendMessage()">إرسال</button>
            </div>
        </div>
    </div>
</div>

<script>
    let mode = null; // 'local' or 'online'
    let roomCode = null;
    let myRole = null; // 'X', 'O', or 'spectator'
    let mySenderId = Math.random().toString(36).substring(2, 8);
    let pollInterval = null;
    let lastSeq = 0;
    let lastMsgId = 0;
    let opponentJoined = false;

    let board = Array(12).fill('');
    let turn = 'X';
    let scores = { X: 0, O: 0 };
    let winner = null;
    let winLine = [];

    const winLines = [
        [0,1,2], [1,2,3], [4,5,6], [5,6,7], [8,9,10], [9,10,11],
        [0,4,8], [1,5,9], [2,6,10], [3,7,11],
        [0,5,10], [1,6,11], [2,5,8], [3,6,9]
    ];

    function showScreen(screenId) {
        document.getElementById('menu-screen').classList.add('hidden');
        document.getElementById('game-screen').classList.add('hidden');
        document.getElementById(screenId).classList.remove('hidden');
    }

    function backToMenu() {
        if (pollInterval) clearInterval(pollInterval);
        mode = null;
        roomCode = null;
        myRole = null;
        lastSeq = 0;
        lastMsgId = 0;
        opponentJoined = false;
        document.getElementById('chat-box').innerHTML = '';
        document.getElementById('menu-error').innerText = '';
        document.getElementById('reset-btn').classList.remove('hidden');
        showScreen('menu-screen');
    }

    function initGameState() {
        board = Array(12).fill('');
        turn = 'X';
        winner = null;
        winLine = [];
        renderBoard();
        updateUI();
    }

    function applyMoveLocally(index, symbol) {
        if (board[index] !== '' || winner) return false;
        board[index] = symbol;

        for (let line of winLines) {
            const [a, b, c] = line;
            if (board[a] && board[a] === board[b] && board[a] === board[c]) {
                winner = symbol;
                winLine = line;
                scores[symbol]++;
                break;
            }
        }
        if (!winner && !board.includes('')) {
            winner = 'draw';
        }
        if (!winner) {
            turn = symbol === 'X' ? 'O' : 'X';
        }
        renderBoard();
        updateUI();
        return true;
    }

    function updateUI() {
        document.getElementById('score-x').innerText = scores.X;
        document.getElementById('score-o').innerText = scores.O;
        const status = document.getElementById('status-text');

        if (mode === 'online' && !opponentJoined) {
            status.innerText = `بانتظار دخول اللاعب الثاني بالرمز (${roomCode})...`;
        } else if (winner === 'draw') {
            status.innerText = 'تعادل!';
        } else if (winner) {
            if (mode === 'local' || myRole === 'spectator') {
                status.innerText = `فاز اللاعب ${winner}! 🎉`;
            } else {
                status.innerText = winner === myRole ? 'أنت فزت! 🎉' : `فاز اللاعب ${winner}`;
            }
        } else {
            if (mode === 'local' || myRole === 'spectator') {
                status.innerText = `دور اللاعب ${turn}`;
            } else {
                status.innerText = turn === myRole ? 'دورك الآن!' : `دور اللاعب ${turn}...`;
            }
        }
    }

    function renderBoard() {
        const boardEl = document.getElementById('board');
        boardEl.innerHTML = '';
        board.forEach((cell, idx) => {
            const div = document.createElement('div');
            div.className = 'cell';
            if (myRole === 'spectator') div.classList.add('readonly');
            if (cell === 'X') div.classList.add('x-color');
            if (cell === 'O') div.classList.add('o-color');
            if (winLine.includes(idx)) div.classList.add('win');
            div.innerText = cell;
            div.onclick = () => onCellClick(idx);
            boardEl.appendChild(div);
        });
    }

    function onCellClick(idx) {
        if (winner || board[idx] !== '') return;

        if (mode === 'local') {
            applyMoveLocally(idx, turn);
        } else if (mode === 'online') {
            if (myRole === 'spectator') return; // المشاهد لا يضغط على الخانات
            if (!opponentJoined || turn !== myRole) return;
            applyMoveLocally(idx, myRole);
            fetch('/api/send_action', {
                method: 'POST',
                headers: { 'Content-Type': 'application/json' },
                body: JSON.stringify({
                    code: roomCode,
                    type: 'move',
                    index: idx,
                    symbol: myRole,
                    sender_id: mySenderId
                })
            });
        }
    }

    function requestReset() {
        if (mode === 'online' && myRole === 'spectator') return;
        initGameState();
        if (mode === 'online') {
            fetch('/api/send_action', {
                method: 'POST',
                headers: { 'Content-Type': 'application/json' },
                body: JSON.stringify({
                    code: roomCode,
                    type: 'reset',
                    symbol: myRole,
                    sender_id: mySenderId
                })
            });
        }
    }

    // --- الشات ---
    function appendMessage(label, text, senderId, role) {
        const chatBox = document.getElementById('chat-box');
        const div = document.createElement('div');
        if (senderId === mySenderId) {
            div.className = 'msg me';
        } else if (role === 'spectator') {
            div.className = 'msg spec-msg';
        } else {
            div.className = 'msg other';
        }
        div.innerText = `${label}: ${text}`;
        chatBox.appendChild(div);
        chatBox.scrollTop = chatBox.scrollHeight;
    }

    async function sendMessage() {
        const input = document.getElementById('chat-input');
        const text = input.value.trim();
        if (!text || mode !== 'online') return;
        input.value = '';

        const label = myRole === 'spectator' ? 'مشاهد' : myRole;
        appendMessage(label, text, mySenderId, myRole);

        await fetch('/api/send_chat', {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify({
                code: roomCode,
                role: myRole,
                label: label,
                sender_id: mySenderId,
                text: text
            })
        });
    }

    // --- اللعب المحلي ---
    function startLocalGame() {
        mode = 'local';
        myRole = 'local';
        scores = { X: 0, O: 0 };
        document.getElementById('room-info').classList.add('hidden');
        document.getElementById('chat-section').classList.add('hidden');
        document.getElementById('reset-btn').classList.remove('hidden');
        showScreen('game-screen');
        initGameState();
    }

    // --- إنشاء / دخول غرفة أونلاين ---
    async function createRoom() {
        document.getElementById('menu-error').innerText = '';
        const res = await fetch('/api/create_room', { method: 'POST' });
        const data = await res.json();
        mode = 'online';
        roomCode = data.code;
        myRole = 'X';
        opponentJoined = false;
        lastSeq = 0;
        lastMsgId = 0;
        scores = { X: 0, O: 0 };
        setupOnlineUI();
    }

    async function joinRoom() {
        const code = document.getElementById('room-code-input').value.trim().toUpperCase();
        if (!code) {
            document.getElementById('menu-error').innerText = 'اكتب رمز الغرفة أولاً';
            return;
        }
        const res = await fetch('/api/join_room', {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify({ code })
        });
        const data = await res.json();
        if (!data.success) {
            document.getElementById('menu-error').innerText = data.message;
            return;
        }
        mode = 'online';
        roomCode = code;
        myRole = data.role; // 'O' أو 'spectator'
        opponentJoined = true;
        lastSeq = 0;
        lastMsgId = 0;
        scores = { X: 0, O: 0 };
        setupOnlineUI();
    }

    function setupOnlineUI() {
        const badge = document.getElementById('room-info');
        if (myRole === 'spectator') {
            badge.innerText = `رمز الغرفة: ${roomCode} | وضع المشاهدة 👁️`;
            badge.classList.add('spec');
            document.getElementById('reset-btn').classList.add('hidden');
        } else {
            badge.innerText = `رمز الغرفة: ${roomCode} | أنت: ${myRole}`;
            badge.classList.remove('spec');
            document.getElementById('reset-btn').classList.remove('hidden');
        }
        badge.classList.remove('hidden');
        document.getElementById('chat-box').innerHTML = '';
        document.getElementById('chat-section').classList.remove('hidden');
        showScreen('game-screen');
        initGameState();
        checkIncomingAction();
        pollInterval = setInterval(checkIncomingAction, 800);
    }

    async function checkIncomingAction() {
        if (!roomCode) return;
        const res = await fetch(`/api/poll/${roomCode}?last_seq=${lastSeq}&last_msg_id=${lastMsgId}`);
        if (!res.ok) return;
        const data = await res.json();

        document.getElementById('spectator-count').innerText = `المشاهدون: ${data.spectators}`;

        if (!opponentJoined && data.players >= 2) {
            opponentJoined = true;
            updateUI();
        }

        // نطبق كل الحركات الجديدة بالترتيب (يفيد المشاهد لو دخل في نص اللعبة)
        if (data.new_actions && data.new_actions.length > 0) {
            data.new_actions.forEach(act => {
                if (act.seq > lastSeq) lastSeq = act.seq;
                if (act.sender_id !== mySenderId) {
                    if (act.type === 'move') {
                        applyMoveLocally(act.index, act.symbol);
                    } else if (act.type === 'reset') {
                        initGameState();
                    }
                }
            });
        }

        if (data.new_messages && data.new_messages.length > 0) {
            data.new_messages.forEach(msg => {
                if (msg.id > lastMsgId) lastMsgId = msg.id;
                if (msg.sender_id !== mySenderId) {
                    appendMessage(msg.label, msg.text, msg.sender_id, msg.role);
                }
            });
        }
    }
</script>

</body>
</html>
"""


@app.route('/')
def index():
  return render_template_string(HTML_TEMPLATE)


@app.route('/api/create_room', methods=['POST'])
def create_room():
  code = generate_room_code()
  rooms[code] = {
      'players': 1,
      'spectators': 0,
      'seq': 0,
      'actions': [],
      'messages': [],
      'next_msg_id': 1,
  }
  return jsonify({'code': code})


@app.route('/api/join_room', methods=['POST'])
def join_room():
  data = request.get_json()
  code = data.get('code', '').upper()
  room = rooms.get(code)
  if not room:
    return jsonify({'success': False, 'message': 'الغرفة غير موجودة!'})

  if room['players'] < 2:
    room['players'] = 2
    return jsonify({'success': True, 'role': 'O'})
  else:
    room['spectators'] += 1
    return jsonify({'success': True, 'role': 'spectator'})


@app.route('/api/send_action', methods=['POST'])
def send_action():
  data = request.get_json()
  code = data.get('code', '').upper()
  room = rooms.get(code)
  if not room:
    return jsonify({'ok': False})

  room['seq'] += 1
  room['actions'].append({
      'seq': room['seq'],
      'type': data.get('type'),
      'index': data.get('index'),
      'symbol': data.get('symbol'),
      'sender_id': data.get('sender_id'),
  })
  return jsonify({'ok': True, 'seq': room['seq']})


@app.route('/api/send_chat', methods=['POST'])
def send_chat():
  data = request.get_json()
  code = data.get('code', '').upper()
  room = rooms.get(code)
  if not room:
    return jsonify({'ok': False})

  text = data.get('text', '').strip()
  if text:
    msg_id = room['next_msg_id']
    room['next_msg_id'] += 1
    room['messages'].append({
        'id': msg_id,
        'role': data.get('role', 'spectator'),
        'label': data.get('label', 'مشاهد'),
        'sender_id': data.get('sender_id', ''),
        'text': text,
    })
    if len(room['messages']) > 50:
      room['messages'] = room['messages'][-50:]

  return jsonify({'ok': True})


@app.route('/api/poll/<code>')
def poll(code):
  room = rooms.get(code.upper())
  if not room:
    return jsonify({'error': 'not found'}), 404

  client_seq = int(request.args.get('last_seq', 0))
  client_msg_id = int(request.args.get('last_msg_id', 0))

  return jsonify({
      'players': room['players'],
      'spectators': room['spectators'],
      'new_actions': [a for a in room['actions'] if a['seq'] > client_seq],
      'new_messages': [m for m in room['messages'] if m['id'] > client_msg_id],
  })


if __name__ == '__main__':
  app.run(host='0.0.0.0', port=5000, debug=True)
