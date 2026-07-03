from flask import Flask, render_template, request, jsonify
import json
import os
import hashlib
from web3 import Web3
from eth_account import Account
from crypto_utils import encrypt_ticket, decrypt_ticket

app = Flask(__name__, template_folder='templates')

USER_DB_FILE = "users.json"

def load_users():
    users = {}
    if os.path.exists(USER_DB_FILE):
        try:
            with open(USER_DB_FILE, "r") as f:
                users = json.load(f)
        except Exception:
            users = {}
            
    # Automatically ensure the owner account exists in users.json with correct address
    try:
        if os.path.exists("config.json"):
            with open("config.json", "r") as f:
                config = json.load(f)
            owner_address = config.get("owner_address")
            if owner_address:
                owner_email = "owner@decentticket.com"
                owner_hash = "240be518fabd2724ddb6f04eeb1da5967448d7e831c08c8fa822809f74c720a9"  # "admin123"
                if owner_email not in users or users[owner_email]["address"] != owner_address:
                    users[owner_email] = {
                        "password_hash": owner_hash,
                        "address": owner_address,
                        "private_key": "",
                        "created_at": 0.0
                    }
                    with open(USER_DB_FILE, "w") as f:
                        json.dump(users, f, indent=4)
    except Exception:
        pass
        
    return users


def save_users(users):
    with open(USER_DB_FILE, "w") as f:
        json.dump(users, f, indent=4)

def get_web3_and_contract():
    if not os.path.exists("config.json") or not os.path.exists("contract_data.json"):
        return None, None, None
    try:
        with open("config.json", "r") as f:
            config = json.load(f)
        with open("contract_data.json", "r") as f:
            contract_data = json.load(f)
            
        rpc_url = config.get("rpc_url")
        contract_address = config.get("contract_address")
        abi = contract_data.get("abi")
        
        w3 = Web3(Web3.HTTPProvider(rpc_url))
        if not w3.is_connected():
            return None, None, None
            
        contract = w3.eth.contract(address=contract_address, abi=abi)
        return w3, contract, config
    except Exception:
        return None, None, None

@app.route('/')
def index():
    return render_template('index.html')

@app.route('/api/status', methods=['GET'])
def get_node_status():
    w3, _, config = get_web3_and_contract()
    if not w3:
        return jsonify({
            "connected": False,
            "message": "Node Ethereum Lokal (Ganache/Anvil) tidak terdeteksi. Silakan jalankan node lokal dan deploy contract."
        })
    return jsonify({
        "connected": True,
        "rpc_url": config["rpc_url"],
        "contract_address": config["contract_address"],
        "owner_address": config["owner_address"],
        "latest_block": w3.eth.block_number
    })

@app.route('/api/register', methods=['POST'])
def register():
    w3, contract, config = get_web3_and_contract()
    if not w3:
        return jsonify({"success": False, "message": "Koneksi node terputus!"}), 503
        
    data = request.json
    email = data.get("email")
    password = data.get("password")
    
    if not email or not password:
        return jsonify({"success": False, "message": "Email dan password diperlukan!"}), 400
        
    users = load_users()
    if email in users:
        return jsonify({"success": False, "message": "Email sudah terdaftar!"}), 400
        
    password_hash = hashlib.sha256(password.encode()).hexdigest()
    
    # 1. Generate Wallet
    new_wallet = Account.create()
    user_address = new_wallet.address
    user_private_key = new_wallet.key.hex()
    
    # 2. Fund ETH Faucet (1 ETH)
    owner_address = config["owner_address"]
    try:
        tx_hash_eth = w3.eth.send_transaction({
            'from': owner_address,
            'to': user_address,
            'value': w3.to_wei(1.0, 'ether')
        })
        w3.eth.wait_for_transaction_receipt(tx_hash_eth)
    except Exception as e:
        return jsonify({"success": False, "message": f"Gagal mentransfer Faucet ETH: {str(e)}"}), 500
        
    # 3. Save to mock DB
    users[email] = {
        "password_hash": password_hash,
        "address": user_address,
        "private_key": user_private_key
    }
    save_users(users)
    
    return jsonify({
        "success": True,
        "address": user_address,
        "private_key": user_private_key,
        "tx_hash_eth": tx_hash_eth.hex()
    })

@app.route('/api/login', methods=['POST'])
def login():
    data = request.json
    email = data.get("email")
    password = data.get("password")
    
    if not email or not password:
        return jsonify({"success": False, "message": "Email dan password diperlukan!"}), 400
        
    users = load_users()
    if email not in users:
        return jsonify({"success": False, "message": "Email belum terdaftar!"}), 404
        
    password_hash = hashlib.sha256(password.encode()).hexdigest()
    user_data = users[email]
    
    if user_data["password_hash"] != password_hash:
        return jsonify({"success": False, "message": "Password salah!"}), 401
        
    return jsonify({
        "success": True,
        "email": email,
        "address": user_data["address"],
        "private_key": user_data["private_key"]
    })

