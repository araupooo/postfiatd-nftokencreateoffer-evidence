# Postfiatd NFTokenCreateOffer evidence pack

Pinned postfiatd `0085a1ff885d6a446369cf73a4430f75af22be55`. [FAKTA] Every source claim below
was read at that commit in a local checkout and cited by
file and line. [ANALISIS] The harness is a synthetic branch
model of those citations; it does not execute postfiatd.
[ESTIMASI] No live-network quantities are estimated.

Paths: transactors `src/xrpld/app/tx/detail/`, protocol
`include/xrpl/protocol/`. NFTokenCreateOffer.cpp/.h,
NFTokenUtils.cpp/.h, and Transactor.cpp/.h are
transactor-detail files unless pathed.

## A1. Transactor, format, flags, feature gate

[FAKTA] `ttNFTOKEN_CREATE_OFFER` is transaction type 27,
delegatable, gated on `featureNonFungibleTokensV1`, with
`sfNFTokenID` and `sfAmount` required and `sfDestination`,
`sfOwner`, `sfExpiration` optional
(`include/xrpl/protocol/detail/transactions.macro:366-376`).
The class derives from `Transactor`, uses a `Normal`
consequences factory, and declares only `getFlagsMask`,
`preflight`, `preclaim`, and `doApply`
(`NFTokenCreateOffer.h:27-47`): no `checkExtraFeatures`
override, so the base implementation returning true applies
(`Transactor.h:295-299`), and no `calculateBaseFee`
override, so the base fee is the generic
`base + signerCount * base` (`Transactor.cpp:331-348`).
[FAKTA] Gate order in `invokePreflight`: transaction-type
feature, then `checkExtraFeatures`, then flag-mask
preflight, then `T::preflight` (`Transactor.h:412-431`).
With `featureNonFungibleTokensV1` disabled the result is
`temDISABLED` before any field check. `Rules::enabled`
additionally treats `featureNonFungibleTokensV1_1` as
implying `featureNonFungibleTokensV1`, `fixNFTokenNegOffer`,
and `fixNFTokenDirV1` (`src/libxrpl/protocol/Rules.cpp:150-155`).
[FAKTA] The one specific flag is `tfSellNFToken` = 0x1;
the mask is `~(tfUniversal | tfSellNFToken)`
(`include/xrpl/protocol/TxFlags.h:230-232`), returned by
`getFlagsMask` (`NFTokenCreateOffer.cpp:29-33`).
`tfUniversal` is `tfFullyCanonicalSig | tfInnerBatchTxn`
= 0xC0000000 (`TxFlags.h:60-62`). Any other bit gives
`temINVALID_FLAG` in the flag-mask preflight
(`Transactor.cpp:78-95`, reached via `preflight1` at
`Transactor.cpp:164-184`). Absence of `tfSellNFToken`
means a buy offer; there is no explicit buy flag.
[FAKTA] Feature declarations: `featureNonFungibleTokensV1`
supported obsolete (`features.macro:141` in
`include/xrpl/protocol/detail/`), `fixNFTokenNegOffer`
supported obsolete (`features.macro:139`),
`featureNonFungibleTokensV1_1` supported default-yes
(`features.macro:96`), `featureNFTokenMintOffer` supported
default-yes (`features.macro:72`), `featureDisallowIncoming`
supported default-yes (`features.macro:92`),
`fixNonFungibleTokensV1_2` supported default-yes
(`features.macro:89`), and `fixEnforceNFTokenTrustlineV2`
supported default-yes (`features.macro:48`). Those
declarations alone do not establish enablement on any
live network.
[ANALISIS] Because several branches below key off
amendments rather than the transaction format, the same
signed offer can change validity or result code as
amendments activate; the negative-amount and buy-offer
destination rules are the clearest cases.

## A2. Offer object and token-ID packing

[FAKTA] Offers are `ltNFTOKEN_OFFER` (0x0037) objects with
required `sfOwner`, `sfNFTokenID`, `sfAmount`,
`sfOwnerNode`, `sfNFTokenOfferNode`, optional
`sfDestination`/`sfExpiration`, and required
previous-transaction fields
(`include/xrpl/protocol/detail/ledger_entries.macro:45-55`).
The offer keylet is derived from the creating account and
its sequence (`include/xrpl/protocol/Indexes.h:262-270`).
[FAKTA] Token properties are read out of the token ID
itself, not from a ledger object: flags are the big-endian
uint16 at bytes 0-1, transfer fee the big-endian uint16 at
bytes 2-3, and the issuer the account ID at bytes 4-23
(`include/xrpl/protocol/nft.h:60-76,120-123`). Flag bits:
`flagBurnable` 0x1, `flagOnlyXRP` 0x2,
`flagCreateTrustLines` 0x4, `flagTransferable` 0x8,
`flagMutable` 0x10 (`nft.h:53-57`). Ledger-side,
`lsfSellNFToken` = 0x1 marks a sell offer object, and the
offer-directory pages carry `lsfNFTokenBuyOffers` = 0x1 /
`lsfNFTokenSellOffers` = 0x2
(`include/xrpl/protocol/LedgerFormats.h:176-180`).

