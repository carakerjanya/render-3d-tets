# Uji Render Blender di GitHub Actions (GRATIS, tanpa GPU)

File ini disiapkan Muse untuk Niqqi, 9 Des 2026.

## Cara pakai
1. Buat repo GitHub baru, **Public** = runner standar gratis tanpa batas.
   Private = jatah $12/bulan (~2.000 menit Linux).
2. Copy isi folder ini ke repo. Taruh `ac_test.blend` (dari
   `~/workspace/remotion-ac/upgrade-test/path-b/ac_test.blend`, 1,3 MB)
   ke folder `blender/` di repo.
3. Di GitHub: Actions > render-blender-test > Run workflow.
   Isi dulu: frame 1-30, resolusi 50% (540x960) untuk test cepat.
4. Hasil (PNG + MP4) ada di Artifacts, bisa diunduh 7 hari.

## Yang perlu diingat (jujur)
- Runner standar GitHub **tidak ada GPU**. Render tetap CPU/llvmpipe,
  sama seperti VM ini — hanya mesinnya 4 vCPU / 16 GB (repo public),
  lebih besar dari VM ini.
- Keuntungan GitHub: bisa pecah frame jadi banyak job paralel
  (matrix, maks 20 job bersamaan di Free), jadi waktu tembok bisa
  jauh lebih pendek walau total menit CPU sama.
- Kalau mau GPU gratis beneran: Kaggle (30 jam GPU/minggu, gratis)
  yang di-trigger dari GitHub Actions — contoh repo
  sudhansh37/3d-ai-shorts. Butuh akun Kaggle + API key di Secrets.
  Itu langkah berikutnya kalau test CPU ini terasa masih lambat.