@app.route('/api/state', methods=['GET'])
def get_state():
    w3, contract, config = get_web3_and_contract()
    if not w3:
        return jsonify({"success": False, "message": "Koneksi node terputus!"}), 503
        
    user_address = request.args.get("user_address")
    if not user_address:
        return jsonify({"success": False, "message": "Address user diperlukan!"}), 400
        
    try:
        user_eth_bal = w3.from_wei(w3.eth.get_balance(user_address), 'ether')
        
        owner_address = config["owner_address"]
        owner_eth_bal = w3.from_wei(w3.eth.get_balance(owner_address), 'ether')
        contract_eth_bal = w3.from_wei(w3.eth.get_balance(config["contract_address"]), 'ether')
        
        event_count = contract.functions.eventCount().call()
        
        # Load all events
        events_list = []
        for i in range(1, event_count + 1):
            evt = contract.functions.events(i).call()
            # Struct Event: id, name, price, maxSupply, sold, date, venue, active
            events_list.append({
                "id": int(evt[0]),
                "name": evt[1],
                "price": str(evt[2]),
                "price_eth": float(w3.from_wei(evt[2], 'ether')),
                "maxSupply": int(evt[3]),
                "sold": int(evt[4]),
                "date": evt[5],
                "venue": evt[6],
                "active": bool(evt[7])
            })
            
        # Load user tickets (Scan TicketPurchased logs)
        user_tickets = []
        try:
            logs = contract.events.TicketPurchased().get_logs(from_block=0)
            user_token_ids = []
            for log in logs:
                if log['args']['buyer'].lower() == user_address.lower():
                    token_id = log['args']['tokenId']
                    user_token_ids.append(token_id)
            
            # Remove duplicates
            user_token_ids = sorted(list(set(user_token_ids)))
            
            for t_id in user_token_ids:
                t_details = contract.functions.tickets(t_id).call()
                evt_id = t_details[0]
                checked_in = t_details[1]
                purchase_time = t_details[2]
                
                # Find event name from events list
                evt_info = next((e for e in events_list if e["id"] == evt_id), None)
                user_tickets.append({
                    "tokenId": int(t_id),
                    "eventId": int(evt_id),
                    "checkedIn": bool(checked_in),
                    "purchaseTime": int(purchase_time),
                    "name": evt_info["name"] if evt_info else "Unknown Event",
                    "date": evt_info["date"] if evt_info else "",
                    "venue": evt_info["venue"] if evt_info else ""
                })
        except Exception:
            pass
            
        return jsonify({
            "success": True,
            "latest_block": w3.eth.block_number,
            "user_eth_bal": float(user_eth_bal),
            "owner_address": owner_address,
            "owner_eth_bal": float(owner_eth_bal),
            "contract_eth_bal": float(contract_eth_bal),
            "events": events_list,
            "tickets": user_tickets
        })
    except Exception as e:
        return jsonify({"success": False, "message": f"Gagal membaca blockchain: {str(e)}"}), 500

@app.route('/api/buy', methods=['POST'])
def buy():
    w3, contract, _ = get_web3_and_contract()
    if not w3:
        return jsonify({"success": False, "message": "Koneksi node terputus!"}), 503
        
    data = request.json
    user_address = data.get("user_address")
    private_key = data.get("private_key")
    event_id = int(data.get("event_id"))
    
    if not user_address or not private_key or not event_id:
        return jsonify({"success": False, "message": "Kredensial transaksi tidak lengkap!"}), 400
        
    try:
        # Get event price
        evt = contract.functions.events(event_id).call()
        price_wei = evt[2]
        
        # Build transaction payload
        nonce = w3.eth.get_transaction_count(user_address)
        tx = contract.functions.buyTicket(event_id).build_transaction({
            'from': user_address,
            'nonce': nonce,
            'gas': 300000,
            'gasPrice': w3.eth.gas_price,
            'value': price_wei
        })
        
        # Local signing
        signed_tx = w3.eth.account.sign_transaction(tx, private_key=private_key)
        
        # Broadcast raw transaction
        tx_hash = w3.eth.send_raw_transaction(signed_tx.raw_transaction)
        
        # Wait receipt
        tx_receipt = w3.eth.wait_for_transaction_receipt(tx_hash)
        
        return jsonify({
            "success": True,
            "tx_hash": tx_hash.hex(),
            "block_number": tx_receipt.blockNumber,
            "gas_used": tx_receipt.gasUsed
        })
    except Exception as e:
        return jsonify({"success": False, "message": f"Gagal memproses pembelian: {str(e)}"}), 500

