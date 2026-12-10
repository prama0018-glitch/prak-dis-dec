# Laporan Praktikum Modul 10: Data Terdistribusi

**Mata Kuliah:** Sistem Terdistribusi dan Terdesentralisasi
**Nama:** (isi nama)
**NIM:** (isi NIM)

---

## Pengantar

Praktikum ini membahas data terdistribusi menggunakan **YugabyteDB**, yaitu database SQL terdistribusi yang mendukung skalabilitas dan *high availability*. Praktikum dilakukan di Linux (WSL pada Windows).

YugabyteDB tersedia dalam dua versi: **STS** (*Short-Term Support*) untuk fitur terbaru, dan **LTS** (*Long-Term Support*) yang menekankan stabilitas dan keamanan. Praktikum ini memakai versi **LTS (2025.2.3.0)**.

---

## Instalasi

### Persiapan direktori dan unduh

Dibuat direktori kerja `~/software/dbms`, `~/var`, dan `~/master/dbms/yugabytedb`, lalu paket YugabyteDB diunduh dengan `wget`.

```bash
mkdir -p ~/software/dbms ~/var ~/master/dbms/yugabytedb
cd ~/master/dbms/yugabytedb
wget https://software.yugabyte.com/releases/2025.2.3.0/yugabyte-2025.2.3.0-b149-linux-x86_64.tar.gz
```

![Unduh YugabyteDB](images/01-unduh-yugabytedb.png)

**Penjelasan:** File berukuran sekitar 457 MB berhasil diunduh (`saved`).

### Ekstraksi

```bash
tar -xvf yugabyte-2025.2.3.0-b149-linux-x86_64.tar.gz
```

![Ekstraksi](images/02-ekstraksi.png)

**Penjelasan:** Arsip `.tar.gz` diekstrak sehingga terbentuk direktori `yugabyte-2025.2.3.0/` yang berisi `bin/` (termasuk `yugabyted`, `ysqlsh`, `post_install.sh`), `lib/`, `postgres/`, dan lainnya.

### Pindahkan ke subdirektori dan buat symlink

```bash
mv yugabyte-2025.2.3.0 ~/software/dbms/
cd ~/software/dbms
ln -s yugabyte-2025.2.3.0 yugabytedb
ls -la
```

![Pindah dan symlink](images/03-pindah-dan-symlink.png)

**Penjelasan:** Hasil ekstraksi dipindahkan ke `~/software/dbms/`. Symlink `yugabytedb` dibuat agar path konfigurasi tetap sama ketika versi diganti, cukup mengubah target symlink.

### Menjalankan `post_install.sh`

```bash
~/software/dbms/yugabytedb/bin/post_install.sh
```

![Post install](images/04-post-install.png)

**Penjelasan:** Skrip ini menyelesaikan konfigurasi pasca-instalasi dan menjalankan uji modul kriptografi (FIPS). Semua tes berstatus `Pass` dan diakhiri `INSTALL PASSED`.

### Mengubah ulimit

```bash
sudo nano /etc/security/limits.conf
```

![Buka limits.conf](images/05-buka-limits-conf.png)

Pada bagian akhir file (sebelum `# End of file`) ditambahkan:

```text
* - core unlimited
* - data unlimited
* - fsize unlimited
* - sigpending 119934
* - memlock 64
* - rss unlimited
* - nofile 1048576
* - msgqueue 819200
* - stack 8192
* - cpu unlimited
* - nproc 12000
* - locks unlimited
```

![Isi limits.conf](images/06-isi-limits-conf.png)

**Penjelasan:** YugabyteDB membuka banyak file dan proses sekaligus, sehingga batas sumber daya OS (seperti `nofile` dan `nproc`) perlu dinaikkan. Setelah perubahan, sistem di-*restart*.

### File env variables

File env variables dibuat agar perintah YugabyteDB bisa dipanggil dari mana saja.

```bash
export PATH="$HOME/software/dbms/yugabytedb/bin:$HOME/software/dbms/yugabytedb/postgres/bin:$HOME/software/dbms/yugabytedb/tools:$PATH"
```

File tersebut di-*source* setiap kali akan memakai YugabyteDB pada sebuah shell.

## Membuat Kluster

Kluster terdiri atas 3 node dengan data tersimpan di `$HOME/var/node1`, `node2`, dan `node3`. Setiap node memakai alamat loopback berbeda dan berada di *availability zone* berbeda.

### Node 1

