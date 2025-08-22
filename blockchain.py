import datetime as _dt
import hashlib as _hashlib
import json as _json

class BlockChain:
    def __init__(self) -> None:
        """
        Initialize the blockchain with a genesis block.
        The genesis block is the first block in the chain and has fixed values.
        """
        self.chain = list()
        genesis_block = self.create_block(
            data="i am the gensis block",
            proof=1,
            previous_hash="0",
            index=1
        )
        self.chain.append(genesis_block)

    def mine_block(self, data: str) -> dict:
        """
        Mines (creates) a new block and appends it to the chain.
        
        Args:
            data (str): The data or transactions to include in the block.

        Returns:
            dict: The newly mined block.
        """
        previous_block = self.get_previous_block()
        prev_proof = previous_block['proof']
        index = len(self.chain) + 1
        proof = self._proof_of_work(previous_proof=prev_proof, index=index, data=data)
        previous_hash = self.hash_block(previous_block)
        block = self.create_block(data=data, proof=proof, previous_hash=previous_hash, index=index)
        self.chain.append(block)
        return block

    def _to_digest(self, new_proof: int, previous_proof: int, index: str, data: str) -> bytes:
        """
        Creates the byte string (digest) used to generate the proof of work hash.

        Args:
            new_proof (int): The current proof being tested.
            previous_proof (int): The proof from the previous block.
            index (str): Index of the block being mined.
            data (str): Data stored in the block.

        Returns:
            bytes: Encoded string to be hashed.
        """
        to_digest = str(new_proof ** 2 - previous_proof ** 2 + index) + data
        return to_digest.encode()

    def hash_block(self, block: dict) -> str:
        """
        Generates a SHA-256 hash for a given block.

        Args:
            block (dict): The block to be hashed.

        Returns:
            str: SHA-256 hash string of the block.
        """
        encoded_block = _json.dumps(block, sort_keys=True).encode()
        return _hashlib.sha256(encoded_block).hexdigest()

    def _proof_of_work(self, previous_proof: str, index: int, data: str) -> int:
        """
        Simple Proof-of-Work algorithm:
        - Increment a number (new_proof) until the hash of the digest starts with '0000'.

        Args:
            previous_proof (str): The proof of the previous block.
            index (int): Index of the block being mined.
            data (str): Data included in the block.

        Returns:
            int: A valid proof that satisfies the condition.
        """
        new_proof = 1
        check_proof = False
        while not check_proof:
            to_digest = self._to_digest(
                new_proof=new_proof,
                previous_proof=previous_proof,
                index=index,
                data=data
            )
            hash_value = _hashlib.sha256(to_digest).hexdigest()

            if hash_value[:4] == "0000":
                check_proof = True
            else:
                new_proof += 1
        return new_proof

    def get_previous_block(self) -> dict:
        """
        Retrieves the most recent block in the chain.

        Returns:
            dict: The last block in the blockchain.
        """
        return self.chain[-1]

    def create_block(self, data: str, proof: int, previous_hash: str, index: int) -> dict:
        """
        Creates a new block with the provided details.

        Args:
            data (str): The data or transactions to store in the block.
            proof (int): The proof-of-work number for this block.
            previous_hash (str): Hash of the previous block in the chain.
            index (int): Position of the block in the chain.

        Returns:
            dict: The newly created block.
        """
        block = {
            "index": index,
            "timestamp": str(_dt.datetime.now()),
            "data": data,
            "proof": proof,
            "previous_hash": previous_hash
        }
        return block

    def is_chain_valid(self) -> bool:
        """
        Validates the entire blockchain.
        - Checks if each block's `previous_hash` matches the hash of the previous block.
        - Verifies the proof-of-work for each block.

        Returns:
            bool: True if the chain is valid, False otherwise.
        """
        current_block = self.chain[0]
        block_index = 1

        while block_index < len(self.chain):
            next_block = self.chain[block_index]

            # Validate hash link
            if next_block['previous_hash'] != self.hash_block(current_block):
                return False

            # Validate proof of work
            current_proof = current_block["proof"]
            next_index, next_data, next_proof = (
                next_block["index"],
                next_block["data"],
                next_block["proof"]
            )
            hash_value = _hashlib.sha256(
                self._to_digest(
                    new_proof=next_proof,
                    previous_proof=current_proof,
                    index=next_index,
                    data=next_data
                )
            ).hexdigest()

            if hash_value[:4] != "0000":
                return False

            current_block = next_block
            block_index += 1

        return True
