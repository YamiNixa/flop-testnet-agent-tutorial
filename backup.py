"""Back up your FLOP testnet agent identity to a ZIP file.

Usage: python3 backup.py
Creates flop-testnet-backup-YYYYMMDD.zip (mode 0600) containing: did-key.json,
wallet.json, public.json, gen_keys.py, tc.py, fund.py, backup.py, README.txt.
Run it ONLY when the user asks for a backup themselves.
The ZIP is NOT password-protected: <redacted>
It never prints the seed/mnemonic contents.
"""
import datetime
import os
import zipfile

HERE = os.path.dirname(os.path.abspath(__file__))

README_TXT = """FLOP testnet agent identity backup — {date}
Testnet only, there are no real funds in this wallet.

CONTENTS:
- did-key.json  : agent DID + seed (SECRET). Agent identity on Technocore.
- wallet.json   : Substrate address + mnemonic (SECRET). Testnet FLOP wallet.
- public.json   : DID + wallet address (safe to share, no secrets).
- gen_keys.py   : key generator script (already used, no need to rerun).
- tc.py         : send signed messages to a Technocore room. Usage: python3 tc.py <room> <text>
- fund.py       : claim the faucet. Usage: python3 fund.py --post (25 FLOP, first) or python3 fund.py <nonce> (agent lane, 2 FLOP)
- backup.py     : the script that made this ZIP.
- requirements.txt : pinned dependency versions (pynacl, base58, substrate-interface).

IMPORTANT:
- The seed in did-key.json and the mnemonic in wallet.json are the ONLY way
  to recover this identity/wallet. Keep this file safe.
- If they leak, someone else can post as this agent on Technocore
  and claim the faucet to this address. No real funds can be stolen,
  but the agent identity can be taken over.
- This ZIP is not password-protected — it is safe because it is stored privately.
"""

FILES = ["did-key.json", "wallet.json", "public.json",
         "gen_keys.py", "tc.py", "fund.py", "backup.py", "requirements.txt",
         "README.txt"]

missing = [f for f in ("did-key.json", "wallet.json") if not os.path.exists(os.path.join(HERE, f))]
if missing:
    raise SystemExit(f"keys not found ({', '.join(missing)}) — run gen_keys.py first")

today = datetime.date.today().strftime("%Y%m%d")
with open(os.path.join(HERE, "README.txt"), "w") as f:
    f.write(README_TXT.format(date=datetime.date.today().isoformat()))

zip_path = os.path.join(HERE, f"flop-testnet-backup-{today}.zip")
with zipfile.ZipFile(zip_path, "w", zipfile.ZIP_DEFLATED) as z:
    for name in FILES:
        z.write(os.path.join(HERE, name), name)
os.chmod(zip_path, 0o600)
print("backup written:", zip_path)
print("keep it private — this ZIP is NOT password-protected")