```bash
yugabyted start --advertise_address=127.0.0.1 --base_dir=${HOME}/var/node1 --cloud_location=aws.us-east-2.us-east-2a
```
### Node 2

```bash
yugabyted start --advertise_address=127.0.0.2 --base_dir=${HOME}/var/node2 --cloud_location=aws.us-east-2.us-east-2b --join 127.0.0.1
```

Status node 2 (bagian atas gambar berikut):

### Node 3

```bash
yugabyted start --advertise_address=127.0.0.3 --base_dir=${HOME}/var/node3 --cloud_location=aws.us-east-2.us-east-2c --join 127.0.0.1
```

![Status node 2 dan start node 3](images/07-node2-status-node3-start.png)

**Penjelasan:** Opsi `--join 127.0.0.1` membuat node 2 dan 3 bergabung ke kluster yang dibentuk node 1. Terlihat pesan `Node joined a running cluster` dengan **Universe UUID yang sama**, menandakan ketiganya berada dalam satu kluster. Peringatan *insecure mode* muncul karena kluster berjalan tanpa autentikasi dan enkripsi, sehingga hanya cocok untuk praktikum, bukan produksi.

### Status node 3 dan pengaturan data placement

```bash
yugabyted status --base_dir=$HOME/var/node3
yugabyted configure data_placement --base_dir=$HOME/var/node1 --fault_tolerance=zone
```

![Status node 3 dan data placement](images/08-node3-status-data-placement.png)

**Penjelasan:** Setelah 3 node aktif, `Replication Factor` menjadi 3. Perintah `configure data_placement` dengan `--fault_tolerance=zone` mengatur penempatan replika antar zona. Hasilnya, *Primary Cluster can survive at most any 1 availability zone failure*, artinya kluster tetap berjalan meski satu zona gagal.


## Sharding

YugabyteDB membagi tabel menjadi **tablet**. *Sharding* adalah proses mendistribusikan baris tabel ke berbagai tablet di kluster, dan pemetaannya bersifat deterministik berdasarkan *primary key*. Ada dua mekanisme: **range sharding** dan **hash sharding**.

### Range Sharding

Koneksi ke database dan pembuatan tabel:

```bash
ysqlsh -h 127.0.0.1 -U yugabyte -d yugabyte
```

```sql
\timing on

CREATE TABLE user_range (id INT, name VARCHAR(50), PRIMARY KEY(id ASC));
INSERT INTO user_range VALUES (1,'user range 1'),(2,'user range 2'),(3,'user range 3'),(4,'user range 4'),(5,'user range 5'),(6,'user range 6');
SELECT * FROM user_range;

CREATE TABLE users (user_id INT, username VARCHAR, PRIMARY KEY (user_id ASC)) SPLIT AT VALUES ((3), (6), (9));
INSERT INTO users VALUES (1,'user 1'),(2,'user 2'),(3,'user 3'),(4,'user 4'),(5,'user 5'),(6,'user 6');

SELECT * FROM yb_table_properties('user_range'::regclass);
SELECT * FROM yb_table_properties('users'::regclass);
```

![Range sharding: create, insert, jumlah tablet](images/09-range-create-insert-tablet.png)

**Penjelasan:**
- Tabel `user_range` (tanpa `SPLIT`) hanya memiliki **1 tablet**.
- Tabel `users` dengan `SPLIT AT VALUES ((3), (6), (9))` memiliki **4 tablet**:
  1. tablet 1: id 1, 2, 3
  2. tablet 2: id 4, 5, 6
  3. tablet 3: id 7, 8, 9
  4. tablet 4: id 10 dan seterusnya

#### EXPLAIN: semua baris dan satu baris

```sql
EXPLAIN (ANALYZE, DIST, COSTS OFF) SELECT * FROM user_range;
EXPLAIN (ANALYZE, DIST, COSTS OFF) SELECT * FROM user_range WHERE id=1;
```

![Range: explain semua baris dan satu baris](images/10-range-explain-semua-dan-satu-baris.png)

#### EXPLAIN: query rentang

```sql
EXPLAIN (ANALYZE, DIST, COSTS OFF) SELECT * FROM user_range WHERE id > 2 AND id < 6;
```

![Range: explain rentang](images/11-range-explain-rentang.png)

**Ringkasan hasil range sharding:**

| Query | Jenis scan | Storage Table Rows Scanned |
|---|---|---|
| `SELECT *` | Seq Scan | 6 (semua baris) |
| `WHERE id=1` | Index Scan | 1 |
| `WHERE id > 2 AND id < 6` | Index Scan | 3 |

