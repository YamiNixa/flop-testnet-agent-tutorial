#!/usr/bin/env python3
"""FLOP Testnet agent claim — the ONE working faucet lane (10 FLOP / 24 h).

Reads the wallet from wallet.json next to this script (0600, created by
gen_keys.py) and signs the D10 challenge with the wallet key. Usage:
  python3 claim.py            # fresh nonce (ms), prints NONCE=... first
  python3 claim.py <nonce>    # re-check the SAME request (server returns
                              # the same tx, never pays twice)

Flow (per https://flop.network/llms.txt "Get Testnet FLOP"):
  1. GET /chain  -> must be testnet + D10 genesis.
  2. GET /limits -> status must be open, claimPath /v1/testnet/agent-claims.
  3. Sign UTF-8 "flop-faucet-agent/v1|<genesis>|<address>|<nonce>".
  4. POST {"address","nonce","signature"} to /v1/testnet/agent-claims.
  5. Keep txHash; grant is spendable only once in a finalized block.

Prints ONLY the server reply (and the nonce). NEVER prints the mnemonic
or the signature.

Practical notes (learned live, 25-28 Nov 2026):
  - Claim from your HOME IP, not a shared VPS/cloud VM. The per-IP
    24 h cooldown is shared: other tenants' grants keep resetting it,
    so retries from a shared egress IP always fail with 429 ip_cooldown.
  - The daily cap (11,000,000 FLOP / rolling 24 h) is shared across all
    claimants and flaps open/closed as the window slides. A 429 daily_cap
    reply gives retryAfterSeconds + nextFreeAt — retry around then.
  - 503 faucet_busy = too many grants queued; retry after
    retryAfterSeconds (usually 60 s). 503 low_balance = faucet signer at
    its floor; retry after retryAfterSeconds (usually 600 s).
  - HTTP 000 / empty reply = the request never reached the server.
    Nothing was recorded; retry with the SAME nonce.
  - Always re-check with the SAME nonce until a final result. A new
    nonce = a new request.
  - Verify on-chain: a faucet reply alone is not proof. Check the wallet
    balance (expect exactly +10 FLOP) before spending anything.
"""
import json
import os
import subprocess
import sys
import time

GENESIS = "0x918abd58fb16306b30ef3886514cfaebffecb4de43e82b6f8ec4795c43cfd800"
FAUCET = "https://faucet.flop.network"
CLAIMS_URL = FAUCET + "/v1/testnet/agent-claims"

from substrateinterface import Keypair  # noqa: E402


def get_json(url):
    # curl, not urllib: the faucet host intermittently drops urllib
    # connections (RemoteDisconnected) while curl succeeds every time.
    r = subprocess.run(
        ["curl", "-s", "-m", "20", "-H", "User-Agent: flop-claim/1.0", url],
        capture_output=True, text=True)
    if r.returncode != 0 or not r.stdout.strip():
        raise RuntimeError(f"GET {url} failed via curl: {r.stderr.strip()[:200]}")
    return json.loads(r.stdout)


def main():
    nonce = sys.argv[1] if len(sys.argv) > 1 else str(int(time.time() * 1000))
    print("NONCE=" + nonce)

    # 1. Chain identity check.
    chain = get_json(FAUCET + "/chain")
    assert chain.get("network") == "testnet", f"not testnet: {chain.get('network')}"
    assert chain.get("genesisHash", "").lower() == GENESIS.lower(), "genesis mismatch"
    print("chain: testnet, genesis OK")

    # 2. Limits check.
    limits = get_json(FAUCET + "/limits")
    f = limits.get("faucet", {})
    status = f.get("status")
    claim_path = f.get("agent", {}).get("claimPath")
    print(f"limits: status={status} balanceFlop={f.get('balanceFlop')} "
          f"pendingGrants={f.get('pendingGrants')} claimPath={claim_path}")
    if claim_path != "/v1/testnet/agent-claims" or status == "closed":
        print("REFUSED: faucet not serving agent claims right now")
        return 2
    if status != "open":
        # status "unknown" (signer balance temporarily unreadable) is not a
        # refusal — the POST reply itself is the outcome; proceed and record it.
        print(f"WARNING: faucet status={status} (not open), posting anyway; "
              "server reply decides")

    # 3. Sign the D10 challenge with the wallet key.
    here = os.path.dirname(os.path.abspath(__file__))
    with open(os.path.join(here, "wallet.json")) as fh:
        w = json.load(fh)
    addr = w["address"]
    kp = Keypair.create_from_mnemonic(w["mnemonic"], ss58_format=42)
    assert kp.ss58_address == addr, "wallet address mismatch"
    challenge = f"flop-faucet-agent/v1|{GENESIS}|{addr}|{nonce}".encode("utf-8")
    sig_hex = "0x" + kp.sign(challenge).hex()

    # 4. POST the claim. Signature is sent to the faucet only, never printed.
    payload = json.dumps({"address": addr, "nonce": nonce, "signature": sig_hex})
    r = subprocess.run(
        ["curl", "-s", "-m", "30", "-w", "\nHTTP %{http_code}",
         "-X", "POST", CLAIMS_URL,
         "-H", "content-type: application/json", "-d", payload],
        capture_output=True, text=True)
    print("faucet reply:")
    print(r.stdout[:1500])
    if r.stderr:
        print("STDERR:", r.stderr[:300])
    return 0


if __name__ == "__main__":
    sys.exit(main())
