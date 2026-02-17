# Command Reference - Complete List

## 🎯 Essential Commands

### Setup (One-Time)
```powershell
# Change to project directory
cd d:\Hackathon\chat

# Create virtual environment
python -m venv venv

# Activate virtual environment
d:\Hackathon\chat\venv\Scripts\Activate.ps1

# Install dependencies
pip install --upgrade pip
pip install algokit py-algorand-sdk fastapi uvicorn websockets python-dotenv pydantic pyteal
```

### Running the Application
```powershell
# Terminal 1: Start backend server
cd d:\Hackathon\chat
d:\Hackathon\chat\venv\Scripts\Activate.ps1
python backend/server.py

# Terminal 2: Open frontend in browser
file:///d:/Hackathon/chat/frontend/index.html
```

### Account Setup (One-Time)
```powershell
# Generate new account
python setup_account.py

# Then manually edit .env file and paste the mnemonic
```

### Smart Contract Deployment (Optional)
```powershell
# Get test tokens first from: https://testnet-dispenser.algonode.cloud

# Deploy contract
python deploy.py

# App ID will be saved to .env automatically
```

---

## 🔧 Development Commands

### Check Status
```powershell
# Test if server is running
Invoke-WebRequest http://localhost:8000/health

# View application status
Invoke-WebRequest http://localhost:8000/status
```

### View Logs
```powershell
# Last 50 lines
Get-Content logs/blockchain_chat.log -Tail 50

# Search for errors
Select-String "error\|ERROR" logs/blockchain_chat.log

# Follow logs in real-time
Get-Content logs/blockchain_chat.log -Wait -Tail 0
```

### Stop Server
```powershell
# Kill Python process
Get-Process python | Stop-Process -Force

# Or press Ctrl+C in the terminal running server.py
```

### Restart Server
```powershell
# Kill existing instance
Get-Process python | Stop-Process -Force

# Wait 2 seconds
Start-Sleep -Seconds 2

# Restart
python backend/server.py
```

---

## 📦 Package Management

### List Installed Packages
```powershell
pip list
```

### Check Specific Package
```powershell
pip list | grep fastapi
```

### Install Additional Package
```powershell
pip install package_name
```

### Update Package
```powershell
pip install --upgrade package_name
```

### Check Package Version
```powershell
python -c "import fastapi; print(fastapi.__version__)"
```

---

## 🐍 Python Commands

### Check Python Version
```powershell
python --version
```

### Virtual Environment Check
```powershell
# Should show (venv) prefix in prompt
# If not, run:
d:\Hackathon\chat\venv\Scripts\Activate.ps1
```

### Run Python Script
```powershell
python filename.py
```

### Interactive Python
```powershell
python
# Then type Python commands
# Exit with: exit()
```

### Quick Python Tests
```powershell
# Test Algorand connection
python -c "from algosdk.v2client import algod; c = algod.AlgodClient('', 'https://testnet-api.algonode.cloud'); print(c.status()['last-round'])"

# Test FastAPI import
python -c "import fastapi; print('FastAPI works!')"

# Test AlgoSDK
python -c "from algosdk import account; pk, addr = account.generate_account(); print(addr)"
```

---

## 🌐 Network Commands

### Check Port 8000 (Server)
```powershell
# See if port is in use
netstat -ano | find "8000"

# Specific port check
Test-NetConnection -ComputerName localhost -Port 8000
```

### Kill Process on Port
```powershell
# Find process using port 8000
$process = Get-NetTCPConnection -LocalPort 8000 -ErrorAction SilentlyContinue
if ($process) {
    Stop-Process -Id $process.OwningProcess -Force
}
```

### Test Algorand Connection
```powershell
# Check TestNet API
Invoke-WebRequest https://testnet-api.algonode.cloud/health

# Get latest round
Invoke-WebRequest "https://testnet-api.algonode.cloud/v2/status"
```

### Check Wallet Balance
```powershell
# Visit in browser (replace ADDRESS with your account)
# https://testnet.algoexplorer.io/address/ZXPZMBXUSHMLSJ4W5KEBU75TPF3DLQQS25RVAV5N7G5OU7P5KTXHM2ZSUY

# Or use API:
$addr = "ZXPZMBXUSHMLSJ4W5KEBU75TPF3DLQQS25RVAV5N7G5OU7P5KTXHM2ZSUY"
Invoke-WebRequest "https://testnet-idx.algonode.cloud/v2/accounts/$addr"
```

---

## 📝 File Management

### View File Contents
```powershell
# View .env file
Get-Content .env

# View specific file size
Get-Item logs/blockchain_chat.log | Select-Object Length

# View directory structure
Get-ChildItem -Recurse | Select-Object FullName
```

### Edit Files
```powershell
# Open in default editor
.env

# Open in Notepad
notepad .env

# Open in VS Code
code .env
```

### Clear Logs
```powershell
# Clear log file
Clear-Content logs/blockchain_chat.log

# Or delete and recreate
Remove-Item logs/blockchain_chat.log
```

---

## 🚀 Deployment Commands

### Create Virtual Environment For Distribution
```powershell
# Generate requirements.txt
pip freeze > requirements.txt

# On new machine, install all:
pip install -r requirements.txt
```

