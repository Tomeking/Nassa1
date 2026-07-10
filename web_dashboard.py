"""
Web Dashboard to Control Bot from Browser/Mobile
Access from: http://localhost:5000 or http://your-ip:5000
"""

from flask import Flask, render_template, jsonify, request
import asyncio
import threading
import os
from datetime import datetime

app = Flask(__name__)

# Global bot state
bot_running = False
bot_thread = None
bot_logs = []
max_logs = 100

def add_log(message, log_type="info"):
    """Add log message"""
    timestamp = datetime.now().strftime("%H:%M:%S")
    log_entry = {
        "time": timestamp,
        "message": message,
        "type": log_type  # info, success, error, warning
    }
    bot_logs.append(log_entry)
    if len(bot_logs) > max_logs:
        bot_logs.pop(0)
    print(f"[{timestamp}] {message}")

def run_bot():
    """Run the bot in a separate thread"""
    global bot_running
    try:
        add_log("🤖 Bot starting...", "warning")
        
        # Import after thread starts
        import main as bot_main
        
        # Run async bot
        asyncio.run(bot_main.main())
    except Exception as e:
        add_log(f"❌ Bot Error: {str(e)}", "error")
        bot_running = False

@app.route('/')
def dashboard():
    """Render main dashboard"""
    return render_template('dashboard.html')

@app.route('/api/status')
def get_status():
    """Get bot status"""
    return jsonify({
        "running": bot_running,
        "logs": bot_logs[-20:],  # Last 20 logs
        "test_mode": os.getenv('TEST_MODE', 'False').lower() == 'true',
        "phone": os.getenv('PHONE_NUMBER', 'N/A')
    })

@app.route('/api/start', methods=['POST'])
def start_bot():
    """Start the bot"""
    global bot_running, bot_thread
    
    if bot_running:
        return jsonify({"success": False, "message": "Bot already running!"}), 400
    
    add_log("🟢 Starting bot...", "warning")
    bot_running = True
    
    bot_thread = threading.Thread(target=run_bot, daemon=True)
    bot_thread.start()
    
    add_log("✅ Bot thread started", "success")
    return jsonify({"success": True, "message": "Bot started!"})

@app.route('/api/stop', methods=['POST'])
def stop_bot():
    """Stop the bot"""
    global bot_running
    
    if not bot_running:
        return jsonify({"success": False, "message": "Bot not running!"}), 400
    
    bot_running = False
    add_log("🔴 Bot stopped", "warning")
    return jsonify({"success": True, "message": "Bot stopped!"})

@app.route('/api/logs')
def get_logs():
    """Get all logs"""
    return jsonify({"logs": bot_logs})

@app.route('/api/clear-logs', methods=['POST'])
def clear_logs():
    """Clear logs"""
    global bot_logs
    bot_logs = []
    add_log("📝 Logs cleared", "info")
    return jsonify({"success": True})

@app.route('/api/config')
def get_config():
    """Get bot configuration"""
    return jsonify({
        "test_mode": os.getenv('TEST_MODE', 'False').lower() == 'true',
        "production_mode": os.getenv('PRODUCTION_MODE', 'False').lower() == 'true',
        "phone": os.getenv('PHONE_NUMBER', 'N/A'),
        "test_chat_id": os.getenv('TEST_CHAT_ID', 'N/A')
    })

if __name__ == '__main__':
    add_log("🌐 Web Dashboard Starting...", "warning")
    print("\n" + "="*50)
    print("🌐 OPEN YOUR BROWSER:")
    print("   http://localhost:5000")
    print("="*50 + "\n")
    
    app.run(host='0.0.0.0', port=5000, debug=False)
