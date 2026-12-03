# Laporan Praktikum Modul 9
## Arsitektur Microservices untuk Sistem Terdistribusi: GraphQL dan gRPC

| | |
|---|---|
| **Mata Kuliah** | Praktikum Sistem Terdistribusi dan Terdesentralisasi |

> Letakkan file ini sejajar dengan folder `Images/` agar semua gambar tampil.

---

## 2. Dasar Teori

### Arsitektur Microservices

Microservices adalah gaya arsitektur yang memecah aplikasi menjadi layanan-layanan kecil yang berdiri sendiri dan saling berkomunikasi melalui jaringan. Pada pola yang dipakai di modul ini, aplikasi terdiri atas **frontend** (UI/UX, titik interaksi pengguna) dan **backend** berupa service yang melayani permintaan dari frontend. Setiap service dapat dikembangkan, dijalankan, dan diskalakan secara terpisah. Teknologi yang umum dipakai untuk membuat service adalah REST API, GraphQL, dan gRPC. Praktikum ini memakai GraphQL dan gRPC.

### GraphQL

GraphQL adalah spesifikasi *query language* untuk API di sisi server. Ciri utamanya:

- **Satu endpoint.** Seluruh permintaan dikirim ke satu alamat (pada praktikum ini `http://localhost:8000/graphql`), berbeda dengan REST yang memiliki banyak endpoint.
- **Client menentukan data yang diminta.** Client menuliskan field apa saja yang diinginkan, dan server hanya mengembalikan field tersebut. Hal ini mengurangi pengambilan data berlebih (*over-fetching*).
- **Berbasis skema bertipe.** Server mendefinisikan tipe data dan *query* yang tersedia, sehingga client dapat memeriksa struktur data sebelum memakainya.
- **GraphQL Explorer (GraphiQL)** menyediakan antarmuka web untuk menulis dan menguji query secara langsung.

Pustaka yang digunakan:

| Pustaka | Peran |
|---|---|
| **Strawberry** | Membangun server GraphQL di Python dengan pendekatan *code-first* (skema dibentuk dari class dan type hint). |
| **gql** | Pustaka client GraphQL untuk Python. Pada praktikum ini memakai `AIOHTTPTransport` yang bersifat asinkron. |
| **SQLModel** | Menggabungkan model data dan akses database (berbasis SQLAlchemy dan Pydantic). |

### gRPC dan Protocol Buffers

gRPC (*gRPC Remote Procedure Calls*) adalah mekanisme komunikasi antara dua node, yaitu client memanggil fungsi yang berada di server seolah-olah fungsi lokal. gRPC memakai **protocol buffers** sebagai format serialisasi data yang berbentuk biner, sehingga lebih ringkas dibandingkan teks seperti JSON.

Alur kerjanya:

1. Struktur pesan dan layanan didefinisikan pada file `service.proto`.
2. File proto **dikompilasi** menggunakan `grpc_tools.protoc` menjadi *stub*: `service_pb2.py` (kelas pesan) dan `service_pb2_grpc.py` (kelas server dan client).
3. Server mengimplementasikan *servicer*, sedangkan client memakai *stub* untuk mengirim request dan menerima response.
4. Proto dan hasil kompilasi di sisi server dan client **harus sama**.

File hasil kompilasi tidak boleh diedit langsung. Perubahan dilakukan pada `service.proto`, lalu dikompilasi ulang. Pada kolom bertipe `repeated`, satu pesan dapat berisi banyak data (daftar).

### Perbandingan Singkat

| Aspek | GraphQL | gRPC |
|---|---|---|
| Format data | Teks (JSON) | Biner (protocol buffers) |
| Kontrak | Skema GraphQL | File `.proto` |
| Pengambilan data | Client memilih field | Struktur response tetap |
| Cara akses | Query ke satu endpoint HTTP | Pemanggilan fungsi lewat stub |
| Penanganan error | Pesan error pada response | Kode status, misalnya `NOT_FOUND` |

### SQLite

