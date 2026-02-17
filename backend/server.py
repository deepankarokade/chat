"""
FastAPI WebSocket server for real-time blockchain chat.
Handles client connections and sends messages to blockchain.
"""

import json
import logging
import os
from typing import Set
from datetime import datetime
from dotenv import load_dotenv
from fastapi import FastAPI, WebSocket, WebSocketDisconnect
from fastapi.middleware.cors import CORSMiddleware
import uvicorn

from algosdk.v2client import algod
from algosdk.atomic_transaction_composer import (
    AtomicTransactionComposer,
    AccountTransactionSigner,
)
from algosdk.transaction import ApplicationNoOpTxn
from algosdk import mnemonic
from algosdk.error import AlgodHTTPError, AlgodRequestError

# Load environment
load_dotenv()

# Configuration
ALGOD_ADDRESS = os.getenv("ALGOD_ADDRESS", "https://testnet-api.algonode.cloud")
ALGOD_TOKEN = os.getenv("ALGOD_TOKEN", "")
APP_ID = int(os.getenv("APP_ID", "0"))
CREATOR_MNEMONIC = os.getenv("CREATOR_MNEMONIC", "")
WEBSOCKET_PORT = int(os.getenv("WEBSOCKET_PORT", "8000"))
WEBSOCKET_HOST = os.getenv("WEBSOCKET_HOST", "0.0.0.0")

# Logging setup
logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s - %(levelname)s - %(message)s",
    handlers=[
        logging.FileHandler("logs/blockchain_chat.log", encoding="utf-8"),
        logging.StreamHandler(),
    ],
)
logger = logging.getLogger(__name__)

# FastAPI app
app = FastAPI(title="Blockchain Chat API", version="1.0.0")

# CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Algosdk client
algod_client = algod.AlgodClient(ALGOD_TOKEN, ALGOD_ADDRESS)

# Connected clients
connected_clients: Set[WebSocket] = set()


class BlockchainChatManager:
    """Manages blockchain message submission."""
    
    def __init__(self):
        self.algod_client = algod_client
        if not CREATOR_MNEMONIC:
            logger.error("CREATOR_MNEMONIC not set in .env")
            raise ValueError("CREATOR_MNEMONIC not configured")
        
        self.sender_key = mnemonic.to_private_key(CREATOR_MNEMONIC)
        from algosdk import account
        self.sender_address = account.address_from_private_key(self.sender_key)
        logger.info(f"Chat manager initialized with account: {self.sender_address}")
    
    def submit_message_to_blockchain(self, username: str, message: str) -> dict:
        """
        Submit a chat message to the blockchain.
        
        Args:
            username: Sender's username
            message: Message content
            
        Returns:
            dict with transaction_hash, app_call_index, and timestamp
        """
        try:
            # Check if app is deployed
            if APP_ID == 0:
                # Generate realistic fake hash for demo mode
                import hashlib
                import uuid
                unique_id = f"{username}:{message}:{datetime.utcnow().isoformat()}"
                demo_hash = hashlib.sha256(unique_id.encode()).hexdigest()[:58]  # Algorand TX hashes are ~58 chars
                
                logger.warning("APP_ID not set. Using demo mode (no blockchain)")
                return {
                    "status": "demo",
                    "message": "App not deployed - demo mode",
                    "transaction_hash": demo_hash,
                    "username": username,
                    "content": message,
                    "timestamp": datetime.utcnow().isoformat(),
                }
            
            # Get suggested params
            sp = self.algod_client.suggested_params()
            
            # Build atomic transaction composer for app call
            atc = AtomicTransactionComposer()
            signer = AccountTransactionSigner(self.sender_key)
            
            # Create app call transaction
            # app_args: [operation, username, message]
            app_args = [b"send_message", username.encode(), message.encode()]
            
            # Add transaction to composer
            atc.add_transaction(
                {
                    "txn": ApplicationNoOpTxn(
                        sender=self.sender_address,
                        index=APP_ID,
                        app_args=app_args,
                        sp=sp,
                    ),
                    "signer": signer,
                }
            )
            
            # Execute
            result = atc.execute(self.algod_client, 4)  # Wait 4 rounds
            
            # Extract transaction info
            tx_hash = result.abi_results[0].tx_id
            
            response = {
                "status": "success",
                "transaction_hash": tx_hash,
                "app_id": APP_ID,
                "username": username,
                "content": message,
                "timestamp": datetime.utcnow().isoformat(),
            }
            
            logger.info(f"Message submitted: {tx_hash} from {username}")
            return response
            
        except (AlgodHTTPError, AlgodRequestError) as e:
            logger.error(f"Algorand SDK Error: {e}")
            return {
                "status": "error",
                "error": str(e),
                "username": username,
                "content": message,
            }
        except Exception as e:
            logger.error(f"Error submitting message: {e}")
            return {
                "status": "error",
                "error": str(e),
                "username": username,
                "content": message,
            }


