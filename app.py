from flask import Flask, render_template_string, request, jsonify
import sqlite3
from datetime import datetime

app = Flask(__name__)

# Database setup
def init_db():
    conn = sqlite3.connect('history.db')
    c = conn.cursor()
    c.execute('''CREATE TABLE IF NOT EXISTS analyses
                 (id INTEGER PRIMARY KEY AUTOINCREMENT,
                  text TEXT,
                  result TEXT,
                  confidence REAL,
                  timestamp TEXT)''')
    conn.commit()
    conn.close()

init_db()

# Text analysis algorithm
def analyze_text(text):
    words = text.lower().split()
    if len(words) == 0:
        return "Unknown", 50
    
    avg_len = sum(len(w) for w in words) / len(words)
    
    child_words = ['like', 'love', 'mom', 'dad', 'dog', 'cat', 'play', 'friend', 'happy', 'fun', 'toy']
    adult_words = ['report', 'meeting', 'budget', 'strategy', 'project', 'management', 'financial']
    
    child_score = sum(1 for w in child_words if w in text.lower())
    adult_score = sum(1 for w in adult_words if w in text.lower())
    
    if avg_len < 5 and child_score >= adult_score:
        return "Child", min(90, 65 + child_score * 5)
    else:
        return "Adult", min(90, 70 + adult_score * 5)