SQLite adalah database relasional berbasis satu file (`departemen-sdm.db`) tanpa server terpisah. Praktikum ini memakai tabel `sdm` dengan satu primary key dan tipe data INT, CHAR, VARCHAR, BOOLEAN, dan FLOAT.

###  uv dan Virtual Environment

`uv` adalah peranti untuk mengelola instalasi Python, *virtual environment*, dan paket. Perintah yang dipakai: `uv venv` (membuat environment), `source .venv/bin/activate` (mengaktifkan), dan `uv pip install -r requirements.txt` (memasang paket). Setiap direktori `server` dan `client` memiliki environment sendiri sehingga dependensinya tidak saling bercampur.

---

## 3. Alat dan Lingkungan

| Komponen | Keterangan |
|---|---|
| Sistem operasi | Ubuntu 26.04.1 LTS (WSL pada Windows) |
| Python | 3.14.4 |
| Pengelola paket | uv 0.13.12 |
| Server GraphQL | strawberry-graphql 0.343.3, sqlmodel 0.0.50 |
| Client GraphQL | gql 4.4.0, aiohttp 3.14.5 |
| gRPC | grpcio 1.86.0, grpcio-tools 1.86.0, protobuf 7.36.2 |
| Database | SQLite (`departemen-sdm.db`) |

Struktur direktori:

```
modul9/
└─ src/
   ├─ graphql/
   │  ├─ server/
   │  └─ client/
   └─ grpc/
      ├─ server/
      └─ client/
```

---

## 4. Pembahasan Hasil Praktikum

###  Persiapan Lingkungan

#### Gambar 1. Pembuatan struktur direktori dan pengecekan uv

![Gambar 1](Images/1_.png)

Pada gambar ini dibuat struktur direktori `modul9/src/graphql/{server,client}` dan `modul9/src/grpc/{server,client}` menggunakan `mkdir -p`, lalu berpindah ke `modul9`. Perintah `uv --version` menampilkan versi uv yang sudah tersedia, yaitu 0.13.9 pada x86_64 Linux. Hal ini menunjukkan struktur direktori sudah sesuai kebutuhan modul dan uv dapat dijalankan.

#### Gambar 2. Memasang curl dan memasang uv

![Gambar 2](Images/2_.png)

Perintah pertama `sudo apt instal -y curl` menghasilkan `Invalid operation instal` karena salah ketik (kurang huruf *l*). Setelah dikoreksi menjadi `sudo apt install -y curl`, sistem menyatakan curl sudah versi terbaru. Selanjutnya uv dipasang dengan skrip resmi `curl -LsSf https://astral.sh/uv/install.sh | sh`. Hasilnya uv 0.13.12 terpasang di `/home/rama/.local/bin` beserta `uv` dan `uvx`, ditandai dengan pesan *everything's installed!*.

#### Gambar 3. Pembaruan daftar paket sistem

![Gambar 3](Images/3_.png)

Perintah `sudo apt update` mengambil daftar paket terbaru dari repositori Ubuntu (rilis *resolute*) sebesar 5399 kB. Terdapat 113 paket yang dapat diperbarui. Langkah ini memastikan paket yang dipasang berikutnya berasal dari indeks repositori terbaru.

#### Gambar 4. Informasi sistem operasi dan versi Python

![Gambar 4](Images/4_.png)

Perintah `cat /etc/os-release` menunjukkan sistem berjalan pada **Ubuntu 26.04.1 LTS (Resolute Raccoon)**, dan `python3 --version` menampilkan **Python 3.14.4**. Versi ini memenuhi kebutuhan modul, yang memakai Python 3.14.x.

#### Gambar 5a dan 5b. Bantuan perintah uv

![Gambar 5a](Images/5_a.png)

![Gambar 5b](Images/5_b.png)

