# Export Tulisan - markdown -> DOCX / PDF / EPUB
# Usage:
#   python3 export.py --input naskah.md --type novel --format all
#   python3 export.py --input bab/ --type novel --format docx
#   python3 export.py --input bab/ --merge --title Rumah yang Tidak Mau Mendengar --type novel --format all
# Needs: pandoc (pkg install pandoc). For PDF needs xelatex.
import argparse, pathlib, subprocess, sys, shutil, re

PROFILES = {
    'novel': {'label': 'Novel', 'pdf_geometry': 'a5paper', 'pdf_fontsize': '11pt', 'pdf_linestretch': '1.5', 'docx_toc': False, 'epub_toc': True},
    'novella': {'label': 'Novella', 'pdf_geometry': 'a5paper', 'pdf_fontsize': '11pt', 'pdf_linestretch': '1.5', 'docx_toc': False, 'epub_toc': True},
    'cerpen': {'label': 'Cerpen', 'pdf_geometry': 'a5paper', 'pdf_fontsize': '11pt', 'pdf_linestretch': '1.5', 'docx_toc': False, 'epub_toc': False},
    'naskah drama': {'label': 'Naskah Drama', 'pdf_geometry': 'a4paper', 'pdf_fontsize': '12pt', 'pdf_linestretch': '1.0', 'docx_toc': False, 'epub_toc': False},
    'skenario film': {'label': 'Skenario Film', 'pdf_geometry': 'a4paper', 'pdf_fontsize': '12pt', 'pdf_linestretch': '1.0', 'docx_toc': False, 'epub_toc': False, 'mono': True},
    'skenario sinetron': {'label': 'Skenario Sinetron', 'pdf_geometry': 'a4paper', 'pdf_fontsize': '12pt', 'pdf_linestretch': '1.0', 'docx_toc': False, 'epub_toc': False, 'mono': True},
    'fanfic': {'label': 'Fanfic', 'pdf_geometry': 'a5paper', 'pdf_fontsize': '11pt', 'pdf_linestretch': '1.5', 'docx_toc': False, 'epub_toc': True},
    'cerita bersambung': {'label': 'Cerita Bersambung', 'pdf_geometry': 'a5paper', 'pdf_fontsize': '11pt', 'pdf_linestretch': '1.5', 'docx_toc': False, 'epub_toc': True},
    'web novel': {'label': 'Web Novel', 'pdf_geometry': 'a5paper', 'pdf_fontsize': '11pt', 'pdf_linestretch': '1.5', 'docx_toc': False, 'epub_toc': True},
    'esai': {'label': 'Esai', 'pdf_geometry': 'a4paper', 'pdf_fontsize': '12pt', 'pdf_linestretch': '1.5', 'docx_toc': True, 'epub_toc': True},
    'artikel opini': {'label': 'Artikel Opini', 'pdf_geometry': 'a4paper', 'pdf_fontsize': '12pt', 'pdf_linestretch': '1.5', 'docx_toc': False, 'epub_toc': False},
    'blog': {'label': 'Blog', 'pdf_geometry': 'a4paper', 'pdf_fontsize': '11pt', 'pdf_linestretch': '1.5', 'docx_toc': False, 'epub_toc': False},
    'memoir': {'label': 'Memoir', 'pdf_geometry': 'a5paper', 'pdf_fontsize': '11pt', 'pdf_linestretch': '1.5', 'docx_toc': True, 'epub_toc': True},
    'biografi': {'label': 'Biografi', 'pdf_geometry': 'a5paper', 'pdf_fontsize': '11pt', 'pdf_linestretch': '1.5', 'docx_toc': True, 'epub_toc': True},
    'buku non-fiksi': {'label': 'Buku Non-Fiksi', 'pdf_geometry': 'a5paper', 'pdf_fontsize': '11pt', 'pdf_linestretch': '1.5', 'docx_toc': True, 'epub_toc': True},
    'buku pengembangan diri': {'label': 'Buku Pengembangan Diri', 'pdf_geometry': 'a5paper', 'pdf_fontsize': '11pt', 'pdf_linestretch': '1.5', 'docx_toc': True, 'epub_toc': True},
    'buku motivasi': {'label': 'Buku Motivasi', 'pdf_geometry': 'a5paper', 'pdf_fontsize': '11pt', 'pdf_linestretch': '1.5', 'docx_toc': True, 'epub_toc': True},
    'cerita pribadi': {'label': 'Cerita Pribadi', 'pdf_geometry': 'a5paper', 'pdf_fontsize': '11pt', 'pdf_linestretch': '1.5', 'docx_toc': False, 'epub_toc': False},
    'diary': {'label': 'Diary', 'pdf_geometry': 'a5paper', 'pdf_fontsize': '11pt', 'pdf_linestretch': '1.5', 'docx_toc': False, 'epub_toc': False},
    'tulisan perjalanan': {'label': 'Tulisan Perjalanan', 'pdf_geometry': 'a5paper', 'pdf_fontsize': '11pt', 'pdf_linestretch': '1.5', 'docx_toc': True, 'epub_toc': True},
    'skripsi': {'label': 'Skripsi', 'pdf_geometry': 'a4paper', 'pdf_fontsize': '12pt', 'pdf_linestretch': '1.5', 'docx_toc': True, 'epub_toc': False},
    'tesis': {'label': 'Tesis', 'pdf_geometry': 'a4paper', 'pdf_fontsize': '12pt', 'pdf_linestretch': '1.5', 'docx_toc': True, 'epub_toc': False},
    'jurnal': {'label': 'Jurnal', 'pdf_geometry': 'a4paper', 'pdf_fontsize': '11pt', 'pdf_linestretch': '1.15', 'docx_toc': False, 'epub_toc': False},
    'makalah': {'label': 'Makalah', 'pdf_geometry': 'a4paper', 'pdf_fontsize': '12pt', 'pdf_linestretch': '1.5', 'docx_toc': True, 'epub_toc': False},
    'proposal': {'label': 'Proposal', 'pdf_geometry': 'a4paper', 'pdf_fontsize': '12pt', 'pdf_linestretch': '1.5', 'docx_toc': True, 'epub_toc': False},
    'laporan kerja': {'label': 'Laporan Kerja', 'pdf_geometry': 'a4paper', 'pdf_fontsize': '12pt', 'pdf_linestretch': '1.5', 'docx_toc': True, 'epub_toc': False},
    'surat resmi': {'label': 'Surat Resmi', 'pdf_geometry': 'a4paper', 'pdf_fontsize': '12pt', 'pdf_linestretch': '1.0', 'docx_toc': False, 'epub_toc': False},
    'email formal': {'label': 'Email Formal', 'pdf_geometry': 'a4paper', 'pdf_fontsize': '11pt', 'pdf_linestretch': '1.0', 'docx_toc': False, 'epub_toc': False},
    'puisi': {'label': 'Puisi', 'pdf_geometry': 'a5paper', 'pdf_fontsize': '12pt', 'pdf_linestretch': '1.5', 'docx_toc': False, 'epub_toc': False, 'preserve_lines': True},
    'lirik lagu': {'label': 'Lirik Lagu', 'pdf_geometry': 'a5paper', 'pdf_fontsize': '12pt', 'pdf_linestretch': '1.5', 'docx_toc': False, 'epub_toc': False, 'preserve_lines': True},
    'pantun': {'label': 'Pantun', 'pdf_geometry': 'a5paper', 'pdf_fontsize': '12pt', 'pdf_linestretch': '1.5', 'docx_toc': False, 'epub_toc': False, 'preserve_lines': True},
    'syair': {'label': 'Syair', 'pdf_geometry': 'a5paper', 'pdf_fontsize': '12pt', 'pdf_linestretch': '1.5', 'docx_toc': False, 'epub_toc': False, 'preserve_lines': True},
    'dokumen hukum': {'label': 'Dokumen Hukum', 'pdf_geometry': 'a4paper', 'pdf_fontsize': '12pt', 'pdf_linestretch': '1.5', 'docx_toc': True, 'epub_toc': False},
    'kontrak': {'label': 'Kontrak', 'pdf_geometry': 'a4paper', 'pdf_fontsize': '12pt', 'pdf_linestretch': '1.5', 'docx_toc': True, 'epub_toc': False},
    'peraturan': {'label': 'Peraturan', 'pdf_geometry': 'a4paper', 'pdf_fontsize': '12pt', 'pdf_linestretch': '1.5', 'docx_toc': True, 'epub_toc': False},
    'tulisan teknis': {'label': 'Tulisan Teknis', 'pdf_geometry': 'a4paper', 'pdf_fontsize': '11pt', 'pdf_linestretch': '1.15', 'docx_toc': True, 'epub_toc': True},
    'manual': {'label': 'Manual', 'pdf_geometry': 'a4paper', 'pdf_fontsize': '11pt', 'pdf_linestretch': '1.15', 'docx_toc': True, 'epub_toc': True},
    'dokumentasi kode': {'label': 'Dokumentasi Kode', 'pdf_geometry': 'a4paper', 'pdf_fontsize': '11pt', 'pdf_linestretch': '1.15', 'docx_toc': True, 'epub_toc': False},
}

