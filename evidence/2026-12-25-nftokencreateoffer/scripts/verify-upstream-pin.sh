#!/usr/bin/env bash
# Fetch postfiatd at the pinned commit, verify HEAD, and grep anchor
# symbols as spot checks. The greps are anchors only: they do not
# verify every line cited in REPORT.md.
set -euo pipefail
PIN=0085a1ff885d6a446369cf73a4430f75af22be55
WORK="$(mktemp -d)"
git init -q "$WORK"
cd "$WORK"
git remote add origin https://github.com/postfiatorg/postfiatd.git
git fetch -q --depth 1 origin "$PIN"
git checkout -q FETCH_HEAD
HEAD_SHA="$(git rev-parse HEAD)"
echo "$HEAD_SHA"
test "$HEAD_SHA" = "$PIN"
echo "PIN VERIFIED: HEAD == $PIN"
grep -n "NFTokenCreateOffer::getFlagsMask" src/xrpld/app/tx/detail/NFTokenCreateOffer.cpp
grep -n "NFTokenCreateOffer::preflight" src/xrpld/app/tx/detail/NFTokenCreateOffer.cpp
grep -n "NFTokenCreateOffer::preclaim" src/xrpld/app/tx/detail/NFTokenCreateOffer.cpp
grep -n "NFTokenCreateOffer::doApply" src/xrpld/app/tx/detail/NFTokenCreateOffer.cpp
grep -n "tokenOfferCreatePreflight" src/xrpld/app/tx/detail/NFTokenUtils.cpp
grep -n "tokenOfferCreatePreclaim" src/xrpld/app/tx/detail/NFTokenUtils.cpp
grep -n "tokenOfferCreateApply" src/xrpld/app/tx/detail/NFTokenUtils.cpp
grep -n "TRANSACTION(ttNFTOKEN_CREATE_OFFER, 27, NFTokenCreateOffer," include/xrpl/protocol/detail/transactions.macro
grep -n "tfSellNFToken                = 0x00000001" include/xrpl/protocol/TxFlags.h
grep -n "tecUNFUNDED_OFFER = 103" include/xrpl/protocol/TER.h
grep -n "LEDGER_ENTRY(ltNFTOKEN_OFFER, 0x0037, NFTokenOffer, nft_offer," include/xrpl/protocol/detail/ledger_entries.macro
echo "UPSTREAM PIN CHECK PASS"