Menjalankan `uv` tanpa argumen menampilkan daftar perintah yang tersedia, di antaranya `run`, `init`, `add`, `sync`, `python`, `pip`, `venv`, `build`, dan `self`. Opsi *Cache*, *Python* (`--managed-python`, `--no-managed-python`, `--no-python-downloads`), dan *Global* (`--quiet`, `--verbose`, `--offline`, `--directory`, `--version`, dan lainnya) juga ditampilkan. Gambar ini membuktikan uv telah terpasang dan berfungsi. Baris `An: command not found` di bagian bawah Gambar 5b adalah perintah salah ketik yang tidak memengaruhi praktikum.

### GraphQL: Contoh pada Modul

#### Gambar 6. Source code server GraphQL (`graphql_server.py`)

![Gambar 6](Images/6_.png)

File `graphql_server.py` dibuka di editor nano. Isinya:

- `class Sdm(SQLModel, table=True)` merupakan model sekaligus tipe GraphQL (didekorasi `@strawberry.type`), dengan kolom `id` (primary key), `npp`, `nama`, `aktif` (bool), dan `gaji` (float).
- `create_engine("sqlite:///departemen-sdm.db")` menghubungkan ke database SQLite.
- Fungsi `get_sdms()` membuka `Session`, menjalankan `select(Sdm)`, dan mengembalikan seluruh baris.
- `class Query` memiliki field `sdms` bertipe `List[Sdm]` yang memakai `get_sdms` sebagai *resolver*.
- `strawberry.Schema(query=Query)` membentuk skema GraphQL.

#### Gambar 7. Menjalankan server GraphQL

![Gambar 7](Images/7_.png)

Setelah venv `(server)` aktif, server dijalankan dengan `strawberry dev graphql_server`. Keluaran `Running strawberry on http://0.0.0.0:8000/graphql` menandakan server aktif dan menerima permintaan di port 8000 pada path `/graphql`.

#### Gambar 8. Pengujian di GraphQL Explorer

![Gambar 8](Images/8_.png)

Alamat `http://localhost:8000/graphql` dibuka di browser sehingga tampil GraphiQL. Panel kiri berisi query:

```graphql
{
  sdms {
    id
    npp
    nama
  }
}
```

Setelah tombol *Execute* (▶) ditekan, panel kanan menampilkan `data.sdms` berisi tiga record (Budi Santoso, Siti Aminah, Agus Wijaya). Query hanya meminta `id`, `npp`, dan `nama`, dan response hanya berisi ketiga field itu, meskipun tabel memiliki kolom lain. Ini memperlihatkan ciri utama GraphQL, yaitu client menentukan sendiri field yang diambil.

#### Gambar 9. Source code client GraphQL (`graphql_client.py`)

![Gambar 9](Images/9_.png)

Client memakai `gql` dengan `AIOHTTPTransport(url="http://localhost:8000/graphql")` dan dijalankan secara asinkron melalui `asyncio.run(main())`. Query `getSdms` meminta lima field: `id`, `npp`, `nama`, `aktif`, dan `gaji`. Pemanggilan dilakukan di dalam blok `async with client as session` dengan `await session.execute(query)`, lalu hasilnya dicetak.

###  gRPC: Contoh pada Modul

#### Gambar 10. Definisi `service.proto`

![Gambar 10](Images/10_.png)

File proto dibuka di nano. Isinya:

- `syntax = "proto3"` dan `package mydb`.
- `SdmRequest` berisi `int32 id = 1`, yaitu id yang dicari.
- `SdmResponse` berisi `id`, `npp`, dan `nama` dengan nomor field 1 sampai 3 (versi awal dari contoh modul).
- `service SdmService` memiliki satu method `rpc GetSdm (SdmRequest) returns (SdmResponse)`.

Nomor pada setiap field adalah identitas field dalam format biner protocol buffers. Versi akhir proto dengan kolom tambahan ditunjukkan pada Gambar Tugas 2d.

#### Gambar 11. Source code server gRPC (`server.py`)

![Gambar 11](Images/11_.png)

Server mengimpor stub `service_pb2` dan `service_pb2_grpc`. Class `SdmServiceServicer` mengimplementasikan method `GetSdm`:

1. Membuka `Session` dan menjalankan `select(Sdm).where(Sdm.id == request.id)`.
2. Jika hasil kosong, server mengatur `grpc.StatusCode.NOT_FOUND` dengan detail `"Sdm not found"` dan mengembalikan response kosong.
3. Jika data ada, server mengembalikan `SdmResponse` berisi `id`, `npp`, `nama`, `aktif`, dan `gaji`.

Fungsi `serve()` membuat server dengan `ThreadPoolExecutor(max_workers=10)`, mendaftarkan servicer, membuka port **50051** melalui `add_insecure_port('[::]:50051')`, lalu `wait_for_termination()` agar server terus berjalan.

#### Gambar 12. Source code client gRPC (`client.py`)

![Gambar 12](Images/12_.png)

Client membuka channel tidak aman ke `localhost:50051`, membuat `SdmServiceStub`, lalu mengirim dua permintaan:

1. `SdmRequest(id=1)`, yaitu id yang **ada**. Response dicetak.
2. `SdmRequest(id=10000)`, yaitu id yang **tidak ada**. Server membalas `NOT_FOUND`, yang ditangkap oleh `except grpc.RpcError` dan dicetak sebagai kode dan detail error.

---


# TUGAS

## 5. Tugas 1: GraphQL Endpoint untuk Tabel SDM

**Soal.** Buat GraphQL endpoint untuk tabel (1 primary key; tipe INT, CHAR, VARCHAR, BOOLEAN, FLOAT) dan berikan contoh akses client untuk mengambil semua data.

### Gambar Tugas 1a. Pembuatan tabel dan data

![Tugas 1a](Images/Tugas1_a.png)

Database `departemen-sdm.db` dibuat di `src/graphql/server` memakai skrip Python dengan modul `sqlite3`. Tabel `sdm` memiliki kolom:

| Kolom | Tipe SQL | Keterangan |
|---|---|---|
| `id` | INTEGER | Primary key |
| `npp` | CHAR(8) | Nomor pegawai |
| `nama` | VARCHAR(100) | Nama |
| `aktif` | BOOLEAN | Status aktif |
| `gaji` | FLOAT | Gaji |

Tiga baris data dimasukkan dengan `executemany`: Budi Santoso (aktif, 7500000.50), Siti Aminah (aktif, 8200000.00), dan Agus Wijaya (tidak aktif, 6100000.75). Perintah `ls` menampilkan `departemen-sdm.db`, yang menandakan database berhasil dibuat. Kelima tipe yang diminta (INT, CHAR, VARCHAR, BOOLEAN, FLOAT) sudah terpenuhi.

### Gambar Tugas 1b. Salin database, venv, dan paket server

![Tugas 1b](Images/Tugas1_b.png)

Database disalin ke `src/grpc/server` agar dapat dipakai server gRPC pada Tugas 2. Pada `src/graphql/server` dibuat venv dengan `uv venv` (memakai CPython 3.14.4), lalu diaktifkan sehingga prompt berubah menjadi `(server)`. Paket dipasang dengan `uv pip install -r requirements.txt`, yaitu 30 paket, antara lain `strawberry-graphql==0.343.3`, `sqlmodel==0.0.50`, `sqlalchemy==2.1.9`, `pydantic==2.14.4`, `uvicorn==0.55.0`, dan `graphql-core==3.3.2`.

### Gambar Tugas 1c. Venv dan paket client

![Tugas 1c](Images/Tugas1_c.png)

Di `src/graphql/client` dibuat venv baru yang terpisah `(client)` lalu dipasang 14 paket, di antaranya `gql==4.4.0`, `aiohttp==3.14.5`, dan `graphql-core==3.3.2`. Setelah itu file `graphql_client.py` dibuat dengan nano. Pemisahan venv server dan client menjaga dependensi masing-masing tetap rapi.

### Gambar Tugas 1d. Hasil client GraphQL mengambil semua data

![Tugas 1d](Images/Tugas1_d.png)