## A3. Preflight

[FAKTA] `NFTokenCreateOffer::preflight` extracts the token
flags from `sfNFTokenID` and delegates everything to the
shared `nft::tokenOfferCreatePreflight`, passing account,
amount, optional destination, optional expiration, token
flags, rules, optional owner, and the transaction flags
(`NFTokenCreateOffer.cpp:35-56`).
[FAKTA] Shared preflight checks, in source order
(`NFTokenUtils.cpp:837-894`): (1) a negative amount gives
`temBAD_AMOUNT`, but only with `fixNFTokenNegOffer`
enabled; without it a negative amount passes this stage.
(2) A non-XRP amount gives `temBAD_AMOUNT` when the token
carries `flagOnlyXRP`, and a zero non-XRP amount gives
`temBAD_AMOUNT` for sell and buy alike. (3) A zero XRP
amount gives `temBAD_AMOUNT` only for a buy offer; a sell
offer may ask zero XRP. (4) `sfExpiration` present and
equal to 0 gives `temBAD_EXPIRATION`. (5) `sfOwner`
presence must be the opposite of the sell flag: owner
present on a sell offer, or owner absent on a buy offer,
gives `temMALFORMED`. (6) `sfOwner` equal to `sfAccount`
gives `temMALFORMED`. (7) A destination on a buy offer
gives `temMALFORMED` unless `fixNFTokenNegOffer` is
enabled (the comment at `NFTokenUtils.cpp:879-885`
records the broker use case piggy-backing on that fix);
a destination equal to `sfAccount` always gives
`temMALFORMED`.
[ANALISIS] The zero-amount asymmetry is deliberate: a
zero-XRP sell offer is a giveaway, while a zero buy offer
offers nothing. The IOU zero case is stricter than XRP:
it is rejected even for sell offers, in the non-XRP
branch before the buy-only check.

## A4. Preclaim

[FAKTA] `NFTokenCreateOffer::preclaim` first rejects an
already-expired offer with `tecEXPIRED`
(`NFTokenCreateOffer.cpp:58-62`); expiry compares the
parent close time against `sfExpiration` with `>=`
(`src/libxrpl/ledger/View.cpp:175-181`). It then looks the
token up in the seller's directory for a sell offer
(`sfAccount`) or in `sfOwner`'s directory for a buy offer,
returning `tecNO_ENTRY` when not found
(`NFTokenCreateOffer.cpp:64-71`); `findToken` scans the
candidate page's `sfNFTokens` array for the ID
(`NFTokenUtils.cpp:560-579`). Only then does it delegate
to the shared `nft::tokenOfferCreatePreclaim` with the
issuer, token flags, and transfer fee decoded from the
token ID (`NFTokenCreateOffer.cpp:73-85`).
[FAKTA] Shared preclaim checks, in source order
(`NFTokenUtils.cpp:897-1020`): (1) Transfer-fee trust
line: when the token lacks `flagCreateTrustLines`, the
amount is non-native, and the transfer fee is non-zero,
a missing NFT-issuer account gives `tecNO_ISSUER`; a
missing issuer trust line for the amount's issue gives
`tecNO_LINE`, except that with `featureNFTokenMintOffer`
the line is not required when the NFT issuer is also the
amount issuer; a frozen issuer line gives `tecFROZEN`.
Any of `flagCreateTrustLines`, a native amount, or a zero
fee skips the whole block. (2) Transferability: when the
account is not the NFT issuer and the token lacks
`flagTransferable`, an account that is also not the
issuer's authorized `sfNFTokenMinter` gives
`tefNFTOKEN_IS_NOT_TRANSFERABLE`. (3) A frozen amount
line for the account gives `tecFROZEN`. (4) Buy offers
only: non-positive available funds give
`tecUNFUNDED_OFFER`; the balance source is
`accountFunds` with `fixNonFungibleTokensV1_2` (which
lets an IOU issuer buy with its own currency) and
`accountHolds` without it, both treating frozen balances
as zero. Sell offers skip the funds check entirely, and
the comment at `NFTokenUtils.cpp:944-946` notes buy funds
are not reserved, so an offer can later become unfunded.
(5) A present destination must exist (`tecNO_DST`) and,
with `featureDisallowIncoming`, must not carry
`lsfDisallowIncomingNFTokenOffer` (`tecNO_PERMISSION`).
(6) With `featureDisallowIncoming`, a present owner must
exist (`tecNO_TARGET`) and not disallow incoming offers
(`tecNO_PERMISSION`); without that amendment the owner
account is not re-checked here. (7) With
`fixEnforceNFTokenTrustlineV2` and a non-native amount,
`checkTrustlineAuthorized` runs for the account
(`NFTokenUtils.cpp:1097-1150`): a missing amount-issuer
account gives `tecNO_ISSUER`; the amount issuer itself
passes; under `lsfRequireAuth` a missing line gives
`tecNO_LINE` and an unauthorized line gives `tecNO_AUTH`;
without require-auth the check passes even with no line.
[ANALISIS] Two different `tecNO_LINE` paths exist with
different subjects: the issuer's fee-receiving line in
block (1) and the offer creator's authorized line in
block (7). Block (2) applies to buy offers as well as
sell offers, so a stranger cannot even bid on a
non-transferable token unless they are the authorized
minter.

