#!/usr/bin/env python3
"""Synthetic offline model of NFTokenCreateOffer branches at pinned
postfiatd 0085a1ff885d6a446369cf73a4430f75af22be55. Does not execute
postfiatd and does not observe a ledger. Stdlib only."""
import hashlib, json, sys

PIN = "0085a1ff885d6a446369cf73a4430f75af22be55"
TX_TYPE = 27            # transactions.macro:366-376
LT_NFTOKEN_OFFER = 0x0037  # ledger_entries.macro:45-55
TF_SELL = 0x00000001    # TxFlags.h:230
TF_UNIVERSAL = 0xC0000000  # TxFlags.h:60-62
FLAG_ONLY_XRP = 0x0002        # nft.h:54
FLAG_CREATE_TRUSTLINES = 0x0004  # nft.h:55
FLAG_TRANSFERABLE = 0x0008    # nft.h:56
LSF_SELL = 0x00000001         # LedgerFormats.h:180

def gate(feature_v1=True, feature_v1_1=False, flags=0):
    # Transactor.h:412-431 order: tx feature, checkExtraFeatures
    # (no override in NFTokenCreateOffer.h:27-47, base returns true),
    # flag mask (NFTokenCreateOffer.cpp:29-33, TxFlags.h:230-232),
    # then preflight. Rules.cpp:150-155: V1_1 implies V1.
    if not (feature_v1 or feature_v1_1):
        return "temDISABLED"
    if flags & ~(TF_UNIVERSAL | TF_SELL):
        return "temINVALID_FLAG"
    return "tesSUCCESS"

def preflight(sell=True, kind="xrp", amount=100, negative=False,
              fix_neg=True, nft_flags=0, expiration=None, owner=None,
              dest=None, account="acct"):
    # NFTokenUtils.cpp:837-894, source order. kind: "xrp" or "iou".
    if negative and fix_neg:
        return "temBAD_AMOUNT"
    if kind != "xrp":
        if nft_flags & FLAG_ONLY_XRP:
            return "temBAD_AMOUNT"
        if amount == 0:
            return "temBAD_AMOUNT"
    if not sell and amount == 0:
        return "temBAD_AMOUNT"
    if expiration is not None and expiration == 0:
        return "temBAD_EXPIRATION"
    if (owner is not None) == sell:
        return "temMALFORMED"
    if owner is not None and owner == account:
        return "temMALFORMED"
    if dest is not None:
        if not sell and not fix_neg:
            return "temMALFORMED"
        if dest == account:
            return "temMALFORMED"
    return "tesSUCCESS"

def shared_preclaim(sell=True, account="acct", nft_issuer="issuer",
                    kind="xrp", amount_issuer="iou_issuer", xfer_fee=0,
                    nft_flags=FLAG_TRANSFERABLE, issuer_exists=True,
                    issuer_line=True, issuer_frozen=False, minter=None,
                    acct_frozen=False, funds_signum=1, holds_signum=1,
                    fix_v1_2=True, dest=None, dest_exists=True,
                    dest_disallow=False, owner=None, owner_exists=True,
                    owner_disallow=False, disallow_feature=True,
                    mint_offer_feature=True, enforce_v2=True,
                    amount_issuer_exists=True, require_auth=False,
                    acct_line=True, acct_line_auth=True):
    # NFTokenUtils.cpp:897-1020, source order.
    if not (nft_flags & FLAG_CREATE_TRUSTLINES) and kind != "xrp" and xfer_fee:
        if not issuer_exists:
            return "tecNO_ISSUER"
        if mint_offer_feature:
            if nft_issuer != amount_issuer and not issuer_line:
                return "tecNO_LINE"
        elif not issuer_line:
            return "tecNO_LINE"
        if issuer_frozen:
            return "tecFROZEN"
    if nft_issuer != account and not (nft_flags & FLAG_TRANSFERABLE):
        if minter != account:
            return "tefNFTOKEN_IS_NOT_TRANSFERABLE"
    if acct_frozen:
        return "tecFROZEN"
    if not sell:
        signum = funds_signum if fix_v1_2 else holds_signum
        if signum <= 0:
            return "tecUNFUNDED_OFFER"
    if dest is not None:
        if not dest_exists:
            return "tecNO_DST"
        if disallow_feature and dest_disallow:
            return "tecNO_PERMISSION"
    if owner is not None and disallow_feature:
        if not owner_exists:
            return "tecNO_TARGET"
        if owner_disallow:
            return "tecNO_PERMISSION"
    if enforce_v2 and kind != "xrp":
        # checkTrustlineAuthorized, NFTokenUtils.cpp:1097-1150.
        if not amount_issuer_exists:
            return "tecNO_ISSUER"
        if amount_issuer == account:
            return "tesSUCCESS"
        if require_auth:
            if not acct_line:
                return "tecNO_LINE"
            if not acct_line_auth:
                return "tecNO_AUTH"
    return "tesSUCCESS"

