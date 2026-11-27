# Export Tulisan

Tools saja untuk ekspor tulisan dari Markdown ke DOCX / PDF / EPUB.

Markdown tetap sumbernya. Tools ini hanya mengubah format akhir, tidak mengubah isi.

## Install

Di Termux:

```bash
pkg install pandoc
pkg install texlive  # hanya kalau mau PDF, ukurannya besar
```

## 3 Mode

### 1. Satu file - satu bab

```bash
python3 export.py --input bab-01.md --type novel --format docx
```

Untuk cek satu bab yang baru selesai, kirim ke editor per bab.

### 2. Satu folder - batch per bab

```bash
python3 export.py --input bab/ --type novel --format docx
./export.sh bab/ novel docx
```

Folder `bab/` berisi `bab-01.md`, `bab-02.md`, dst. Tools akan ekspor satu per satu, jadi hasilnya `bab-01.docx`, `bab-02.docx`, dst di folder `output/`. Urutan diurutkan natural: bab-01, bab-02, ... bab-12, bukan bab-1, bab-10, bab-2.

Pakai mode ini selama nulis.

### 3. Satu folder - merge jadi satu buku

```bash
python3 export.py --input bab/ --merge --title "Rumah yang Tidak Mau Mendengar" --type novel --format all
./export.sh bab/ novel all --merge --title "Rumah yang Tidak Mau Mendengar"
```

Tools akan gabung semua file di folder jadi satu file Markdown sementara, lalu ekspor jadi satu buku:

```
output/
  rumah-yang-tidak-mau-mendengar.docx
  rumah-yang-tidak-mau-mendengar.pdf
  rumah-yang-tidak-mau-mendengar.epub
```

Daftar isi dan nomor halaman nyambung dari bab 1 sampai akhir. Antar bab disisipi page break, jadi tiap bab mulai di halaman baru.

Pakai mode ini untuk final: kirim ke penerbit, cetak, atau ebook.

## Aturan

- Nama file bab harus konsisten: `bab-01.md`, `bab-02.md`, ... `bab-12.md`. Jangan campur `bab-1.md` dan `bab-01.md` kalau bisa, biar urutannya benar.
- Jangan taruh file lain di folder bab, kecuali file bab. `README.md` di folder bab akan diabaikan.
- Sumber tetap Markdown. Kalau ada revisi, revisi di Markdown, lalu ekspor ulang. Jangan edit hasil DOCX lalu anggap itu sumber.
- PDF untuk cetak dan pengumpulan resmi. DOCX untuk editor/dosen yang masih akan merevisi.

## Jenis tulisan dan setting PDF

- Fiksi (novel, cerpen, fanfic, web novel): A5, 11pt, spasi 1.5
- Akademik (skripsi, tesis, makalah): A4, 12pt, spasi 1.5
- Skenario film / sinetron: A4, 12pt, spasi 1.0, mono
- Puisi / lirik / pantun / syair: A5, 12pt, spasi 1.5, baris dipertahankan
- Hukum (kontrak, peraturan): A4, 12pt, spasi 1.5
- Teknis / manual / dokumentasi kode: A4, 11pt, spasi 1.15

Deteksi otomatis akan menebak jenisnya, lalu minta konfirmasi. Kalau salah, kunci dengan `--type`.

## Output

Semua hasil masuk ke folder `output/` secara default. Ubah dengan `--output`.

## License

MIT