## A5. Apply: offer creation

[FAKTA] `doApply` delegates to the shared
`nft::tokenOfferCreateApply` with account, amount,
destination, expiration, sequence proxy, token ID, prior
balance, and flags (`NFTokenCreateOffer.cpp:87-102`).
[FAKTA] Apply checks, in source order
(`NFTokenUtils.cpp:1023-1094`): (1) reserve: prior
balance below `accountReserve(ownerCount + 1)` gives
`tecINSUFFICIENT_RESERVE`; exactly equal passes. (2) The
offer ID is `keylet::nftoffer(account, sequence)`. (3) The
offer is inserted into the creator's owner directory;
failure gives `tecDIR_FULL`. (4) The offer is inserted
into the token's sell directory (`keylet::nft_sells`) or
buy directory (`keylet::nft_buys`) by the sell flag, with
the directory page flagged `lsfNFTokenSellOffers` or
`lsfNFTokenBuyOffers` and carrying `sfNFTokenID`; failure
gives `tecDIR_FULL`. (5) The `ltNFTOKEN_OFFER` object is
created with `sfOwner`, `sfNFTokenID`, `sfAmount`,
`sfFlags` (`lsfSellNFToken` for sell, 0 for buy),
`sfOwnerNode`, `sfNFTokenOfferNode`, and `sfExpiration` /
`sfDestination` only when present in the transaction.
(6) The creator's owner count increases by exactly 1 and
the result is `tesSUCCESS`. No funds move at creation:
a buy offer's amount is not escrowed, and a sell offer
does not move the token.
[ANALISIS] Creation cost is one owner-reserve increment
regardless of amount, and the reserve check uses the
prior balance, so the transaction fee itself is not
counted against the reserve it must cover.

## A6. Result codes

[FAKTA] Codes reachable from the paths above, with values
where `include/xrpl/protocol/TER.h` assigns them
explicitly: `temMALFORMED` -299 (`TER.h:87`),
`temBAD_AMOUNT` (`TER.h:89`), `temBAD_EXPIRATION`
(`TER.h:91`), `temINVALID_FLAG` (`TER.h:111`),
`temDISABLED` (`TER.h:114`),
`tefNFTOKEN_IS_NOT_TRANSFERABLE` (`TER.h:186`),
`tecUNFUNDED_OFFER` 103 (`TER.h:284`), `tecDIR_FULL` 121
(`TER.h:287`), `tecNO_DST` 124 (`TER.h:290`),
`tecNO_ISSUER` 133 (`TER.h:299`), `tecNO_AUTH` 134
(`TER.h:300`), `tecNO_LINE` 135 (`TER.h:301`),
`tecFROZEN` 137 (`TER.h:303`), `tecNO_TARGET` 138
(`TER.h:304`), `tecNO_PERMISSION` 139 (`TER.h:305`),
`tecNO_ENTRY` 140 (`TER.h:306`),
`tecINSUFFICIENT_RESERVE` 141 (`TER.h:307`), and
`tecEXPIRED` 148 (`TER.h:314`). `tesSUCCESS` is the only
success code on these paths.

## A7. Negative cases and limits

[FAKTA] Negative summary: disabled feature, stray flag
bit, negative amount under the fix, IOU amount on an
only-XRP token, zero IOU amount, zero XRP buy amount,
zero expiration, owner/sell-flag mismatch, owner or
destination equal to the account, buy destination without
the fix, expired offer, token not in the expected
directory, missing issuer/line/frozen fee line,
non-transferable token from a stranger, frozen account
line, unfunded buy, missing or disallowing destination,
missing or disallowing owner, unauthorized trust line,
insufficient reserve, and full directories. Each maps to
a harness case in INDEX.md.
[ANALISIS] The harness models branch outcomes with
synthetic inputs (amount kind, sign, presence flags,
amendment toggles); it does not serialize transactions,
verify signatures, execute postfiatd, or observe a
ledger. Directory-full and reserve outcomes are modeled
as booleans and a numeric boundary, not as real directory
or fee-schedule state. Amendment enablement on any live
network is not established by this pack.
[ESTIMASI] None. No quantities are estimated; every
number above is a source constant or a harness input.