def outer_preclaim(expired=False, token_found=True, **kw):
    # NFTokenCreateOffer.cpp:58-85: expiry, findToken in seller
    # (sell) or sfOwner (buy) directory, then shared preclaim.
    if expired:
        return "tecEXPIRED"
    if not token_found:
        return "tecNO_ENTRY"
    return shared_preclaim(**kw)

def apply_offer(sell=True, account="acct", seq=7, amount=100,
                expiration=None, dest=None, prior_balance=100,
                reserve_next=50, owner_dir_full=False,
                offer_dir_full=False):
    # NFTokenUtils.cpp:1023-1094, source order.
    if prior_balance < reserve_next:
        return ("tecINSUFFICIENT_RESERVE", 0, {})
    if owner_dir_full:
        return ("tecDIR_FULL", 0, {})
    if offer_dir_full:
        return ("tecDIR_FULL", 0, {})
    fields = {"sfOwner": account, "sfNFTokenID": "nft",
              "sfAmount": amount,
              "sfFlags": LSF_SELL if sell else 0,
              "sfOwnerNode": "owner_node",
              "sfNFTokenOfferNode": "offer_node",
              "dir": "nft_sells" if sell else "nft_buys",
              "offer_key": (account, seq)}
    if expiration is not None:
        fields["sfExpiration"] = expiration
    if dest is not None:
        fields["sfDestination"] = dest
    return ("tesSUCCESS", 1, fields)

def parse_id(buf):
    # nft.h:60-76,120-123: flags BE16@0, fee BE16@2, issuer@4..24.
    return {"flags": int.from_bytes(buf[0:2], "big"),
            "fee": int.from_bytes(buf[2:4], "big"),
            "issuer": buf[4:24]}

CASES = []
def case(name):
    def deco(fn):
        CASES.append((name, fn)); return fn
    return deco

# A1 format / flags / gate
@case("tx_format_type27_delegatable_required_fields")
def _(): return TX_TYPE == 27 and LT_NFTOKEN_OFFER == 0x0037
@case("flags_sell_and_universal_allowed")
def _(): return gate(flags=TF_SELL | TF_UNIVERSAL) == "tesSUCCESS" and gate(flags=0) == "tesSUCCESS"
@case("flags_other_bit_invalid")
def _(): return gate(flags=0x2) == "temINVALID_FLAG" and gate(flags=TF_SELL | 0x10) == "temINVALID_FLAG"
@case("feature_v1_off_disabled")
def _(): return gate(feature_v1=False) == "temDISABLED"
@case("feature_v1_1_implies_v1")
def _(): return gate(feature_v1=False, feature_v1_1=True) == "tesSUCCESS"
@case("gate_feature_checked_before_flags")
def _(): return gate(feature_v1=False, flags=0x2) == "temDISABLED"
@case("token_id_flags_fee_issuer_offsets")
def _():
    buf = (0x0009).to_bytes(2, "big") + (250).to_bytes(2, "big") + bytes(range(20)) + bytes(8)
    p = parse_id(buf)
    return p == {"flags": 9, "fee": 250, "issuer": bytes(range(20))}

