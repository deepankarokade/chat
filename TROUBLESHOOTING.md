# Blockchain Chat - Troubleshooting Guide

## Network Connectivity Issues

### Problem 1: "Connection refused" to blockchain
```
Error: urllib.error.URLError: <urlopen error [WinError 10061] No connection could be made>
```
**Cause:** Trying to connect to localhost:4001 (local blockchain) without Docker

**Solution:**
- ✅ Already using TestNet in .env: `https://testnet-api.algonode.cloud`
- Verify `.env` has correct ALGOD_ADDRESS
- Check internet connection

**Verify:**
```powershell
python -c "from algosdk.v2client import algod; c = algod.AlgodClient('', 'https://testnet-api.algonode.cloud'); print('Connected!' if c.status()['last-round'] else 'Failed')"
```

---

## Python Environment Issues

### Problem 2: "ModuleNotFoundError: No module named 'fastapi'"

**Cause:** Virtual environment not activated

**Solution:**
```powershell
# Activate venv
d:\Hackathon\chat\venv\Scripts\Activate.ps1

# Verify it's activated (should show (venv) in prompt)
pip list | grep -i fastapi

# If not found, install:
pip install fastapi uvicorn websockets
```

### Problem 3: "ImportError: cannot import name 'AlgosdkError'"

**Cause:** Wrong exception class from algosdk.error

**Solution:** Already fixed in current `server.py`

Use: `from algosdk.error import AlgodHTTPError, AlgodRequestError`

### Problem 4: UnicodeEncodeError with emojis

```
UnicodeEncodeError: 'charmap' codec can't encode character...
```

**Cause:** Windows console doesn't support emoji in logs

**Solution:** Already fixed - using UTF-8 encoding

---

## WebSocket Connection Issues

### Problem 5: "Failed to establish WebSocket connection"

**Symptoms:**
- Browser console shows: `WebSocket is closed`
- Frontend shows "Disconnected"

**Troubleshooting steps:**

1. **Check backend is running:**
```powershell
# Terminal should show: Application startup complete
# Check health endpoint:
Invoke-WebRequest http://localhost:8000/health
```

2. **Check port isn't blocked:**
```powershell
# List listening ports
netstat -ano | grep 8000

# Or check specific port
Test-NetConnection -ComputerName localhost -Port 8000
```

3. **Check firewall:**
   - Windows Defender Firewall > Allow apps through
   - Ensure Python/Uvicorn is allowed

