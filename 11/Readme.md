# Laporan Praktikum Modul 11
## Sistem Terdesentralisasi, Blockchain dan Web 3.0

**Mata kuliah:** Sistem Terdistribusi dan Terdesentralisasi


## 1. Cara Kerja Blockchain

### 1.1 Tugas 1: Hash SHA-256

Percobaan ini membuat hash SHA-256 dari dua teks memakai modul `hashlib` di Python (dijalankan di WSL Ubuntu).

![Script hash di Python interaktif](Images/1_ScriptHash.png)

**Pembahasan:** Gambar di atas menunjukkan Python interaktif dijalankan di terminal WSL (`rama@LAPTOP-2R7PMNAB:~/modul11$ python3`). Teks `"UTDI"` dan `"Fakultas Teknologi Informasi"` diubah ke byte dengan `encode('utf-8')`, di-hash dengan `hashlib.sha256()`, lalu hasilnya ditampilkan dalam hexadesimal lewat `hexdigest()`. Hasilnya:

| Teks | SHA-256 |
|---|---|
| `UTDI` | `e26d7d497c24e33ca2027102df133770c250847dd64280218fb7cb38a5127e64` |
| `Fakultas Teknologi Informasi` | `55763386b23c14645c89874760dd19a42023e7b67b080e4d0d142ac82ef608fa` |

Kedua nilai ini sama persis dengan hasil pada modul, sehingga praktik berjalan benar.

**Simpulan Tugas 1:**
1. Hash SHA-256 selalu berukuran tetap, yaitu 64 karakter hexadesimal (256 bit), walaupun panjang teks inputnya berbeda. "UTDI" hanya 4 karakter, sedangkan "Fakultas Teknologi Informasi" 28 karakter, tetapi hasilnya sama-sama 64 karakter.
2. Hash bersifat deterministik: input yang sama selalu menghasilkan hash yang sama, di mesin mana pun.
3. Input yang berbeda menghasilkan hash yang sama sekali berbeda, dan sedikit perubahan pada input mengubah hash secara drastis (*avalanche effect*).
4. Hash bersifat satu arah (*one-way*): dari hash tidak dapat dihitung balik ke teks aslinya.
5. Sifat-sifat ini membuat hash cocok sebagai "sidik jari" data. Di blockchain, hash dipakai untuk menjamin integritas data dan mengunci satu blok ke blok sebelumnya.

---

### 1.2 Tugas 2: Membuat UtdiBlockchain

Blockchain sederhana dibangun dari tiga file Python di folder `~/modul11`: `CoreBlockchain.py`, `UtdiBlockchain.py`, dan `blockchain_demo_01.py`.

#### a. CoreBlockchain.py

![Source code CoreBlockchain.py](Images/2_CoreBlockchain.png)

**Pembahasan:** File ini mendefinisikan class `CoreBlockchain`, yaitu **satu blok** dalam blockchain.
- Baris 1-2: mengimpor `hashlib` (untuk SHA-256) dan `time` (untuk waktu pembuatan blok).
- Konstruktor `__init__(self, idx, data, previous_hash)` menyimpan atribut blok: `idx` (nomor urut blok), `timestamp` (waktu pembuatan dari `time.time()`), `data` (isi transaksi), `previous_hash` (hash blok sebelumnya), dan `nonce` (nilai awal 0).
- `nonce` ("number used only once") adalah angka yang dipakai dalam kriptografi blockchain untuk mengamankan jaringan, mengotentikasi transaksi, dan membantu pembuatan blok baru (misalnya pada proses mining / proof-of-work). Pada modul ini nilainya masih tetap 0.
- Baris 15: `self.hash = self.count_hash()` menghitung hash blok saat blok dibuat.
- Method `count_hash()` menggabungkan `idx`, `timestamp`, `data`, `previous_hash`, dan `nonce` menjadi satu string (`block_contents`), lalu menghitung SHA-256-nya. Karena semua field ikut di-hash, perubahan pada salah satunya akan mengubah hash blok.

#### b. UtdiBlockchain.py

![Source code UtdiBlockchain.py](Images/4_UtdiBlockchain.png)