# A3 preflight
@case("preflight_negative_amount_fix_on")
def _(): return preflight(negative=True, amount=-5) == "temBAD_AMOUNT"
@case("preflight_negative_amount_fix_off_passes")
def _(): return preflight(negative=True, amount=-5, fix_neg=False) == "tesSUCCESS"
@case("preflight_iou_only_xrp_token")
def _(): return preflight(kind="iou", nft_flags=FLAG_ONLY_XRP) == "temBAD_AMOUNT"
@case("preflight_iou_zero_sell")
def _(): return preflight(kind="iou", amount=0) == "temBAD_AMOUNT"
@case("preflight_xrp_zero_sell_ok")
def _(): return preflight(amount=0) == "tesSUCCESS"
@case("preflight_xrp_zero_buy_bad")
def _(): return preflight(sell=False, amount=0, owner="owner") == "temBAD_AMOUNT"
@case("preflight_expiration_zero")
def _(): return preflight(expiration=0) == "temBAD_EXPIRATION"
@case("preflight_sell_with_owner_malformed")
def _(): return preflight(owner="owner") == "temMALFORMED"
@case("preflight_buy_without_owner_malformed")
def _(): return preflight(sell=False) == "temMALFORMED"
@case("preflight_buy_owner_is_account_malformed")
def _(): return preflight(sell=False, owner="acct") == "temMALFORMED"
@case("preflight_buy_dest_fix_off_malformed")
def _(): return preflight(sell=False, owner="owner", dest="broker", fix_neg=False) == "temMALFORMED"
@case("preflight_buy_dest_fix_on_ok")
def _(): return preflight(sell=False, owner="owner", dest="broker") == "tesSUCCESS"
@case("preflight_dest_is_account_malformed")
def _(): return preflight(dest="acct") == "temMALFORMED" and preflight(sell=False, owner="owner", dest="acct") == "temMALFORMED"
@case("preflight_amount_checked_before_expiration")
def _(): return preflight(kind="iou", amount=0, expiration=0) == "temBAD_AMOUNT"

# A4 outer + shared preclaim
@case("preclaim_expired_before_token_lookup")
def _(): return outer_preclaim(expired=True, token_found=False) == "tecEXPIRED"
@case("preclaim_token_not_found_no_entry")
def _(): return outer_preclaim(token_found=False) == "tecNO_ENTRY"
@case("preclaim_fee_iou_issuer_missing")
def _(): return shared_preclaim(kind="iou", xfer_fee=100, issuer_exists=False) == "tecNO_ISSUER"
@case("preclaim_fee_iou_issuer_no_line")
def _(): return shared_preclaim(kind="iou", xfer_fee=100, issuer_line=False) == "tecNO_LINE"
@case("preclaim_fee_same_issuer_line_exempt_mint_offer")
def _(): return shared_preclaim(kind="iou", xfer_fee=100, amount_issuer="issuer", issuer_line=False) == "tesSUCCESS"
@case("preclaim_fee_same_issuer_no_exempt_without_mint_offer")
def _(): return shared_preclaim(kind="iou", xfer_fee=100, amount_issuer="issuer", issuer_line=False, mint_offer_feature=False) == "tecNO_LINE"
@case("preclaim_fee_create_trustlines_flag_skips_block")
def _(): return shared_preclaim(kind="iou", xfer_fee=100, nft_flags=FLAG_TRANSFERABLE | FLAG_CREATE_TRUSTLINES, issuer_exists=False, issuer_line=False) == "tesSUCCESS"
@case("preclaim_fee_zero_or_xrp_skips_block")
def _(): return shared_preclaim(kind="iou", xfer_fee=0, issuer_exists=False) == "tesSUCCESS" and shared_preclaim(kind="xrp", xfer_fee=100, issuer_exists=False) == "tesSUCCESS"
@case("preclaim_fee_issuer_line_frozen")
def _(): return shared_preclaim(kind="iou", xfer_fee=100, issuer_frozen=True) == "tecFROZEN"
@case("preclaim_nontransferable_stranger")
def _(): return shared_preclaim(nft_flags=0) == "tefNFTOKEN_IS_NOT_TRANSFERABLE"
@case("preclaim_nontransferable_issuer_and_minter_ok")
def _(): return shared_preclaim(nft_flags=0, account="issuer") == "tesSUCCESS" and shared_preclaim(nft_flags=0, minter="acct") == "tesSUCCESS"
@case("preclaim_account_frozen")
def _(): return shared_preclaim(acct_frozen=True) == "tecFROZEN"
@case("preclaim_buy_unfunded_zero_and_negative")
def _(): return shared_preclaim(sell=False, owner="owner", funds_signum=0) == "tecUNFUNDED_OFFER" and shared_preclaim(sell=False, owner="owner", funds_signum=-1) == "tecUNFUNDED_OFFER"
@case("preclaim_sell_skips_funds_check")
def _(): return shared_preclaim(funds_signum=0, holds_signum=0) == "tesSUCCESS"
@case("preclaim_buy_funds_source_by_fix_v1_2")
def _(): return shared_preclaim(sell=False, owner="owner", funds_signum=1, holds_signum=0, fix_v1_2=True) == "tesSUCCESS" and shared_preclaim(sell=False, owner="owner", funds_signum=1, holds_signum=0, fix_v1_2=False) == "tecUNFUNDED_OFFER"
@case("preclaim_dest_missing_no_dst")
def _(): return shared_preclaim(dest="dst", dest_exists=False) == "tecNO_DST"
@case("preclaim_dest_disallow_incoming")
def _(): return shared_preclaim(dest="dst", dest_disallow=True) == "tecNO_PERMISSION" and shared_preclaim(dest="dst", dest_disallow=True, disallow_feature=False) == "tesSUCCESS"
@case("preclaim_owner_missing_or_disallow")
def _(): return shared_preclaim(sell=False, owner="owner", owner_exists=False) == "tecNO_TARGET" and shared_preclaim(sell=False, owner="owner", owner_disallow=True) == "tecNO_PERMISSION"
@case("preclaim_owner_unchecked_without_disallow_feature")
def _(): return shared_preclaim(sell=False, owner="owner", owner_exists=False, disallow_feature=False) == "tesSUCCESS"
@case("preclaim_enforce_v2_issuer_missing")
def _(): return shared_preclaim(kind="iou", amount_issuer_exists=False) == "tecNO_ISSUER"
@case("preclaim_enforce_v2_self_issuer_ok")
def _(): return shared_preclaim(kind="iou", amount_issuer="acct", require_auth=True, acct_line=False) == "tesSUCCESS"
@case("preclaim_enforce_v2_require_auth_no_line")
def _(): return shared_preclaim(kind="iou", require_auth=True, acct_line=False) == "tecNO_LINE"
@case("preclaim_enforce_v2_require_auth_unauthorized")
def _(): return shared_preclaim(kind="iou", require_auth=True, acct_line_auth=False) == "tecNO_AUTH"
@case("preclaim_enforce_v2_off_or_no_require_auth_ok")
def _(): return shared_preclaim(kind="iou", enforce_v2=False, amount_issuer_exists=False) == "tesSUCCESS" and shared_preclaim(kind="iou", require_auth=False, acct_line=False) == "tesSUCCESS"