def slugify(text):
    s = text.lower().strip()
    s = re.sub(r'[^a-z0-9]+', '-', s)
    return s.strip('-') or 'naskah-lengkap'

def natural_key(p):
    parts = re.split(r'(\d+)', p.name)
    return [int(x) if x.isdigit() else x.lower() for x in parts]

def collect_md_files(input_path):
    if input_path.is_file():
        return [input_path]
    files = [x for x in input_path.glob('*.md') if x.is_file()]
    files = [x for x in files if x.name.lower() not in ('readme.md',)]
    files.sort(key=natural_key)
    return files

def detect_type(text):
    lower = text.lower()
    if 'pasal' in lower and 'ayat' in lower:
        return 'dokumen hukum'
    if 'bab i' in lower and 'daftar pustaka' in lower:
        return 'skripsi'
    if 'kepada yth' in lower or 'dengan hormat' in lower:
        return 'surat resmi'
    if 'int.' in lower or 'ext.' in lower or 'cut to' in lower:
        return 'skenario film'
    if '```' in text:
        return 'dokumentasi kode'
    lines = text.splitlines()
    short = sum(1 for l in lines if 0 < len(l.strip()) < 40)
    if short > 10 and len(lines) > 15:
        return 'puisi'
    quoted = ''.join(re.findall(r'"[^"]*"', text))
    if len(quoted) / max(1, len(text)) > 0.2:
        return 'cerpen' if len(text) < 20000 else 'novel'
    return 'artikel opini' if 'menurut saya' in lower else 'esai'