**Pembahasan:** File ini mendefinisikan class `UtdiBlockchain`, yaitu **rantai blok**.
- `__init__` membuat list kosong `self.chain` lalu memanggil `init_genesis_block()`.
- `init_genesis_block()` membuat blok pertama (Genesis Block) dengan `idx = 0`, data `"Blok Genesis / Awal"`, dan `previous_hash = "0"` karena belum ada blok sebelumnya, lalu memasukkannya ke `chain`. (Komentar pada kode tertulis "9", tetapi nilai yang dipakai pada kode adalah `"0"`.)
- `add_block(new_data)` mengambil blok terakhir (`self.chain[-1]`), lalu membuat blok baru dengan `idx` sama dengan jumlah blok yang ada, data baru, dan `previous_hash` diisi `last_block.hash`. Inilah yang "mengunci" blok baru ke blok sebelumnya sehingga membentuk rantai. Blok baru kemudian ditambahkan ke `chain`.

#### c. blockchain_demo_01.py

![Source code blockchain_demo_01.py](Images/3_blockchain_demo_01.png)

**Pembahasan:** File ini adalah program demo.
- Membuat objek `UtdiBlockchain` (otomatis berisi blok genesis).
- Menambah dua transaksi: `"Bambang transfer ke Zaky sebesar 5 koin"` dan `"Zaky transfer ke Didik sebesar 10 koin"`.
- Melakukan perulangan pada seluruh blok di `chain` dan mencetak nomor blok, data, hash sebelumnya, dan hash sekarang. Pemisah antar blok dicetak dengan `"-"*40`.

#### d. Hasil eksekusi

![Output blockchain_demo_01.py](Images/5_Output.png)

**Pembahasan:** Program dijalankan dengan `python3 blockchain_demo_01.py` dan menghasilkan tiga blok:

| Blok | Data | Hash Sebelumnya | Hash Sekarang |
|---|---|---|---|
| #0 | Blok Genesis / Awal | `0` | `5cf112e7...5c0f04a` |
| #1 | Bambang transfer ke Zaky sebesar 5 koin | `5cf112e7...5c0f04a` | `2aac0ef7...4e9de5` |
| #2 | Zaky transfer ke Didik sebesar 10 koin | `2aac0ef7...4e9de5` | `3058e27d...9e0e8b` |

Terlihat bahwa **`Hash Sebelumnya` pada tiap blok sama dengan `Hash Sekarang` blok sebelumnya**. Blok #0 memakai `0` sebagai hash sebelumnya karena merupakan blok awal.

**Simpulan Tugas 2:** Blockchain adalah rangkaian blok yang saling terhubung lewat hash. Jika data pada suatu blok diubah, hash blok itu ikut berubah dan tidak lagi sama dengan `previous_hash` yang tersimpan di blok berikutnya, sehingga manipulasi data dapat terdeteksi. Hash yang kamu lihat akan berbeda setiap kali program dijalankan karena `timestamp` ikut dihitung dalam hash.

---

## 2. Pengenalan Blockchain dan Ethereum

Blockchain dibedakan menjadi *public*, *private*, dan *consortium*. Pada praktikum ini dipakai Ethereum sebagai public blockchain dengan wallet **MetaMask** dan jaringan uji **Sepolia**.

### 2.1 Instalasi MetaMask

![Halaman metamask.io](Images/6_instal_Metamask.png)

**Pembahasan:** Halaman resmi MetaMask (metamask.io). Tombol **Get MetaMask** (ditandai panah merah) dipilih untuk mengunduh ekstensi sesuai browser yang dipakai.

![Halaman add-on MetaMask di Firefox](Images/7_InstalMetamask.png)

**Pembahasan:** Browser yang dipakai adalah Firefox, sehingga ekstensi dipasang dari Firefox Add-ons ("MetaMask – Dompet Crypto"). Tombol **Tambahkan ke Firefox** diklik untuk memulai instalasi. Firefox menampilkan peringatan bahwa add-on ini tidak dipantau secara aktif oleh Mozilla, sehingga pengguna harus memastikan sumbernya terpercaya.

