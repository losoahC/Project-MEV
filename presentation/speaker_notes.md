# MEV Research Presentation — Speaker Script

## Use this folder

- Open `slides.html` in a current desktop browser. It contains 32 English slides and the embedded graph.
- Use Left/Right or Space to navigate, F for fullscreen, N for notes, O for contents, and G for the graph. Escape closes the graph.
- Open `arbitrage_graph.html` for the standalone graph. Both HTML files embed their data and work offline. Public source and explorer links require internet access.
- Edit the paragraphs below to rehearse. Section numbers match slide numbers. The script is a separate editable text document, not a live two-way editor for the HTML notes.
- The graph retains the bounded 23,106-transaction evidence set. It is not the complete transfer universe of the 104,064-transaction unified ledger. Native quantities, claims, fees, and reference-value allocations keep their original definitions.
- Non-English or confusable token symbols are displayed using their contract identifier rather than an invented English ticker.

## Speaking sequence

Slides 1–9: mechanisms. Slides 10–12: incident and scope. Slides 13–19: methods. Slides 20–21: real cases. Slides 22–30: distribution and conclusions. Slides 31–32: sources and evidence index.

## Slide 01: Who profits from urgent swaps?

[Open this slide](slides.html#slide=1)

Today I will explain how urgent swaps create trading opportunities and how the resulting value is distributed. We begin with MEV, its history, and the roles involved in block production. We then review the Binance incident using the source provided by our professor. Finally, we examine our identification rules, actual transaction cases, and earnings calculations. Our main focus is DEX arbitrage. Sandwich attacks provide a useful comparison because they make the effect of transaction order especially clear. Throughout the talk, I will distinguish teaching examples, observed cash flows, reference-price estimates, and conditional replay results.

**Sources:** [https://ethereum.org/en/developers/docs/mev/](https://ethereum.org/en/developers/docs/mev/) ; [https://binance.lamps.works/?tab=breakdown](https://binance.lamps.works/?tab=breakdown)

## Slide 02: Three questions

[Open this slide](slides.html#slide=2)

These are the three questions that organize the presentation. The first section introduces the economic mechanisms without requiring blockchain expertise. The second establishes the incident context and clarifies the meaning of frozen, movable, and permanently unrecoverable. The final section connects those ideas to the project. We reconstruct quantities before interpreting profit, and we separate the broader execution-value budget from the narrower catalogue of verified closed units. The interactive graph will connect the roles, addresses, and individual transactions after we have explained the evidence behind them.

**Sources:** [https://ethereum.org/en/developers/docs/mev/](https://ethereum.org/en/developers/docs/mev/) ; [https://support.uniswap.org/hc/en-us/articles/19387081481741-What-is-a-sandwich-attack](https://support.uniswap.org/hc/en-us/articles/19387081481741-What-is-a-sandwich-attack)

## Slide 03: MEV: transaction order has economic value

[Open this slide](slides.html#slide=3)

MEV is not the name of a particular bot, and a high gas fee is not its definition. The central idea is that transaction order can change the state of a smart contract and therefore change who can earn value. A public mempool is a collection of transactions waiting for inclusion in a block. Searchers can observe public transactions and current pool states, then submit their own transactions. Builders and proposers influence whether and where those transactions are included. The standard definition describes additional value relative to ordinary block rewards and gas fees. It does not make all fees incident-caused MEV.

**Sources:** [https://ethereum.org/en/developers/docs/mev/](https://ethereum.org/en/developers/docs/mev/)

## Slide 04: From miner to maximal extractable value

[Open this slide](slides.html#slide=4)

The 2019 Flash Boys 2.0 paper systematically studied DEX arbitrage bots, priority gas auctions, and miner extractable value. Flashbots formed in 2020, followed by its Auction Alpha in January 2021. In September 2022, the Merge moved Ethereum from proof of work to proof of stake. Mining stopped being part of Ethereum mainnet block production, but ordering opportunities remained. This helps explain the shift from the term miner extractable value to maximal extractable value. The architecture discussed here is Ethereum-specific. TRON uses different consensus and resource-fee mechanisms, so we do not copy the Ethereum auction model onto it.

**Sources:** [https://arxiv.org/abs/1904.05234](https://arxiv.org/abs/1904.05234) ; [https://docs.flashbots.net/flashbots-auction/overview](https://docs.flashbots.net/flashbots-auction/overview) ; [https://ethereum.org/en/roadmap/merge/](https://ethereum.org/en/roadmap/merge/)

## Slide 05: Who finds, builds, relays, and proposes?

[Open this slide](slides.html#slide=5)

A miner and a builder are not interchangeable terms. Miners competed under proof of work. In the current Ethereum model, a builder organizes the execution payload, while a selected validator acts as proposer. A relay checks and routes candidate blocks between them. Searchers can earn from trading without becoming validators. A DEX pool is a smart contract, and an LP supplies liquidity to it; neither is automatically an ordering actor. One organization can perform several roles, but an address label or a shared execution contract does not establish common beneficial ownership. That distinction will matter when we discuss who retained value.

**Sources:** [https://ethereum.org/en/roadmap/merge/](https://ethereum.org/en/roadmap/merge/) ; [https://docs.flashbots.net/flashbots-mev-boost/block-builders](https://docs.flashbots.net/flashbots-mev-boost/block-builders) ; [https://docs.flashbots.net/flashbots-mev-boost/relay](https://docs.flashbots.net/flashbots-mev-boost/relay) ; [https://docs.flashbots.net/flashbots-mev-boost/introduction](https://docs.flashbots.net/flashbots-mev-boost/introduction)

## Slide 06: The auction: who bids to whom?

[Open this slide](slides.html#slide=6)

There are two layers of competition. Searchers compete to have their transaction combinations included by builders. Builders then compete to have an entire candidate block proposed. Relays validate candidate blocks and promised payments. MEV-Boost compares valid offers from connected relays, and the proposer signs a blinded block before receiving the full payload. The numbers here are teaching assumptions, not observed bids from this incident. If builder B receives 0.50 ETH and pays 0.40 ETH onward, 0.10 ETH remains before other costs. The receipt and the onward payment must not both be counted as new extraction.

**Sources:** [https://docs.flashbots.net/flashbots-mev-boost/block-builders](https://docs.flashbots.net/flashbots-mev-boost/block-builders) ; [https://docs.flashbots.net/flashbots-mev-boost/relay](https://docs.flashbots.net/flashbots-mev-boost/relay) ; [https://docs.flashbots.net/flashbots-mev-boost/introduction](https://docs.flashbots.net/flashbots-mev-boost/introduction)

## Slide 07: DEX arbitrage: turn a price gap into earnings

[Open this slide](slides.html#slide=7)

The searcher buys where the executable price is lower and sells where it is higher. In this example, buying and selling one ETH produces 100 USDC before the listed execution and inclusion costs. Deducting 10 USDC of gas-equivalent cost and a 30 USDC inclusion payment leaves 60 USDC. Pool fees are already inside the assumed executable quotes, so we do not deduct them again. The legs can often execute in one atomic transaction, although failure and gas costs still matter. The two pools need not belong to different DEX brands. The official 1,000-to-1,045 ETH example is a separate public case, not our teaching calculation.

**Sources:** [https://ethereum.org/en/developers/docs/mev/](https://ethereum.org/en/developers/docs/mev/) ; [https://eth.blockscout.com/tx/0x5e1657ef0e9be9bc72efefe59a2528d0d730d478cfc9e6cdd09af9f997bb3ef4](https://eth.blockscout.com/tx/0x5e1657ef0e9be9bc72efefe59a2528d0d730d478cfc9e6cdd09af9f997bb3ef4)

## Slide 08: Sandwich attack: trade around the user

[Open this slide](slides.html#slide=8)

This constant-product teaching example follows the mechanism described by Uniswap. It is not an observed Binance transaction. With no front leg, the user receives about 0.909091 ETH for 1,000 USDC. The bot first spends 500 USDC to buy about 0.476190 ETH. The user then receives only about 0.828157 ETH. Finally, the bot sells its ETH back for about 597.065463 USDC. Gross earnings are 97.065463 USDC; subtracting an assumed 20 USDC cost leaves 77.065463 USDC. The user minimum output is 0.82 ETH, so the swap can still execute. User output loss and bot profit are different quantities.

**Presentation cue:** Click Normal swap, then Sandwiched swap. Compare the identical user input and different output.

**Sources:** [https://support.uniswap.org/hc/en-us/articles/19387081481741-What-is-a-sandwich-attack](https://support.uniswap.org/hc/en-us/articles/19387081481741-What-is-a-sandwich-attack) ; [https://docs.uniswap.org/contracts/v2/concepts/advanced-topics/pricing](https://docs.uniswap.org/contracts/v2/concepts/advanced-topics/pricing)

## Slide 09: Two mechanisms, different evidence

[Open this slide](slides.html#slide=9)

Both mechanisms exploit the economic value of ordering, but they should not be classified with the same shortcut. An arbitrageur can trade an existing price discrepancy without attacking a particular user. A sandwich strategy deliberately places trades around a target. We focus on DEX arbitrage, as recommended by the professor, and use sandwiching to explain ordering effects and counterfactual replay. In either case, a profitable observed strategy and proof that one target caused the earnings are separate claims. With these mechanisms established, we can now ask why the Binance incident created concentrated trading opportunities.

**Sources:** [https://ethereum.org/en/developers/docs/mev/](https://ethereum.org/en/developers/docs/mev/) ; [https://support.uniswap.org/hc/en-us/articles/19387081481741-What-is-a-sandwich-attack](https://support.uniswap.org/hc/en-us/articles/19387081481741-What-is-a-sandwich-attack)

## Slide 10: The incident: conversion before freezes

[Open this slide](slides.html#slide=10)

This is a concise recap of the professor-provided static Breakdown page. It records the initial sweep, rapid movement and conversion, and subsequent issuer freezes. The economic question is what happened during that conversion window. Swapping quickly into ETH could reduce exposure to a stablecoin issuer freeze, but large urgent trades can receive very poor execution. That creates opportunities for counterparties and arbitrageurs. We use the page to establish context, not to claim that we independently proved the intrusion mechanism or attacker identity. The source also distinguishes verified observations from inferred attribution.

**Sources:** [https://binance.lamps.works/?tab=breakdown](https://binance.lamps.works/?tab=breakdown)

## Slide 11: Frozen, movable, and unrecoverable

[Open this slide](slides.html#slide=11)

The question of how much is permanently unrecoverable needs a precise answer: the linked page does not publish that dollar total. It reports approximately 2.7 billion dollars frozen or seized and separately lists assets described as gone or movable. Freezing does not itself prove that funds were returned to their original owner. Similarly, funds that can move or have not yet been recovered are not necessarily permanently unrecoverable. We therefore do not subtract frozen value from a theft estimate to manufacture a final loss figure. The source uses a static ETH mark of about 2,250 dollars, not a current market quote.

**Sources:** [https://binance.lamps.works/?tab=breakdown](https://binance.lamps.works/?tab=breakdown)

## Slide 12: Research focus and event scope

[Open this slide](slides.html#slide=12)

Our research focuses on market execution and value distribution, rather than claiming a complete recovery audit. We identify affected pools and reconstruct how other participants traded during the conversion window. The common-window verification set contains 834 targets and 104,064 unique transactions. The original strict closed-unit catalogue spans 3,311 blocks and is not identical to that common window. The interactive flow graph is another bounded evidence set. These distinctions matter because totals from different samples cannot simply be added. After defining scope, we turn to the data fields and identification rules before examining real cases.

**Sources:** [https://binance.lamps.works/?tab=breakdown](https://binance.lamps.works/?tab=breakdown)

## Slide 13: Method: reconstruct first, then classify

[Open this slide](slides.html#slide=13)

The pipeline does not reduce everything to one isMEV flag. Receipts and successful traces establish quantities. Pool identity and operating boundaries make those quantities interpretable. Accounting then establishes observed earnings after costs. For sandwiches, a bracketing structure is only a candidate. We first reproduce the actual historical prefix, then remove specified front legs and re-execute the target. If the counterfactual changes the input or reverts, its output cannot be treated as the same-input loss. This sequence separates candidate discovery, cash-flow verification, and causal evidence.

**Sources:** new/src/decoding/extended_events.py | new/src/arbitrage/accounting.py | new/src/arbitrage/strategy_accounting.py | new/src/arbitrage/joint_front_replays.py

## Slide 14: What the code reads on chain

[Open this slide](slides.html#slide=14)

The code reads concrete on-chain fields, not just explorer labels. Swap logs describe exchange activity. Transfer logs and successful native call traces establish asset movement. Trace-tree validation prevents a failed parent call from leaving apparently successful child transfers in the accounting. Block number and transaction index establish order. PoolId matters because one V4 manager can settle many independent pools. Gas is calculated from receipt gas used and effective gas price. We also verify pool metadata or factory relationships because ABI-compatible logs alone cannot identify a DEX brand.

**Sources:** new/src/decoding/extended_events.py: extended_swap | new/src/arbitrage/accounting.py: native_flows

## Slide 15: The strict positive-cycle code branch

[Open this slide](slides.html#slide=15)

This is the actual decision branch, with formatting adjusted for the slide. The mechanical predicate first rules out unexplained residual assets, missing pool identities, and position-related complications. The pool-side reconstruction must then agree exactly with operating gross earnings. Finally, net retention after recorded costs must be positive. A unit that fails one of these conditions does not receive this strict label. This label verifies a closed profitable operating unit; it does not independently prove that all of its earnings were caused by one associated target transaction.

**Sources:** new/src/arbitrage/strategy_accounting.py: 57-64 | strategy_accounts_v4.json

## Slide 16: Event association in the code

[Open this slide](slides.html#slide=16)

The association rule compares a pair of ordering keys: block number and transaction index. Within a block, a smaller index executes earlier. A later transaction in the same pool can enter the associated set, but that set can still contain ordinary trading. For V4, comparing only the manager address would be too coarse because different PoolIds can have unrelated activity. We preserve before-target and unrelated-pool controls. This is useful candidate discovery and scope definition, but it cannot by itself establish incident-induced MEV.

**Sources:** new/src/event_allocation/allocate.py: Pools.first and subsequent_allocation

## Slide 17: Historical replay: a specified intervention

[Open this slide](slides.html#slide=17)

We have 319 joint block interventions covering 372 unique target transactions. The first requirement is to reproduce the actual transaction prefix. We then remove specified front transactions and compare the target execution. A revert or changed input is recorded as such, not converted into a zero-output loss. Each block begins from its own historical state. We therefore cannot sum these local experiments and call the result a continuous whole-event equilibrium effect. This method answers a narrower but defensible question: what did this specified ordering intervention change under the recorded historical conditions?

**Sources:** new/data/processed/mev_full_window/joint_front_replays.json | new/src/arbitrage/joint_front_replays.py

## Slide 18: Wrapping, claims, and borrowed principal

[Open this slide](slides.html#slide=18)

A received token is not automatically profit. Borrowed ETH creates a liability, and wrapped tokens or V4 claims can represent an existing underlying asset rather than additional value. The largest Comet order illustrates the issue. It involves about 28.60 million USDT of collateral and roughly 10,041.44 WETH of new debt. Historical position adjustments produce about 6.14 million dollars of reference equity increase, rather than treating all collateral or all received ETH as earnings. These adjustments are necessary before calculating an operating boundary result.

**Sources:** new/src/event_allocation/ethereum_journal.py: position_adjustments | comet_resolver_equity.json

## Slide 19: Gas, priority fees, and real payments

[Open this slide](slides.html#slide=19)

Before looking at the real cases, we need a consistent fee rule. Priority fees are part of gas, so adding gas and priority would double-count them. Direct payments already appear as actual cash outflows and must not be deducted again from observed net flow. We add identified payments back only when constructing a before-payment gross measure. Pool fees are already embedded in received quantities. The next arbitrage example has zero priority fees but a substantial direct block payment, illustrating why gas alone misses real competition. On TRON, we use actual receipt fees and leave unobserved external energy-rental costs unresolved.

**Sources:** new/src/arbitrage/accounting.py: cashflow | new/src/arbitrage/indirect_payments.py | new/src/event_allocation/tron_journal.py

## Slide 20: Real arbitrage: 0.160412 ETH retained

[Open this slide](slides.html#slide=20)

This is transaction 0xb7122c...7c5b6 in block 26,300,821, index 175. Both pools trade WBTC and WETH. One is Uniswap V3; the other passed factory-identity checks but has no confirmed DEX brand in the project. Non-WETH operating residuals and non-ETH/WETH pool residuals are empty. Pool-side surplus matches operating gross earnings. After the direct block payment and execution gas, the stated operating boundary retains 0.1604120473 ETH. That boundary includes a gas-paying EOA and an execution address, without verified common beneficial ownership. The transaction proves observed arbitrage surplus, not standalone incident causality.

**Presentation cue:** Open the transaction graph. Point out the two pools, wrapper, execution contract, and block payment.

**Sources:** [https://etherscan.io/tx/0xb7122cf480699c94bccc161f147dfde4fc207e0db0e6da0249fff284af47c5b6](https://etherscan.io/tx/0xb7122cf480699c94bccc161f147dfde4fc207e0db0e6da0249fff284af47c5b6)

## Slide 21: Real sandwich: output effect versus earnings

[Open this slide](slides.html#slide=21)

In block 26,301,699, the front transaction is at index zero, the target at index two, and the back transaction at index three. The current strict strategy account reports 92.622597 ETH gross, a verified indirect payment of 90.495703 ETH, and 0.091689 ETH of gas. Net operating retention is 2.035205 ETH. In the historical intervention, removing the specified front leg improves target output by 74.457361 ETH while preserving the target input and successful execution. These are different quantities: target output effect, operating profit, and competitive payment. The two real cases show how the rules become transaction evidence; next we aggregate the verified units.

**Presentation cue:** Open the front/back paths. Use the transaction selector to inspect both legs, then return with Escape.

**Sources:** [https://etherscan.io/tx/0x662ff54a34a6f1fa258b01c57aff1d7f53601699fe4f1f8a8a66a0f76cae7c74](https://etherscan.io/tx/0x662ff54a34a6f1fa258b01c57aff1d7f53601699fe4f1f8a8a66a0f76cae7c74)

## Slide 22: How much was earned? Two estimands

[Open this slide](slides.html#slide=22)

The first total is a native-asset operating result from strict closed units. The second is a broader reference-price execution edge, including inventory-based trading. A trader can sell existing inventory at a favorable price without completing a buy-and-sell cycle in one transaction. The reference edge measures that execution advantage; it does not recover historical inventory acquisition cost, every external hedge, or ultimate corporate profit. The original 3,311-block catalogue is also not identical to the newer common window. The estimates are complementary, but overlapping transactions and different estimands prevent additive interpretation.

**Sources:** new/data/processed/mev_full_window/strategy_accounting_v4_summary.json | new/data/processed/event_allocation/allocation_by_role.json

## Slide 23: Verified closed units: who receives the surplus?

[Open this slide](slides.html#slide=23)

This slide follows one consistent set of strict closed units. Gross surplus is 1,655.216112 ETH. Operating boundaries retain 244.618802 ETH. The block-receipt stage receives 1,350.548232 ETH, and base fees burn 60.049079 ETH. These components reconcile exactly before display rounding. About 81.6 percent enters the block-receipt stage. That stage includes identified direct and indirect payments plus priority fees. It is not verified builder corporate profit, because some receipts are paid onward to proposers. We now widen the view to the common-window reference allocation, which uses a different scope and valuation basis.

**Presentation cue:** Emphasize the exact decomposition and the distinction between receiving-stage value and final owner profit.

**Sources:** new/data/processed/presentation_graph/closed_cycle_distribution.json | strategy_accounts_v4.json

## Slide 24: Common-window reference-value allocation

[Open this slide](slides.html#slide=24)

The broader budget shows several economic stages, not a single group receiving everything. The priced component of trading operating-address edge is about 51.27 million dollars. Block receipts are about 35.88 million, pool trading inventory about 15.18 million, and known order operating boundaries about 6.48 million. These are four major categories rather than the full signed budget. Associated ordinary trading and unpriced participant assets remain relevant limits. The 115.93 million dollar target shortfall is a reference execution measure, not automatically a whole-event causal MEV loss or permanently unrecoverable value.

**Sources:** new/data/processed/event_allocation/allocation_by_role.json | summary.json

## Slide 25: LP inventory: valuation time changes the result

[Open this slide](slides.html#slide=25)

The same swap inventory can look different under different valuation times. On TRON, trade-time reference value is approximately positive 6.40 million dollars, while the same inventory changes marked at the common endpoint are approximately negative 1.71 million. Ethereum changes are about 8.78 million at trade time and 9.09 million at the endpoint, with unpriced pool claims still retained separately. These columns cannot be added. They hold non-trading capital flows fixed and do not measure an individual LP portfolio, initial holdings, or a second independent fee income stream.

**Sources:** new/data/processed/event_allocation/lp_inventory_valuations.json

## Slide 26: After block receipt: proposer redistribution

[Open this slide](slides.html#slide=26)

These columns are not two profit pools that can be added. The primary incident-associated budget and whole-block settlement use different scopes. We reconstruct relevant native settlements over 3,138 blocks and match relay evidence and actual payments for 2,794 of them. A matched proposer payment proves that a payment occurred, not that the incident generated all of it. When value moves from a block-receiving address to a proposer, it is downstream redistribution. Its primary additive value is therefore zero. The 344 blocks without a matched relay record are not treated as zero-payout blocks.

**Sources:** new/data/processed/event_allocation/proposer_secondary_allocation.json | whole_block_native_settlements.json

## Slide 27: Bitquery comparison: align definitions first

[Open this slide](slides.html#slide=27)

Bitquery provides an external research comparison, not a target number we force our results to match. Price timing, stablecoin treatment, cutoff times, and potentially the transaction universe differ. The public article does not expose a complete transaction-level universe that we can align exactly. We also archived coarser Hyperliquid history for sensitivity analysis, which is not a missing one-minute replication. Therefore, neither numerical proximity nor the difference between totals is a valid error rate. With these definitions explicit, we can use the graph to connect economic roles to the underlying transaction evidence.

**Sources:** [https://bitquery.io/investigations/binance-hack-who-profited](https://bitquery.io/investigations/binance-hack-who-profited)

## Slide 28: Who sends assets to whom, and who earns?

[Open this slide](slides.html#slide=28)

This is the macro-to-micro evidence explorer. Start with observed role-to-role flows, then click a role to expand addresses. Click an address or a flow to inspect transaction evidence. The arbitrage-operator view groups verified operating units by gas-paying EOA while retaining their execution boundaries. Opening a unit reveals actual pool, wrapper, execution, and block-payment paths with net earnings. Solid edges represent observed asset flows, dashed edges only pool/order association, and dotted edges wrapping conversions. The reference-value graph is a separate mode. This is a bounded graph of 23,106 transactions, not the entire 104,064-transaction unified ledger.

**Presentation cue:** Start with Macro flows. Click Trading operators, open an address or unit, then inspect a transaction. Use Back one level to return. Keep Reference allocation separate.

**Sources:** Original flow evidence + strict-cycle receipts/traces + TRON common-window receipts; press G

## Slide 29: What the evidence does and does not establish

[Open this slide](slides.html#slide=29)

Completing a ledger does not mean that every research estimand becomes identifiable. Valuing all target-wallet changes is different from valuing every participant asset or claim. Operating boundaries are not verified corporate ownership. Local replay interventions are not a continuous equilibrium counterfactual. Whole-block payment verification is not an estimate of the incident share. We preserve unknown quantities and unpriced asset vectors instead of inserting zeros. Within these stated boundaries, however, the observed strict-unit earnings and recorded redistribution are reproducible and useful findings.

**Sources:** new/data/processed/event_allocation/summary.json | archived unified allocation research

## Slide 30: Conclusions: verified earnings, layered attribution

[Open this slide](slides.html#slide=30)

Our main result is not simply a large loss number. We show how DEX price dislocations become observable trading earnings, and we verify those earnings with quantities, costs, and an independent pool-side bridge. The strict sample contains 2,483 positive closed units retaining 244.6188 ETH. About 81.6 percent of the same gross surplus reaches the block-receipt stage, illustrating competitive redistribution. Broader inventory and LP reference-value changes use a different scope and are shown separately. Sandwich replay provides evidence for specified local ordering effects. We do not turn these findings into unsupported claims about permanent unrecoverability, final corporate profit, or whole-event causal MEV.

**Sources:** [https://binance.lamps.works/?tab=breakdown](https://binance.lamps.works/?tab=breakdown)

## Slide 31: Public sources and examples

[Open this slide](slides.html#slide=31)

These sources support the definitions, historical milestones, role descriptions, and teaching mechanisms. The Lamps page is the professor-provided static incident account, not our independent recovery audit. The Ethereum documentation cites the separate published arbitrage example. Our project examples use their own transaction hashes, archived receipts, traces, and replay records. The teaching AMM numbers are explicitly hypothetical. Public source links require internet access, but the slide deck and graph data are embedded and work locally without those links.

**Sources:** [https://ethereum.org/en/developers/docs/mev/](https://ethereum.org/en/developers/docs/mev/) ; [https://arxiv.org/abs/1904.05234](https://arxiv.org/abs/1904.05234) ; [https://binance.lamps.works/?tab=breakdown](https://binance.lamps.works/?tab=breakdown)

## Slide 32: Code and evidence index

[Open this slide](slides.html#slide=32)

This index connects the presentation to the research implementation. The repository paths are identifiers for audit and follow-up, rather than dependencies of this portable folder. The strict decision branch and association excerpt are already embedded in the slides. All graph records needed for this presentation are embedded in both HTML files, including source paths and transaction links. The standalone graph provides the same interaction independently of the deck. This Markdown file remains editable, and its numbered sections correspond exactly to the slide order.

**Sources:** Research source-code paths; embedded English graph and editable speaker script