# HTML interface (English version, no emojis, with AI accuracy)
HTML = """
<!DOCTYPE html>
<html>
<head>
    <meta charset="UTF-8">
    <title>Text Analyzer - Child vs Adult</title>
    <style>
        * {
            margin: 0;
            padding: 0;
            box-sizing: border-box;
        }
        
        body {
            font-family: 'Segoe UI', Tahoma, Geneva, Verdana, sans-serif;
            background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
            min-height: 100vh;
            padding: 20px;
        }
        
        .container {
            max-width: 800px;
            margin: 0 auto;
        }
        
        .card {
            background: white;
            border-radius: 20px;
            padding: 30px;
            margin-bottom: 20px;
            box-shadow: 0 20px 40px rgba(0,0,0,0.2);
        }
        
        h1 {
            text-align: center;
            color: #333;
            margin-bottom: 10px;
        }
        
        .subtitle {
            text-align: center;
            color: #666;
            margin-bottom: 30px;
        }
        
        textarea {
            width: 100%;
            padding: 15px;
            font-size: 16px;
            border: 2px solid #e0e0e0;
            border-radius: 12px;
            resize: vertical;
            font-family: monospace;
            transition: border-color 0.3s;
        }
        
        textarea:focus {
            outline: none;
            border-color: #667eea;
        }
        
        .buttons {
            display: flex;
            gap: 15px;
            margin-top: 20px;
            justify-content: center;
        }
        
        button {
            background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
            color: white;
            border: none;
            padding: 12px 30px;
            font-size: 16px;
            border-radius: 30px;
            cursor: pointer;
            transition: transform 0.2s;
            font-weight: bold;
        }
        
        button:hover {
            transform: translateY(-2px);
        }
        
        button:active {
            transform: translateY(0);
        }
        
        .result {
            margin-top: 25px;
            padding: 20px;
            border-radius: 12px;
            text-align: center;
            display: none;
            animation: fadeIn 0.4s;
        }
        
        @keyframes fadeIn {
            from { opacity: 0; transform: translateY(10px); }
            to { opacity: 1; transform: translateY(0); }
        }
        
        .result.child {
            background: #d4edda;
            border: 2px solid #28a745;
        }
        
        .result.adult {
            background: #fff3cd;
            border: 2px solid #ffc107;
        }
        
        .prediction {
            font-size: 32px;
            font-weight: bold;
            margin-bottom: 10px;
        }
        
        .confidence {
            font-size: 18px;
            color: #555;
        }
        
        .stats {
            background: white;
            border-radius: 20px;
            padding: 20px;
            box-shadow: 0 5px 15px rgba(0,0,0,0.1);
        }
        
        .stats h3 {
            margin-bottom: 15px;
            color: #333;
        }
        
        .stats-grid {
            display: grid;
            grid-template-columns: repeat(4, 1fr);
            gap: 15px;
            text-align: center;
        }
        
        .stat-box {
            background: #f8f9fa;
            padding: 15px;
            border-radius: 12px;
        }
        
        .stat-number {
            font-size: 28px;
            font-weight: bold;
            color: #667eea;
        }
        
        .stat-label {
            font-size: 14px;
            color: #666;
            margin-top: 5px;
        }
        
        .history-list {
            max-height: 300px;
            overflow-y: auto;
        }
        
        .history-item {
            padding: 12px;
            border-bottom: 1px solid #e0e0e0;
            cursor: pointer;
            transition: background 0.2s;
        }
        
        .history-item:hover {
            background: #f5f5f5;
        }
        
        .loading {
            display: none;
            text-align: center;
            margin-top: 20px;
        }
        
        .spinner {
            width: 40px;
            height: 40px;
            border: 4px solid #f3f3f3;
            border-top: 4px solid #667eea;
            border-radius: 50%;
            animation: spin 1s linear infinite;
            margin: 0 auto;
        }
        
        @keyframes spin {
            0% { transform: rotate(0deg); }
            100% { transform: rotate(360deg); }
        }
        
        .nav-buttons {
            display: flex;
            gap: 10px;
            margin-bottom: 20px;
        }
        
        .nav-btn {
            flex: 1;
            background: #f0f0f0;
            color: #333;
            padding: 10px;
        }
        
        .nav-btn.active {
            background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
            color: white;
        }
        
        .hidden {
            display: none;
        }
        
        .accuracy-bar {
            margin-top: 15px;
            background: #e0e0e0;
            border-radius: 10px;
            overflow: hidden;
            height: 25px;
        }
        
        .accuracy-fill {
            background: linear-gradient(90deg, #28a745, #20c997);
            height: 100%;
            display: flex;
            align-items: center;
            justify-content: center;
            color: white;
            font-size: 12px;
            font-weight: bold;
            transition: width 0.5s ease;
        }
        
        @media (max-width: 600px) {
            .card { padding: 20px; }
            .stats-grid { grid-template-columns: repeat(2, 1fr); }
            .buttons { flex-direction: column; }
            button { width: 100%; }
        }
    </style>
</head>
<body>
    <div class="container">
        <div class="card">
            <h1>Who Wrote This Text?</h1>
            <div class="subtitle">Detect: Child or Adult</div>
            
            <div class="nav-buttons">
                <button class="nav-btn active" onclick="showTab('analyze')">Analyze</button>
                <button class="nav-btn" onclick="showTab('history')">History</button>
                <button class="nav-btn" onclick="showTab('stats')">Statistics</button>
            </div>
            
            <div id="analyzeTab">
                <textarea id="textInput" rows="6" placeholder="Enter English text... Example: I love playing with my dog. He is so funny!"></textarea>
                
                <div class="buttons">
                    <button onclick="analyzeText()">Analyze</button>
                    <button onclick="clearText()">Clear</button>
                </div>
                
                <div class="loading" id="loading">
                    <div class="spinner"></div>
                    <p>Analyzing text...</p>
                </div>
                
                <div id="result" class="result"></div>
            </div>
            
            <div id="historyTab" class="hidden">
                <button onclick="loadHistory()" style="width: 100%; margin-bottom: 15px;">Load History</button>
                <div id="historyList" class="history-list"></div>
            </div>
            
            <div id="statsTab" class="hidden">
                <div class="stats-grid" id="statsGrid">
                    <div class="stat-box">
                        <div class="stat-number" id="totalCount">0</div>
                        <div class="stat-label">Total Analyses</div>
                    </div>
                    <div class="stat-box">
                        <div class="stat-number" id="childCount">0</div>
                        <div class="stat-label">Child Texts</div>
                    </div>
                    <div class="stat-box">
                        <div class="stat-number" id="adultCount">0</div>
                        <div class="stat-label">Adult Texts</div>
                    </div>
                    <div class="stat-box">
                        <div class="stat-number" id="aiAccuracy">0</div>
                        <div class="stat-label">AI Accuracy</div>
                    </div>
                </div>
                <div class="accuracy-bar">
                    <div class="accuracy-fill" id="accuracyFill" style="width: 0%">0%</div>
                </div>
                <p style="text-align: center; margin-top: 10px; font-size: 12px; color: #666;">
                    AI accuracy is calculated based on average confidence of all predictions
                </p>
            </div>
        </div>
    </div>

    <script>
        function showTab(tab) {
            document.getElementById('analyzeTab').classList.add('hidden');
            document.getElementById('historyTab').classList.add('hidden');
            document.getElementById('statsTab').classList.add('hidden');
            document.querySelectorAll('.nav-btn').forEach(btn => btn.classList.remove('active'));
            
            if (tab === 'analyze') {
                document.getElementById('analyzeTab').classList.remove('hidden');
                document.querySelector('.nav-btn:nth-child(1)').classList.add('active');
            } else if (tab === 'history') {
                document.getElementById('historyTab').classList.remove('hidden');
                document.querySelector('.nav-btn:nth-child(2)').classList.add('active');
                loadHistory();
            } else if (tab === 'stats') {
                document.getElementById('statsTab').classList.remove('hidden');
                document.querySelector('.nav-btn:nth-child(3)').classList.add('active');
                loadStats();
            }
        }
        
        async function analyzeText() {
            const text = document.getElementById('textInput').value;
            if (!text.trim()) {
                alert('Please enter some text');
                return;
            }
            
            document.getElementById('loading').style.display = 'block';
            document.getElementById('result').style.display = 'none';
            
            const formData = new FormData();
            formData.append('text', text);
            
            try {
                const response = await fetch('/analyze', { method: 'POST', body: formData });
                const data = await response.json();
                
                document.getElementById('loading').style.display = 'none';
                
                if (data.error) {
                    alert(data.error);
                    return;
                }
                
                const resultDiv = document.getElementById('result');
                resultDiv.className = 'result ' + (data.prediction === 'Child' ? 'child' : 'adult');
                resultDiv.innerHTML = `
                    <div class="prediction">${data.prediction}</div>
                    <div class="confidence">Confidence: ${data.confidence}%</div>
                `;
                resultDiv.style.display = 'block';
                loadStats();
            } catch (error) {
                document.getElementById('loading').style.display = 'none';
                alert('Error: ' + error.message);
            }
        }
        
        function clearText() {
            document.getElementById('textInput').value = '';
            document.getElementById('result').style.display = 'none';
        }
        
        async function loadHistory() {
            const response = await fetch('/history');
            const data = await response.json();
            const historyDiv = document.getElementById('historyList');
            
            if (data.length === 0) {
                historyDiv.innerHTML = '<p style="text-align: center; color: #999;">No history yet</p>';
                return;
            }
            
            historyDiv.innerHTML = data.map(item => `
                <div class="history-item" onclick="loadFromHistory(${item.id})">
                    <strong>${item.timestamp}</strong><br>
                    ${item.text.substring(0, 100)}...<br>
                    <span style="color: ${item.result === 'Child' ? '#28a745' : '#ffc107'}">${item.result}</span> (${item.confidence}%)
                </div>
            `).join('');
        }
        
        async function loadFromHistory(id) {
            const response = await fetch(`/history_item/${id}`);
            const data = await response.json();
            document.getElementById('textInput').value = data.text;
            showTab('analyze');
            analyzeText();
        }
        
        async function loadStats() {
            const response = await fetch('/stats');
            const stats = await response.json();
            document.getElementById('totalCount').textContent = stats.total;
            document.getElementById('childCount').textContent = stats.child_count;
            document.getElementById('adultCount').textContent = stats.adult_count;
            document.getElementById('aiAccuracy').textContent = stats.avg_confidence + '%';
            
            const accuracyFill = document.getElementById('accuracyFill');
            accuracyFill.style.width = stats.avg_confidence + '%';
            accuracyFill.textContent = stats.avg_confidence + '%';
        }
        
        loadStats();
    </script>
</body>
</html>
"""