![Dialog izin ekstensi MetaMask](Images/8_InstalMetamask.png)

**Pembahasan:** Firefox meminta persetujuan izin ekstensi: mengakses data pada semua situs dan menampilkan pemberitahuan. Tombol **Tambahkan** diklik untuk melanjutkan.

![Notifikasi MetaMask berhasil ditambahkan](Images/9_InstalMetamask.png)

**Pembahasan:** Firefox menampilkan pesan "MetaMask telah ditambahkan", yang menandakan instalasi ekstensi berhasil. Klik **OKE** untuk menutup.

![MetaMask pada menu Ekstensi](Images/10_InstalMetamask.png)

**Pembahasan:** MetaMask kini muncul di daftar **Ekstensi** (ikon puzzle) pada toolbar Firefox. Dari sini ekstensi dibuka dengan mengkliknya.

### 2.2 Membuat Wallet

![Persetujuan data penggunaan MetaMask](Images/11_MembuatDompet.png)

**Pembahasan:** Pada pembukaan pertama, MetaMask meminta izin pengumpulan data. Opsi **Data penggunaan dasar** dicentang dan **Data pemasaran** tidak dicentang, kemudian klik **Lanjutkan**.

![Halaman awal MetaMask](Images/12_BuatDompet.png)

**Pembahasan:** Halaman awal MetaMask (bahasa Indonesia) menawarkan dua pilihan. Karena belum memiliki wallet, dipilih **Buat dompet baru**. Setelah ini MetaMask meminta password dan menampilkan *Recovery Phrase* yang wajib disimpan di tempat aman dan tidak boleh diketahui orang lain (tidak ditampilkan di laporan ini demi keamanan).

![Wallet siap digunakan](Images/13_BuatDompet.png)

**Pembahasan:** Setelah recovery phrase divalidasi, MetaMask menampilkan "Dompet Anda sudah siap". Wallet sudah dapat dipakai untuk mengirim dan menerima cryptocurrency.

### 2.3 Menggunakan Testnet Sepolia

![Memilih jaringan Sepolia](Images/14_TestNet_ETH.png)

**Pembahasan:** Pada menu jaringan MetaMask, opsi **Show test networks** diaktifkan sehingga bagian **Testnet** muncul. Jaringan **Sepolia** (ditandai) dipilih sebagai jaringan uji Ethereum. Testnet dipakai agar kita bisa berlatih transaksi tanpa menggunakan uang sungguhan.

![Tampilan wallet pada jaringan Sepolia](Images/15_TestNet_ETH.png)

**Pembahasan:** Wallet dengan nama akun **AlfaRR** (nama akun sudah diubah dari "Account 1") berada pada jaringan **Sepolia**, dengan alamat `0xC69D1...572d4`. Saldo masih **0 SepoliaETH**. Gambar ini diambil sebelum permintaan token testnet dilakukan.

### 2.4 Meminta Token Testnet dari Faucet

![Memilih faucet Ethereum Sepolia di Chainlink](Images/16_Testnet_ETH.png)

**Pembahasan:** Pada situs `faucets.chain.link`, dipilih faucet **Ethereum Sepolia** (ditandai centang) yang menyediakan tetes **25 LINK** testnet. Token testnet tidak bernilai uang dan hanya untuk uji coba.

![Memasukkan alamat wallet](Images/17_TestNet_ETH.png)

**Pembahasan:** Pada kotak dialog "Hubungkan dompet Anda", alamat wallet Ethereum dimasukkan pada kolom yang tersedia sebagai tujuan pengiriman token, lalu klik tombol **Terhubung**.

![Memilih MetaMask sebagai wallet](Images/18_TestNet_ETH.png)

**Pembahasan:** Persyaratan Layanan Chainlink Foundation dicentang, lalu **MetaMask** dipilih dari daftar wallet yang tersedia (MetaMask, Coinbase, WalletConnect, Rabby, Phantom).

![Persetujuan koneksi MetaMask ke faucet](Images/19_TestNet_ETH.png)