### Package for Distribution
```powershell
# Install build tools
pip install build wheel

# Create package
python -m build

# Check output in dist/
dir dist/
```

---

## 🔍 Debugging Commands

### Enable Debug Mode (In Code)
```python
# In backend/server.py, change:
logging.basicConfig(
    level=logging.DEBUG,  # Changed from INFO
)
```

### Check Environment Variables
```powershell
# View all environment variables
Get-ChildItem env:

# View specific variable
$env:ALGOD_ADDRESS

# Set environment variable
$env:CUSTOM_VAR = "value"
```

### Test WebSocket Connection
```powershell
# Install WebSocket client (if needed)
pip install websocket-client

# Test WebSocket
python -c "
import websocket
ws = websocket.create_connection('ws://localhost:8000/ws')
ws.send('{\"content\": \"test\"}')
result = ws.recv()
print(result)
ws.close()
"
```

---

## 🛠️ Troubleshooting Commands

### Restart Everything (Nuclear Option)
```powershell
# 1. Kill all Python processes
Get-Process python | Where-Object {$_.ProcessName -eq 'python'} | Stop-Process -Force

# 2. Reactivate venv
d:\Hackathon\chat\venv\Scripts\Activate.ps1

# 3. Verify packages
pip list | grep fastapi

# 4. Start fresh
python backend/server.py
```

### Check System Resources
```powershell
# CPU and Memory
Get-Process python | Select-Object ProcessName, CPU, Memory

# Disk space
Get-Volume

# Network connections
Get-NetTCPConnection | Where-Object LocalPort -eq 8000
```

### Verify Virtual Environment
```powershell
# Check venv is active (should show path with venv)
$env:VIRTUAL_ENV

# Check Python executable
Get-Command python
```

### Clean Install
```powershell
# Remove venv
Remove-Item -Recurse -Force venv

# Remove cache
Remove-Item -Recurse -Force __pycache__
Remove-Item -Recurse -Force *.egg-info

# Recreate from scratch
python -m venv venv
d:\Hackathon\chat\venv\Scripts\Activate.ps1
pip install -r requirements.txt
```

---

## 📊 Monitoring Commands

### Watch Server Logs
```powershell
# Real-time log viewer
Get-Content logs/blockchain_chat.log -Wait -Tail 20
```

### Monitor Performance
```powershell
# CPU/Memory of Python
Get-Process python | Select-Object ProcessName, CPU, Memory | Format-Table

# Continuous monitor
while ($true) {
    Clear-Host
    Get-Process python | Select-Object ProcessName, CPU, Memory | Format-Table
    Start-Sleep -Seconds 2
}
```

### Count Messages
```powershell
# Count "Message from" in logs
(Select-String "Message from" logs/blockchain_chat.log | Measure-Object).Count
```

---

## 🌍 Browser Developer Tools

### DevTools Shortcuts
```
F12          Open Developer Tools
Ctrl+Shift+I Alternative open DevTools
Ctrl+Shift+C Element picker
Ctrl+Shift+K Open console
Ctrl+Shift+J Alternative open console
Ctrl+Shift+E Open inspector
Ctrl+Shift+N Open network tab
```

### Console Commands (In Browser)
```javascript
// Check WebSocket connection
JSON.stringify(ws.readyState)  // 1 = OPEN, 3 = CLOSED

// Send test message
ws.send(JSON.stringify({type: "message", content: "test"}))

// Monitor WebSocket
ws.onmessage = (e) => console.log(e.data)
```

---

## 🔗 Useful URLs

### Local
```
Frontend: file:///d:/Hackathon/chat/frontend/index.html
Server Health: http://localhost:8000/health
Server Status: http://localhost:8000/status
```

### Blockchain TestNet
```
API: https://testnet-api.algonode.cloud
Explorer: https://testnet.algoexplorer.io
Dispenser: https://testnet-dispenser.algonode.cloud
Indexer: https://testnet-idx.algonode.cloud
```

### Documentation
```
README: file:///d:/Hackathon/chat/README.md
Quick Start: file:///d:/Hackathon/chat/QUICK_START.md
Troubleshooting: file:///d:/Hackathon/chat/TROUBLESHOOTING.md
Production: file:///d:/Hackathon/chat/PRODUCTION_ARCHITECTURE.md
```

---

## 📋 Checklist for First Run

```powershell
# ✅ 1. Terminal setup
cd d:\Hackathon\chat
d:\Hackathon\chat\venv\Scripts\Activate.ps1
# Should see (venv) in prompt

# ✅ 2. Start server
python backend/server.py
# Should see: "Application startup complete"

# ✅ 3. Test server (new PowerShell window)
Invoke-WebRequest http://localhost:8000/health
# Should return JSON with status=ok

# ✅ 4. Open frontend
file:///d:/Hackathon/chat/frontend/index.html
# Should show chat UI in browser

# ✅ 5. Send test message
# Type name and message, click Send
# Should see message appear with blockchain hash

# ✅ 6. Verify on blockchain
# Click the transaction hash link
# Should show on testnet.algoexplorer.io
```

---

**Keep this file open for reference while developing!**