# A5 apply
@case("apply_reserve_boundary")
def _(): return apply_offer(prior_balance=49, reserve_next=50)[0] == "tecINSUFFICIENT_RESERVE" and apply_offer(prior_balance=50, reserve_next=50)[0] == "tesSUCCESS"
@case("apply_owner_dir_full")
def _(): return apply_offer(owner_dir_full=True)[0] == "tecDIR_FULL"
@case("apply_offer_dir_full")
def _(): return apply_offer(offer_dir_full=True)[0] == "tecDIR_FULL" and apply_offer(sell=False, offer_dir_full=True)[0] == "tecDIR_FULL"
@case("apply_sell_offer_fields_and_dir")
def _():
    r, n, f = apply_offer(expiration=999, dest="dst")
    return r == "tesSUCCESS" and n == 1 and f["sfFlags"] == LSF_SELL and f["dir"] == "nft_sells" and f["sfExpiration"] == 999 and f["sfDestination"] == "dst" and f["offer_key"] == ("acct", 7)
@case("apply_buy_offer_fields_and_dir")
def _():
    r, n, f = apply_offer(sell=False)
    return r == "tesSUCCESS" and n == 1 and f["sfFlags"] == 0 and f["dir"] == "nft_buys" and "sfExpiration" not in f and "sfDestination" not in f

def main():
    results = []
    for name, fn in CASES:
        try:
            ok = bool(fn()); detail = "ok" if ok else "assertion false"
        except Exception as exc:
            ok, detail = False, f"{type(exc).__name__}: {exc}"
        results.append({"case": name, "pass": ok, "detail": detail})
    payload = {"pin": PIN, "cases": results,
               "passed": sum(r["pass"] for r in results),
               "total": len(results),
               "overall_pass": all(r["pass"] for r in results)}
    canonical = json.dumps(payload, sort_keys=True, separators=(",", ":"))
    payload["digest"] = hashlib.sha256(canonical.encode()).hexdigest()
    print(json.dumps(payload, indent=2, sort_keys=True))
    print(f"HARNESS {'PASS' if payload['overall_pass'] else 'FAIL'}: "
          f"{payload['passed']}/{payload['total']} cases passed", file=sys.stderr)
    print(f"digest: {payload['digest']}", file=sys.stderr)
    return 0 if payload["overall_pass"] else 1

if __name__ == "__main__":
    raise SystemExit(main())
