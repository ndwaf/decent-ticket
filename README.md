# 🎟️ DecentTicket - Simulasi Web3 & NFT Ticketing Edukasi

Selamat datang di **DecentTicket** (Decentralized Ticket)! Proyek ini dirancang sebagai alat bantu mengajar dan simulasi interaktif untuk mahasiswa guna memahami dasar-dasar teknologi blockchain, kriptografi, pembuatan wallet, gas fee, interaksi smart contract (ERC-721 NFT), client-side signing, dan validasi check-in tiket secara on-chain.

Aplikasi ini ditransformasikan dari sistem toko koin sederhana menjadi **NFT Ticketing System** yang mensimulasikan pembelian tiket konser/event secara aman menggunakan NFT, serta proses verifikasi kepemilikan dan pemakaian tiket langsung di atas blockchain.

---

## 🛠️ Rencana Restrukturisasi Aplikasi (Implementation Plan)


```mermaid
graph TD
    subgraph Client [Browser & CLI]
        UI[Streamlit UI / Flask UI / CLI]
        HashCalc["Kalkulator Hash (SHA-256)"]
        MyTickets["My Tickets View (NFTs Visual)"]
    end

    subgraph Backend [Server Web Python]
        App[app.py / server.py Logic]
        W3[Web3.py Client Interface]
        DB[(Local Mock Database: users.json)]
    end

    subgraph Blockchain [EVM Local Node]
        SC["Smart Contract (DecentTicket.sol)"]
        Ledger[(EVM State: Event Details & Ticket NFTs)]
    end

    UI -->|"1. Input Password"| HashCalc
    HashCalc -->|"2. Password Hashed"| UI
    UI -->|"3. Register & Faucet"| App
    App -->|"4. Gas Faucet (1 ETH)"| SC
    UI -->|"5. Beli Tiket NFT"| App
    App -->|"6. Sign Tx & Broadcast"| SC
    SC -->|"7. Mint ERC-721 NFT"| Ledger
    UI -->|"8. Check-in Tiket"| App
    App -->|"9. Sign Tx & Mark Checked-in"| SC
```

### 1. Smart Contract (`DecentTicket.sol`)
Mengganti `PebriCoinShop.sol` dengan smart contract NFT berbasis standar ERC-721 (disederhanakan untuk visualisasi mahasiswa).
* **Fungsi Utama:**
  * `createEvent(name, price, maxSupply, venue, date)`: Membuat event baru (hanya Owner).
  * `buyTicket(eventId)`: Membeli tiket event tertentu. Pengguna mengirimkan ETH sesuai harga tiket. Kontrak akan mencetak (mint) NFT tiket baru kepada pembeli.
  * `checkInTicket(tokenId)`: Melakukan validasi masuk. Memotong status tiket menjadi `checkedIn = true` secara on-chain agar tidak dapat digunakan lagi.
  * `refillStock(eventId, amount)`: Menambah kuota tiket event (hanya Owner).
  * `withdraw()`: Menarik akumulasi ETH hasil penjualan tiket ke dompet Owner.

### 2. Antarmuka Utama Streamlit (`app.py`)
Mendesain ulang dashboard dengan tema gelap bernuansa konser/event premium (Neon Purple & Cyan).
* **Tab Registrasi & Login:**
  * Tetap mempertahankan visualisasi kalkulator SHA-256.
  * Akun baru mendapatkan faucet **1 ETH** untuk biaya gas dan pembelian tiket simulasi.
* **Tab Event Marketplace:**
  * Menampilkan daftar konser/event aktif (contoh: *Coldplay Concert*, *Tech Summit*, *Block & Roll Festival*) sebagai kartu visual premium.
  * Tombol pembelian tiket yang memicu pembuatan transaksi `buyTicket` secara client-side, ditandatangani dengan private key pengguna, dan dipancarkan ke node blockchain.
* **Tab Tiket Saya (My Tickets):**
  * Menampilkan koleksi NFT tiket yang dimiliki pengguna.
  * Setiap tiket dirender dengan visual kupon konser premium, menyertakan Barcode/QR Code interaktif dan status check-in (`Active` / `Checked In`).
  * Menyediakan tombol **"Check-in / Gunakan Tiket"** yang mengirimkan transaksi `checkInTicket(tokenId)` ke blockchain untuk validasi pintu masuk.
* **Tab Panel Admin (Organizer Panel):**
  * Hanya dapat diakses oleh akun Owner (Account 0).
  * Digunakan untuk membuat event baru, menambah kuota tiket, menonaktifkan event, dan melakukan withdraw hasil penjualan tiket.

### 3. Server Flask & Frontend Bootstrap (`server.py` & `templates/index.html`)
Menyediakan alternatif antarmuka HTML/JS interaktif yang sepenuhnya direstrukturisasi untuk:
* Mendukung alur pendaftaran, login, penjelajahan event, pembelian tiket, dan check-in tiket.
* Visualisasi alur transaksi dari client-side signing hingga masuk blok secara real-time.

### 4. CLI Simulation (`simulation.py`)
Memperbarui simulasi berbasis terminal (CLI) agar mahasiswa dapat mengamati langkah demi langkah dari pendaftaran wallet, melihat daftar event, menandatangani transaksi pembelian tiket secara offline, mengirimkannya ke node, hingga memvalidasi tiket (check-in) secara on-chain.

### 5. Kompilasi & Deployment (`compile_contract.py` & `deploy.py`)
* Mengupdate script agar mengkompilasi file baru `DecentTicket.sol` dan mendeploy class `DecentTicket`.

---

## 💻 2. Cara Menjalankan Project (Setup & Run)

### A. Instalasi Dependensi Python
Pastikan dependensi berikut terpasang (lihat `requirements.txt`):
```bash
pip install -r requirements.txt
```
*Dependensi utama:* `streamlit`, `flask`, `web3`, `py-solc-x`, `eth-account`.

### B. Menjalankan Blockchain Node Lokal (Ganache/Anvil)
Simulasi transaksi memerlukan blockchain node berjalan secara lokal:
* **Menggunakan Anvil (Foundry):**
  ```bash
  anvil
  ```
* **Menggunakan Ganache CLI:**
  ```bash
  npx ganache-cli
  ```

### C. Kompilasi & Deploy Smart Contract
1. Kompilasi kontrak Solidity:
   ```bash
   python3 compile_contract.py
   ```
2. Deploy kontrak ke emulator lokal yang sedang aktif:
   ```bash
   python3 deploy.py
   ```
   *Script ini akan membuat berkas `config.json` dan `contract_data.json` secara otomatis.*

### D. Eksekusi Aplikasi
* **Menjalankan Dashboard Streamlit (Rekomendasi):**
  ```bash
  streamlit run app.py
  ```
* **Menjalankan Server Flask (Alternatif):**
  ```bash
  python3 server.py
  ```
* **Menjalankan Simulasi CLI (Terminal):**
  ```bash
  python3 simulation.py
  ```
