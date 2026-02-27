from cryptography.hazmat.primitives.ciphers import Cipher, algorithms, modes
from cryptography.hazmat.primitives import padding
import os
import base64

class SecurityTools:
    def __init__(self):
        # E2EE Data Bundler Keys (Stubbed for demo)
        self.aes_key = os.urandom(32) # AES-256
        self.iv = os.urandom(16)
        
    def bundle_e2ee(self, payload_dict: dict) -> str:
        """
        E2EE Data Bundler: AES-256 and RSA Encryption stub.
        Only the authorized Hospital ER Dashboard can decrypt.
        """
        import json
        payload_str = json.dumps(payload_dict)
        
        # Padding
        padder = padding.PKCS7(128).padder()
        padded_data = padder.update(payload_str.encode()) + padder.finalize()
        
        # Encrypting
        cipher = Cipher(algorithms.AES(self.aes_key), modes.CBC(self.iv))
        encryptor = cipher.encryptor()
        encrypted_data = encryptor.update(padded_data) + encryptor.finalize()
        
        return base64.b64encode(self.iv + encrypted_data).decode('utf-8')
        
    def privacy_filter(self, data) -> dict:
        """
        Privacy-by-Design Filter: Ensure raw sensor data stays on edge.
        Only processed anomalies and scores are transmitted.
        """
        return {
            "processed_anomalies": data.get("anomalies", []),
            "risk_score": data.get("score", 0),
            "user_id": data.get("user")
        }
