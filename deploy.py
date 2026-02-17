"""
Deployment script for the blockchain chat application.
Handles contract compilation, deployment, and fund setup.
"""

import json
import os
import sys
from pathlib import Path
from dotenv import load_dotenv

from algosdk import account, mnemonic
from algosdk.v2client import algod, indexer
from algosdk.atomic_transaction_composer import AtomicTransactionComposer, AccountTransactionSigner
from algosdk.abi import Contract
from pyteal import *

# Load environment variables
load_dotenv()

ALGOD_ADDRESS = os.getenv("ALGOD_ADDRESS", "http://localhost:4001")
ALGOD_TOKEN = os.getenv("ALGOD_TOKEN", "a" * 64)
CREATOR_MNEMONIC = os.getenv("CREATOR_MNEMONIC", "")

# Initialize clients
algod_client = algod.AlgodClient(ALGOD_TOKEN, ALGOD_ADDRESS)


def compile_contract():
    """Compile the PyTeal contract to TEAL."""
    
    # Approval program
    approval_program = Cond(
        # Contract creation
        [Txn.application_id() == Int(0), Int(1)],
        # NoOp call - store message
        [Txn.on_completion() == OnComplete.NoOp, handle_message()],
        # Close out
        [Txn.on_completion() == OnComplete.CloseOut, Int(1)],
        # Delete
        [Txn.on_completion() == OnComplete.DeleteApplication, Int(1)],
    )
    
    # Clear program
    clear_program = Int(1)
    
    # Compile
    approval_teal = compileTeal(approval_program, Mode.Application, version=10)
    clear_teal = compileTeal(clear_program, Mode.Application, version=10)
    
    return approval_teal, clear_teal


def handle_message():
    """Handle message storage logic."""
    return Seq([
        # Verify we have app arguments
        Assert(Txn.application_args.length() >= Int(1)),
        # For now, just accept and log
        # In production, use box storage for many messages
        Int(1)
    ])


def get_creator_from_mnemonic(mnemonic_phrase):
    """Extract account address and private key from mnemonic."""
    if not mnemonic_phrase:
        raise ValueError("CREATOR_MNEMONIC not set in .env file")
    
    private_key = mnemonic.to_private_key(mnemonic_phrase)
    account_address = account.address_from_private_key(private_key)
    return account_address, private_key


def deploy_contract(approval_program, clear_program):
    """Deploy the contract to the Algorand network."""
    
    # Get creator account
    try:
        creator_address, creator_key = get_creator_from_mnemonic(CREATOR_MNEMONIC)
    except Exception as e:
        print(f"❌ Error getting creator account: {e}")
        print("Please set CREATOR_MNEMONIC in .env file")
        return None
    
    try:
        # Get account info
        params = algod_client.suggested_params()
        
        # TX: Create application
        index = 0
        approval_program_compiled = algod_client.compile(approval_program)
        clear_program_compiled = algod_client.compile(clear_program)
        
        global_state_schema = StateSchema(num_uints=0, num_byte_slices=0)
        local_state_schema = StateSchema(num_uints=0, num_byte_slices=0)
        
        from algosdk.transaction import ApplicationCreateTxn, wait_for_confirmation, assign_group_indices
        
        create_txn = ApplicationCreateTxn(
            sender=creator_address,
            index=0,
            approval_program=approval_program_compiled["result"].encode(),
            clear_program=clear_program_compiled["result"].encode(),
            global_schema=global_state_schema,
            local_schema=local_state_schema,
            sp=params,
        )
        
        # Sign and send
        from algosdk.transaction import sign_transaction
        signed_txn = sign_transaction(create_txn, creator_key)
        txid = algod_client.send_transaction(signed_txn)
        
        print(f"📤 Transaction sent: {txid}")
        
        # Wait for confirmation
        result = wait_for_confirmation(algod_client, txid, 4)
        app_id = result["application-index"]
        
        print(f"✅ Contract deployed with App ID: {app_id}")
        
        return app_id
        
    except Exception as e:
        print(f"❌ Deployment error: {e}")
        return None


def setup_test_account():
    """Set up a test account in sandbox environment."""
    try:
        accounts = algod_client.account_info("AAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAY5HIFY")
        print(f"✅ Sandbox account found with balance: {accounts['amount']} microAlgos")
        return True
    except:
        print("⚠️  Sandbox not running. Make sure to start with: algokit localnet start")
        return False


def main():
    """Main deployment flow."""
    
    print("🚀 Blockchain Chat Deployment")
    print("=" * 50)
    
    # Check connection
    try:
        status = algod_client.status()
        print(f"✅ Connected to Algorand node at {ALGOD_ADDRESS}")
        print(f"   Round: {status['last-round']}")
    except Exception as e:
        print(f"❌ Failed to connect to Algorand node: {e}")
        print(f"   Make sure node is running at {ALGOD_ADDRESS}")
        return
    
    # Compile contract
    print("\n📝 Compiling smart contract...")
    try:
        approval_teal, clear_teal = compile_contract()
        print("✅ Contract compiled successfully")
        
        # Save TEAL for reference
        with open("contracts/approval.teal", "w") as f:
            f.write(approval_teal)
        with open("contracts/clear.teal", "w") as f:
            f.write(clear_teal)
        print("   TEAL code saved to contracts/")
        
    except Exception as e:
        print(f"❌ Compilation error: {e}")
        return
    
    # Deploy contract
    print("\n🌐 Deploying contract...")
    app_id = deploy_contract(approval_teal, clear_teal)
    
    if app_id:
        # Save app ID
        env_file = ".env"
        with open(env_file, "r") as f:
            env_content = f.read()
        
        env_content = env_content.replace("APP_ID=0", f"APP_ID={app_id}")
        
        with open(env_file, "w") as f:
            f.write(env_content)
        
        print(f"✅ App ID {app_id} saved to .env file")
        print("\n" + "=" * 50)
        print("✨ Deployment complete!")
    else:
        print("❌ Deployment failed")


if __name__ == "__main__":
    main()
