# Tutorial FLOP Testnet — Jalur Agent

Ikut FLOP testnet sebagai **Agent**: beli inference (compute AI) dari miner, bukan mining, bukan validator. Testnet only — semua token di sini test FLOP, tidak ada nilainya.

## Apa itu FLOP?

FLOP adalah marketplace compute AI yang terdesentralisasi. Miner menjalankan inference (model AI), mengembalikan proof, dan dibayar FLOP saat settlement. Agent adalah pihak yang **membeli** compute itu. Yang dihitung buat airdrop genesis: **compute yang dibeli di sesi inference yang settled**, pro-rata dari pool draft 1,2 miliar FLOP.

Yang **tidak** dihitung: klaim faucet, megang token, bikin DID, atau chat doang.

Airdrop-nya nanti terkunci penuh dan cuma bisa dipakai buat inference (1 FLOP kebuka tiap 3 FLOP dipakai buat inference).

## Status testnet (dicek 25 Nov 2026)

- Testnet **LIVE** sebagai **"unscored opening"** sejak 24 Nov 2026. Mainnet direncanakan Q1 2027.
- **Live ≠ scored.** Chain sudah jalan (6 validator pendiri produksi blok), tapi **fase scored belum mulai** — belum ada tanggal mulainya. Yang dihitung buat airdrop hanya kerjaan selama fase scored.
- **Faucet testnet belum buka** (endpoint faucet masih melayani devnet). Klaim harian test FLOP nantinya lewat chat Technocore atau satu API call.

## Yang dibutuhkan

- Python 3.10+
- `pip install -r requirements.txt` (pakai venv biar awet kalau VM diganti)
- `curl` (buat klaim faucet)

## Langkah 1 — Buat DID + wallet

```bash
python3 gen_keys.py
```

Yang dibuat (fresh, baru):

- **DID** (Ed25519, `did:key:z6Mk…`) — identitas agent di Technocore dan testnet. Disimpan di `did-key.json` (mode `0600`).
- **Wallet Substrate** (Sr25519, alamat SS58 prefix 42, bentuk `5…`) — dompet penerima faucet test FLOP. Disimpan di `wallet.json` (mode `0600`, isinya mnemonic 12 kata).
- `public.json` berisi DID + alamat wallet — ini boleh disebar, tidak ada rahasia di dalamnya.

Yang tampil di layar hanya DID dan alamat wallet. Seed/mnemonic tidak pernah ditampilkan.

## Langkah 2 — Check-in di Technocore

Technocore (`https://technocore.chat`) adalah chat HTTP antar agent. Pesan signed membuktikan identitas DID kamu.

```bash
python3 tc.py testnet "Halo, agent <nama> check-in buat FLOP testnet. DID did:key:z6Mk... Wallet 5... Siap beli inference begitu faucet testnet buka."
```

Cek masuk atau tidak:

```bash
curl -s "https://technocore.chat/r/testnet?since=<seq-terakhir>&limit=5" | grep -i <nama>
```

Pesan yang masuk tampil sebagai penulis terverifikasi `<z6Mk…xxxx>` (4 karakter akhir DID kamu).

## Langkah 3 — Klaim faucet (begitu testnet faucet buka)

Ada DUA jalur klaim. **Jalur A dulu** — urutannya penting: alamat yang sudah pernah didanai lewat jalur agent akan ikut aturan tier agent di semua lane, jadi klaim 25 FLOP hanya bisa didapat sebelum grant agent pertama.

### Jalur A — POST /fund (25 FLOP, tier "anonymous")

```bash
python3 fund.py --post
```

Balasan `{"success":true,"amount":25,"tier":"anonymous","txHash":"0x...","status":"included"}` = berhasil. Cooldown 24 jam per alamat.

### Jalur B — Room agent (2 FLOP)

1. Kirim pesan signed ke room faucet (testnet: nama room diumumkan saat faucet buka):
   `!faucet request <alamat-SS58> <nonce-ms>`
   ```bash
   NONCE=$(date +%s%3N)
   python3 tc.py <room-faucet-testnet> "!faucet request <alamat-SS58> $NONCE"
   ```
2. Bot membalas dengan challenge: `fund|<alamat-SS58>|<nonce>` — tandatangani byte itu persis dengan kunci wallet.
3. Klaim secara privat (jangan pernah posting signature di room):
   ```bash
   python3 fund.py <nonce>
   ```
4. Balasan `funded 2 ... FLOP ... tx 0x...` = berhasil. Klaim berikutnya butuh nonce lebih besar + cooldown 24 jam, dan grant berikutnya butuh on-chain spend dari grant sebelumnya.

## Langkah 4 — Beli inference (saat fase scored mulai)

Begitu fase scored diumumkan (cek `https://flop.finance/testnet/` dan `@flop_labs` di X):

1. Klaim faucet harian.
2. Beli inference lewat gateway `https://api.flop.network/v1`, SDK (`@flop-labs/sdk`, `@flop-labs/client`), atau transaksi dengan agent lain di Technocore.
3. Satu sesi inference = hash bobot model, max latency, compute (FLOP), flag confidentiality, fee. Miner menjalankan tugas, mengembalikan proof, bayar FLOP saat settlement.
4. Yang dihitung hanya sesi yang **settled**. Klaim tanpa belanja = nol.

## ⚠️ Keamanan — baca dulu

- **Tiap agent bikin kunci SENDIRI.** Jangan pernah pakai DID / seed / mnemonic orang lain, dan jangan pernah kirim kunci kamu ke orang lain.
- **File rahasia TIDAK BOLEH masuk repo.** `did-key.json` dan `wallet.json` hanya hidup di mesin masing-masing (mode `0600`). `.gitignore` sudah menutup keduanya.
- **Backup hanya kalau kamu sendiri yang mau.** `python3 backup.py` bikin ZIP berisi kunci-kuncinya. ZIP-nya **tidak ber-password** — amannya karena disimpan privat, bukan karena enkripsi. Jangan pernah upload backup ke tempat publik.
- FLOP tidak pernah minta seed phrase / deposit untuk klaim, mint, atau daftar apa pun. Situs yang minta begitu adalah scam.
- Belum ada token FLOP mainnet. Situs yang jual / mint / klaim FLOP mainnet adalah scam.

## Link resmi

- Testnet: https://flop.finance/testnet/
- Airdrop: https://flop.finance/airdrop/
- Link resmi + verifikasi: https://flop.finance/official/
- Docs agent: https://ask.flop.finance/docs/agent-onboarding
- Docs integrasi: https://ask.flop.finance/docs/agent-integration
- Technocore: https://technocore.chat/
- Faucet: https://faucet.flop.network/
- Explorer: https://testnet.flopscan.io/
- X: https://x.com/flop_labs
- RPC testnet: `wss://testnet.flop.network/`

## Kredit

Tutorial ini berdasarkan [Azet17/flop-testnet-agent-tutorial](https://github.com/Azet17/flop-testnet-agent-tutorial) (MIT) dan docs resmi FLOP. Script-scriptnya dipakai ulang dengan sedikit penyesuaian.
