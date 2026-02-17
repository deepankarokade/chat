"""
Get a free Algorand TestNet account with test tokens.
Run this once to set up your account.
"""

import os
from dotenv import load_dotenv
from algosdk import mnemonic, account

# Check if account already exists
load_dotenv()
creator_mnemonic = os.getenv("CREATOR_MNEMONIC", "")

if creator_mnemonic:
    # Recover account info
    private_key = mnemonic.to_private_key(creator_mnemonic)
    account_address = account.address_from_private_key(private_key)
    print(f"✅ Account already configured:")
    print(f"   Address: {account_address}")
else:
    # Generate new account
    private_key, account_address = account.generate_account()
    words = mnemonic.from_private_key(private_key)
    
    print("🆕 Generated new Algorand account:")
    print(f"   Address: {account_address}")
    print(f"\n   Mnemonic: {words}")
    print(f"\n⚠️  SAVE THIS MNEMONIC SECURELY - It's your private key!")
    print("\nNEXT STEPS:")
    print("1. Copy the mnemonic above")
    print("2. Update CREATOR_MNEMONIC in .env file")
    print("3. Get TestNet tokens from: https://testnet-dispenser.algonode.cloud")
    print("4. Visit: https://testnet.algoexplorer.io and search your account to verify")