4. **Verify frontend URL:**
   - Check browser shows: `file:///d:/Hackathon/chat/frontend/index.html`
   - Not: `http://localhost:8000/` (that's the WebSocket server, not frontend)

5. **Browser console errors:**
   - Open DevTools: F12 → Console
   - Look for specific error messages
   - Check Network tab > WS (WebSocket) tab

### Problem 6: "Auto-reconnecting" every 3 seconds

**Cause:** WebSocket connection failing, auto-retry triggered

**Check:**
1. Is backend running? (`python backend/server.py`)
2. Is port 8000 listening? (`netstat -ano`)
3. Any firewall blocking?
4. Check backend console for errors

**Restart backend:**
```powershell
# Kill existing process
Get-Process | Where-Object {$_.ProcessName -like "*python*"} | Stop-Process

# Restart
python backend/server.py
```

---

## Blockchain Account Issues

### Problem 7: "CREATOR_MNEMONIC not set in .env"

**Solution:**
```powershell
python setup_account.py
# Copy output mnemonic
# Edit .env and paste it to CREATOR_MNEMONIC=
```

### Problem 8: Account has no balance

**Error when deploying:**
```
TransactionRejectedError: The requested transaction was not valid...
```

**Cause:** No test tokens

**Solution:**
1. Visit: https://testnet-dispenser.algonode.cloud
2. Paste account: `ZXPZMBXUSHMLSJ4W5KEBU75TPF3DLQQS25RVAV5N7G5OU7P5KTXHM2ZSUY`
3. Request tokens
4. Wait 5-10 seconds
5. Verify: https://testnet.algoexplorer.io

### Problem 9: Account mnemonic lost

**Solution:**
1. Generate new: `python setup_account.py`
2. Update `.env`
3. Get tokens for new account
4. Redeploy contract

⚠️ **Important:** Never commit mnemonics to git!

---

## Transaction Submission Issues

### Problem 10: "Transaction failed: insufficient funds"

```
AlgodHTTPError: ...insufficient funds...
```

**Cause:**
- Account still has no tokens
- Messages cost 1000 µAlgo each

**Solution:**
1. Get test tokens (see Problem 8)
2. Wait for confirmation
3. Check balance: https://testnet.algoexplorer.io

### Problem 11: "Transaction rejected" from network

**Cause:** Many possible reasons:
- Invalid app arguments
- Network error
- Server overload

**Debug:**
```python
# Add to submit_message_to_blockchain():
print(f"Trying to submit with args: {app_args}")
print(f"Sender: {self.sender_address}")
print(f"App ID: {APP_ID}")
```

### Problem 12: Transaction takes too long

**Normal behavior:** Takes 3-5 seconds per transaction

**If >30 seconds:**
1. Check network status: https://status.algorand.com
2. Check: `python -c "from algosdk.v2client import algod; c = algod.AlgodClient('', 'https://testnet-api.algonode.cloud'); print(c.status()['last-round'])"`
3. If network is behind, wait or switch endpoint

---

## Smart Contract Issues

### Problem 13: "APP_ID not set" error

```
AppNotFound: Application does not exist
```

**Cause:** APP_ID=0 in .env

**Solution for demo:** This is normal! Demo mode works with APP_ID=0

**Solution for production:**
1. Deploy contract: `python deploy.py`
2. APP_ID will be auto-updated
3. Ensure account has tokens

### Problem 14: "Invalid app arguments"

**Cause:** Contract expects specific app args

**Solution:** Contract is flexible, accepts any app args. Check:
```python
app_args = [b"send_message", username.encode(), message.encode()]
```

---

## Frontend Display Issues

### Problem 15: Messages not displaying

**Cause:** JavaScript error or WebSocket not connecting

**Debugging:**
1. Open browser DevTools: F12
2. Go to Console tab
3. Look for red error messages
4. Check Network tab > WS for WebSocket status

**Solution:**
- Check if backend is running
- Reload page: Ctrl+F5 (hard refresh)
- Check browser console for specific errors

### Problem 16: Transaction hash not showing

**Cause:** Blockchain response not received

**Check:**
1. Is APP_ID configured? (APP_ID=0 is OK for demo)
2. Check network tab in DevTools
3. Look for error in WebSocket messages

### Problem 17: Message looks garbled

**Cause:** HTML encoding issue

**Solution:** Should be auto-fixed. If not:
```javascript
// In frontend/index.html, check escapeHtml() function
function escapeHtml(text) {
    const div = document.createElement("div");
    div.textContent = text;
    return div.innerHTML;
}
```

---

## Performance Issues

### Problem 18: Slow message submission

**Cause:** Network latency, blockchain confirmation

**Timeline:**
- 0-1s: JavaScript sends to WebSocket
- 1-2s: Backend receives, creates transaction
- 2-5s: Blockchain processes (4 rounds)
- 5-6s: Frontend receives response, updates UI

**Is this normal?** Yes! Blockchain is slower than databases

**Optimize:** Batch transactions (production)

### Problem 19: Memory leak / Growing file size

**Check:**
```powershell
# See log file size
Get-Item logs/blockchain_chat.log | Select-Object Length

# Clear log if too large
Clear-Content logs/blockchain_chat.log
```

**Solution:**
- Log files rotate automatically (in production)
- Implement log rotation in production

---

## Deployment-Specific Issues

### Problem 20: "Failed to get suggested params"

**Error:**
```
AlgodHTTPError: ...failed to get suggested parameters...
```

**Cause:** Network timeout or API rate limiting

**Solution:**
```python
# Retry logic
import time
for attempt in range(3):
    try:
        sp = self.algod_client.suggested_params()
        break
    except:
        time.sleep(1)  # Wait 1 second
        if attempt == 2:
            raise
```

### Problem 21: CORS errors

**Error:**
```
Access to XMLHttpRequest blocked by CORS policy
```

**Cause:** Modern browsers block cross-origin requests

**Solution:** Already handled in `server.py`
```python
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # In production, specify exact origins
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)
```

---

## Getting More Help

### Check Logs

```powershell
# View recent logs
Get-Content logs/blockchain_chat.log -Tail 50

# Search for errors
Select-String "error\|ERROR" logs/blockchain_chat.log
```

### Enable Debug Mode

```python
# In backend/server.py, change:
logging.basicConfig(
    level=logging.DEBUG,  # Changed from INFO
    ...
)
```

Restart server and check detailed logs.

### Useful Commands

```powershell
# Check if port is in use
netstat -ano | find "8000"

# Kill Python process
Get-Process python | Stop-Process -Force

# Check Algorand network status
Invoke-WebRequest https://status.algorand.com

# Verify account balance
Invoke-WebRequest "https://idx-testnet.algonode.net/v2/accounts/ZXPZMBXUSHMLSJ4W5KEBU75TPF3DLQQS25RVAV5N7G5OU7P5KTXHM2ZSUY"
```

### External Resources

- **Algorand Status:** https://status.algorand.com
- **TestNet Dispenser:** https://testnet-dispenser.algonode.cloud
- **Block Explorer:** https://testnet.algoexplorer.io
- **SDK Docs:** https://github.com/algorand/py-algorand-sdk
- **FastAPI Docs:** https://fastapi.tiangolo.com

---

## Emergency Recovery

### If everything broke:

1. **Stop everything:**
```powershell
Get-Process python | Stop-Process -Force
```

2. **Recreate virtual environment:**
```powershell
Remove-Item -Recurse -Force venv
python -m venv venv
d:\Hackathon\chat\venv\Scripts\Activate.ps1
pip install algokit py-algorand-sdk fastapi uvicorn websockets python-dotenv pydantic pyteal
```

3. **Reset configuration:**
```powershell
# Backup current .env
Copy-Item .env .env.backup
# Regenerate
python setup_account.py
```

4. **Restart:**
```powershell
python backend/server.py
# In another terminal:
python -m http.server 8001 -d frontend
```

---

## Still Stuck?

1. Check this file for your error
2. Review logs: `logs/blockchain_chat.log`
3. Check browser console: F12 → Console
4. Verify basic setup:
   - ✅ Python version: `python --version`
   - ✅ Venv activated: Should see `(venv)` in prompt
   - ✅ Packages installed: `pip list | grep fastapi`
5. Try exact "Quick Start" commands in README.md
6. Restart computer (nuclear option - actually works!)
