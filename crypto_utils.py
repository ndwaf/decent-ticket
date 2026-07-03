import base64
import json
from Crypto.Protocol.KDF import PBKDF2
from Crypto.Cipher import AES
from Crypto.Random import get_random_bytes

def encrypt_ticket(data_dict, password):
    """
    Encrypts a dictionary of ticket data using AES-GCM and a PBKDF2 derived key.
    Returns a URL-safe Base64 encoded string.
    """
    # 1. Convert data to JSON string and bytes
    data_str = json.dumps(data_dict)
    data_bytes = data_str.encode('utf-8')
    
    # 2. Generate random salt and nonce
    salt = get_random_bytes(16)
    # Derive key
    key = PBKDF2(password, salt, dkLen=32, count=1000)
    
    # 3. Encrypt using AES-GCM
    cipher = AES.new(key, AES.MODE_GCM)
    ciphertext, tag = cipher.encrypt_and_digest(data_bytes)
    
    # 4. Package all components
    payload = {
        "salt": base64.b64encode(salt).decode('utf-8'),
        "nonce": base64.b64encode(cipher.nonce).decode('utf-8'),
        "tag": base64.b64encode(tag).decode('utf-8'),
        "ciphertext": base64.b64encode(ciphertext).decode('utf-8')
    }
    
    # 5. Convert payload to JSON and encode outer wrapper in Base64
    payload_str = json.dumps(payload)
    return base64.b64encode(payload_str.encode('utf-8')).decode('utf-8')

def decrypt_ticket(encrypted_str, password):
    """
    Decrypts a base64 encoded payload using AES-GCM and password.
    Returns (data_dict, None) on success or (None, error_msg) on failure.
    """
    try:
        # 1. Decode outer Base64
        payload_str = base64.b64decode(encrypted_str.strip().encode('utf-8')).decode('utf-8')
        payload = json.loads(payload_str)
        
        # Validate payload components
        for field in ["salt", "nonce", "tag", "ciphertext"]:
            if field not in payload:
                return None, f"Payload format is missing field: {field}"
        
        # 2. Extract components
        salt = base64.b64decode(payload["salt"])
        nonce = base64.b64decode(payload["nonce"])
        tag = base64.b64decode(payload["tag"])
        ciphertext = base64.b64decode(payload["ciphertext"])
        
        # 3. Derive key
        key = PBKDF2(password, salt, dkLen=32, count=1000)
        
        # 4. Decrypt and verify
        cipher = AES.new(key, AES.MODE_GCM, nonce=nonce)
        decrypted_bytes = cipher.decrypt_and_verify(ciphertext, tag)
        
        # 5. Convert back to dict
        decrypted_str = decrypted_bytes.decode('utf-8')
        return json.loads(decrypted_str), None
    except Exception as e:
        return None, f"Decryption failed: {str(e)}"