def run_pandoc(input_path, output_path, fmt, profile, title, author):
    cmd = ['pandoc', str(input_path), '-o', str(output_path)]
    if title:
        cmd += ['--metadata', f'title={title}']
    if author:
        cmd += ['--metadata', f'author={author}']
    if fmt == 'pdf':
        cmd += ['--pdf-engine=xelatex', '-V', f"geometry:{profile['pdf_geometry']}", '-V', f"fontsize={profile['pdf_fontsize']}", '-V', f"linestretch={profile['pdf_linestretch']}"]
        if profile.get('mono'):
            cmd += ['-V', 'monofont=DejaVu Sans Mono', '-V', 'mainfont=DejaVu Sans Mono']
        if profile.get('preserve_lines'):
            cmd += ['-V', 'header-includes=\\setlength{\\parskip}{0pt}']
    if fmt == 'docx' and profile.get('docx_toc'):
        cmd += ['--toc']
    if fmt == 'epub' and profile.get('epub_toc'):
        cmd += ['--toc']
    print(' '.join(cmd))
    res = subprocess.run(cmd, capture_output=True, text=True)
    if res.returncode != 0:
        print(res.stderr[:2000])
        return False
    return True

def export_one(inp, outdir, fmts, profile, title, author, dry_run, stem_override=None):
    stem = stem_override or inp.stem
    ok = True
    for fmt in fmts:
        out = outdir / f"{stem}.{fmt}"
        if dry_run:
            print(f'[dry-run] {inp} -> {out} ({fmt})')
            continue
        if not run_pandoc(inp, out, fmt, profile, title, author):
            print(f'Gagal ekspor {fmt} untuk {inp.name}')
            ok = False
        else:
            print(f'OK: {out}')
    return ok

