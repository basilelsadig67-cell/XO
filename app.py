import random
import string
from flask import Flask, jsonify, render_template_string, request

app = Flask(__name__)

rooms = {}
ROLES_2 = ['X', 'O']
ROLES_3 = ['X', 'O', 'V']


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
    <meta name="viewport" content="width=device-width, initial-scale=1.0, maximum-scale=1.0, user-scalable=no">
    <title>لعبة XO / XOV أونلاين</title>
    <style>
        * { box-sizing: border-box; font-family: system-ui, -apple-system, sans-serif; }
        html, body {
            margin: 0;
            padding: 0;
            width: 100vw;
            height: 100dvh;
            overflow: hidden;
            background-color: #0d1117;
            color: #ffffff;
            transition: background-color 0.25s ease;
        }
        /* ألوان الشاشة حسب الدور */
        body.my-turn-bg {
            background-color: #ff6a00; /* برتقالي فاقع لما يكون دورك */
        }
        body.opp-turn-bg {
            background-color: #1d4ed8; /* أزرق لما يكون دور غيرك */
        }

        .app-container {
            display: flex;
            flex-direction: column;
            width: 100%;
            height: 100%;
            padding: 12px;
            background-color: rgba(13, 17, 23, 0.78);
            backdrop-filter: blur(5px);
        }

        /* القائمة الرئيسية */
        #menu-screen {
            display: flex;
            flex-direction: column;
            justify-content: center;
            align-items: center;
            height: 100%;
            width: 100%;
            max-width: 420px;
            margin: 0 auto;
            text-align: center;
        }
        h1 { color: #38bdf8; margin: 0 0 6px 0; font-size: 28px; }
        .mode-selector {
            display: grid;
            grid-template-columns: 1fr 1fr;
            gap: 8px;
            width: 100%;
            margin: 12px 0;
        }
        .mode-btn {
            background-color: #21262d;
            color: #9ca3af;
            border: 2px solid #30363d;
            padding: 10px;
            border-radius: 10px;
            font-size: 14px;
            font-weight: bold;
            cursor: pointer;
            margin-top: 0;
            transition: 0.2s;
        }
        .mode-btn.active {
            background-color: rgba(56, 189, 248, 0.15);
            color: #38bdf8;
            border-color: #38bdf8;
        }

        button {
            background-color: #38bdf8;
            color: #000000;
            border: none;
            padding: 13px 18px;
            border-radius: 10px;
            font-size: 16px;
            font-weight: bold;
            cursor: pointer;
            width: 100%;
            margin-top: 10px;
            transition: 0.2s;
        }
        button:hover { background-color: #0ea5e9; }
        button.secondary {
            background-color: #21262d;
            color: #ffffff;
            border: 1px solid #30363d;
        }
        button.danger { background-color: #ef4444; color: #ffffff; }
        button.accept { background-color: #10b981; color: #000000; }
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

        /* شاشة اللعب */
        #game-screen {
            display: flex;
            flex-direction: column;
            height: 100%;
            width: 100%;
            max-width: 600px;
            margin: 0 auto;
            gap: 8px;
        }
        .top-bar {
            display: flex;
            justify-content: space-between;
            align-items: center;
            gap: 8px;
        }
        .room-badge {
            background: rgba(56, 189, 248, 0.15);
            color: #38bdf8;
            padding: 6px 12px;
            border-radius: 20px;
            font-size: 13px;
            font-weight: bold;
            white-space: nowrap;
        }
        .room-badge.spec {
            background: rgba(255, 255, 255, 0.12);
            color: #e6edf3;
            border: 1px solid #30363d;
        }
        .top-actions { display: flex; gap: 6px; }
        .top-actions button {
            margin-top: 0;
            padding: 6px 12px;
            font-size: 13px;
            width: auto;
        }

        .scoreboard {
            display: grid;
            gap: 6px;
            background-color: rgba(13, 17, 23, 0.9);
            padding: 8px;
            border-radius: 12px;
            border: 1px solid #30363d;
            text-align: center;
        }
        .scoreboard.p2 { grid-template-columns: repeat(2, 1fr); }
        .scoreboard.p3 { grid-template-columns: repeat(3, 1fr); }

        .score-box { display: flex; flex-direction: column; gap: 2px; }
        .score-label { font-size: 12px; color: #9ca3af; }
        .score-val { font-size: 20px; font-weight: bold; }
        .x-color { color: #38bdf8; }  /* أزرق */
        .o-color { color: #ffffff; }  /* أبيض */
        .v-color { color: #10b981; }  /* أخضر */

        .status {
            font-size: 15px;
            font-weight: bold;
            padding: 7px;
            border-radius: 8px;
            background-color: #21262d;
            text-align: center;
        }

        .reset-prompt {
            background-color: #1c2128;
            border: 1px solid #ff6a00;
            border-radius: 10px;
            padding: 8px 12px;
            text-align: center;
        }
        .reset-prompt p { margin: 0 0 6px 0; font-size: 13px; font-weight: bold; }
        .reset-prompt-btns { display: flex; gap: 8px; }
        .reset-prompt-btns button { margin-top: 0; padding: 6px; font-size: 13px; }

        .board-wrap {
            flex: 1;
            display: flex;
            align-items: center;
            justify-content: center;
            min-height: 0;
        }
        .board {
            display: grid;
            direction: ltr;
            height: 100%;
            max-height: 100%;
            max-width: 100%;
        }
        /* شبكة 4 صفوف × 3 أعمدة لنفرين */
        .board.grid-4x3 {
            grid-template-columns: repeat(3, 1fr);
            grid-template-rows: repeat(4, 1fr);
            aspect-ratio: 3 / 4;
        }
        /* شبكة 4 × 4 لثلاثة أنفار */
        .board.grid-4x4 {
            grid-template-columns: repeat(4, 1fr);
            grid-template-rows: repeat(4, 1fr);
            aspect-ratio: 1 / 1;
        }

        .cell {
            background: transparent;
            display: flex;
            align-items: center;
            justify-content: center;
            cursor: pointer;
            user-select: none;
            transition: background-color 0.2s;
            border-right: 3px solid rgba(255,255,255,0.28);
            border-bottom: 3px solid rgba(255,255,255,0.28);
        }
        /* إزالة الخطوط الخارجية لـ 4×3 */
        .board.grid-4x3 .cell:nth-child(3n) { border-right: none; }
        .board.grid-4x3 .cell:nth-child(n+10) { border-bottom: none; }
        /* إزالة الخطوط الخارجية لـ 4×4 */
        .board.grid-4x4 .cell:nth-child(4n) { border-right: none; }
        .board.grid-4x4 .cell:nth-child(n+13) { border-bottom: none; }

        .cell:hover:not(.readonly) { background-color: rgba(255, 255, 255, 0.06); }
        .cell.readonly { cursor: default; }
        .cell.win {
            background-color: rgba(16, 185, 129, 0.28);
            border-radius: 8px;
        }
        .cell svg {
            width: 62%;
            height: 62%;
            animation: popIn 0.16s ease-out;
        }
        @keyframes popIn {
            0% { transform: scale(0.4); opacity: 0; }
            100% { transform: scale(1); opacity: 1; }
        }

        /* الشات */
        .chat-section {
            border-top: 1px solid #30363d;
            padding-top: 6px;
            display: flex;
            flex-direction: column;
            height: 130px;
            flex-shrink: 0;
        }
        .chat-title {
            font-size: 12px;
            color: #9ca3af;
            margin-bottom: 4px;
            display: flex;
            justify-content: space-between;
        }
        .chat-box {
            background-color: #0d1117;
            border: 1px solid #30363d;
            border-radius: 10px;
            flex: 1;
            overflow-y: auto;
            padding: 6px 8px;
            display: flex;
            flex-direction: column;
            gap: 5px;
            margin-bottom: 6px;
        }
        .msg {
            padding: 4px 8px;
            border-radius: 8px;
            font-size: 13px;
            max-width: 85%;
            word-wrap: break-word;
            line-height: 1.3;
        }
        .msg.me { background-color: #38bdf8; color: #000000; align-self: flex-start; font-weight: 500; }
        .msg.other { background-color: #21262d; color: #ffffff; align-self: flex-end; border: 1px solid #30363d; }
        .msg.spec-msg { background-color: #1c2128; color: #9ca3af; align-self: flex-end; border: 1px dashed #30363d; }

        .chat-input-row { display: flex; gap: 6px; }
        .chat-input-row input {
            margin-top: 0;
            font-size: 13px;
            text-align: right;
            text-transform: none;
            letter-spacing: 0;
            padding: 8px 10px;
            flex: 1;
        }
        .chat-input-row button {
            margin-top: 0;
            width: auto;
            padding: 8px 14px;
            font-size: 13px;
        }

        .hidden { display: none !important; }
        .error { color: #ef4444; font-size: 14px; margin-top: 8px; }
    </style>
</head>
<body>

<div class="app-container">
    <!-- القائمة الرئيسية -->
    <div id="menu-screen">
        <h1>لعبة XO / XOV</h1>
        <p style="color:#9ca3af; font-size:14px; margin:0 0 8px 0;">اختر عدد اللاعبين وحجم الشبكة</p>

        <div class="mode-selector">
            <button type="button" id="btn-mode-2" class="mode-btn active" onclick="selectPlayerCount(2)">
                نفرين (4 × 3)<br><span style="font-size:11px; font-weight:normal;">X و O</span>
            </button>
            <button type="button" id="btn-mode-3" class="mode-btn" onclick="selectPlayerCount(3)">
                3 أنفار (4 × 4)<br><span style="font-size:11px; font-weight:normal;">X و O و V</span>
            </button>
        </div>

        <button onclick="startLocalGame()">لعب محلي (نفس الجهاز)</button>
        <button onclick="createRoom()">إنشاء غرفة أونلاين</button>
        <div style="width:100%; margin: 16px 0; border-top: 1px solid #30363d;"></div>
        <input type="text" id="room-code-input" maxlength="4" placeholder="رمز الغرفة (مثال: A4F2)">
        <button class="secondary" onclick="joinRoom()">دخول إلى غرفة / مشاهدة</button>
        <div id="menu-error" class="error"></div>
    </div>

    <!-- شاشة اللعب -->
    <div id="game-screen" class="hidden">
        <div class="top-bar">
            <div id="room-info" class="room-badge hidden"></div>
            <div class="top-actions">
                <button id="reset-btn" onclick="requestReset()">جولة جديدة</button>
                <button class="secondary" onclick="backToMenu()">خروج</button>
            </div>
        </div>

        <div id="scoreboard" class="scoreboard p2">
            <div class="score-box">
                <span class="score-label" id="label-x">اللاعب X</span>
                <span class="score-val x-color" id="score-x">0</span>
            </div>
            <div class="score-box">
                <span class="score-label" id="label-o">اللاعب O</span>
                <span class="score-val o-color" id="score-o">0</span>
            </div>
            <div class="score-box hidden" id="score-box-v">
                <span class="score-label" id="label-v">اللاعب V</span>
                <span class="score-val v-color" id="score-v">0</span>
            </div>
        </div>

        <div id="reset-prompt" class="reset-prompt hidden">
            <p>أحد اللاعبين يطلب بدء جولة جديدة، موافق؟</p>
            <div class="reset-prompt-btns">
                <button class="accept" onclick="respondReset(true)">موافق ✅</button>
                <button class="danger" onclick="respondReset(false)">رفض ❌</button>
            </div>
        </div>

        <div id="status-text" class="status">جاري التحميل...</div>

        <div class="board-wrap">
            <div class="board grid-4x3" id="board"></div>
        </div>

        <!-- الشات -->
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
    const ROLE_COLORS = {
        'X': '#38bdf8', // أزرق
        'O': '#ffffff', // أبيض
        'V': '#10b981'  // أخضر
    };

    function getSvgSymbol(symbol, color) {
        if (symbol === 'X') {
            return `<svg viewBox="0 0 100 100" fill="none" stroke="${color}" stroke-width="12" stroke-linecap="round">
                <line x1="20" y1="20" x2="80" y2="80" />
                <line x1="80" y1="20" x2="20" y2="80" />
            </svg>`;
        } else if (symbol === 'O') {
            return `<svg viewBox="0 0 100 100" fill="none" stroke="${color}" stroke-width="12">
                <circle cx="50" cy="50" r="32" />
            </svg>`;
        } else if (symbol === 'V') {
            return `<svg viewBox="0 0 100 100" fill="none" stroke="${color}" stroke-width="12" stroke-linecap="round" stroke-linejoin="round">
                <polyline points="18,22 50,82 82,22" />
            </svg>`;
        }
        return '';
    }

    // توليد خطوط الفوز (3 متتالية) ديناميكياً حسب الصفوف والأعمدة
    function buildWinLines(rows, cols) {
        const lines = [];
        for (let r = 0; r < rows; r++) {
            for (let c = 0; c < cols; c++) {
                if (c + 2 < cols) lines.push([r*cols+c, r*cols+c+1, r*cols+c+2]);
                if (r + 2 < rows) lines.push([r*cols+c, (r+1)*cols+c, (r+2)*cols+c]);
                if (r + 2 < rows && c + 2 < cols) lines.push([r*cols+c, (r+1)*cols+c+1, (r+2)*cols+c+2]);
                if (r + 2 < rows && c - 2 >= 0) lines.push([r*cols+c, (r+1)*cols+c-1, (r+2)*cols+c-2]);
            }
        }
        return lines;
    }

    let selectedMaxPlayers = 2; // افتراضي نفرين (4×3)
    let maxPlayers = 2;
    let rows = 4;
    let cols = 3;
    let roles = ['X', 'O'];
    let winLines = buildWinLines(4, 3);

    let mode = null;
    let roomCode = null;
    let myRole = null;
    let mySenderId = Math.random().toString(36).substring(2, 8);
    let pollInterval = null;
    let lastSeq = 0;
    let lastMsgId = 0;
    let playerCount = 1;
    let waitingResetApproval = false;

    let board = Array(12).fill('');
    let turn = 'X';
    let scores = { X: 0, O: 0, V: 0 };
    let winner = null;
    let winLine = [];

    function selectPlayerCount(count) {
        selectedMaxPlayers = count;
        document.getElementById('btn-mode-2').classList.toggle('active', count === 2);
        document.getElementById('btn-mode-3').classList.toggle('active', count === 3);
    }

    function configureBoardType(count) {
        maxPlayers = count;
        const boardEl = document.getElementById('board');
        const scoreboardEl = document.getElementById('scoreboard');
        const scoreBoxV = document.getElementById('score-box-v');

        if (maxPlayers === 3) {
            rows = 4; cols = 4;
            roles = ['X', 'O', 'V'];
            boardEl.className = 'board grid-4x4';
            scoreboardEl.className = 'scoreboard p3';
            scoreBoxV.classList.remove('hidden');
        } else {
            rows = 4; cols = 3;
            roles = ['X', 'O'];
            boardEl.className = 'board grid-4x3';
            scoreboardEl.className = 'scoreboard p2';
            scoreBoxV.classList.add('hidden');
        }
        winLines = buildWinLines(rows, cols);
    }

    function nextTurnOf(current) {
        const idx = roles.indexOf(current);
        return roles[(idx + 1) % roles.length];
    }

    function randomStarter() {
        return roles[Math.floor(Math.random() * roles.length)];
    }

    function showScreen(screenId) {
        document.getElementById('menu-screen').classList.add('hidden');
        document.getElementById('game-screen').classList.add('hidden');
        document.getElementById(screenId).classList.remove('hidden');
    }

    function clearTurnBg() {
        document.body.classList.remove('my-turn-bg', 'opp-turn-bg');
    }

    function backToMenu() {
        if (pollInterval) clearInterval(pollInterval);
        clearTurnBg();
        mode = null;
        roomCode = null;
        myRole = null;
        lastSeq = 0;
        lastMsgId = 0;
        playerCount = 1;
        waitingResetApproval = false;
        document.getElementById('reset-prompt').classList.add('hidden');
        document.getElementById('chat-box').innerHTML = '';
        document.getElementById('menu-error').innerText = '';
        document.getElementById('reset-btn').classList.remove('hidden');
        showScreen('menu-screen');
    }

    function initGameState(startingTurn) {
        board = Array(rows * cols).fill('');
        turn = startingTurn || randomStarter();
        winner = null;
        winLine = [];
        waitingResetApproval = false;
        document.getElementById('reset-prompt').classList.add('hidden');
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
            turn = nextTurnOf(symbol);
        }
        renderBoard();
        updateUI();
        return true;
    }

    function updateUI() {
        document.getElementById('score-x').innerText = scores.X;
        document.getElementById('score-o').innerText = scores.O;
        document.getElementById('score-v').innerText = scores.V;

        document.getElementById('label-x').innerText = (myRole === 'X') ? 'أنت (X)' : 'اللاعب X';
        document.getElementById('label-o').innerText = (myRole === 'O') ? 'أنت (O)' : 'اللاعب O';
        document.getElementById('label-v').innerText = (myRole === 'V') ? 'أنت (V)' : 'اللاعب V';

        const status = document.getElementById('status-text');
        const ready = (mode === 'local') || (playerCount >= maxPlayers);

        clearTurnBg();
        if (mode === 'online' && roles.includes(myRole) && ready && !winner) {
            if (turn === myRole) document.body.classList.add('my-turn-bg');
            else document.body.classList.add('opp-turn-bg');
        }

        if (waitingResetApproval) {
            status.innerText = 'بانتظار موافقة اللاعبين على جولة جديدة...';
            return;
        }

        if (mode === 'online' && playerCount < maxPlayers) {
            status.innerText = `بانتظار اكتمال اللاعبين (${playerCount}/${maxPlayers}) — الرمز: ${roomCode}`;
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
            if (winLine.includes(idx)) div.classList.add('win');
            if (cell) {
                div.innerHTML = getSvgSymbol(cell, ROLE_COLORS[cell]);
            }
            div.onclick = () => onCellClick(idx);
            boardEl.appendChild(div);
        });
    }

    function onCellClick(idx) {
        if (winner || board[idx] !== '') return;

        if (mode === 'local') {
            applyMoveLocally(idx, turn);
        } else if (mode === 'online') {
            if (!roles.includes(myRole)) return;
            if (playerCount < maxPlayers || turn !== myRole) return;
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

    function isGameInProgress() {
        return !winner && board.some(c => c !== '');
    }

    function requestReset() {
        if (mode === 'local') {
            initGameState(randomStarter());
            return;
        }
        if (myRole === 'spectator') return;

        if (!isGameInProgress()) {
            const nextStarter = randomStarter();
            initGameState(nextStarter);
            fetch('/api/send_action', {
                method: 'POST',
                headers: { 'Content-Type': 'application/json' },
                body: JSON.stringify({
                    code: roomCode,
                    type: 'reset_now',
                    starting_turn: nextStarter,
                    sender_id: mySenderId
                })
            });
        } else {
            waitingResetApproval = true;
            updateUI();
            fetch('/api/send_action', {
                method: 'POST',
                headers: { 'Content-Type': 'application/json' },
                body: JSON.stringify({
                    code: roomCode,
                    type: 'reset_request',
                    sender_id: mySenderId
                })
            });
        }
    }

    function respondReset(accepted) {
        document.getElementById('reset-prompt').classList.add('hidden');
        if (accepted) {
            const nextStarter = randomStarter();
            initGameState(nextStarter);
            fetch('/api/send_action', {
                method: 'POST',
                headers: { 'Content-Type': 'application/json' },
                body: JSON.stringify({
                    code: roomCode,
                    type: 'reset_now',
                    starting_turn: nextStarter,
                    sender_id: mySenderId
                })
            });
        } else {
            fetch('/api/send_action', {
                method: 'POST',
                headers: { 'Content-Type': 'application/json' },
                body: JSON.stringify({
                    code: roomCode,
                    type: 'reset_reject',
                    sender_id: mySenderId
                })
            });
        }
    }

    function appendMessage(label, text, senderId, role) {
        const chatBox = document.getElementById('chat-box');
        const div = document.createElement('div');
        if (senderId === mySenderId) div.className = 'msg me';
        else if (role === 'spectator') div.className = 'msg spec-msg';
        else div.className = 'msg other';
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

    function startLocalGame() {
        mode = 'local';
        myRole = 'local';
        configureBoardType(selectedMaxPlayers);
        scores = { X: 0, O: 0, V: 0 };
        document.getElementById('room-info').classList.add('hidden');
        document.getElementById('chat-section').classList.add('hidden');
        document.getElementById('reset-btn').classList.remove('hidden');
        showScreen('game-screen');
        initGameState(randomStarter());
    }

    async function createRoom() {
        document.getElementById('menu-error').innerText = '';
        const res = await fetch('/api/create_room', {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify({ max_players: selectedMaxPlayers })
        });
        const data = await res.json();
        mode = 'online';
        roomCode = data.code;
        myRole = 'X';
        playerCount = 1;
        configureBoardType(data.max_players);
        lastSeq = 0;
        lastMsgId = 0;
        scores = { X: 0, O: 0, V: 0 };
        setupOnlineUI(data.starting_turn);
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
        myRole = data.role;
        playerCount = data.players;
        configureBoardType(data.max_players);
        lastSeq = 0;
        lastMsgId = 0;
        scores = { X: 0, O: 0, V: 0 };
        setupOnlineUI(data.starting_turn);
    }

    function setupOnlineUI(startingTurn) {
        const badge = document.getElementById('room-info');
        if (myRole === 'spectator') {
            badge.innerText = `غرفة: ${roomCode} | مشاهد 👁️`;
            badge.classList.add('spec');
            document.getElementById('reset-btn').classList.add('hidden');
        } else {
            badge.innerText = `غرفة: ${roomCode} | أنت: ${myRole}`;
            badge.classList.remove('spec');
            document.getElementById('reset-btn').classList.remove('hidden');
        }
        badge.classList.remove('hidden');
        document.getElementById('chat-box').innerHTML = '';
        document.getElementById('chat-section').classList.remove('hidden');
        showScreen('game-screen');
        initGameState(startingTurn);
        checkIncomingAction();
        pollInterval = setInterval(checkIncomingAction, 700);
    }

    async function checkIncomingAction() {
        if (!roomCode) return;
        const res = await fetch(`/api/poll/${roomCode}?last_seq=${lastSeq}&last_msg_id=${lastMsgId}`);
        if (!res.ok) return;
        const data = await res.json();

        document.getElementById('spectator-count').innerText = `المشاهدون: ${data.spectators}`;

        if (data.players !== playerCount) {
            playerCount = data.players;
            updateUI();
        }

        if (data.new_actions && data.new_actions.length > 0) {
            data.new_actions.forEach(act => {
                if (act.seq > lastSeq) lastSeq = act.seq;
                if (act.sender_id !== mySenderId) {
                    if (act.type === 'move') {
                        applyMoveLocally(act.index, act.symbol);
                    } else if (act.type === 'reset_now') {
                        initGameState(act.starting_turn);
                    } else if (act.type === 'reset_request' && roles.includes(myRole)) {
                        document.getElementById('reset-prompt').classList.remove('hidden');
                    } else if (act.type === 'reset_reject') {
                        waitingResetApproval = false;
                        updateUI();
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
  data = request.get_json() or {}
  max_players = int(data.get('max_players', 2))
  if max_players not in (2, 3):
    max_players = 2

  roles_order = ROLES_3 if max_players == 3 else ROLES_2
  code = generate_room_code()
  starting_turn = random.choice(roles_order)
  rooms[code] = {
      'max_players': max_players,
      'players': 1,
      'spectators': 0,
      'starting_turn': starting_turn,
      'seq': 0,
      'actions': [],
      'messages': [],
      'next_msg_id': 1,
  }
  return jsonify({
      'code': code,
      'max_players': max_players,
      'starting_turn': starting_turn,
  })


@app.route('/api/join_room', methods=['POST'])
def join_room():
  data = request.get_json()
  code = data.get('code', '').upper()
  room = rooms.get(code)
  if not room:
    return jsonify({'success': False, 'message': 'الغرفة غير موجودة!'})

  max_players = room['max_players']
  roles_order = ROLES_3 if max_players == 3 else ROLES_2

  if room['players'] < max_players:
    role = roles_order[room['players']]
    room['players'] += 1
    return jsonify({
        'success': True,
        'role': role,
        'players': room['players'],
        'max_players': max_players,
        'starting_turn': room['starting_turn'],
    })
  else:
    room['spectators'] += 1
    return jsonify({
        'success': True,
        'role': 'spectator',
        'players': room['players'],
        'max_players': max_players,
        'starting_turn': room['starting_turn'],
    })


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
      'starting_turn': data.get('starting_turn'),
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
 
