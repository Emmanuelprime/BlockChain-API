import json
import os
from fastapi import FastAPI, HTTPException, status
from scalar_fastapi import get_scalar_api_reference
from blockchain import BlockChain

blockchain_obj = BlockChain()
app = FastAPI(title="BlockChain API")

DB_FILE = "blockchain.json"


def save_chain():
    with open(DB_FILE, "w") as f:
        json.dump(blockchain_obj.chain, f, indent=4)


def load_chain():
    if os.path.exists(DB_FILE):
        with open(DB_FILE, "r") as f:
            blockchain_obj.chain = json.load(f)


load_chain()


@app.post("/mine_block/")
def mine_block(data: str):
    if not blockchain_obj.is_chain_valid():
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Blockchain is invalid"
        )
    block = blockchain_obj.mine_block(data=data)
    save_chain() 
    return block


@app.get("/blockchain")
def get_blockchain():
    if not blockchain_obj.is_chain_valid():
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Blockchain is invalid"
        )
    return blockchain_obj.chain


@app.get("/scalar")
def scalar():
    return get_scalar_api_reference(
        openapi_url=app.openapi_url,
        title="BlockChain"
    )
