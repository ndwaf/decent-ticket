import os
import json
import hashlib
import time
from web3 import Web3
from eth_account import Account

# ANSI Escape Colors for Beautiful Terminal Output
GREEN = "\033[92m"
BLUE = "\033[94m"
CYAN = "\033[96m"
YELLOW = "\033[93m"
RED = "\033[91m"
BOLD = "\033[1m"
UNDERLINE = "\033[4m"
RESET = "\033[0m"

def print_header(title):
    print(f"\n{BOLD}{BLUE}{'='*70}{RESET}")
    print(f"{BOLD}{CYAN}🎫 {title.upper()} 🎫{RESET}")
    print(f"{BOLD}{BLUE}{'='*70}{RESET}\n")

def get_web3_and_contract():
    if not os.path.exists("config.json") or not os.path.exists("contract_data.json"):
        return None, None, None
    try:
        with open("config.json", "r") as f:
            config = json.load(f)
        with open("contract_data.json", "r") as f:
            contract_data = json.load(f)
        
        w3 = Web3(Web3.HTTPProvider(config["rpc_url"]))
        contract = w3.eth.contract(address=config["contract_address"], abi=contract_data["abi"])
        return w3, contract, config
    except Exception as e:
        print(f"Error loading configs: {e}")
        return None, None, None

def sha256_hash(text):
    return hashlib.sha256(text.encode('utf-8')).hexdigest()

