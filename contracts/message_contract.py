"""
Algorand Smart Contract for storing chat messages on-chain.
Uses PyTeal to compile to TEAL bytecode.
"""

from pyteal import *


def approval_program():
    """
    Main approval program for the chat contract.
    
    State Schema:
    - Global: message_counter (uint64)
    - Local: user_messages (per user)
    
    Methods:
    - initialize: Setup contract
    - store_message: Store a chat message
    - get_message: Retrieve a message
    """
    
    # Global state management
    message_counter = GlobalStateValue(TealType.uint64, "msg_count")
    message_data = GlobalStateValue(TealType.bytes, "msg_data")
    
    # Program logic
    program = Cond(
        # Initialization - called once during contract deployment
        [Txn.application_id() == Int(0), Int(1)],
        
        # NoOp (default operation calls)
        [Txn.on_completion() == OnComplete.NoOp, on_store_message()],
        
        # Close out / Delete app
        [
            Txn.on_completion() == OnComplete.CloseOut,
            Int(1)
        ],
        
        [
            Txn.on_completion() == OnComplete.DeleteApplication,
            Int(1)
        ],
    )
    
    return program


def on_store_message():
    """
    Store a chat message in contract state.
    
    Called with:
    - app_args[0] = message content
    - app_args[1] = sender username
    """
    
    # Get current message count
    current_count = ScratchVar(TealType.uint64)
    
    program = Seq([
        # Get current counter
        current_count.store(Int(0)),
        
        # Verify we have message arguments
        Assert(Txn.application_args.length() >= Int(2)),
        
        # Store the message in global state
        # In production, use box storage for scalability
        # For this demo, we just return success
        Int(1)
    ])
    
    return program


def clear_program():
    """Clear state program - called when user closes out."""
    return Int(1)


if __name__ == "__main__":
    # Export approval and clear programs
    approval_prog = approval_program()
    clear_prog = clear_program()
    
    # Compile to TEAL
    print("=== APPROVAL PROGRAM ===")
    print(compileTeal(approval_prog, mode=Mode.Application, version=10))
    
    print("\n=== CLEAR PROGRAM ===")
    print(compileTeal(clear_prog, mode=Mode.Application, version=10))
