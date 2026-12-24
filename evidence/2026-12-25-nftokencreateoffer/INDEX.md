# Claim index — NFTokenCreateOffer

Pinned postfiatd `0085a1ff885d6a446369cf73a4430f75af22be55`.
Paths: transactors `src/xrpld/app/tx/detail/`, protocol
`include/xrpl/protocol/`. NFTokenCreateOffer.cpp/.h,
NFTokenUtils.cpp/.h and Transactor.cpp/.h are transactor-detail
files unless pathed; transactions.macro, ledger_entries.macro
and features.macro are in `include/xrpl/protocol/detail/`;
Rules.cpp is `src/libxrpl/protocol/`, View.cpp is
`src/libxrpl/ledger/`.

| Claim | Citation; harness case | Expected | Status |
|---|---|---|---|
| tx format type27 delegatable required fields (A1) | transactions.macro:366-376; ledger_entries.macro:45-55; tx_format_type27_delegatable_required_fields | type 27 / 0x0037 | verified |
| flags sell and universal allowed (A1) | TxFlags.h:60-62,230-232; NFTokenCreateOffer.cpp:29-33; flags_sell_and_universal_allowed | tesSUCCESS | verified |
| flags other bit invalid (A1) | TxFlags.h:230-232; Transactor.cpp:78-95; flags_other_bit_invalid | temINVALID_FLAG | verified |
| feature v1 off disabled (A1) | transactions.macro:368; Transactor.h:412-431; feature_v1_off_disabled | temDISABLED | verified |
| feature v1 1 implies v1 (A1) | Rules.cpp:150-155; feature_v1_1_implies_v1 | tesSUCCESS | verified |
| gate feature checked before flags (A1) | Transactor.h:412-431; gate_feature_checked_before_flags | temDISABLED | verified |
| token id flags fee issuer offsets (A2) | nft.h:60-76,120-123; token_id_flags_fee_issuer_offsets | offsets | verified |
| preflight negative amount fix on (A3) | NFTokenUtils.cpp:847-849; preflight_negative_amount_fix_on | temBAD_AMOUNT | verified |
| preflight negative amount fix off passes (A3) | NFTokenUtils.cpp:847-849; preflight_negative_amount_fix_off_passes | tesSUCCESS | verified |
| preflight iou only xrp token (A3) | NFTokenUtils.cpp:851-858; nft.h:54; preflight_iou_only_xrp_token | temBAD_AMOUNT | verified |
| preflight iou zero sell (A3) | NFTokenUtils.cpp:851-858; preflight_iou_zero_sell | temBAD_AMOUNT | verified |
| preflight xrp zero sell ok (A3) | NFTokenUtils.cpp:862-864; preflight_xrp_zero_sell_ok | tesSUCCESS | verified |
| preflight xrp zero buy bad (A3) | NFTokenUtils.cpp:862-864; preflight_xrp_zero_buy_bad | temBAD_AMOUNT | verified |
| preflight expiration zero (A3) | NFTokenUtils.cpp:866-867; preflight_expiration_zero | temBAD_EXPIRATION | verified |
| preflight sell with owner malformed (A3) | NFTokenUtils.cpp:871-872; preflight_sell_with_owner_malformed | temMALFORMED | verified |
| preflight buy without owner malformed (A3) | NFTokenUtils.cpp:871-872; preflight_buy_without_owner_malformed | temMALFORMED | verified |
| preflight buy owner is account malformed (A3) | NFTokenUtils.cpp:874-875; preflight_buy_owner_is_account_malformed | temMALFORMED | verified |
| preflight buy dest fix off malformed (A3) | NFTokenUtils.cpp:886-887; preflight_buy_dest_fix_off_malformed | temMALFORMED | verified |
| preflight buy dest fix on ok (A3) | NFTokenUtils.cpp:886-887; preflight_buy_dest_fix_on_ok | tesSUCCESS | verified |
| preflight dest is account malformed (A3) | NFTokenUtils.cpp:890-891; preflight_dest_is_account_malformed | temMALFORMED | verified |
| preflight amount checked before expiration (A3) | NFTokenUtils.cpp:847-867; preflight_amount_checked_before_expiration | temBAD_AMOUNT | verified |
| preclaim expired before token lookup (A4) | NFTokenCreateOffer.cpp:61-71; View.cpp:175-181; preclaim_expired_before_token_lookup | tecEXPIRED | verified |
| preclaim token not found no entry (A4) | NFTokenCreateOffer.cpp:67-71; NFTokenUtils.cpp:560-579; preclaim_token_not_found_no_entry | tecNO_ENTRY | verified |
| preclaim fee iou issuer missing (A4) | NFTokenUtils.cpp:909-912; preclaim_fee_iou_issuer_missing | tecNO_ISSUER | verified |
| preclaim fee iou issuer no line (A4) | NFTokenUtils.cpp:916-924; preclaim_fee_iou_issuer_no_line | tecNO_LINE | verified |
| preclaim fee same issuer line exempt mint offer (A4) | NFTokenUtils.cpp:916-920; preclaim_fee_same_issuer_line_exempt_mint_offer | tesSUCCESS | verified |
| preclaim fee same issuer no exempt without mint offer (A4) | NFTokenUtils.cpp:922-924; preclaim_fee_same_issuer_no_exempt_without_mint_offer | tecNO_LINE | verified |
| preclaim fee create trustlines flag skips block (A4) | NFTokenUtils.cpp:909; nft.h:55; preclaim_fee_create_trustlines_flag_skips_block | tesSUCCESS | verified |
| preclaim fee zero or xrp skips block (A4) | NFTokenUtils.cpp:909; preclaim_fee_zero_or_xrp_skips_block | tesSUCCESS | verified |
| preclaim fee issuer line frozen (A4) | NFTokenUtils.cpp:927-928; preclaim_fee_issuer_line_frozen | tecFROZEN | verified |
| preclaim nontransferable stranger (A4) | NFTokenUtils.cpp:931-938; preclaim_nontransferable_stranger | tefNFTOKEN_IS_NOT_TRANSFERABLE | verified |
| preclaim nontransferable issuer and minter ok (A4) | NFTokenUtils.cpp:931-938; preclaim_nontransferable_issuer_and_minter_ok | tesSUCCESS | verified |
| preclaim account frozen (A4) | NFTokenUtils.cpp:941-942; preclaim_account_frozen | tecFROZEN | verified |
| preclaim buy unfunded zero and negative (A4) | NFTokenUtils.cpp:947-968; preclaim_buy_unfunded_zero_and_negative | tecUNFUNDED_OFFER | verified |
| preclaim sell skips funds check (A4) | NFTokenUtils.cpp:947; preclaim_sell_skips_funds_check | tesSUCCESS | verified |
| preclaim buy funds source by fix v1 2 (A4) | NFTokenUtils.cpp:951-968; preclaim_buy_funds_source_by_fix_v1_2 | source-dependent | verified |
| preclaim dest missing no dst (A4) | NFTokenUtils.cpp:970-977; preclaim_dest_missing_no_dst | tecNO_DST | verified |
| preclaim dest disallow incoming (A4) | NFTokenUtils.cpp:980-986; preclaim_dest_disallow_incoming | tecNO_PERMISSION | verified |
| preclaim owner missing or disallow (A4) | NFTokenUtils.cpp:990-1003; preclaim_owner_missing_or_disallow | tecNO_TARGET/tecNO_PERMISSION | verified |
| preclaim owner unchecked without disallow feature (A4) | NFTokenUtils.cpp:990-993; preclaim_owner_unchecked_without_disallow_feature | tesSUCCESS | verified |
| preclaim enforce v2 issuer missing (A4) | NFTokenUtils.cpp:1007-1017,1111-1117; preclaim_enforce_v2_issuer_missing | tecNO_ISSUER | verified |
| preclaim enforce v2 self issuer ok (A4) | NFTokenUtils.cpp:1123-1125; preclaim_enforce_v2_self_issuer_ok | tesSUCCESS | verified |
| preclaim enforce v2 require auth no line (A4) | NFTokenUtils.cpp:1128-1135; preclaim_enforce_v2_require_auth_no_line | tecNO_LINE | verified |
| preclaim enforce v2 require auth unauthorized (A4) | NFTokenUtils.cpp:1141-1144; preclaim_enforce_v2_require_auth_unauthorized | tecNO_AUTH | verified |
| preclaim enforce v2 off or no require auth ok (A4) | NFTokenUtils.cpp:1007,1128; preclaim_enforce_v2_off_or_no_require_auth_ok | tesSUCCESS | verified |
| apply reserve boundary (A5) | NFTokenUtils.cpp:1036-1038; apply_reserve_boundary | tecINSUFFICIENT_RESERVE | verified |
| apply owner dir full (A5) | NFTokenUtils.cpp:1045-1049; apply_owner_dir_full | tecDIR_FULL | verified |
| apply offer dir full (A5) | NFTokenUtils.cpp:1055-1066; apply_offer_dir_full | tecDIR_FULL | verified |
| apply sell offer fields and dir (A5) | NFTokenUtils.cpp:1068-1093; apply_sell_offer_fields_and_dir | tesSUCCESS | verified |
| apply buy offer fields and dir (A5) | NFTokenUtils.cpp:1068-1093; apply_buy_offer_fields_and_dir | tesSUCCESS | verified |
