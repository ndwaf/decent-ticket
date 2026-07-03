import streamlit as st
import json
import os
import hashlib
import time
from web3 import Web3
from eth_account import Account
from crypto_utils import encrypt_ticket, decrypt_ticket

# Page Configuration
st.set_page_config(
    page_title="DecentTicket - NFT Ticketing System Simulation",
    page_icon="🎫",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Custom CSS for Premium UI & Aesthetics (Neon Purples/Pinks/Cyans Theme)
st.markdown("""
<style>
    @import url('https://fonts.googleapis.com/css2?family=Outfit:wght@300;400;600;800&family=Space+Grotesk:wght@400;500;700&display=swap');
    
    /* Overall Theme Overrides */
    html, body, [class*="css"] {
        font-family: 'Outfit', sans-serif;
    }
    
    .stApp {
        background: linear-gradient(135deg, #090a15 0%, #121324 50%, #090a15 100%);
        color: #e2e8f0;
    }
    
    /* Header Customization */
    h1, h2, h3, h4 {
        font-family: 'Space Grotesk', sans-serif;
        font-weight: 700;
        letter-spacing: -0.5px;
    }
    
    .main-title {
        background: linear-gradient(45deg, #818cf8, #c084fc, #f472b6);
        -webkit-background-clip: text;
        -webkit-background-fill-color: transparent;
        -webkit-text-fill-color: transparent;
        font-size: 3.2rem;
        font-weight: 800;
        text-align: center;
        margin-bottom: 5px;
    }
    
    .subtitle {
        text-align: center;
        color: #94a3b8;
        font-size: 1.2rem;
        margin-bottom: 30px;
    }

    /* Glassmorphism Cards & Native Bordered Containers */
    .glass-card, div[data-testid="stVerticalBlockBorderWrapper"] {
        background: rgba(17, 24, 39, 0.55) !important;
        border: 1px solid rgba(255, 255, 255, 0.08) !important;
        border-radius: 16px !important;
        padding: 24px !important;
        backdrop-filter: blur(12px) !important;
        -webkit-backdrop-filter: blur(12px) !important;
        margin-bottom: 20px !important;
        box-shadow: 0 10px 40px 0 rgba(0, 0, 0, 0.4) !important;
    }

    
    .glass-card-header {
        font-size: 1.3rem;
        font-weight: 600;
        color: #f8fafc;
        border-bottom: 1px solid rgba(255, 255, 255, 0.1);
        padding-bottom: 12px;
        margin-bottom: 18px;
        display: flex;
        align-items: center;
        gap: 10px;
    }

    /* Ticket Card styling */
    .ticket-card {
        background: radial-gradient(circle at top left, #1e1b4b 0%, #0f172a 100%);
        border: 2px solid #818cf8;
        border-radius: 16px;
        padding: 0;
        margin-bottom: 20px;
        overflow: hidden;
        position: relative;
        box-shadow: 0 8px 30px rgba(99, 102, 241, 0.2);
    }
    .ticket-header {
        background: linear-gradient(90deg, #6366f1 0%, #a855f7 100%);
        padding: 12px 20px;
        font-weight: 700;
        font-size: 1.1rem;
        color: white;
        display: flex;
        justify-content: space-between;
    }
    .ticket-body {
        padding: 20px;
    }
    .ticket-title {
        font-size: 1.4rem;
        font-weight: 800;
        color: #f8fafc;
        margin-bottom: 8px;
    }
    .ticket-detail {
        font-size: 0.9rem;
        color: #cbd5e1;
        margin-bottom: 4px;
        display: flex;
        align-items: center;
        gap: 8px;
    }
    .ticket-footer {
        background: rgba(0, 0, 0, 0.2);
        padding: 15px 20px;
        display: flex;
        justify-content: space-between;
        align-items: center;
        border-top: 1px dashed rgba(255, 255, 255, 0.15);
    }
    .ticket-badge {
        padding: 6px 12px;
        border-radius: 9999px;
        font-size: 0.8rem;
        font-weight: 600;
    }
    .badge-active {
        background-color: rgba(16, 185, 129, 0.2);
        color: #34d399;
        border: 1px solid #10b981;
    }
    .badge-used {
        background-color: rgba(239, 68, 68, 0.2);
        color: #f87171;
        border: 1px solid #ef4444;
    }
    
    /* Mock Barcode */
    .barcode-svg {
        background-color: white;
        padding: 5px;
        border-radius: 4px;
    }

    /* Input Fields Styling */
    div[data-baseweb="input"] {
        background-color: rgba(15, 23, 42, 0.65) !important;
        border: 1px solid rgba(255, 255, 255, 0.1) !important;
        border-radius: 8px !important;
    }
    
    /* Metrics Customization */
    div[data-testid="stMetricValue"] {
        font-family: 'Space Grotesk', sans-serif;
        font-size: 2.3rem;
        font-weight: 700;
        background: linear-gradient(45deg, #38bdf8, #818cf8);
        -webkit-background-clip: text;
        -webkit-text-fill-color: transparent;
    }
    
    /* Status Boxes */
    .status-box {
        padding: 14px 18px;
        border-radius: 10px;
        font-size: 0.95rem;
        margin-bottom: 18px;
        border-left: 5px solid;
    }
    
    .status-success {
        background: rgba(16, 185, 129, 0.12);
        border-left-color: #10b981;
        color: #34d399;
    }
    
    .status-info {
        background: rgba(59, 130, 246, 0.12);
        border-left-color: #3b82f6;
        color: #60a5fa;
    }
    
    .status-warning {
        background: rgba(245, 158, 11, 0.12);
        border-left-color: #f59e0b;
        color: #fbbf24;
    }

    /* Real-Time Hash Stream Visualizer */
    .hash-container {
        background-color: #030712;
        border: 1px solid #1f2937;
        font-family: 'Courier New', Courier, monospace;
        padding: 12px;
        border-radius: 8px;
        color: #38bdf8;
        overflow-x: auto;
        white-space: pre-wrap;
        word-break: break-all;
        font-size: 0.9rem;
    }
    
    .hash-label {
        font-size: 0.8rem;
        color: #94a3b8;
        margin-bottom: 4px;
        text-transform: uppercase;
        letter-spacing: 1px;
    }
    
    /* Flowchart CSS Diagram */
    .flow-wrapper {
        display: flex;
        justify-content: space-between;
        align-items: center;
        flex-wrap: wrap;
        padding: 20px 10px;
        gap: 15px;
    }
    
    .flow-node {
        background: rgba(17, 24, 39, 0.8);
        border: 1px solid rgba(129, 140, 248, 0.3);
        border-radius: 12px;
        padding: 15px;
        text-align: center;
        flex: 1;
        min-width: 145px;
        position: relative;
        box-shadow: 0 4px 15px rgba(0, 0, 0, 0.3);
    }
    
    .flow-node.active {
        border-color: #c084fc;
        box-shadow: 0 0 18px rgba(192, 132, 252, 0.45);
    }
    
    .flow-node h5 {
        margin: 0 0 5px 0;
        color: #f8fafc;
        font-size: 0.95rem;
    }
    
    .flow-node p {
        margin: 0;
        font-size: 0.8rem;
        color: #94a3b8;
    }
    
    .flow-arrow {
        color: #818cf8;
        font-weight: bold;
        font-size: 1.5rem;
        display: flex;
        flex-direction: column;
        align-items: center;
        animation: pulse 1.6s infinite;
    }
    
    .flow-arrow-text {
        font-size: 0.7rem;
        color: #c084fc;
        text-transform: uppercase;
        margin-top: -5px;
    }
    
    @keyframes pulse {
        0%, 100% { opacity: 0.4; transform: scale(1); }
        50% { opacity: 1; transform: scale(1.1); }
    }
    
    /* Custom transaction animation */
    .tx-animation-box {
        background: #090a15;
        border: 1px dashed rgba(192, 132, 252, 0.4);
        padding: 20px;
        border-radius: 12px;
        text-align: center;
        margin-top: 15px;
    }
    
    .coin-flow {
        display: flex;
        justify-content: center;
        align-items: center;
        gap: 30px;
        margin: 20px 0;
    }
    
    .ticket-anim {
        font-size: 2.2rem;
        animation: fly-ticket 2s infinite linear;
    }
    
    @keyframes fly-ticket {
        0% { transform: rotate(-10deg) translateX(-40px); opacity: 0; }
        10% { opacity: 1; }
        90% { opacity: 1; }
        100% { transform: rotate(10deg) translateX(40px); opacity: 0; }
    }
</style>
""", unsafe_allow_html=True)

# File DB Configurations
USER_DB_FILE = "users.json"

def load_users():
    if os.path.exists(USER_DB_FILE):
        try:
            with open(USER_DB_FILE, "r") as f:
                return json.load(f)
        except Exception:
            return {}
    return {}

def save_users(users):
    with open(USER_DB_FILE, "w") as f:
        json.dump(users, f, indent=4)

# Web3 Helpers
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

# Initialization of web3
w3, contract, config = get_web3_and_contract()

# Automatically ensure the owner account exists in users.json with correct address
if config:
    try:
        users = load_users()
        owner_email = "owner@decentticket.com"
        owner_pass = "admin123"
        # SHA-256 hash of "admin123"
        owner_hash = "240be518fabd2724ddb6f04eeb1da5967448d7e831c08c8fa822809f74c720a9"
        
        if owner_email not in users or users[owner_email]["address"] != config["owner_address"]:
            users[owner_email] = {
                "password_hash": owner_hash,
                "address": config["owner_address"],
                "private_key": "",
                "created_at": time.time()
            }
            save_users(users)
    except Exception:
        pass


# Session State Initialization
if 'logged_in' not in st.session_state:
    st.session_state.logged_in = False
if 'user_email' not in st.session_state:
    st.session_state.user_email = ""
if 'user_address' not in st.session_state:
    st.session_state.user_address = ""
if 'user_private_key' not in st.session_state:
    st.session_state.user_private_key = ""
if 'imported_tickets' not in st.session_state:
    st.session_state.imported_tickets = []

# Sidebar - Node Connection Status
with st.sidebar:
    st.markdown('<div style="text-align: center;"><span style="font-size: 3rem;">🎫</span></div>', unsafe_allow_html=True)
    st.markdown("<h3 style='text-align: center; color: #fff;'>Blockchain Node</h3>", unsafe_allow_html=True)
    
    if w3:
        st.markdown(f"""
        <div class="status-box status-success">
            <b>Status: Connected ✅</b><br>
            Network: Local Node (Ganache/Anvil)<br>
            URL: <code>{config['rpc_url']}</code><br>
            Contract: <code>{config['contract_address'][:8]}...{config['contract_address'][-6:]}</code>
        </div>
        """, unsafe_allow_html=True)
        
        # Display block info
        latest_block = w3.eth.block_number
        st.metric(label="Block Terbaru", value=f"#{latest_block}")
    else:
        st.markdown("""
        <div class="status-box status-warning">
            <b>Status: Disconnected ❌</b><br>
            Local simulator node tidak terdeteksi.<br>
            Silakan jalankan node lokal (Ganache/Anvil), compile, dan deploy kontrak.
        </div>
        """, unsafe_allow_html=True)
        
    st.markdown("---")
    
    # Lecture Guide section
    st.markdown("<h4 style='color: #c084fc;'>Panduan Kuliah Web3</h4>", unsafe_allow_html=True)
    st.markdown("""
    Aplikasi **DecentTicket** mendemonstrasikan:
    1. **Kriptografi Client-Side**: Hashing password lokal sebelum terkirim ke database users.json.
    2. **Ethereum Faucet**: Pengiriman modal awal 1 ETH langsung ke dompet baru saat registrasi.
    3. **ERC-721 NFT**: Tiket diterbitkan sebagai token NFT unik kepemilikan pengguna.
    4. **Client-side Signing**: Pembelian & check-in ditandatangani lokal oleh private key pembeli sebelum dikirim ke jaringan.
    5. **On-Chain Check-in**: Validasi tiket terpakai langsung terkunci di status blockchain.
    """)

# Main Title Area
st.markdown('<div class="main-title">DecentTicket</div>', unsafe_allow_html=True)
st.markdown('<div class="subtitle">Simulasi NFT Ticketing & Kriptografi untuk UAS</div>', unsafe_allow_html=True)

# Error Screen if Web3 Connection Fails
if not w3:
    st.markdown("""
    <div class="glass-card">
        <div class="glass-card-header">🛠️ Panduan Konfigurasi & Setup Simulasi</div>
        <p>Aplikasi belum mendeteksi deployment Smart Contract atau Local Node (Ganache / Anvil).</p>
        <p>Silakan ikuti langkah-langkah di bawah untuk memulai simulasi:</p>
        <ol>
            <li>
                <b>Jalankan Blockchain Node Lokal:</b>
                <pre><code>anvil</code></pre>
                atau menggunakan Ganache CLI:
                <pre><code>npx ganache-cli</code></pre>
            </li>
            <li>
                <b>Kompilasi Smart Contract:</b>
                <pre><code>python compile_contract.py</code></pre>
                <i>(Ini akan mengunduh compiler Solidity 0.8.20 dan menghasilkan ABI/Bytecode di <code>contract_data.json</code>)</i>
            </li>
            <li>
                <b>Deploy Contract ke Node Lokal:</b>
                <pre><code>python deploy.py</code></pre>
                <i>(Ini akan mendeteksi node yang aktif, mendeploy kontrak DecentTicket, dan membuat file konfigurasi <code>config.json</code>)</i>
            </li>
            <li>
                <b>Jalankan Streamlit App:</b>
                <pre><code>streamlit run app.py</code></pre>
            </li>
        </ol>
        <div class="status-box status-info">
            <b>Info Edukasi:</b><br>
            Anvil/Ganache memproses transaksi di bawah 1 detik secara instan sehingga mahasiswa bisa melihat visualisasi perubahan saldo dan check-in tiket secara real-time tanpa menunggu delay konfirmasi testnet publik.
        </div>
    </div>
    """, unsafe_allow_html=True)
    st.stop()

# Helper hash function for visual display
def sha256_visual(password):
    if not password:
        return "", ""
    hash_obj = hashlib.sha256(password.encode('utf-8'))
    hex_digest = hash_obj.hexdigest()
    bin_digest = "".join(f"{int(c, 16):04b} " for c in hex_digest[:16]) + "..."
    return hex_digest, bin_digest

# App Logic Routing
if not st.session_state.logged_in:
    # ------------------ AUTHENTICATION PAGE ------------------
    tab1, tab2 = st.tabs(["🔑 Login Pengguna", "📝 Register Pengguna Baru"])
    
    with tab1:
        with st.container(border=True):
            st.markdown('<div class="glass-card-header">🔑 Masuk ke Aplikasi</div>', unsafe_allow_html=True)
            
            login_email = st.text_input("Email", placeholder="nama@mahasiswa.ac.id", key="login_email_input")
        login_password = st.text_input("Password", type="password", key="login_pass_input")
        
        if login_password:
            hex_hash, bin_hash = sha256_visual(login_password)
            st.markdown(f"""
            <div style="margin-top: 10px;">
                <div class="hash-label">Visualisasi Kriptografi: Client-Side SHA-256 Hash</div>
                <div class="hash-container">
<b>Plain Password:</b> {login_password}<br>
<b>SHA-256 Hex:</b> {hex_hash}<br>
<b>Bit Stream (16 karakter pertama):</b> {bin_hash}
                </div>
            </div>
            """, unsafe_allow_html=True)
            
        login_btn = st.button("Masuk Sekarang 🚀", type="primary", use_container_width=True)
        
        if login_btn:
            if not login_email or not login_password:
                st.error("Silakan isi email dan password!")
            else:
                users = load_users()
                hashed_input, _ = sha256_visual(login_password)
                
                if login_email in users:
                    user_data = users[login_email]
                    if user_data["password_hash"] == hashed_input:
                        st.session_state.logged_in = True
                        st.session_state.user_email = login_email
                        st.session_state.user_address = user_data["address"]
                        st.session_state.user_private_key = user_data["private_key"]
                        st.success("Login berhasil!")
                        st.rerun()
                    else:
                        st.error("Password salah!")
                else:
                    st.error("Email belum terdaftar!")
        
    with tab2:
        with st.container(border=True):
            st.markdown('<div class="glass-card-header">📝 Registrasi & Pembuatan Wallet Kripto</div>', unsafe_allow_html=True)
            
            col1, col2 = st.columns(2)
        with col1:
            reg_email = st.text_input("Email Baru", placeholder="mahasiswa@univ.ac.id")
            reg_password = st.text_input("Password Baru", type="password")
            reg_repassword = st.text_input("Ulangi Password", type="password")
            
        with col2:
            st.markdown("""
            ##### Alur Registrasi Blockchain:
            Saat Anda menekan 'Register':
            1. Password di-hash lokal dengan SHA-256.
            2. Sebuah **Ethereum Wallet (Address & Private Key)** baru dibuat offline.
            3. Akun owner mentransfer **1 ETH** Faucet ke alamat dompet baru Anda.
            4. Kredensial (email, hash password, address, private key) disimpan secara lokal di `users.json`.
            """)
            
            if reg_password:
                hex_hash, bin_hash = sha256_visual(reg_password)
                st.markdown(f"""
                <div class="hash-label">Visualisasi Hash Password Pendaftaran</div>
                <div class="hash-container">
<b>Raw:</b> {reg_password}<br>
<b>SHA-256:</b> {hex_hash}
                </div>
                """, unsafe_allow_html=True)
                
                if reg_repassword and reg_password != reg_repassword:
                    st.markdown("<p style='color:#ef4444; font-size:0.9rem;'>⚠️ Password tidak cocok!</p>", unsafe_allow_html=True)
                elif reg_repassword and reg_password == reg_repassword:
                    st.markdown("<p style='color:#10b981; font-size:0.9rem;'>✅ Password cocok!</p>", unsafe_allow_html=True)

        reg_btn = st.button("Daftar & Minta Faucet ETH 🪙", type="secondary", use_container_width=True)
        
        if reg_btn:
            if not reg_email or not reg_password or not reg_repassword:
                st.error("Harap isi semua input!")
            elif reg_password != reg_repassword:
                st.error("Ulangi password dengan benar!")
            else:
                users = load_users()
                if reg_email in users:
                    st.error("Email sudah terdaftar!")
                else:
                    with st.status("Memproses Pembuatan Akun Blockchain...", expanded=True) as status:
                        status.write("🔑 1. Meng-hash password menggunakan SHA-256...")
                        hashed_pass, _ = sha256_visual(reg_password)
                        time.sleep(0.5)
                        
                        status.write("🌐 2. Meng-generate pasangan kunci kriptografi (Address & Private Key) baru...")
                        new_account = Account.create()
                        user_address = new_account.address
                        user_private_key = new_account.key.hex()
                        time.sleep(0.5)
                        
                        owner_address = config["owner_address"]
                        status.write(f"⛽ 3. Mentransfer Faucet 1 ETH dari owner ({owner_address[:8]}...) ke address Anda ({user_address[:8]}...)...")
                        
                        try:
                            tx_hash_eth = w3.eth.send_transaction({
                                'from': owner_address,
                                'to': user_address,
                                'value': w3.to_wei(1, 'ether')
                            })
                            status.write(f"✔️ Faucet ETH dikirim! Tx Hash: {tx_hash_eth.hex()[:15]}...")
                            w3.eth.wait_for_transaction_receipt(tx_hash_eth)
                            time.sleep(0.5)
                        except Exception as e:
                            status.update(label="Registrasi Gagal!", state="error")
                            st.error(f"Gagal mengirim Faucet ETH: {e}")
                            st.stop()
                            
                        # Save details in json db
                        users[reg_email] = {
                            "password_hash": hashed_pass,
                            "address": user_address,
                            "private_key": user_private_key,
                            "created_at": time.time()
                        }
                        save_users(users)
                        status.update(label="Akun Berhasil Dibuat!", state="complete")
                        
                    st.success(f"Akun berhasil didaftarkan! Address Anda: {user_address}")
                    st.info("Sekarang Anda dapat login menggunakan tab Login Pengguna.")

else:
    # ------------------ DASHBOARD PAGE ------------------
    # Top User Profile Header
    st.markdown(f"""
    <div style="display: flex; justify-content: space-between; align-items: center; background: rgba(17, 24, 39, 0.45); padding: 14px 24px; border-radius: 12px; margin-bottom: 25px; border: 1px solid rgba(255, 255, 255, 0.05);">
        <div>
            <span style="color: #94a3b8; font-size: 0.85rem;">LOGGED IN AS</span><br>
            <strong style="color: #fff; font-size: 1.1rem;">{st.session_state.user_email}</strong>
        </div>
        <div>
            <span style="color: #94a3b8; font-size: 0.85rem;">WALLET ADDRESS</span><br>
            <code style="background: #090a15; color: #38bdf8; padding: 4px 8px; border-radius: 6px; font-size: 0.9rem;">{st.session_state.user_address}</code>
        </div>
    </div>
    """, unsafe_allow_html=True)
    
    col_out1, col_out2 = st.columns([2, 10])
    with col_out1:
        if st.button("Keluar Akun 🚪", use_container_width=True):
            st.session_state.logged_in = False
            st.session_state.user_email = ""
            st.session_state.user_address = ""
            st.session_state.user_private_key = ""
            st.rerun()

    owner_address = config["owner_address"]
    
    # Query Balances and Contract status
    try:
        user_eth_bal = w3.from_wei(w3.eth.get_balance(st.session_state.user_address), 'ether')
        owner_eth_bal = w3.from_wei(w3.eth.get_balance(owner_address), 'ether')
        event_count = contract.functions.eventCount().call()
    except Exception as e:
        st.error(f"Gagal membaca blockchain: {e}")
        st.stop()

    # Layout Tabs
    tab_market, tab_tickets, tab_export, tab_security, tab_admin = st.tabs([
        "🎟️ Event Marketplace",
        "📋 Tiket Saya (NFTs)",
        "📤 Ekspor & Impor Tiket",
        "🔒 Keamanan & Hash",
        "⚙️ Organizer Panel (Admin)"
    ])

    with tab_market:
        with st.container(border=True):
            st.markdown('<div class="glass-card-header">🎟️ Jelajahi Tiket Konser & Event (NFT)</div>', unsafe_allow_html=True)
        
        # Display current balances
        bal_col1, bal_col2 = st.columns(2)
        with bal_col1:
            st.metric("Saldo ETH Anda (Gas & Pembelian)", f"{user_eth_bal:.4f} ETH")
        with bal_col2:
            st.metric("Saldo Pengelola (Event Contract)", f"{owner_eth_bal:.4f} ETH")
            
        st.markdown("<br><h5>Event Aktif yang Tersedia:</h5>", unsafe_allow_html=True)
        
        events_list = []
        for i in range(1, event_count + 1):
            evt = contract.functions.events(i).call()
            # Struct Event: id, name, price, maxSupply, sold, date, venue, active
            if evt[7]: # active
                events_list.append(evt)
                
        if not events_list:
            st.warning("Belum ada event aktif yang tersedia saat ini.")
        else:
            # Display events as beautiful grid cards
            for idx, evt in enumerate(events_list):
                evt_id, evt_name, evt_price, evt_max, evt_sold, evt_date, evt_venue, evt_active = evt
                price_eth = w3.from_wei(evt_price, 'ether')
                stock_left = evt_max - evt_sold
                
                col_e1, col_e2 = st.columns([3, 1])
                with col_e1:
                    st.markdown(f"""
                    <div style="background: rgba(30, 41, 59, 0.4); border: 1px solid rgba(129, 140, 248, 0.2); border-radius: 12px; padding: 20px; margin-bottom: 15px;">
                        <h4 style="margin: 0; color: #cbd5e1;">🎫 {evt_name}</h4>
                        <p style="margin: 5px 0 0 0; color: #94a3b8; font-size: 0.9rem;">
                            📅 Tanggal: <b>{evt_date}</b> | 📍 Lokasi: <b>{evt_venue}</b>
                        </p>
                        <p style="margin: 5px 0 0 0; color: #38bdf8; font-size: 0.95rem;">
                            Harga Tiket: <b>{price_eth:.3f} ETH</b> | Kuota Tersisa: <b style="color:#10b981;">{stock_left} / {evt_max} Pcs</b>
                        </p>
                    </div>
                    """, unsafe_allow_html=True)
                with col_e2:
                    st.markdown("<div style='height: 10px;'></div>", unsafe_allow_html=True)
                    btn_buy = st.button(f"Beli Tiket ({price_eth:.3f} ETH)", key=f"buy_btn_{evt_id}", use_container_width=True)
                    
                    if btn_buy:
                        if stock_left <= 0:
                            st.error("Stok tiket habis!")
                        elif user_eth_bal < price_eth:
                            st.error("Saldo ETH Anda tidak mencukupi!")
                        else:
                            # signed transaction flow visualization
                            with st.status("Memproses Pembelian Tiket NFT...", expanded=True) as tx_status:
                                tx_status.write("🛠️ 1. Membangun Payload Transaksi (Calling `buyTicket` in DecentTicket.sol)...")
                                nonce = w3.eth.get_transaction_count(st.session_state.user_address)
                                tx = contract.functions.buyTicket(evt_id).build_transaction({
                                    'from': st.session_state.user_address,
                                    'nonce': nonce,
                                    'gas': 300000,
                                    'gasPrice': w3.eth.gas_price,
                                    'value': evt_price
                                })
                                time.sleep(0.6)
                                
                                tx_status.write("✍️ 2. Menandatangani Transaksi Lokal menggunakan Private Key Anda...")
                                signed_tx = w3.eth.account.sign_transaction(tx, private_key=st.session_state.user_private_key)
                                time.sleep(0.6)
                                
                                tx_status.write("🚀 3. Memancarkan (Broadcasting) Transaksi Kriptografis ke Jaringan...")
                                st.markdown(f"""
                                <div class="tx-animation-box">
                                    <p style="margin: 0; font-size: 0.85rem; color: #c084fc; font-weight: bold; text-transform: uppercase;">Transaksi NFT Tiket Berjalan</p>
                                    <div class="coin-flow">
                                        <span>👦 Alamat Anda ({user_eth_bal:.3f} ETH)</span>
                                        <span class="ticket-anim">🎟️</span>
                                        <span>📜 Smart Contract (DecentTicket)</span>
                                    </div>
                                    <p style="margin: 0; color: #94a3b8; font-size: 0.8rem;">Membeli tiket event "{evt_name}" seharga {price_eth} ETH...</p>
                                </div>
                                """, unsafe_allow_html=True)
                                time.sleep(1.0)
                                
                                try:
                                    tx_hash = w3.eth.send_raw_transaction(signed_tx.raw_transaction)
                                    tx_status.write(f"Tx Hash Terbit: `{tx_hash.hex()[:20]}...`. Menunggu konfirmasi block...")
                                    receipt = w3.eth.wait_for_transaction_receipt(tx_hash)
                                    tx_status.update(label="Transaksi Pembelian Sukses! 🎉", state="complete")
                                    st.balloons()
                                    
                                    st.markdown(f"""
                                    <div class="status-box status-success" style="margin-top: 15px;">
                                        <b>Detail Resi Transaksi Blockchain:</b><br>
                                        • Tx Hash: <code>{receipt.transactionHash.hex()}</code><br>
                                        • Block Number: <code>#{receipt.blockNumber}</code><br>
                                        • Gas Digunakan: <code>{receipt.gasUsed} gas units</code><br>
                                        • Status: <code>Success (1)</code>
                                    </div>
                                    """, unsafe_allow_html=True)
                                    time.sleep(1.0)
                                    st.rerun()
                                except Exception as e:
                                    tx_status.update(label="Transaksi Gagal!", state="error")
                                    st.error(f"Gagal memancarkan transaksi: {e}")

    with tab_tickets:
        with st.container(border=True):
            st.markdown('<h5>📋 Koleksi Tiket Konser NFT Saya</h5>', unsafe_allow_html=True)
            st.markdown("<p style='color: #94a3b8;'>Tiket-tiket di bawah adalah aset digital ERC-721 yang tersimpan di blockchain di bawah alamat publik Anda. Anda dapat menggunakannya untuk Check-In (validasi masuk).</p>", unsafe_allow_html=True)
        
        # Scan for user tickets
        user_tickets = []
        
        try:
            # Let's inspect logs of TicketPurchased for this buyer address
            logs = contract.events.TicketPurchased().get_logs(from_block=0)
            user_token_ids = []
            for log in logs:
                if log['args']['buyer'].lower() == st.session_state.user_address.lower():
                    token_id = log['args']['tokenId']
                    user_token_ids.append(token_id)
            
            # Remove duplicates if any
            user_token_ids = sorted(list(set(user_token_ids)))
            
            for t_id in user_token_ids:
                # Get ticket details
                # tickets mapping: tokenId => (eventId, checkedIn, purchaseTime)
                t_details = contract.functions.tickets(t_id).call()
                evt_id = t_details[0]
                checked_in = t_details[1]
                purchase_time = t_details[2]
                
                # Get event details
                evt = contract.functions.events(evt_id).call()
                user_tickets.append({
                    "tokenId": t_id,
                    "eventId": evt_id,
                    "checkedIn": checked_in,
                    "purchaseTime": purchase_time,
                    "name": evt[1],
                    "date": evt[5],
                    "venue": evt[6]
                })
        except Exception as e:
            st.warning(f"Belum ada tiket terdaftar atau gagal memparsing: {e}")
            
        if not user_tickets:
            st.info("Anda belum memiliki tiket konser NFT. Silakan beli tiket di marketplace!")
        else:
            # Display visually stunning ticket items
            for ticket in user_tickets:
                t_id = ticket["tokenId"]
                t_name = ticket["name"]
                t_date = ticket["date"]
                t_venue = ticket["venue"]
                checked_in = ticket["checkedIn"]
                
                badge_class = "badge-used" if checked_in else "badge-active"
                badge_text = "Checked-in 🛑" if checked_in else "Aktif / Belum Dipakai 🟢"
                
                # Mock Barcode representation using SVG/div boxes
                barcode_html = f"""
                <div style="background-color: white; padding: 6px; border-radius: 4px; display: inline-block;">
                    <div style="font-family: 'Courier New'; color: black; font-weight: bold; font-size: 0.6rem; letter-spacing: 2px; text-align: center;">
                        ||||| | |||| ||| || | |||| || ||| | ||<br>
                        TKT-NFT-#{t_id:04d}
                    </div>
                </div>
                """
                
                st.markdown(f"""
                <div class="ticket-card">
                    <div class="ticket-header">
                        <span>DecentTicket NFT Series</span>
                        <span>Token ID: #{t_id}</span>
                    </div>
                    <div class="ticket-body">
                        <div class="ticket-title">{t_name}</div>
                        <div class="ticket-detail">📅 Tanggal: {t_date}</div>
                        <div class="ticket-detail">📍 Lokasi: {t_venue}</div>
                        <div class="ticket-detail">👤 Pemegang: {st.session_state.user_address[:20]}...</div>
                    </div>
                    <div class="ticket-footer">
                        <div>
                            {barcode_html}
                        </div>
                        <div>
                            <span class="ticket-badge {badge_class}">{badge_text}</span>
                        </div>
                    </div>
                </div>
                """, unsafe_allow_html=True)
                
                if not checked_in:
                    btn_checkin = st.button(f"Gunakan / Check-In Tiket #{t_id} 🎫", key=f"checkin_btn_{t_id}", type="primary")
                    if btn_checkin:
                        with st.status(f"Melakukan Check-In tiket #{t_id}...", expanded=True) as checkin_status:
                            checkin_status.write("🛠️ 1. Membangun Payload Transaksi (Calling `checkInTicket` in contract)...")
                            nonce = w3.eth.get_transaction_count(st.session_state.user_address)
                            tx = contract.functions.checkInTicket(t_id).build_transaction({
                                'from': st.session_state.user_address,
                                'nonce': nonce,
                                'gas': 150000,
                                'gasPrice': w3.eth.gas_price
                            })
                            time.sleep(0.6)
                            
                            checkin_status.write("✍️ 2. Menandatangani Transaksi Lokal di Sisi Klien...")
                            signed_tx = w3.eth.account.sign_transaction(tx, private_key=st.session_state.user_private_key)
                            time.sleep(0.6)
                            
                            checkin_status.write("🚀 3. Mengirim Transaksi Check-in ke Blockchain...")
                            try:
                                tx_hash = w3.eth.send_raw_transaction(signed_tx.raw_transaction)
                                checkin_status.write("Menunggu Receipt...")
                                w3.eth.wait_for_transaction_receipt(tx_hash)
                                checkin_status.update(label="Check-In Berhasil Divalidasi! Selamat Menikmati Konser! 🎸", state="complete")
                                st.balloons()
                                time.sleep(1.0)
                                st.rerun()
                            except Exception as e:
                                checkin_status.update(label="Check-In Gagal!", state="error")
                                st.error(f"Gagal melakukan checkin: {e}")
                st.markdown("<div style='height: 15px;'></div>", unsafe_allow_html=True)

    with tab_export:
        with st.container(border=True):
            st.markdown('<div class="glass-card-header">📤 Ekspor Tiket (AES-GCM Encrypted)</div>', unsafe_allow_html=True)
            st.markdown("<p style='color: #94a3b8;'>Pilih tiket yang ingin Anda ekspor, tentukan password enkripsi, lalu salin kode ekspor atau unduh file JSON-nya.</p>", unsafe_allow_html=True)
            
            export_user_tickets = []
            try:
                logs = contract.events.TicketPurchased().get_logs(from_block=0)
                user_token_ids = []
                for log in logs:
                    if log['args']['buyer'].lower() == st.session_state.user_address.lower():
                        user_token_ids.append(log['args']['tokenId'])
                user_token_ids = sorted(list(set(user_token_ids)))
                
                for t_id in user_token_ids:
                    t_details = contract.functions.tickets(t_id).call()
                    evt_id = t_details[0]
                    checked_in = t_details[1]
                    purchase_time = t_details[2]
                    
                    evt = contract.functions.events(evt_id).call()
                    export_user_tickets.append({
                        "tokenId": int(t_id),
                        "eventId": int(evt_id),
                        "checkedIn": bool(checked_in),
                        "purchaseTime": int(purchase_time),
                        "name": evt[1],
                        "date": evt[5],
                        "venue": evt[6],
                        "owner": st.session_state.user_address
                    })
            except Exception as e:
                st.warning(f"Gagal memuat tiket untuk ekspor: {e}")
                
            if not export_user_tickets:
                st.info("Anda belum memiliki tiket untuk diekspor.")
            else:
                ticket_options = {f"Token ID #{t['tokenId']} - {t['name']}": t for t in export_user_tickets}
                selected_ticket_label = st.selectbox("Pilih Tiket yang Akan Diekspor", list(ticket_options.keys()), key="export_ticket_select")
                selected_ticket = ticket_options[selected_ticket_label]
                
                enc_password = st.text_input("Password Enkripsi AES", type="password", key="export_enc_password", placeholder="Masukkan password kuat...")
                
                if st.button("Ekspor Tiket 🔒", key="do_export_btn", type="primary"):
                    if not enc_password:
                        st.error("Silakan masukkan password enkripsi terlebih dahulu!")
                    else:
                        try:
                            encrypted_data = encrypt_ticket(selected_ticket, enc_password)
                            st.success("Tiket berhasil dienkripsi!")
                            st.text_area("Salin Kode Enkripsi Tiket", value=encrypted_data, height=120, key="copy_encrypted_text")
                            
                            download_payload = json.dumps({
                                "tokenId": selected_ticket["tokenId"],
                                "name": selected_ticket["name"],
                                "encrypted_payload": encrypted_data
                            }, indent=4)
                            
                            st.download_button(
                                label="Unduh File Tiket (.json) 📥",
                                data=download_payload,
                                file_name=f"decentticket_#{selected_ticket['tokenId']}_encrypted.json",
                                mime="application/json"
                            )
                        except Exception as e:
                            st.error(f"Gagal mengenkripsi tiket: {e}")
                            
        with st.container(border=True):
            st.markdown('<div class="glass-card-header">📥 Impor & Dekripsi Tiket (Tanpa Sentuh Akun)</div>', unsafe_allow_html=True)
            st.markdown("<p style='color: #94a3b8;'>Tempel kode enkripsi atau unggah berkas tiket terenkripsi, lalu masukkan password dekripsi untuk melihat detail tiket di browser.</p>", unsafe_allow_html=True)
            
            import_type = st.radio("Metode Impor", ["Tempel Kode Base64", "Unggah File JSON"], key="import_method_radio")
            encrypted_input = ""
            
            if import_type == "Tempel Kode Base64":
                encrypted_input = st.text_area("Tempel Kode Enkripsi Tiket", placeholder="Tempel kode Base64 di sini...", key="import_paste_area")
            else:
                uploaded_file = st.file_uploader("Pilih File JSON Tiket Terenkripsi", type=["json"], key="import_file_uploader")
                if uploaded_file is not None:
                    try:
                        file_data = json.load(uploaded_file)
                        encrypted_input = file_data.get("encrypted_payload", "")
                    except Exception as e:
                        st.error(f"Gagal membaca file JSON: {e}")
                        
            dec_password = st.text_input("Password Dekripsi AES", type="password", key="import_dec_password", placeholder="Masukkan password dekripsi...")
            
            col_imp1, col_imp2 = st.columns([3, 7])
            with col_imp1:
                btn_import = st.button("Dekripsi & Tampilkan Tiket 🔓", key="do_import_btn", type="primary")
            with col_imp2:
                btn_clear_imported = st.button("Bersihkan Tiket Terimpor 🧹", key="clear_imported_btn")
                if btn_clear_imported:
                    st.session_state.imported_tickets = []
                    st.success("Daftar tiket terimpor dibersihkan!")
                    time.sleep(0.5)
                    st.rerun()
            
            if btn_import:
                if not encrypted_input:
                    st.error("Silakan masukkan kode terenkripsi atau unggah berkas tiket terlebih dahulu!")
                elif not dec_password:
                    st.error("Silakan masukkan password dekripsi!")
                else:
                    decrypted_data, err = decrypt_ticket(encrypted_input, dec_password)
                    if err:
                        st.error(f"Gagal mendekripsi tiket: Password salah atau format payload tidak valid. ({err})")
                    else:
                        exists = any(t["tokenId"] == decrypted_data["tokenId"] for t in st.session_state.imported_tickets)
                        if not exists:
                            st.session_state.imported_tickets.append(decrypted_data)
                            st.success(f"Berhasil mendekripsi tiket #{decrypted_data.get('tokenId')}!")
                        else:
                            st.info(f"Tiket #{decrypted_data.get('tokenId')} sudah ada di daftar hasil impor.")
            
            if st.session_state.imported_tickets:
                st.markdown("---")
                st.markdown("##### 🔍 Daftar Tiket Hasil Impor (Read-Only)")
                for t in st.session_state.imported_tickets:
                    t_id = t.get("tokenId")
                    t_name = t.get("name", "N/A")
                    t_date = t.get("date", "N/A")
                    t_venue = t.get("venue", "N/A")
                    checked_in = t.get("checkedIn", False)
                    owner_addr = t.get("owner", "0x0")
                    
                    badge_class = "badge-used" if checked_in else "badge-active"
                    badge_text = "Checked-in 🛑" if checked_in else "Aktif / Belum Dipakai 🟢"
                    
                    st.markdown(f"""
                    <div class="ticket-card" style="border-color: #f472b6; box-shadow: 0 8px 30px rgba(244, 114, 182, 0.25);">
                        <div class="ticket-header" style="background: linear-gradient(90deg, #ec4899 0%, #f43f5e 100%);">
                            <span>Imported DecentTicket (Read-Only)</span>
                            <span>Token ID: #{t_id}</span>
                        </div>
                        <div class="ticket-body">
                            <div class="ticket-title">{t_name}</div>
                            <div class="ticket-detail">📅 Tanggal: {t_date}</div>
                            <div class="ticket-detail">📍 Lokasi: {t_venue}</div>
                            <div class="ticket-detail">👤 Pemilik Aset: <code style="font-size:0.8rem; background:#090a15; color:#f472b6; padding:2px 4px; border-radius:4px;">{owner_addr}</code></div>
                            <div class="ticket-detail" style="margin-top:10px; color:#f472b6; font-size:0.85rem; font-style:italic;">⚠️ Ini adalah visualisasi tiket hasil impor berkas dan tidak tersinkronisasi langsung ke wallet Anda.</div>
                        </div>
                        <div class="ticket-footer">
                            <div style="background-color: white; padding: 6px; border-radius: 4px; display: inline-block;">
                                <div style="font-family: 'Courier New'; color: black; font-weight: bold; font-size: 0.6rem; letter-spacing: 2px; text-align: center;">
                                    ||||| | |||| ||| || | |||| || ||| | ||<br>
                                    IMP-NFT-#{t_id:04d}
                                </div>
                            </div>
                            <div>
                                <span class="ticket-badge {badge_class}">{badge_text}</span>
                            </div>
                        </div>
                    </div>
                    """, unsafe_allow_html=True)

    with tab_security:
        users = load_users()
        saved_hash = users[st.session_state.user_email]["password_hash"]
        
        st.markdown(f"""
        <div class="glass-card">
            <div class="glass-card-header">🔐 Kredensial & Validasi Hash Kriptografi</div>
            <p>Dalam database local <code>users.json</code>, kami <b>tidak</b> menyimpan password teks asli Anda. Kami hanya mencocokkan hash SHA-256 yang dibuat di sisi browser:</p>
            <div class="hash-label">Saved Hash in Database (users.json)</div>
            <div class="hash-container" style="color: #c084fc;">
{saved_hash}
            </div>
            <p style="margin-top: 10px; font-size: 0.85rem; color: #94a3b8;">
                💡 <i>Setiap kali Anda login, password masukan di-hash ulang dan dicocokkan dengan nilai di atas. Jika satu huruf saja berbeda, nilai hash akan berubah total (Efek Avalanche).</i>
            </p>
        </div>
        """, unsafe_allow_html=True)

    with tab_admin:
        if st.session_state.user_address.lower() != owner_address.lower():
            st.warning("⚠️ Akses Terbatas: Hanya akun deployer/owner (Account 0) yang dapat mengakses Panel Organizer Admin.")
            st.info(f"Dompet Owner Terdaftar: `{owner_address}`. Dompet Anda saat ini: `{st.session_state.user_address}`")
        else:
            with st.container(border=True):
                st.markdown('<div class="glass-card-header">⚙️ Panel Demonstrator Organizer (Owner Only)</div>', unsafe_allow_html=True)
            
            # Create new event section
            st.markdown("##### 1. Buat Event Baru (Tiket NFT Baru)")
            new_evt_name = st.text_input("Nama Event", placeholder="e.g. Coldplay Music of the Spheres")
            new_evt_price = st.number_input("Harga Tiket (ETH)", min_value=0.001, max_value=10.0, value=0.02, step=0.005)
            new_evt_max = st.number_input("Kuota Tiket (Maksimum Supply NFT)", min_value=1, max_value=5000, value=100)
            new_evt_venue = st.text_input("Lokasi / Venue", placeholder="e.g. Gelora Bung Karno Stadium")
            new_evt_date = st.text_input("Tanggal", placeholder="e.g. 2026-11-15")
            
            btn_create = st.button("Buat Event Baru di Blockchain ➕")
            if btn_create:
                if not new_evt_name or not new_evt_venue or not new_evt_date:
                    st.error("Semua input harus diisi!")
                else:
                    try:
                        price_wei = w3.to_wei(new_evt_price, 'ether')
                        # Transaction from unlocked node owner account
                        tx_hash = contract.functions.createEvent(
                            new_evt_name, price_wei, new_evt_max, new_evt_venue, new_evt_date
                        ).transact({'from': owner_address})
                        w3.eth.wait_for_transaction_receipt(tx_hash)
                        st.success(f"Event baru '{new_evt_name}' berhasil dibuat on-chain!")
                        time.sleep(1)
                        st.rerun()
                    except Exception as e:
                        st.error(f"Gagal membuat event: {e}")
                        
            st.markdown("---")
            
            # Manage ticket refills
            st.markdown("##### 2. Refill Stok Kuota Tiket Event")
            refill_event_id = st.number_input("ID Event untuk Refill", min_value=1, max_value=event_count, value=1, step=1)
            refill_amount = st.number_input("Jumlah Refill Kuota", min_value=1, max_value=1000, value=50)
            
            btn_refill = st.button("Lakukan Refill Kuota 🔄")
            if btn_refill:
                try:
                    tx_hash = contract.functions.refillStock(refill_event_id, refill_amount).transact({'from': owner_address})
                    w3.eth.wait_for_transaction_receipt(tx_hash)
                    st.success(f"Berhasil me-refill tiket untuk Event ID #{refill_event_id} sebanyak {refill_amount} tiket!")
                    time.sleep(1)
                    st.rerun()
                except Exception as e:
                    st.error(f"Gagal me-refill kuota: {e}")
                    
            st.markdown("---")
            
            # Withdraw funds
            st.markdown("##### 3. Penarikan Pendapatan (Withdraw ETH)")
            contract_eth_balance = w3.from_wei(w3.eth.get_balance(config["contract_address"]), 'ether')
            st.write(f"Akumulasi Pendapatan Kontrak Tiket: **{contract_eth_balance:.4f} ETH**")
            
            btn_withdraw = st.button("Tarik Dana ke Dompet Owner 💰", type="primary")
            if btn_withdraw:
                if contract_eth_balance <= 0:
                    st.error("Tidak ada saldo pendapatan di dalam kontrak!")
                else:
                    try:
                        tx_hash = contract.functions.withdraw().transact({'from': owner_address})
                        w3.eth.wait_for_transaction_receipt(tx_hash)
                        st.success(f"Dana hasil tiket sebesar {contract_eth_balance:.4f} ETH berhasil ditarik ke Owner!")
                        time.sleep(1)
                        st.rerun()
                    except Exception as e:
                        st.error(f"Gagal menarik dana: {e}")
