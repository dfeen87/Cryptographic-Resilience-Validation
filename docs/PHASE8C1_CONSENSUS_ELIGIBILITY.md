# Phase 8C.1 observable consensus eligibility

## Chain context and bounds

Each measurement names its chain context, source, observed tip height and
hash, previous median time past and the single candidate next block.
The versioned `utxo_temporal_eligibility` context contract uses
`candidate_height = tip_height + 1`. It does not construct a candidate
transaction or assume a future chain. The modern mainnet profile requires
the tip to reach Taproot activation. The historical height-100 cohort is
explicitly pre-CLTV, so the analyzer does not apply modern script-locktime
activation rules retroactively. The Regtest fixture supplies and checks
Core's reported tip context under the controlled deployment rules.

| Condition | Interpretation |
| --- | --- |
| Confirmed coinbase | The confirmed creation height is candidate height minus confirmations. Consensus requires candidate height minus creation height to be at least 100. A coinbase with 100 confirmations can pass this gate for the next block even when the wallet still labels it immature. |
| Supported modern CLTV height | The script operand must have the same type as transaction nLockTime and be no larger than it, with a non-final input sequence. The minimum feasible nLockTime is the operand. Bitcoin's strict transaction-finality comparison requires it to be less than candidate height. At equality the temporal gate fails. |
| Supported modern CLTV time | The same strict comparison uses the previous tip's median time past under BIP113. The height/time threshold is 500,000,000. A timestamp equal to median time past does not satisfy next-block finality for that CLTV route. |
| Relative locktime | The supported Phase 8C templates do not evaluate BIP68/112 sequence locks. A relevant route that would require CSV or additional transaction conditions stays unsupported or unresolved. |
| Unconfirmed output | An unconfirmed row is a node-local dependency. Parent inclusion, mempool policy and survival of the output are unresolved. Output-script key visibility alone in that row establishes node-local material only. |
| Unknown template or absent script | Report unsupported or unresolved as appropriate. Unsupported alternatives cannot establish that unrestricted spending is possible. |

These are observable temporal gates. Authorization possession, signatures,
full consensus validity, mempool policy, fees, transaction propagation,
operational wallet availability and settlement stay unestablished. The
wallet's reported `safe` and `solvable` are separate caller-visible fields.
A passing supported route does not establish inventory completeness.
A failed modeled CLTV route yields an overall known unsatisfied state only
when the analyzed template has no unresolved alternative route.

The primary joint matrix cross-tabulates mutually exclusive cryptographic and
eligibility categories. The dedicated `same_route_known_temporal_sats`
measure requires one supported route with both established hypothetical
public-key exposure and satisfied observable temporal conditions. Service
clock, public disclosure evidence and settlement cannot be inferred from
one another. A CLTV route can carry cryptographic exposure even while
its temporal gate is unsatisfied. A key in node-local mempool output data is
reported apart from confirmed chain material. Phase 8C's original result
types and conventions remain available under their original contracts.

Sources include pinned [Core consensus maturity and finality](https://github.com/bitcoin/bitcoin/blob/v30.2/src/consensus/tx_verify.cpp),
[Core script locktime checks](https://github.com/bitcoin/bitcoin/blob/v30.2/src/script/interpreter.cpp),
[Core wallet maturity](https://github.com/bitcoin/bitcoin/blob/v30.2/src/wallet/wallet.cpp),
[BIP65](https://bips.dev/65/), [BIP68](https://bips.dev/68/), [BIP112](https://bips.dev/112/) and
[BIP113](https://bips.dev/113/).