Perintah `python graphql_client.py` mencetak hasil query berupa dictionary `sdms` berisi tiga record lengkap dengan lima field:

| id | npp | nama | aktif | gaji |
|---|---|---|---|---|
| 1 | NPP00001 | Budi Santoso | True | 7500000.5 |
| 2 | NPP00002 | Siti Aminah | True | 8200000.0 |
| 3 | NPP00003 | Agus Wijaya | False | 6100000.75 |

Hasil ini menunjukkan semua data pada tabel berhasil diambil lewat GraphQL, dan setiap tipe data terbaca dengan benar: `int`, `str`, `bool` (`True`/`False`), dan `float`. Source code endpoint ditunjukkan pada Gambar 6, server berjalan pada Gambar 7, dan pengujian di Explorer pada Gambar 8.

---

## 6. Tugas 2: gRPC untuk Tabel SDM

**Soal.** Buat `service.proto` untuk semua data tersebut, kompilasi, buat gRPC server, lalu berikan contoh gRPC client untuk mengambil salah satu data.

### Gambar Tugas 2a. Venv server gRPC

![Tugas 2a](Images/Tugas2_a.png)

Di `src/grpc/server` dibuat environment dengan `uv venv` (CPython 3.14.4) di `.venv`.

### Gambar Tugas 2b. Paket server gRPC

![Tugas 2b](Images/Tugas2_b.png)

Venv diaktifkan `(server)`, lalu `requirements.txt` dibuat dengan nano dan dipasang melalui `uv pip install -r requirements.txt`. Terpasang 10 paket, di antaranya `grpcio==1.86.0`, `grpcio-tools==1.86.0`, `protobuf==7.36.2`, `sqlmodel==0.0.50`, dan `sqlalchemy==2.1.9`. `grpcio-tools` menyediakan kompilator proto, sedangkan `sqlmodel` dipakai untuk membaca database SQLite.

### Gambar Tugas 2c. Kompilasi proto dan menjalankan server

![Tugas 2c](Images/Tugas2_c.png)

Setelah `service.proto` dibuat, kompilasi dilakukan dengan:

```bash
python -m grpc_tools.protoc -I. --python_out=. --grpc_python_out=. service.proto
```

Tanda titik berarti direktori saat ini. Perintah `ls` menunjukkan dua file hasil kompilasi, yaitu `service_pb2.py` dan `service_pb2_grpc.py`, di samping `departemen-sdm.db`, `requirements.txt`, dan `service.proto`. Setelah `server.py` dibuat, server dijalankan dengan `python server.py` dan menampilkan `Server started. Listening on port 50051...`, tanda server gRPC siap menerima permintaan.

### Gambar Tugas 2d. Isi `service.proto` akhir

![Tugas 2d](Images/Tugas2_d.png)

Proto akhir mencakup seluruh kolom tabel:

```proto
message SdmResponse {
  int32 id = 1;
  string npp = 2;
  string nama = 3;
  bool aktif = 4;
  float gaji = 5;
}
```

Pemetaan tipe data dari SQLite ke protocol buffers:

| Kolom SQLite | Tipe proto |
|---|---|
| INTEGER (`id`) | `int32` |
| CHAR (`npp`) | `string` |
| VARCHAR (`nama`) | `string` |
| BOOLEAN (`aktif`) | `bool` |
| FLOAT (`gaji`) | `float` |

Tipe `float` pada proto berukuran 32 bit. Untuk nilai yang membutuhkan presisi tinggi (misalnya nominal uang yang besar) tipe `double` lebih sesuai.

### Gambar Tugas 2e. Venv client gRPC

![Tugas 2e](Images/Tugas2_e.png)

Di `src/grpc/client` dibuat environment tersendiri dengan `uv venv` (CPython 3.14.4).

### Gambar Tugas 2f. Paket client gRPC

![Tugas 2f](Images/Tugas2_f.png)

