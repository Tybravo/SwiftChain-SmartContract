#!/usr/bin/env python3

# ============================================================
# SwiftChain - GitHub [Doc] Issues Generator (Python Version)
# Documentation Issues: 20 Issues (Batch 02)
# Coverage: Phase 1 (Escrow/Foundation), Phase 2 (Logistics
#           Expansion), Phase 3 (Cross-Border & Settlement)
# Overlap-free vs create-swift-smart-contract-issues01.py
# ============================================================
# ⚠️  SECURITY: Never hardcode your token.
# Before running, export your token in Git Bash/PowerShell:
#     export GITHUB_TOKEN="your-github-token"
# Then run:
#     python ./scripts/initialize/create-swift-smart-contract-issues02.py
# ============================================================

import os
import sys
import json
import time
import ssl
import urllib.request
import urllib.error

# ── Configuration ─────────────────────────────────────────────
TOKEN = os.environ.get("GITHUB_TOKEN")
REPO  = "SwiftChainn/SwiftChain-SmartContract"
API_URL = f"https://api.github.com/repos/{REPO}/issues"

# ── Pre-flight Check ──────────────────────────────────────────
if not TOKEN:
    print("❌ ERROR: GITHUB_TOKEN environment variable not set.")
    print("   Run: export GITHUB_TOKEN='your-github-token'")
    sys.exit(1)

print("✅ Pre-flight checks passed.")
print(f"📦 Target Repo: {REPO}")
print("🚀 Starting issue creation...\n")

# ── Helper Function ───────────────────────────────────────────
def create_issue(title, body, labels):
    print(f"\n🆕 Creating: {title}")

    payload = json.dumps({
        "title": title,
        "body": body,
        "labels": [l.strip() for l in labels.split(",")]
    }).encode("utf-8")

    req = urllib.request.Request(
        API_URL,
        data=payload,
        headers={
            "Authorization": f"Bearer {TOKEN}",
            "Accept": "application/vnd.github.v3+json",
            "Content-Type": "application/json",
            "User-Agent": "SwiftChain-Issue-Creator"
        },
        method="POST"
    )

    # Bypass Windows SSL certificate verification issues
    ctx = ssl.create_default_context()
    ctx.check_hostname = False
    ctx.verify_mode = ssl.CERT_NONE

    for attempt in range(1, 4):
        try:
            with urllib.request.urlopen(req, timeout=30, context=ctx) as response:
                result = json.loads(response.read().decode("utf-8"))
                print(f"✅ SUCCESS: {result.get('html_url')}")
                break
        except urllib.error.HTTPError as e:
            error_body = e.read().decode("utf-8")
            print(f"❌ FAILED (HTTP {e.code}): {error_body}")
            break
        except Exception as e:
            print(f"⚠️  Attempt {attempt}/3 failed: {str(e)}")
            if attempt < 3:
                print(f"   Retrying in 5 seconds...")
                time.sleep(5)
            else:
                print(f"❌ ERROR: All 3 attempts failed for this issue.")

    # ⏱ Rate-limit buffer
    time.sleep(1)

def build_body(description, goal, reqs, branch, target_dir):
    return f"""## 📁 Implementation Directory
Contributors should work within this directory (create `.md` documentation files here):
`{target_dir}`

## 🎯 Goal
{goal}

## #\tDescription
{description}

## 📋 Requirements
{reqs}

## 🔧 Technical Scope
- Documentation (Markdown)
- Rust / Soroban Smart Contract references
- Architecture Reference: [Smart Contract Architecture Docs](https://github.com/SwiftChainn/SwiftChain-SmartContract/blob/main/docs/architecture/smart-contract-architecture.md)

## 🌿 Branch
- Fork the repository
- Branch: `git checkout -b {branch}`

## ✅ Acceptance Criteria
- Documentation follows existing `docs/` conventions and structure
- All referenced functions, structs, and events exist in the contract source under `contracts/`
- Clear, contributor-friendly, and technically accurate content
- No hardcoded secrets, tokens, or sensitive values

## 📌 PR Requirements
- Open a Pull Request against the `main` branch
- Reference this issue in the PR description (e.g., `Closes #<issue-number>`)
- Keep the diff scoped to the documented contract/directory
- Update the relevant `docs/` file(s) under the Implementation Directory"""