**Pembahasan:** MetaMask membuka permintaan koneksi dari `faucets.chain.link` untuk akun **AlfaRR**. Izin yang diminta: melihat alamat, saldo, dan aktivitas, serta mengirim permintaan transaksi. Situs **tidak dapat memindahkan dana tanpa izin pengguna**. Klik **Hubungkan** untuk menyetujui.

![Faucet berhasil mengirim token](Images/20_TestNet_ETH.png)

**Pembahasan:** Faucet menampilkan "Selesai" dengan status **Sukses** pada Ethereum Sepolia (25 LINK), disertai **Hash Transaksi** `0x9c8f...c557`. Ini menandakan token testnet berhasil dikirim ke wallet dan transaksi tercatat di blockchain Sepolia. Catatan: faucet yang dipilih mengirim token **LINK**, sehingga pada MetaMask token ini perlu ditambahkan (*import token*) agar tampil. Saldo **SepoliaETH** tetap terpisah.

**Simpulan Bagian 2:** MetaMask berhasil dipasang dan dibuat wallet-nya, jaringan Sepolia diaktifkan, dan token testnet berhasil diminta dari faucet Chainlink. Wallet ini akan dipakai lagi pada praktikum Smart Contracts.

---

## 3. Tugas 3

### 3.1 Penjelasan istilah

**a. DApps (Decentralized Applications)**
DApps adalah aplikasi yang logika utamanya (backend) berjalan di jaringan blockchain melalui *smart contract*, bukan di satu server milik satu pihak. Bagian antarmuka (frontend) berupa web atau aplikasi biasa yang terhubung ke blockchain melalui wallet seperti MetaMask. Karena kodenya berjalan di jaringan terdesentralisasi, DApps bersifat transparan (kode dan transaksi dapat diperiksa), tahan sensor, dan tidak bergantung pada satu otoritas. Contoh: Uniswap (pertukaran token) dan Aave (pinjam-meminjam).

**b. NFT (Non-Fungible Token)**
NFT adalah token kriptografis yang **unik** dan tidak dapat saling dipertukarkan satu lawan satu seperti mata uang (*non-fungible*). Setiap NFT memiliki identitas sendiri yang tercatat di blockchain sehingga dapat dipakai sebagai bukti kepemilikan aset digital, misalnya karya seni, koleksi, item game, tiket, atau sertifikat. Pada Ethereum, standar yang umum dipakai adalah ERC-721 dan ERC-1155.

**c. DEX (Decentralized Exchange)**
DEX adalah bursa pertukaran aset kripto yang berjalan tanpa perantara terpusat. Transaksi ditangani oleh smart contract (umumnya dengan mekanisme *automated market maker* dan *liquidity pool*), dan pengguna tetap memegang aset di wallet mereka sendiri (*non-custodial*). Berbeda dengan bursa terpusat (CEX) yang menyimpan dana pengguna dan mensyaratkan pendaftaran akun. Contoh: Uniswap, SushiSwap, dan PancakeSwap.

**d. Tokenization**
Tokenization adalah proses mengubah hak atas suatu aset (nyata maupun digital) menjadi token digital di blockchain. Aset yang dapat ditokenisasi antara lain properti, saham, obligasi, komoditas, karya seni, atau poin loyalitas. Manfaatnya: kepemilikan dapat dipecah menjadi bagian kecil (*fractional ownership*), dipindahtangankan dengan cepat, riwayat kepemilikan tercatat transparan, dan transaksi dapat berjalan 24 jam tanpa banyak perantara.

**e. Stablecoins**
Stablecoin adalah cryptocurrency yang nilainya dirancang stabil dengan dipatok (*pegged*) pada aset tertentu, umumnya mata uang fiat seperti dolar AS. Tujuannya mengurangi volatilitas yang tinggi pada kripto biasa sehingga cocok sebagai alat tukar, penyimpan nilai jangka pendek, dan pasangan perdagangan. Jenisnya antara lain berjaminan fiat (USDT, USDC), berjaminan kripto (DAI), dan algoritmik (stabilitas dijaga oleh mekanisme algoritma, yang lebih berisiko).

### 3.2 Peranti pengembangan DApps di Ethereum