@app.route('/api/checkin', methods=['POST'])
def checkin():
    w3, contract, _ = get_web3_and_contract()
    if not w3:
        return jsonify({"success": False, "message": "Koneksi node terputus!"}), 503
        
    data = request.json
    user_address = data.get("user_address")
    private_key = data.get("private_key")
    token_id = int(data.get("token_id"))
    
    if not user_address or not private_key or not token_id:
        return jsonify({"success": False, "message": "Kredensial transaksi tidak lengkap!"}), 400
        
    try:
        # Build transaction payload
        nonce = w3.eth.get_transaction_count(user_address)
        tx = contract.functions.checkInTicket(token_id).build_transaction({
            'from': user_address,
            'nonce': nonce,
            'gas': 150000,
            'gasPrice': w3.eth.gas_price
        })
        
        # Local signing
        signed_tx = w3.eth.account.sign_transaction(tx, private_key=private_key)
        
        # Broadcast raw transaction
        tx_hash = w3.eth.send_raw_transaction(signed_tx.raw_transaction)
        
        # Wait receipt
        tx_receipt = w3.eth.wait_for_transaction_receipt(tx_hash)
        
        return jsonify({
            "success": True,
            "tx_hash": tx_hash.hex(),
            "block_number": tx_receipt.blockNumber,
            "gas_used": tx_receipt.gasUsed
        })
    except Exception as e:
        return jsonify({"success": False, "message": f"Gagal memproses check-in: {str(e)}"}), 500

@app.route('/api/admin/create_event', methods=['POST'])
def create_event():
    w3, contract, config = get_web3_and_contract()
    if not w3:
        return jsonify({"success": False, "message": "Koneksi node terputus!"}), 503
        
    data = request.json
    name = data.get("name")
    price_eth = float(data.get("price"))
    max_supply = int(data.get("maxSupply"))
    venue = data.get("venue")
    date = data.get("date")
    
    owner_address = config["owner_address"]
    try:
        price_wei = w3.to_wei(price_eth, 'ether')
        tx_hash = contract.functions.createEvent(name, price_wei, max_supply, venue, date).transact({'from': owner_address})
        w3.eth.wait_for_transaction_receipt(tx_hash)
        return jsonify({"success": True, "tx_hash": tx_hash.hex()})
    except Exception as e:
        return jsonify({"success": False, "message": f"Gagal membuat event: {str(e)}"}), 500

@app.route('/api/admin/refill_stock', methods=['POST'])
def refill_stock():
    w3, contract, config = get_web3_and_contract()
    if not w3:
        return jsonify({"success": False, "message": "Koneksi node terputus!"}), 503
        
    data = request.json
    event_id = int(data.get("eventId"))
    amount = int(data.get("amount"))
    
    owner_address = config["owner_address"]
    try:
        tx_hash = contract.functions.refillStock(event_id, amount).transact({'from': owner_address})
        w3.eth.wait_for_transaction_receipt(tx_hash)
        return jsonify({"success": True, "tx_hash": tx_hash.hex()})
    except Exception as e:
        return jsonify({"success": False, "message": f"Gagal refill stok: {str(e)}"}), 500

@app.route('/api/admin/withdraw', methods=['POST'])
def withdraw():
    w3, contract, config = get_web3_and_contract()
    if not w3:
        return jsonify({"success": False, "message": "Koneksi node terputus!"}), 503
        
    owner_address = config["owner_address"]
    try:
        tx_hash = contract.functions.withdraw().transact({'from': owner_address})
        w3.eth.wait_for_transaction_receipt(tx_hash)
        return jsonify({"success": True, "tx_hash": tx_hash.hex()})
    except Exception as e:
        return jsonify({"success": False, "message": f"Gagal withdraw: {str(e)}"}), 500

@app.route('/api/export_ticket', methods=['POST'])
def export_ticket_api():
    data = request.json
    ticket_data = data.get("ticket")
    password = data.get("password")
    
    if not ticket_data or not password:
        return jsonify({"success": False, "message": "Data tiket dan password diperlukan!"}), 400
        
    try:
        encrypted_data = encrypt_ticket(ticket_data, password)
        return jsonify({"success": True, "encrypted_payload": encrypted_data})
    except Exception as e:
        return jsonify({"success": False, "message": f"Gagal mengenkripsi tiket: {str(e)}"}), 500

@app.route('/api/import_ticket', methods=['POST'])
def import_ticket_api():
    data = request.json
    encrypted_data = data.get("encrypted_payload")
    password = data.get("password")
    
    if not encrypted_data or not password:
        return jsonify({"success": False, "message": "Kode enkripsi dan password diperlukan!"}), 400
        
    decrypted_data, err = decrypt_ticket(encrypted_data, password)
    if err:
        return jsonify({"success": False, "message": f"Dekripsi gagal: {err}"}), 400
        
    return jsonify({"success": True, "ticket": decrypted_data})

if __name__ == '__main__':
    print("Membuka server Flask DecentTicket...")
    app.run(host='0.0.0.0', port=5000, debug=True)