ISSUES = [
    # ============================================================
    # PHASE 1 — ESCROW MVP & SHARED FOUNDATION (7 issues)
    # ============================================================

    (
        "[Doc] DeliveryId Newtype Wrapper in shared_types",
        "Document the `DeliveryId` newtype wrapper in `shared_types`: its `new()`/`value()` constructors, the three `From` impls (`u64 → DeliveryId`, `DeliveryId → u64`), and the two `PartialEq<u64>` impls that allow direct comparison like `delivery_id == 42`. Explain the type-safety rationale over raw `u64` and its use as a storage-key component and cross-contract argument.",
        "Create a technical doc explaining the `DeliveryId` wrapper and its conversion impls in `contracts/shared_types/lib.rs`.",
        "- Cover `DeliveryId::new`, `value`, all `From` impls and the equality impls\n- Explain why a newtype beats a raw `u64`\n- Document usage as storage-key component and cross-contract argument\n- Reference the consuming contracts and tests",
        "doc-delivery-id-wrapper",
        "docs/shared_types/delivery-id"
    ),
    (
        "[Doc] PartyAddresses Structural Grouping",
        "Document the `PartyAddresses` struct (`sender`, `driver`, `recipient`) in `shared_types`: its grouping purpose, why it exists alongside `DeliveryRecord`, and which contracts consume it.",
        "Create a technical doc for the `PartyAddresses` type in `contracts/shared_types/lib.rs`.",
        "- Cover every field and its meaning\n- Explain the grouping rationale vs `DeliveryRecord`\n- List which contracts/read-paths consume it\n- Include serialization notes (`#[contracttype]`)",
        "doc-party-addresses",
        "docs/shared_types/party-addresses"
    ),
    (
        "[Doc] DeliveryStatus and EscrowStatus Correlation Map",
        "Create the `DeliveryStatus` ↔ `EscrowStatus` correlation map: how the delivery state machine (`Pending|Active|InTransit|Delivered|Disputed|Cancelled`) aligns with the escrow lifecycle (`Locked|Paused|Released|Refunded`). Include the expected pairing table (e.g., `InTransit` ↔ `Locked`, `Delivered` ↔ `Released`, `Disputed` ↔ `Paused`) and edge cases where the two can diverge.",
        "Produce a state-correlation reference mapping the delivery lifecycle to the escrow lifecycle.",
        "- Provide a pairing table for all delivery and escrow states\n- Document expected alignments per lifecycle stage\n- Explain divergence edge cases\n- Reference the state-machine validation in `delivery_contract`",
        "doc-status-correlation",
        "docs/shared_types/status-correlation"
    ),
    (
        "[Doc] escrow get_status Placeholder and Stub Analysis",
        "Document `escrow_contract.get_status`, which currently returns a **hardcoded `DeliveryStatus::Pending` placeholder** regardless of the escrow's real state. Flag it as a stub/known limitation, describe the current signature and return contract, and note what a correct implementation should return.",
        "Write an analysis doc of the `get_status` placeholder in `contracts/escrow_contract/lib.rs`.",
        "- Document the current hardcoded `Pending` return\n- Flag this as a stub with a clear limitation note\n- Define the intended return contract\n- Note implications for off-chain consumers",
        "doc-get-status-stub",
        "docs/escrow_contract/get-status-stub"
    ),
    (
        "[Doc] Escrow Fee Arithmetic Helper (calculate_fee)",
        "Document the escrow **fee-arithmetic helper** `calculate_fee(amount, platform_fee_bps)` — the `saturating_mul` / division-by-10_000 basis-point math, the `new_fee_bps > 1000` (10%) cap on `update_platform_fee`, and how the same math is reused in `release_escrow`, `resolve_dispute` (pay-driver), and `resolve_dispute_split`.",
        "Document the fee-calculation helper and its reuse across escrow payout paths.",
        "- Cover the bps math (`saturating_mul`, `/ 10_000`)\n- Document the 1000-bps cap on `update_platform_fee`\n- Map every call site (release, resolve, split)\n- Note overflow/rounding behavior",
        "doc-fee-arithmetic",
        "docs/escrow_contract/fee-arithmetic"
    ),
    (
        "[Doc] Escrow payout_driver Routing Helper",
        "Document the internal `payout_driver` helper in `escrow_contract` — the routing decision on release: querying `get_driver_preference` on the settlement contract, deciding between `execute_settlement_swap` (preferred asset ≠ escrow token) and a direct `token.transfer`, and why it returns early after a swap to avoid double-paying.",
        "Document the `payout_driver` routing helper and its settlement interaction.",
        "- Cover the preference query via `get_driver_preference`\n- Document the swap-vs-transfer decision branch\n- Explain the early return after a successful swap\n- Note behavior when no settlement contract is set",
        "doc-payout-driver",
        "docs/escrow_contract/payout-driver"
    ),
    (
        "[Doc] Temporal Option-Field Lifecycle on Records",
        "Document the temporal Option-field lifecycle on `DeliveryRecord` and `EscrowRecord`: which function sets each field and when — `delivered_at`/`transit_started_at` (set by `confirm_delivery`/`mark_in_transit`), `disputed_by`/`disputed_at` (set by `raise_dispute`, plus `disputed_at` by the permissionless `freeze_funds`). Explain `created_at` always uses `env.ledger().timestamp()`, the `None → Some` transition points, and how the indexer should interpret unresolved vs resolved fields.",
        "Produce a field-lifecycle reference for all Option timestamp fields on the core records.",
        "- Enumerate every Option field on `DeliveryRecord` and `EscrowRecord`\n- Map each field to its setting function and state\n- Explain ledger-timestamp usage\n- Document indexer interpretation of `None` vs `Some`",
        "doc-option-fields-lifecycle",
        "docs/shared_types/option-fields-lifecycle"
    ),

    # ============================================================
    # PHASE 2 — LOGISTICS EXPANSION (9 issues)
    # ============================================================

    (
        "[Doc] Delivery-Side Driver Profile Auto-Creation",
        "Document the delivery-side driver-profile auto-creation in `confirm_delivery`: how the delivery contract creates/loads a `DriverProfile`, increments `deliveries_completed += 1` and `reputation_score += 1` on every confirmed delivery, and refreshes TTL — including the divergence that this local score starts at **0** while the identity contract seeds new drivers at **50**.",
        "Document the side-effect profile mutation inside `confirm_delivery`.",
        "- Cover profile create/load behavior in `confirm_delivery`\n- Document `deliveries_completed += 1` and `reputation_score += 1`\n- Explain the 0-vs-50 base-score divergence with the identity contract\n- Note TTL refresh on the driver key",
        "doc-driver-profile-auto-create",
        "docs/delivery_contract/driver-profile-auto-create"
    ),
    (
        "[Doc] Delivery Query Function Fallback Divergence",
        "Document the differing read-function fallback semantics in the delivery contract: `get_delivery` panics with `DeliveryNotFound`, while `get_driver_profile` returns a synthesized zero-default `DriverProfile` when absent. Explain the rationale and API-contract implications for the indexer.",
        "Document the panic-vs-default asymmetry of the delivery read functions.",
        "- Cover `get_delivery` panic behavior\n- Cover `get_driver_profile` zero-default synthesis\n- Explain the design rationale for the asymmetry\n- Document indexer-facing consequences",
        "doc-query-fallback-divergence",
        "docs/delivery_contract/query-fallback"
    ),
    (
        "[Doc] Escrow raise_dispute vs freeze_funds Auth Asymmetry",
        "Document the auth asymmetry between `escrow_contract.raise_dispute` (requires sender/recipient auth + `Locked` state) and `escrow_contract.freeze_funds` (no auth — permissionless, idempotent `Locked → Paused` only). Explain why `freeze_funds` is intentionally unauthenticated for the dispute contract, and the security boundary this creates.",
        "Write a security-analysis doc contrasting the two escrow dispute entry points.",
        "- Cover `raise_dispute` auth + state requirements\n- Cover `freeze_funds` permissionless, idempotent behavior\n- Explain the security boundary and rationale\n- Document misuse risks and mitigations",
        "doc-dispute-auth-asymmetry",
        "docs/escrow_contract/dispute-auth-asymmetry"
    ),
    (
        "[Doc] DisputeStatus Lifecycle and Transitions",
        "Document the `DisputeStatus` lifecycle in the dispute contract: `Open → ResolvedRefund | ResolvedPayout | Split`, which admin functions drive each transition, the guards requiring `Open` before resolution, and where the escrow is invoked at each outcome.",
        "Produce the dispute-status state-machine reference.",
        "- Enumerate `DisputeStatus` variants\n- Map each transition to its admin resolve function\n- Document the Open-only guard\n- Explain the escrow invocation per outcome",
        "doc-dispute-status-lifecycle",
        "docs/dispute_resolution_contract/dispute-status-lifecycle"
    ),
    (
        "[Doc] Dispute Identity Reputation Contract Linkage",
        "Document `set_identity_reputation_contract` / `get_identity_reputation_contract` in the dispute contract — the admin-only linkage enabling the reputation-penalty cross-contract call, why it's separately configurable after `init`, and the `NotInitialized` panic on read-before-set.",
        "Document the dispute→identity contract-linkage configuration.",
        "- Cover the setter/getter and admin auth\n- Explain when the reputation call is triggered\n- Document why it is post-init configurable\n- Note the `NotInitialized` read-before-set panic",
        "doc-dispute-identity-linkage",
        "docs/dispute_resolution_contract/identity-linkage"
    ),
    (
        "[Doc] Conditional Split Payout Guard",
        "Document the conditional split-payout guard in `resolve_dispute_split_funds`: how it reads the escrow via `get_escrow` and only invokes `resolve_dispute_split` when `EscrowStatus == Paused`, otherwise silently skipping the payout while still finalizing the dispute status — including the state-consistency edge case this creates.",
        "Document the guarded split-payout path and its state-consistency edge case.",
        "- Cover the `get_escrow` read and `Paused` check\n- Document the skip-payout-but-finalize behavior\n- Explain the state-consistency edge case\n- Note implications for funds tracking",
        "doc-split-payout-guard",
        "docs/dispute_resolution_contract/split-guard"
    ),
    (
        "[Doc] Identity Contract Dual Initialization Entry Points",
        "Document the identity contract's dual initialization entry points: `init(admin)` vs `initialize(admin, delivery_contract, dispute_contract)` — why both exist, which is authoritative for production wiring, the double-init guard, and migration implications for the backend deployment script.",
        "Document both init entry points and their production implications.",
        "- Cover `init(admin)` and `initialize(admin, delivery, dispute)`\n- Explain why both exist and the guard\n- Recommend the authoritative production path\n- Document backend deployment/migration consequences",
        "doc-identity-dual-init",
        "docs/identity_reputation_contract/dual-init"
    ),
    (
        "[Doc] Identity Persistence and TTL Extension Pattern",
        "Document the identity contract's persistence and TTL-extension pattern: every profile write (`register_driver`, `register_user`, `update_driver_kyc_status`, `increase_reputation`, `decrease_reputation`) extends TTL on the `DriverProfile`/`UserProfile` persistent keys — except `set_authorized_contract`, which writes the `AuthorizedContract(addr)` key without `extend_ttl`, exposing it to archival risk. Frame as the identity TTL reference plus a debt note.",
        "Audit the identity contract's TTL extension coverage, with a debt note on the authorization flags.",
        "- Enumerate all persistent writes and their TTL extensions\n- Flag `set_authorized_contract` missing `extend_ttl`\n- Document archival risk and off-chain impact\n- Propose a remediation as technical debt",
        "doc-identity-ttl-pattern",
        "docs/identity_reputation_contract/ttl-pattern"
    ),
    (
        "[Doc] Fleet Read-Side (get_fleet, FleetId, FleetCounter)",
        "Document the fleet read-side: the `FleetId = u64` type alias, the `get_fleet` query function (returns `FleetProfile`, panics with `FleetError::FleetNotFound` when absent), the read semantics of the `FleetCounter` key driving auto-incrementing fleet IDs, and how it feeds off-chain fleet dashboards — with a panic-vs-default comparison to other contracts' reads.",
        "Document the fleet contract's read-side types and functions.",
        "- Cover `FleetId = u64` and `FleetProfile` return type\n- Document `get_fleet` and its panic behavior\n- Explain `FleetCounter` read semantics\n- Compare panic vs default reads with other contracts",
        "doc-fleet-read-side",
        "docs/fleet_management_contract/read-side"
    ),

    # ============================================================
    # PHASE 3 — CROSS-BORDER & SETTLEMENT (4 issues)
    # ============================================================

    (
        "[Doc] Settlement Same-Asset Shortcut and Token Approval",
        "Document the settlement same-asset (source == destination) shortcut path inside `execute_settlement_swap`: it bypasses the router and pair whitelist, enforces `amount_in >= min_amount_out` (`SlippageExceeded` otherwise), applies the FX fee, and transfers directly — plus the token-approval mechanism for the cross-asset path (`approve → router` with `ledger().sequence() + 100` expiry).",
        "Document the same-asset shortcut and the cross-asset token-approval flow.",
        "- Cover the same-asset branch (no router/pair checks)\n- Document `amount_in >= min_amount_out` enforcement\n- Explain the `approve` mechanism with sequence-based expiry\n- Contrast the two branches' validation order",
        "doc-same-asset-and-approval",
        "docs/settlement_contract/same-asset-and-approval"
    ),
    (
        "[Doc] SupportedAsset Enum to On-Chain Address Mapping",
        "Document how the `SupportedAsset` enum (`Xlm`, `Usdc`, `Ngnc`, `Kes`) resolves to concrete on-chain assets at deployment time: it is a compile-time label; actual addresses are passed by callers (`set_supported_asset`, `set_supported_asset_pair`, `register_driver_preference`). Document the `asset_key` → per-asset-boolean mapping, init defaults to `false`, the deployment sequence required before swaps can route, and the symbol→address mapping the indexer must maintain.",
        "Document the enum-to-address indirection and deployment sequence for settlement assets.",
        "- Cover the `SupportedAsset` enum and `asset_key` mapping\n- Document init-time `false` defaults\n- Explain the deployment sequence (assets → flags → pairs)\n- Specify the indexer's symbol→address mapping responsibility",
        "doc-asset-address-mapping",
        "docs/settlement_contract/asset-address-mapping"
    ),
    (
        "[Doc] Settlement Persistent Storage TTL Audit",
        "Write the settlement-contract persistent-storage TTL audit: `DriverPreference` and `AssetPair` are the only persistent keys written without `extend_ttl` (`register_driver_preference`, `set_supported_asset_pair`), unlike every other contract's persistent writes. Explain the archival risk (preferred asset / whitelisted pair silently expiring), off-chain implications, and the recommended remediation (extend TTL on write and/or re-register on read) — flagged as technical debt for Phase 5.",
        "Audit the settlement contract's persistent-storage TTL coverage and propose remediation.",
        "- Confirm `DriverPreference`/`AssetPair` lack `extend_ttl`\n- Explain archival risk for preferences and pairs\n- Document off-chain implications\n- Propose remediation, flagged as Phase 5 debt",
        "doc-settlement-ttl-audit",
        "docs/settlement_contract/ttl-audit"
    ),
    (
        "[Doc] Settlement Amount Validation Guards",
        "Document the amount-validation guards in the settlement swap path: the internal `require_positive_amount` helper (`amount <= 0` → `InvalidAmount`), where it's enforced (`calculate_swap_estimate`, `execute_settlement_swap`), the distinct `min_amount_out < 0` guard inside `execute_settlement_swap` (`InvalidAmount`, kept separate from `SlippageExceeded`), and how validation ordering behaves identically across the same-asset and cross-asset branches.",
        "Document the amount-validation layer of the settlement swap path.",
        "- Cover `require_positive_amount` and its call sites\n- Document the `min_amount_out < 0` guard\n- Explain the separation from `SlippageExceeded`\n- Show validation ordering in both swap branches",
        "doc-amount-validation",
        "docs/settlement_contract/amount-validation"
    )
]

for i, (title, description, goal, reqs, branch, target_dir) in enumerate(ISSUES, 1):
    print(f"\n════════════════════════════════════════")
    print(f"  📋 ISSUE {i}/{len(ISSUES)}: {title}")
    print(f"════════════════════════════════════════")
    body = build_body(description, goal, reqs, branch, target_dir)
    create_issue(title, body, "smart-contract,high,documentation")

print("\n\n════════════════════════════════════════")
print(f"  🎉 All {len(ISSUES)} [Doc] Issues Creation Attempted!")
print(f"  📌 Repo: https://github.com/{REPO}/issues")
print("════════════════════════════════════════")