Jika saya membangun DApps di Ethereum, peranti yang akan saya gunakan adalah kombinasi berikut.

| Kebutuhan | Peranti | Alasan |
|---|---|---|
| Bahasa smart contract | **Solidity** | Bahasa utama untuk Ethereum (EVM) dengan ekosistem terbesar, dokumentasi lengkap, dan contoh yang banyak. |
| Prototipe dan belajar | **Remix IDE** | IDE berbasis browser tanpa instalasi, bisa menulis, kompilasi, deploy, dan debug cepat. Cocok untuk memulai. |
| Framework pengembangan | **Hardhat** (alternatif: Foundry) | Mengelola proyek, kompilasi, pengujian otomatis, deploy lewat skrip, dan menyediakan jaringan Ethereum lokal untuk uji coba. Berbasis JavaScript/TypeScript sehingga sejalan dengan pengembangan frontend. Pesan error dan *stack trace* jelas, plugin banyak. |
| Library kontrak aman | **OpenZeppelin Contracts** | Kumpulan kontrak standar (ERC-20, ERC-721, akses kontrol) yang sudah diaudit, sehingga mengurangi risiko celah keamanan dibanding menulis dari nol. |
| Wallet | **MetaMask** | Wallet yang paling umum, menjadi jembatan antara browser dan blockchain untuk menandatangani transaksi. Sudah dipakai pada praktikum ini. |
| Jaringan uji | **Sepolia testnet + faucet** | Uji coba tanpa biaya dan tanpa risiko kehilangan uang sungguhan, sebelum deploy ke mainnet. |
| Akses jaringan | **Alchemy / Infura** | Penyedia node (RPC) sehingga tidak perlu menjalankan node Ethereum sendiri yang membutuhkan sumber daya besar. |
| Integrasi frontend | **ethers.js** (atau web3.js) + React/Next.js | Library untuk menghubungkan antarmuka web dengan smart contract dan wallet (membaca data, mengirim transaksi). |
| Penyimpanan file | **IPFS** | Penyimpanan terdesentralisasi untuk file besar atau metadata (misalnya gambar NFT) yang mahal bila disimpan langsung di blockchain. |
| Pengujian dan keamanan | **Hardhat/Foundry test**, **Slither** | Tes otomatis dan analisis statis untuk menemukan bug dan celah keamanan, karena smart contract yang sudah di-deploy tidak mudah diubah. |
| Verifikasi dan pemantauan | **Etherscan (Sepolia)** | Melihat transaksi dan memverifikasi kode kontrak agar transparan. |

**Alur kerja yang saya pakai:** menulis kontrak di Solidity (prototipe di Remix) → memindahkan ke proyek Hardhat dengan OpenZeppelin → menguji di jaringan lokal → deploy ke Sepolia lewat Alchemy/Infura → menghubungkan frontend dengan ethers.js dan MetaMask → memverifikasi di Etherscan → deploy ke mainnet setelah audit.

**Alasan utama pemilihan:** peranti-peranti ini paling banyak dipakai komunitas sehingga mudah mencari dokumentasi dan bantuan, gratis atau open source untuk tahap belajar, mendukung siklus pengembangan lengkap (tulis, uji, deploy, integrasi), dan menyediakan lapisan keamanan yang penting karena kesalahan pada smart contract bisa menyebabkan kerugian dana yang tidak dapat dikembalikan.

---

## 4. Kesimpulan

1. Hash SHA-256 menghasilkan sidik jari data yang berukuran tetap, deterministik, dan satu arah.
2. Blockchain sederhana (UtdiBlockchain) berhasil dibuat; setiap blok menyimpan hash blok sebelumnya sehingga membentuk rantai yang sulit dimanipulasi tanpa terdeteksi.
3. Wallet MetaMask berhasil dibuat dan dihubungkan ke jaringan Sepolia, serta token testnet berhasil diminta lewat faucet Chainlink dengan status transaksi sukses.
4. Ekosistem Ethereum menyediakan peranti lengkap (Solidity, Hardhat, OpenZeppelin, MetaMask, ethers.js, dll.) untuk membangun DApps.