def main():
    w3, contract, config = get_web3_and_contract()
    if not w3 or not w3.is_connected():
        print(f"{RED}{BOLD}ERROR: Gagal terhubung ke Ethereum Node.{RESET}")
        print(f"Pastikan Ganache/Anvil Anda sudah berjalan, lalu jalankan:")
        print(f"  {YELLOW}python3 compile_contract.py{RESET}")
        print(f"  {YELLOW}python3 deploy.py{RESET} untuk mendeploy contract terlebih dahulu!")
        return

    # Connection Header
    print_header("Inisialisasi Blockchain Node - DecentTicket")
    print(f"🌐 Node URL         : {GREEN}{config['rpc_url']}{RESET}")
    print(f"📜 Contract Address : {GREEN}{config['contract_address']}{RESET}")
    print(f"🏢 Owner Address    : {GREEN}{config['owner_address']}{RESET}")
    print(f"📦 Blok Terbaru     : {GREEN}#{w3.eth.block_number}{RESET}")

    # Step 1: Cryptography Hashing Demonstration
    print_header("Langkah 1: Simulasi Hashing Kredensial Login")
    print("Mendaftarkan Pengguna Baru secara lokal...")
    email = input(f"{BOLD}Masukkan Email Pengguna Baru: {RESET}").strip()
    password = input(f"{BOLD}Masukkan Password Pengguna Baru: {RESET}").strip()

    pwd_hash = sha256_hash(password)
    print(f"\n🔄 {BOLD}Meng-hash Password dengan Kriptografi SHA-256:{RESET}")
    print(f"  🔑 Raw Password   : {YELLOW}{password}{RESET}")
    print(f"  🔐 Hashed Result   : {GREEN}{pwd_hash}{RESET}")
    print(f"\n💡 {BLUE}Edukasi Kuliah:{RESET}")
    print("   Password asli diubah menjadi hash secara client-side dan hanya hash ini")
    print("   yang disimpan di users.json database. Ini melindunginya dari kebocoran.")

    time.sleep(1.5)

    # Step 2: Keypair Wallet Generation
    print_header("Langkah 2: Pembuatan Kunci Dompet Kripto (Wallet Keypair)")
    print("Meng-generate Pasangan Kunci Kriptografis Baru (Address & Private Key)...")
    new_account = Account.create()
    user_address = new_account.address
    user_private_key = new_account.key.hex()
    
    time.sleep(1.0)
    print(f"  📬 Address Publik  : {CYAN}{user_address}{RESET}")
    print(f"  🔑 Private Key     : {RED}{user_private_key}{RESET}")
    print(f"\n💡 {BLUE}Edukasi Kuliah:{RESET}")
    print(f"   • {UNDERLINE}Address Publik{RESET} adalah pengenal unik dompet Anda di blockchain (seperti nomor rekening).")
    print(f"   • {UNDERLINE}Private Key{RESET} bertindak sebagai kunci tanda tangan rahasia untuk menyetujui transaksi.")

    time.sleep(1.5)

    # Step 3: Faucet
    print_header("Langkah 3: Registrasi Faucet (Pendistribusian Saldo Awal)")
    owner_address = config["owner_address"]
    
    print(f"Mengirim {YELLOW}1.0 ETH{RESET} dari dompet Owner ({owner_address[:8]}...) ke dompet baru Anda...")
    try:
        tx_hash_eth = w3.eth.send_transaction({
            'from': owner_address,
            'to': user_address,
            'value': w3.to_wei(1, 'ether')
        })
        print(f"⏳ Menunggu konfirmasi transaksi Faucet...")
        w3.eth.wait_for_transaction_receipt(tx_hash_eth)
        print(f"  ✅ {GREEN}Faucet Terkirim!{RESET} Tx Hash: {GREEN}{tx_hash_eth.hex()}{RESET}")
    except Exception as e:
        print(f"{RED}Gagal mentransfer ETH faucet: {e}{RESET}")
        return

    time.sleep(1.5)

    # Step 4: Display Marketplace Events
    print_header("Langkah 4: Daftar Event Aktif di Smart Contract")
    event_count = contract.functions.eventCount().call()
    
    events_list = []
    print(f"{BOLD}{'ID':<4} | {'Nama Event':<35} | {'Harga (ETH)':<12} | {'Sisa Tiket':<10} | {'Tempat / Venue':<25}{RESET}")
    print(f"-" * 95)
    for i in range(1, event_count + 1):
        evt = contract.functions.events(i).call()
        # Struct Event: id, name, price, maxSupply, sold, date, venue, active
        evt_id = evt[0]
        evt_name = evt[1]
        evt_price = w3.from_wei(evt[2], 'ether')
        evt_stock = evt[3] - evt[4] # maxSupply - sold
        evt_venue = evt[6]
        evt_active = evt[7]
        
        if evt_active:
            print(f"{evt_id:<4} | {evt_name[:35]:<35} | {evt_price:<12.3f} | {evt_stock:<10} | {evt_venue[:25]:<25}")
            events_list.append(evt)
            
    time.sleep(1.5)

    # Step 5: Simulation of purchase (Signed transaction)
    print_header("Langkah 5: Pembelian Tiket NFT (Client-Side Signed Tx)")
    try:
        chosen_event_id = int(input(f"{BOLD}Masukkan ID Event yang ingin Anda beli tiketnya: {RESET}"))
    except ValueError:
        print(f"{RED}ID tidak valid! Transaksi dibatalkan.{RESET}")
        return

    # Find the chosen event details
    chosen_evt = None
    for evt in events_list:
        if evt[0] == chosen_event_id:
            chosen_evt = evt
            break

    if not chosen_evt:
        print(f"{RED}Event dengan ID tersebut tidak ditemukan atau tidak aktif!{RESET}")
        return

    evt_price_wei = chosen_evt[2]
    user_eth_bal = w3.eth.get_balance(user_address)
    
    if user_eth_bal < evt_price_wei:
        print(f"{RED}Transaksi Dibatalkan: Saldo ETH Anda kurang untuk membeli tiket ini!{RESET}")
        return

    print(f"\n🛠️  {BOLD}Sub-langkah A: Membangun Payload Transaksi (buyTicket)...{RESET}")
    nonce = w3.eth.get_transaction_count(user_address)
    tx = contract.functions.buyTicket(chosen_event_id).build_transaction({
        'from': user_address,
        'nonce': nonce,
        'gas': 300000,
        'gasPrice': w3.eth.gas_price,
        'value': evt_price_wei
    })
    print(f"  📝 Payload JSON Transaksi: {BLUE}{json.dumps({k: str(v) for k, v in tx.items()})}{RESET}")

    time.sleep(1.5)

    print(f"\n✍️  {BOLD}Sub-langkah B: Menandatangani Transaksi dengan Private Key Klien...{RESET}")
    signed_tx = w3.eth.account.sign_transaction(tx, private_key=user_private_key)
    print(f"  🔑 Signature Hash: {GREEN}{signed_tx.hash.hex()}{RESET}")
    print("  (Proses tanda tangan dilakukan offline secara aman, rahasia private key tidak terkirim ke node!)")

    time.sleep(1.5)

    print(f"\n🚀 {BOLD}Sub-langkah C: Memancarkan (Broadcast) Transaksi ke Node Blockchain...{RESET}")
    tx_hash = w3.eth.send_raw_transaction(signed_tx.raw_transaction)
    print("  Menyebarkan transaksi mentah ke jaringan blockchain...")
    
    time.sleep(1.0)
    print("⏳ Menunggu konfirmasi penambangan (Block Mining Confirmation)...")
    receipt = w3.eth.wait_for_transaction_receipt(tx_hash)
    
    print(f"\n✅ {GREEN}{BOLD}TIKET NFT BERHASIL DICETAK DI BLOK #{receipt.blockNumber}!{RESET}")
    print(f"  • Tx Hash       : {GREEN}{receipt.transactionHash.hex()}{RESET}")
    print(f"  • Gas Digunakan : {CYAN}{receipt.gasUsed} gas units{RESET}")

    time.sleep(2.0)

    # Step 6: Ticket Check-in Flow
    print_header("Langkah 6: Validasi Check-In Tiket (Pintu Masuk)")
    print("Membaca koleksi tiket Anda dari blockchain...")
    
    ticket_token_id = None
    logs = contract.events.TicketPurchased().process_receipt(receipt)
    if logs:
        ticket_token_id = logs[0]['args']['tokenId']
        print(f"  🎫 Menemukan Tiket NFT Baru Anda!")
        print(f"    • Token ID   : {GREEN}{ticket_token_id}{RESET}")
        print(f"    • Pemilik    : {GREEN}{user_address}{RESET}")
    else:
        print(f"{RED}Gagal memparsing event log tiket. Menghentikan simulasi.{RESET}")
        return

    time.sleep(1.5)

    print(f"\nMelakukan Check-in tiket dengan mengirimkan transaksi 'checkInTicket'...")
    confirm_checkin = input(f"{BOLD}Ketik 'YES' untuk melakukan Check-In tiket (Masuk Venue): {RESET}").strip()
    if confirm_checkin.upper() != "YES":
        print("Check-in ditunda. Anda dapat melakukannya nanti di dashboard UI.")
        return

    print(f"\n🛠️  {BOLD}Sub-langkah A: Membangun Payload Transaksi (checkInTicket)...{RESET}")
    nonce = w3.eth.get_transaction_count(user_address)
    tx_checkin = contract.functions.checkInTicket(ticket_token_id).build_transaction({
        'from': user_address,
        'nonce': nonce,
        'gas': 150000,
        'gasPrice': w3.eth.gas_price
    })
    
    print(f"\n✍️  {BOLD}Sub-langkah B: Menandatangani Transaksi Check-In secara Offline...{RESET}")
    signed_checkin = w3.eth.account.sign_transaction(tx_checkin, private_key=user_private_key)
    
    print(f"\n🚀 {BOLD}Sub-langkah C: Memancarkan Transaksi Check-In ke Node...{RESET}")
    tx_hash_checkin = w3.eth.send_raw_transaction(signed_checkin.raw_transaction)
    print("⏳ Menunggu konfirmasi penambang...")
    receipt_checkin = w3.eth.wait_for_transaction_receipt(tx_hash_checkin)
    
    # Verify updated status
    ticket_details = contract.functions.tickets(ticket_token_id).call()
    checked_in_status = ticket_details[1]
    
    print(f"\n✅ {GREEN}{BOLD}CHECK-IN BERHASIL DIKONFIRMASI ON-CHAIN!{RESET}")
    print(f"  • Token ID Tiket  : {GREEN}{ticket_token_id}{RESET}")
    print(f"  • Status Check-In : {GREEN}{'Telah Terpakai (Checked-in) ✔️' if checked_in_status else 'Aktif'}{RESET}")
    print(f"  • Tx Hash Checkin : {GREEN}{receipt_checkin.transactionHash.hex()}{RESET}")
    print(f"\n💡 {BLUE}Edukasi Kuliah:{RESET}")
    print("   Status tiket kini terkunci menjadi TRUE di blockchain. Jika tiket disalin atau")
    print("   digunakan lagi, fungsi kontrak akan menolak dengan error revert, mencegah penipuan tiket ganda!")

    print(f"\n{BOLD}{GREEN}🌟 === SIMULASI CLI DECENTTICKET SELESAI === 🌟{RESET}\n")

if __name__ == "__main__":
    main()
