# Postfiatd NFTokenCreateOffer evidence pack

NFTokenCreateOffer transactor rules at a pinned commit:
transaction format and featureNonFungibleTokensV1 gate
(with the V1_1 implication), tfSellNFToken flag mask,
ltNFTOKEN_OFFER ledger object, token-ID flag/fee/issuer
packing, preflight amount/only-XRP/expiration/owner/
destination rules, preclaim expiry, token lookup,
transfer-fee trust line, transferability, frozen,
buy-funds, destination/owner disallow-incoming and
trustline-authorization checks, apply reserve, directory
insertion and offer-object creation, and result codes.
Evidence: `evidence/2026-12-25-nftokencreateoffer/`
(REPORT.md, INDEX.md, harness/model.py,
scripts/verify-upstream-pin.sh, unedited logs,
MANIFEST.sha256, clean-clone transcript archived in repo;
the clean-clone check also runs in CI). CI: harness,
upstream pin, manifest, tamper detection, clean clone;
separate tamper-abort expected-failure workflow.
`ci-evidence.md` at the repository root archives the
verification evidence for this pack: harness result and
digest, manifest and tamper checks, and clean-clone
evidence.