def main():
    ap = argparse.ArgumentParser(description='Export tulisan markdown ke DOCX / PDF / EPUB - satu file atau satu folder')
    ap.add_argument('--input', required=False, help='File .md atau folder berisi .md')
    ap.add_argument('--type', default='auto', help='Jenis tulisan atau auto')
    ap.add_argument('--format', default='all', help='docx, pdf, epub, atau all')
    ap.add_argument('--output', default='output', help='Folder output')
    ap.add_argument('--title', default='', help='Judul buku / naskah')
    ap.add_argument('--author', default='', help='Penulis')
    ap.add_argument('--merge', action='store_true', help='Gabung semua file di folder jadi satu buku')
    ap.add_argument('--list-types', action='store_true')
    ap.add_argument('--dry-run', action='store_true')
    args = ap.parse_args()
    if args.list_types:
        for k in sorted(PROFILES.keys()):
            print(f"- {k} -> {PROFILES[k]['label']} | PDF {PROFILES[k]['pdf_geometry']} {PROFILES[k]['pdf_fontsize']} spasi {PROFILES[k]['pdf_linestretch']}")
        return 0
    if not args.input:
        ap.error('--input wajib kecuali --list-types')
    inp = pathlib.Path(args.input)
    if not inp.exists():
        print(f'Input tidak ada: {inp}')
        return 1
    files = collect_md_files(inp)
    if not files:
        print(f'Tidak ada file .md di {inp}')
        return 1
    print(f'Ditemukan {len(files)} file:')
    for f in files:
        print(f'  - {f.name}')
    # Resolve type
    typ = args.type.lower().strip()
    if typ == 'auto':
        joined = '\n'.join([f.read_text(encoding='utf-8', errors='ignore')[:2000] for f in files[:3]])
        typ = detect_type(joined)
        print(f'Deteksi otomatis: {typ}. Konfirmasi: ini {typ}, benar? (gunakan --type untuk mengunci jika salah)')
    if typ not in PROFILES:
        print(f'Type tidak dikenal: {typ}. Pakai --list-types')
        return 1
    profile = PROFILES[typ]
    print(f'Type terkunci: {typ} ({profile["label"]}) | PDF {profile["pdf_geometry"]} {profile["pdf_fontsize"]} spasi {profile["pdf_linestretch"]}')
    fmts = ['docx','pdf','epub'] if args.format == 'all' else [x.strip() for x in args.format.split(',')]
    outdir = pathlib.Path(args.output)
    outdir.mkdir(parents=True, exist_ok=True)
    if not shutil.which('pandoc') and not args.dry_run:
        print('Pandoc belum terpasang. Di Termux: pkg install pandoc')
        return 1
    # Folder + merge = satu buku
    if inp.is_dir() and args.merge:
        title = args.title or inp.name.replace('-',' ').replace('_',' ').title()
        stem = slugify(title) if args.title else f"{slugify(inp.name)}-lengkap"
        combined = outdir / f"{stem}.md"
        parts = []
        if args.title:
            parts.append(f"# {args.title}\n")
            if args.author:
                parts.append(f"Oleh: {args.author}\n")
        for i, f in enumerate(files):
            txt = f.read_text(encoding='utf-8')
            parts.append(txt.strip())
            if i < len(files)-1:
                parts.append('\n\n\\newpage\n\n')
        if args.dry_run:
            print(f'[dry-run] Gabung {len(files)} file -> {combined} -> {stem}.{{docx,pdf,epub}}')
            print(f'[dry-run] Judul: {title}')
            return 0
        combined.write_text('\n\n'.join(parts), encoding='utf-8')
        print(f'Digabung: {combined} ({len(files)} bab)')
        ok = export_one(combined, outdir, fmts, profile, title, args.author, False, stem_override=stem)
        if ok:
            print(f'Selesai. Satu buku di folder: {outdir}/')
        return 0 if ok else 1
    # Folder tanpa merge = batch per bab
    if inp.is_dir() and not args.merge:
        print(f'Mode batch: ekspor {len(files)} bab satu per satu (tanpa gabung). Pakai --merge untuk jadi satu buku.')
        all_ok = True
        for f in files:
            # Judul per bab: pakai judul file, bukan judul buku
            ok = export_one(f, outdir, fmts, profile, '', args.author, args.dry_run)
            all_ok = all_ok and ok
        if all_ok:
            print(f'Selesai batch. {len(files)} bab di folder: {outdir}/')
        return 0 if all_ok else 1
    # Satu file
    f = files[0]
    ok = export_one(f, outdir, fmts, profile, args.title, args.author, args.dry_run)
    if ok and not args.dry_run:
        print(f'Selesai. File di folder: {outdir}/')
    return 0 if ok else 1

if __name__ == '__main__':
    sys.exit(main())