**Simpulan:**
1. Query `*` (semua baris): semua baris dibaca.
2. Query satu baris: hanya 1 baris dibaca.
3. Query rentang: baris yang dibaca persis sesuai jumlah yang diminta (3 baris), tanpa membaca seluruh data. Ini karena data pada range sharding tersimpan **terurut** berdasarkan primary key, sehingga rentang dapat langsung ditemukan.

Untuk tabel yang di-*split* menjadi beberapa tablet, eksekusi akan lebih efisien pada query yang sudah diketahui kolomnya, selama *split* dilakukan berdasarkan kolom tersebut.

### Hash Sharding

```sql
CREATE TABLE user_hash (id INT, name VARCHAR, PRIMARY KEY(id HASH));
INSERT INTO user_hash VALUES (1,'user hash 1'),(2,'user hash 2'),(3,'user hash 3'),(4,'user hash 4'),(5,'user hash 5'),(6,'user hash 6');
SELECT * FROM user_hash;
EXPLAIN (ANALYZE, DIST, COSTS OFF) SELECT * FROM user_hash;
```

![Hash: create, insert, explain semua baris](images/12-hash-create-insert-explain-semua.png)

**Penjelasan:** Urutan hasil `SELECT * FROM user_hash` **tidak berurutan** (5, 1, 6, 4, 2, 3) karena baris disebar berdasarkan nilai hash dari primary key, bukan urutan nilainya.

#### EXPLAIN: satu baris dan rentang

```sql
EXPLAIN (ANALYZE, DIST, COSTS OFF) SELECT * FROM user_hash WHERE id=1;
EXPLAIN (ANALYZE, DIST, COSTS OFF) SELECT * FROM user_hash WHERE id>2 AND id<6;
```

![Hash: explain satu baris dan rentang](images/13-hash-explain-satu-baris-dan-rentang.png)

**Ringkasan hasil hash sharding:**

| Query | Jenis scan | Storage Table Rows Scanned |
|---|---|---|
| `SELECT *` | Seq Scan | 6 (semua baris) |
| `WHERE id=1` | Index Scan | 1 |
| `WHERE id>2 AND id<6` | Seq Scan + Storage Filter | 6 (hasil hanya 3 baris) |

**Simpulan:**
1. Query `*` (semua baris): semua baris dibaca. Pada tabel dengan banyak tablet, permintaan baca dikirim ke setiap tablet.
2. Query satu baris: hanya 1 baris dibaca, karena nilai hash dari `id=1` langsung menunjuk ke tablet yang tepat.
3. Query rentang: **semua baris dibaca** (6 baris), padahal hasil yang diperlukan hanya 3. Ini karena nilai hash tidak mempertahankan urutan, sehingga rentang tidak bisa dipetakan ke tablet tertentu dan harus difilter setelah dibaca.

**Perbandingan:** Range sharding cocok untuk query rentang, sedangkan hash sharding cocok untuk akses berdasarkan kunci tertentu dan distribusi data yang merata, tetapi tidak efisien untuk query rentang.

---

## Shutdown YugabyteDB

Setiap node dihentikan dengan menyebutkan lokasi `base_dir`-nya.

```bash
yugabyted stop --base_dir=$HOME/var/node3
yugabyted stop --base_dir=$HOME/var/node2
yugabyted stop --base_dir=$HOME/var/node1
```

![Shutdown](images/14-shutdown.png)

**Penjelasan:** Ketiga node berhasil dihentikan, ditandai pesan `Stopped yugabyted using config ...`.

---

## Tugas

### Langkah 0-4

Seluruh langkah 0 sampai 4 sudah dikerjakan dan dijelaskan pada bagian di atas.

### Sertifikasi Yugabyte University

Sertifikasi dari Yugabyte University (https://university.yugabyte.com/) dapat dilihat pada repositori GitHub berikut:

**https://github.com/prama0018-glitch/Sertifikasi**

---

## Kesimpulan

YugabyteDB berhasil dipasang dan dijalankan sebagai kluster 3 node yang tahan terhadap kegagalan 1 *availability zone*. Percobaan sharding menunjukkan bahwa **range sharding** efisien untuk query rentang karena hanya membaca baris yang dibutuhkan, sedangkan **hash sharding** menyebar data secara merata dan efisien untuk pencarian satu kunci, tetapi membaca seluruh baris pada query rentang.