@app.route('/')
def home():
    return render_template_string(HTML)

@app.route('/analyze', methods=['POST'])
def analyze():
    text = request.form.get('text', '').strip()
    if not text:
        return jsonify({'error': 'Please enter text'})
    
    result, confidence = analyze_text(text)
    
    conn = sqlite3.connect('history.db')
    c = conn.cursor()
    c.execute("INSERT INTO analyses (text, result, confidence, timestamp) VALUES (?, ?, ?, ?)",
              (text[:300], result, confidence, datetime.now().strftime('%H:%M:%S %d.%m.%Y')))
    conn.commit()
    conn.close()
    
    return jsonify({'prediction': result, 'confidence': confidence})

@app.route('/history')
def history():
    conn = sqlite3.connect('history.db')
    c = conn.cursor()
    c.execute("SELECT id, text, result, confidence, timestamp FROM analyses ORDER BY id DESC LIMIT 30")
    rows = c.fetchall()
    conn.close()
    
    return jsonify([{'id': row[0], 'text': row[1], 'result': row[2], 'confidence': row[3], 'timestamp': row[4]} for row in rows])

@app.route('/history_item/<int:id>')
def history_item(id):
    conn = sqlite3.connect('history.db')
    c = conn.cursor()
    c.execute("SELECT text FROM analyses WHERE id = ?", (id,))
    row = c.fetchone()
    conn.close()
    return jsonify({'text': row[0] if row else ''})

@app.route('/stats')
def stats():
    conn = sqlite3.connect('history.db')
    c = conn.cursor()
    c.execute("SELECT COUNT(*), SUM(CASE WHEN result='Child' THEN 1 ELSE 0 END), SUM(CASE WHEN result='Adult' THEN 1 ELSE 0 END), AVG(confidence) FROM analyses")
    row = c.fetchone()
    conn.close()
    
    return jsonify({
        'total': row[0] or 0, 
        'child_count': row[1] or 0, 
        'adult_count': row[2] or 0,
        'avg_confidence': round(row[3] or 0, 1)
    })

if __name__ == '__main__':
    print("\n" + "="*50)
    print("SERVER RUNNING!")
    print("Open: http://127.0.0.1:5000")
    print("="*50 + "\n")
    app.run(debug=True, port=5000)