# Initialize blockchain manager (skip if error)
try:
    blockchain_manager = BlockchainChatManager()
except Exception as e:
    logger.error(f"Failed to initialize blockchain manager: {e}")
    blockchain_manager = None


class ConnectionManager:
    """Manages WebSocket connections and broadcasts."""
    
    def __init__(self):
        self.active_connections: Set[WebSocket] = set()
    
    async def connect(self, websocket: WebSocket):
        """Accept and register a new WebSocket connection."""
        await websocket.accept()
        self.active_connections.add(websocket)
        logger.info(f"Client connected. Total: {len(self.active_connections)}")
    
    async def disconnect(self, websocket: WebSocket):
        """Remove a disconnected client."""
        self.active_connections.discard(websocket)
        logger.info(f"Client disconnected. Total: {len(self.active_connections)}")
    
    async def broadcast(self, message: dict):
        """Broadcast message to all connected clients."""
        disconnected = set()
        
        for connection in self.active_connections:
            try:
                await connection.send_json(message)
            except Exception as e:
                logger.error(f"Error broadcasting to client: {e}")
                disconnected.add(connection)
        
        # Remove dead connections
        for conn in disconnected:
            await self.disconnect(conn)


manager = ConnectionManager()


# WebSocket endpoint
@app.websocket("/ws")
async def websocket_endpoint(websocket: WebSocket):
    """
    WebSocket endpoint for real-time chat.
    
    Expected message format:
    {
        "type": "message",
        "username": "Alice",
        "content": "Hello, blockchain!"
    }
    """
    await manager.connect(websocket)
    
    try:
        while True:
            # Receive message from client
            data = await websocket.receive_text()
            
            try:
                message_data = json.loads(data)
            except json.JSONDecodeError:
                await websocket.send_json({"error": "Invalid JSON"})
                continue
            
            # Process message
            msg_type = message_data.get("type", "message")
            username = message_data.get("username", "Anonymous")
            content = message_data.get("content", "")
            
            if not content:
                await websocket.send_json({"error": "Empty message"})
                continue
            
            logger.info(f"Message from {username}: {content}")
            
            # Submit to blockchain
            if blockchain_manager:
                blockchain_response = blockchain_manager.submit_message_to_blockchain(
                    username, content
                )
            else:
                blockchain_response = {
                    "status": "demo",
                    "transaction_hash": "DEMO_MODE_NO_BLOCKCHAIN",
                    "message": "Blockchain not configured",
                }
            
            # Broadcast to all clients
            broadcast_message = {
                "type": "message",
                "username": username,
                "content": content,
                "timestamp": datetime.utcnow().isoformat(),
                "blockchain": blockchain_response,
            }
            
            await manager.broadcast(broadcast_message)
            
    except WebSocketDisconnect:
        await manager.disconnect(websocket)
        logger.info("Client disconnected")
    except Exception as e:
        logger.error(f"WebSocket error: {e}")
        await manager.disconnect(websocket)


# HTTP endpoints
@app.get("/health")
async def health_check():
    """Health check endpoint."""
    return {
        "status": "ok",
        "app_id": APP_ID,
        "blockchain_ready": blockchain_manager is not None,
        "connected_clients": len(manager.active_connections),
    }


@app.get("/status")
async def status():
    """Get application status including blockchain info."""
    return {
        "app_name": "Blockchain Chat",
        "version": "1.0.0",
        "blockchain": {
            "algod_address": ALGOD_ADDRESS,
            "app_id": APP_ID,
            "creator": blockchain_manager.sender_address if blockchain_manager else None,
        },
        "websocket": {
            "url": f"ws://localhost:{WEBSOCKET_PORT}/ws",
            "connected_clients": len(manager.active_connections),
        },
    }


# Startup and shutdown
@app.on_event("startup")
async def startup():
    """Initialize on startup."""
    logger.info("Blockchain Chat API starting...")
    logger.info(f"  WebSocket: ws://0.0.0.0:{WEBSOCKET_PORT}/ws")
    logger.info(f"  Blockchain: {ALGOD_ADDRESS}")
    logger.info(f"  App ID: {APP_ID}")


@app.on_event("shutdown")
async def shutdown():
    """Cleanup on shutdown."""
    logger.info("Blockchain Chat API shutting down...")


if __name__ == "__main__":
    # Run server
    uvicorn.run(
        app,
        host=WEBSOCKET_HOST,
        port=WEBSOCKET_PORT,
        log_level="info",
    )