Venv `(client)` diaktifkan dan dipasang empat paket: `grpcio==1.86.0`, `grpcio-tools==1.86.0`, `protobuf==7.36.2`, dan `typing-extensions==4.16.0`. Client tidak memerlukan SQLModel karena tidak mengakses database secara langsung. Ia hanya meminta data kepada server.

### Gambar Tugas 2g. Salin proto dan kompilasi di sisi client

![Tugas 2g](Images/Tugas2_g.png)

File `service.proto` disalin dari server (`cp ~/modul9/src/grpc/server/service.proto .`) agar identik, lalu dikompilasi dengan perintah yang sama. Hasil `ls` menunjukkan `service_pb2.py` dan `service_pb2_grpc.py` muncul di direktori client. Langkah ini memenuhi aturan bahwa proto dan stub di server dan client harus sama.

### Gambar Tugas 2h. Hasil client gRPC

![Tugas 2h](Images/Tugas2_h.png)

Menjalankan `python client.py` menghasilkan response untuk `id=1`:

```
Sdm Name: Budi Santoso
id: 1
npp: "NPP00001"
nama: "Budi Santoso"
aktif: true
gaji: 7500000.5
```

Seluruh field (INT, CHAR/VARCHAR, BOOLEAN, FLOAT) berhasil dikirim melalui protocol buffers dan diterima oleh client. Ini membuktikan client dapat mengambil salah satu data dari server gRPC. Skenario `id=10000` pada `client.py` (Gambar 12) menghasilkan `NOT_FOUND`, menunjukkan server menangani data yang tidak ada dengan kode status yang tepat.

---

## 7. Analisis

1. **Cara client meminta data.** Pada GraphQL, client menulis query yang menyebut field yang diinginkan, sehingga response dapat disesuaikan (Gambar 8 hanya mengambil tiga field, Gambar Tugas 1d mengambil lima). Pada gRPC, bentuk response sudah tetap sesuai `service.proto`.
2. **Peran skema dan kontrak.** GraphQL memakai skema dari class Strawberry, sedangkan gRPC memakai file proto yang dikompilasi menjadi stub. Dua sisi gRPC harus memakai proto yang sama (Gambar Tugas 2g).
3. **Penanganan data tidak ditemukan.** gRPC memakai kode status standar (`NOT_FOUND`) yang diterima client sebagai `RpcError`.
4. **Pemisahan environment.** Setiap server dan client memiliki venv tersendiri sehingga dependensi tidak bercampur dan mudah direproduksi lewat `requirements.txt`.
5. **Kendala yang ditemui.** Terdapat salah ketik perintah (`apt instal`, Gambar 2) yang diperbaiki dengan menjalankan ulang perintah yang benar. Saat client GraphQL dijalankan dalam kondisi server belum aktif, koneksi ditolak (`Connection refused`). Server harus berjalan lebih dulu sebelum client dijalankan.

---

## 8. Kesimpulan

1. Arsitektur microservices memisahkan frontend dan backend dalam bentuk service yang saling berkomunikasi lewat jaringan. Praktikum ini mengimplementasikannya dengan GraphQL dan gRPC.
2. Server GraphQL berhasil dibuat menggunakan Strawberry dan SQLModel pada tabel `sdm` dengan tipe INT, CHAR, VARCHAR, BOOLEAN, dan FLOAT. Server dapat diuji lewat GraphQL Explorer dan diakses oleh client `gql`, yang berhasil mengambil seluruh data.
3. Server gRPC berhasil dibuat setelah mendefinisikan `service.proto` dan mengompilasinya menjadi stub. Client gRPC berhasil mengambil data berdasarkan `id`, dan menerima kode `NOT_FOUND` untuk data yang tidak ada.
4. GraphQL unggul pada fleksibilitas pemilihan data oleh client. gRPC unggul pada kontrak yang tegas dan serialisasi biner yang ringkas.
5. `uv` memudahkan pembuatan environment dan pemasangan paket yang terpisah untuk tiap komponen, sehingga lingkungan kerja konsisten dan mudah diulang.