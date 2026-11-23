"""English-only graph copy and payload for the portable presentation package."""
import base64
import gzip
import json
import re
from pathlib import Path

ROOT=Path(__file__).resolve().parents[2]
ASSETS=Path(__file__).with_name('flow_explorer_assets')
HAN=re.compile(r'[\u3400-\u9fff]')

COPY=r'''首轮目标交易造成池库存变化；后续关联交易形成库存承接、操作地址参考价差与费用分配。自然交易仍在关联集合中。|Target trades change pool inventory. Later associated trades distribute reference execution value and fees. Ordinary trading is still included.
搜索覆盖整个已归档图谱。打开单笔交易时显示完整路径，不按左上资产筛选裁切；地址网络仍应用当前时间和币种。|Search covers the archived graph. A transaction opens its full recorded path. Address views still apply the time and asset filters.
实线是该组交易中的真实资产流，虚线仅为与目标交易的同池 / 顺序关联。网络按结算合约地址合并，|Solid edges show observed asset flows. Dashed edges show pool/order associations only. Settlement contracts are aggregated; 
从角色总览，追到地址与单笔交易。实线为真实资产流，虚线只表示事件关联，点线为包装凭证转换。|Explore roles, addresses, and transactions. Solid: asset flow. Dashed: association. Dotted: wrapping conversion.
本图谱为有界证据集。关联记录保留了此目标，但未据此虚构转账。请在区块浏览器检查原始交易。|This is a bounded evidence set. The target association is recorded, but its transfers are not included here. Check the original transaction in an explorer.
这是共同窗口已定价部分的两阶段分配，单位为美元参考价值。箭头不是字面意义上的美元转账。|Two-stage allocation of the priced component in the common window, measured in reference USD. Edges are economic allocations, not literal dollar transfers.
这些是资产周转流量，含交换双向腿与中间转账，不能相加当作被盗额、执行损失或套利利润。|Turnover includes both swap legs and intermediary transfers. It is not additive theft, execution loss, or profit.
日志顺序。回调可能使日志发出顺序不同于调用发起顺序，不强行拼接为资金调用时间线。|log order. Callbacks can change emission order relative to call initiation. This is not a forced funding timeline.
节点大小随本层流记录条数变化，单合约边宽按数量的对数缩放；全部资产模式按条数。|Node size follows record count. Edge width uses log quantity for one asset, or record count for all assets.
共同窗口参考价值分配中的经济环节。此节点不是经过最终所有权认证的个人或企业。|An economic stage in the common-window reference allocation. This is not a verified beneficial owner or corporate profit account.
笔交易，本实际图谱不是其全部逐笔转账全集。这里连接原资金流、严格闭合套利及 | transactions. This graph is not the complete transfer universe. It connects the original flow set, strict closed units, and 
这是经济参考价值分配，不是某地址直接转出美元，也不能把这条边标成已证实因果 |This is reference-value allocation, not a direct dollar transfer or verified causal 
转账周转量不等于损失或利润。收益按列示操作边界核验，收款不证明共同所有权。|Turnover is not loss or profit. Earnings use the stated operating boundary. Receipt does not prove ownership.
点击节点下钻 · 点击连线查证据 · 滚轮缩放 · 拖动画布 / 节点|Click nodes to drill down; edges for evidence. Scroll to zoom; drag to pan or move nodes.
合并净额已经消除同次包装的重复计数。图中点线为包装凭证转换，不冒充 |combined net removes duplicate wrapping. Dotted edges record wrapping conversions, not invented 
的目标交易存在可核验先后关系，不是一笔资金转账，也不单独证明因果 | records link a target by pool and order. This is not a transfer or standalone causal 
分组展示，并保留每个单元的执行地址边界。没有认证最终企业所有权。|groups retain each execution boundary. Beneficial ownership is not verified.
点右侧单元，可核验完整路径。边界净额不在不同地址之间重复加总。|Open a unit on the right for its full path. Do not sum the same boundary earnings across its addresses.
下各单元交易不重叠。执行地址保留，不据此推断共同受益所有人。|groups use transaction-disjoint units. Execution addresses remain separate; shared ownership is not inferred.
未计未取得报价的外部能源租赁或场外对冲成本。此案例不沿用 |External energy rental and off-chain hedge costs are not established. This case does not use the 
共同窗口参考价值分配 · 固定口径，不受实际转账筛选影响|Common-window reference allocation; fixed scope, independent of transfer filters
包装凭证转换，非额外转账或利润；完整清单保留全部记录。|wrapping conversions, not extra payment or profit. All records remain in the list.
这张图与实际转账图的样本、价格和估计对象不同。不能把 |Scopes, prices, and estimands differ from the transfer graph. Do not treat 
净留存为整个操作单元扣费结果，不按当前币种筛选拆分。|Net retention covers the full unit after recorded costs; it is not split by the asset filter.
这些地址进入关联集合，不自动获得“已验证套利”标签。|Association alone does not verify arbitrage.
条跨角色流向。角色内转账保留在地址层与逐笔清单中。| inter-role flows. Within-role transfers remain in address views and evidence lists.
回执，其关联操作地址不自动判为套利者。图谱对 | receipts. Associated operators are not automatically arbitrageurs. For 
个人最终利润。关联目标不单独证明事件因果。| personal final profit. A target association alone does not establish incident causality.
仅同池、排序关联，不是目标直接给套利者付款|Pool/order association only, not a direct target-to-bot payment
操作地址 · 实际资金流，收益判定逐案展示|operators: observed flows; earnings assessed case by case
点线 / 包装转换：凭证增减，不是额外转账|Dotted wrapping conversion: claim change, not an extra transfer
收益属于列示的整个操作边界，不能视作该 |Earnings belong to the stated operating boundary, not the 
参与方未定价资产仍保留原币，不视为零。|Unpriced participant assets remain in native units, never assumed zero.
已归档回执，不把未显示记录当作不存在。| archived receipts. Undisplayed records are not assumed absent.
已验证闭合套利 · 当前净留存最高的 |Verified closed units: top 
该目标交易未包含在本图谱的实际流记录中|Target not included in the recorded flow subset
严格闭合收益单列。未定价资产不伪造 |closed-unit earnings are separate. Unpriced assets have no invented 
条地址连线。回执费用另标。点线为 | address edges. Receipt fees are marked separately. Dotted edges show 
属于完整边界，不是该地址个人利润|Full-boundary total, not this address alone
条记录。完整筛选清单可逐笔下钻。| records. The full filtered list supports transaction drilldown.
没有可靠美元估值，保留原币数量。|No reliable USD mark; native quantity is retained.
虚线：同池 / 顺序关联，非转账|Dashed: pool/order association, not a transfer
包装合约的实际路径。原生币与 |wrapping contract paths. Native and 
原资金流证据集的历史参考估值：|Historical mark from the original flow evidence set: 
合并多笔交易后，画布只显示前 |Across these transactions, the canvas shows the top 
回执，以及明确标注的回执费用。| receipts, plus explicitly marked receipt fees.
虚线：关联 · 点线：包装转换|Dashed: association; dotted: wrapping
角色总览 · 点击角色展开地址|Role overview; click a role to see addresses
不与新共同窗口价值分配混加。|Do not add this to the common-window allocation.
个当前链与时间内完整闭合单元| complete units within the chain/time filter
本图谱证据集中没有匹配记录。|No matching record in this evidence set.
输入完整或部分地址、交易哈希|Full or partial address / transaction hash
个。可用完整地址搜索定位。|. Search a full address for a specific match.
地址清单（按本层流量排序）|Addresses ranked by displayed flow
已验证 · 闭合多池正收益|Verified: closed, profitable multi-pool unit
二次付款也不新增主损失。|secondary payment does not add primary loss.
代币精度引用归档的当前 |token decimals use archived current 
全部资产 · 分币种列示|All assets; quantities kept separate
多资产闭合案例 · 与 |multi-asset case; separate from 
查看有闭合证据的操作单元|View verified closed units
个字符，支持完整地址、| characters. Use an address, 
操作单元 / 单笔交易|Operating unit / transaction
日志、成功原生币调用、|logs, successful native calls, 
画布为数量最大的至多 |Canvas: up to 
转账 / 费用记录条数|Transfer / fee record count
个地址，清单显示前 | addresses; the list shows the first 
个完整操作单元，共 | complete units across 
仅筛选单一合约时应用|Applies to a single asset contract only
宏观微观套利资金图谱|Macro-to-micro arbitrage flow explorer
展开这笔交易全部路径|Open full transaction path
查看严格闭合套利样本|View strict closed units
笔操作单元扣费净留存|transaction unit, net after recorded costs
个严格单元不混入 | strict units are not added to 
个相关操作单元净额| associated operating-unit totals
从一个真实案例开始|Open a real case
单笔实际路径 · |Observed transaction path: 
可交互有向资金网络|Interactive directed asset-flow network
同池 / 先后关联|Pool / order association
同池 / 排序关联|Pool / ordering association
回执费用分配（非 |Receipt fee allocation (not a 
实付费用 / 销毁|Paid fees / burn
已验证闭合操作单元|Verified closed operating units
本地图谱加载失败：|Unable to load local graph: 
条实际流记录 · | observed flow / fee records; 
条真实流记录 / | observed records / 
条；结束时点不含。| records; end time is exclusive.
查看已重建的两池 |Open the reconstructed two-pool 
虚线仅表示与同一 |Dashed edges only associate the same 
费用 / 跨链服务|Fees / cross-chain service
资金流向与套利收益|Asset flows and arbitrage earnings
跨链服务 / 出站|Cross-chain service / output
不冒充历史状态。|metadata, not historical state.
个单元；不表示 | units; no inference of zero 
单一合约资产数量|Single-contract quantity
只显示实际流量；|shows observed flow only; 
当前实际流筛选 |Filtered observed records: 
当前流量最大的 |largest-flow 
当前链与时间内 |Current chain/time filter: 
操作单元资金网络|operating-unit flow network
收益单元交易重复|Duplicate transactions across earnings units
查地址 / 交易|Address / transaction
查看区块浏览器 |Open block explorer 
样本的等值利润，|sample as equivalent profit; 
正在加载本地证据|Loading local evidence
谁获得了套利盈余|Who retained arbitrage earnings?
严格单元净留存|strict-unit net retention
交易与收益核验|Transaction and earnings evidence
交易所标注地址|Reported exchange
全部实际流记录|All recorded flows
切回实际资金流|Return to asset flows
包装凭证转换（|Wrapping conversion (
参考价值分配 |Reference-value allocation 
图谱覆盖与边界|Coverage and limits
完整统一账有 |The unified ledger covers 
实际转账 / |Observed transfers / 
展开套利者网络|Explore arbitrage operators
已核验间接付款|Verified indirect payment
已观察资产转账|Observed asset transfer
打开原始交易 |Open original transaction 
打开目标交易 |Open target transaction 
本地归档读取中|Reading local archive
条实际流记录，| observed flow / fee records across 
查找地址或交易|Find an address or transaction
查看原始交易 |View original transaction 
查看实际转账图|View observed asset flows
残余分类条件。|residual classifier.
筛选 / 搜索|Filters / search
经济价值分配图|Reference-value allocation
美元直接当成 | USD as 
这条流向的证据|Evidence for this flow
一跳资金网络|One-hop flow network
交易操作地址|Trading operators
关联目标交易|Associated target transaction
其他地址合并|Other addresses combined
区块收款环节|Block-receipt stage
单元统计分列|unit totals
参考价值分配|Reference allocation
套利操作分组|Arbitrage operator group
实线仅来自 |Solid flows come from 
或交易哈希。|or a transaction hash.
所有已归档链|All archived chains
月跨链补充）|cross-chain supplement)
本层数量口径|Quantity basis
步骤中单列。|steps separately.
池 / 协议|Pools / protocols
画布显示前 |Canvas shows the first 
直接区块付款|Direct block payment
相关操作单元|Associated operating units
笔交易 · | transactions; 
请输入至少 |Enter at least 
返回演示稿 |Back to slides 
两池案例 |two-pool case 
严格单元 |strict units 
个关联目标| associated targets
个地址与 | addresses and 
个完整单元| complete units
个池 · | pools; 
个池及前 | pools and top 
从谁流向谁|Who sends assets to whom?
关联目标 |Associated target 
区块；池 | blocks; pool 
原始数量：|Raw amount: 
套利者网络|Arbitrage operator network
完整数量：|Full quantity: 
宏观资金流|Macro flows
当前关联 |Associated transactions: 
当前展示 |Showing 
执行合约、|execution contract, 
有界图谱：|Bounded graph: 
未取得精度|Decimals unavailable
本单元交易|Transactions in this unit
画布显示 |Canvas shows 
精度未定）|unknown decimals)
资金流概览|Asset-flow overview
返回上一层|Back one level
事件地址|Incident addresses
交易网络|trading network
全部资产|All assets
关联目标|Associated target
其他地址|Other addresses
净留存 |Net retention 
包装合约|wrapper
区块收款|Block receipt
单笔交易|Transaction
原始来源|Original sources
回执费用|Receipt fee
在单笔 |in individual 
地址网络|Address network
应用筛选|Apply filters
归档来源|Archived evidence
按支付 |Group by 
搜索结果|Search results
操作边界|Operating boundary
整体含 |Coverage includes 
最小数量|Minimum quantity
未命名 |Unnamed 
本交易 |current transaction 
本图来源|Graph source
的零非 |zero non-
盈利为零|earnings
笔交易。| transactions.
精度未定|Unknown decimals
角色总览|Role overview
谁在套利|Arbitrage operators
资产合约|Asset contract
逐笔证据|Transfer evidence
上一页|Previous
下一页|Next
个地址| addresses
其中 |including 
净留存|Net retention
另有 |Plus 
合约 |contract 
同一 |Same 
实付 |Paid 
展示 |Shows 
已含 |includes 
开始 |Start 
所有链|All chains
支付 |Paid 
收益。|earnings.
整个 |Full 
日志。|logs.
时间：|Time: 
条记录| records
案例 |case 
毛收益|Gross earnings
相隔 |gap 
笔交易| transactions
结束 |End 
转账）|transfer)
与 |and 
个 | 
值。|values.
分组|groups
放大|Zoom in
查找|Find
案例|case
池、|pool, 
的 | 
笔 | 
缩小|Zoom out
至 |to 
证据|Evidence
适配|Fit
重置|Reset
链|Chain'''

def translate_graph_copy(text):
    pairs=[line.split('|',1) for line in COPY.splitlines() if '|' in line]
    for original,english in sorted(pairs,key=lambda p:len(p[0]),reverse=True):
        text=text.replace(original,english)
    # English grammar around values interpolated into the original templates.
    text=text.replace('11 cross-chain supplement)','November cross-chain supplement)')
    text=text.replace('Gas EOA groups','gas-payer groups')
    text=text.translate(str.maketrans({'（':'(', '）':')', '：':':', '；':';', '，':',', '。':'.', '\u3000':' '}))
    return text

def translated_payload():
    data=json.loads(gzip.decompress((ROOT/'data/processed/presentation_graph/graph_payload.json.gz').read_bytes()))
    data['meta']['window_note']='Bounded graph: original asset-flow evidence, the original 3,311-block strict closed-unit catalogue, and 19,142 TRON receipts in the common window. Default: Oct 29 20:20 to Oct 30 07:00 UTC. November cross-chain records are separate from October MEV.'
    labels={'incident_reference_loss':'Target-wallet reference shortfall','initial_pool':'Initial pool inventory','other_initial':'Other initial recipients','later_operator':'Later trading operators','later_block_protocol':'Block receipts and protocol fees','remaining_pool':'Remaining pool inventory'}
    for n in data['reference']['nodes']:n['label']=labels[n['id']]
    for a,n in data['nodes'].items():
        old=n['label']
        replacements={'交易所标注地址':'Reported exchange','事件地址':'Incident address','已佐证':'corroborated','未命名池':'Unnamed pool','包装合约':'wrapper','事件合约':'event contract','线索':'lead','执行合约':'Execution contract','支付 Gas 的 EOA':'Gas-paying EOA','出站地址':'output address','区块收款':'Block receipt','基础费销毁':'Base-fee burn','交易地址':'trading address','实付资源费用':'paid resource fee','案例操作地址':'case operator'}
        for z,en in replacements.items():old=old.replace(z,en)
        n['label']=old
    origins={'原资金流证据集':'Original flow evidence set','严格闭合套利实际回执 / trace':'Strict closed-unit receipts / traces','TRON 完整共同窗口回执':'TRON common-window receipt'}
    for tx in data['txs'].values():
        if tx.get('origin') in origins:tx['origin']=origins[tx['origin']]
    # Do not invent English ticker identities for non-English/confusable tokens.
    for key,token in data['tokens'].items():
        if not re.fullmatch(r'[A-Za-z0-9 ._+/-]{1,30}',token.get('symbol') or ''):
            token['symbol']='Token '+token['address'][:10]
    # Raw symbols also occur in archived route and TRON case metadata.
    def clean(value,key=''):
        if isinstance(value,dict):return {k:clean(v,k) for k,v in value.items()}
        if isinstance(value,list):return [clean(v,key) for v in value]
        if isinstance(value,str) and HAN.search(value):
            if key=='symbol':return 'Unlabeled token'
            raise ValueError('Untranslated payload string: '+value[:200])
        return value
    return clean(data)

def components():
    css=(ASSETS/'explorer.css').read_text()
    markup=translate_graph_copy((ASSETS/'explorer.html').read_text()).replace('lang="zh-CN"','lang="en"')
    js=translate_graph_copy((ASSETS/'explorer.js').read_text())
    for text in [css,markup,js]:
        if HAN.search(text):raise ValueError('Untranslated graph UI: '+str(HAN.findall(text)[:12]))
    js=js.replace('Scopes, prices, and estimands differ from the transfer graph. Do not treat 51.27M  USD as 244.6188 ETH sample as equivalent profit; proposer secondary payment does not add primary loss.', 'The $51.27M reference edge and 244.6188 ETH retention use different scopes and valuations. They are not equivalent profit estimates. Proposer redistribution adds no primary loss.')
    js=js.replace("n.sub=new Set(related.flatMap(e=>[e[1],e[2]]).filter(a=>role(a)===n.id)).size+'  addresses'", "n.sub='Addresses: '+new Set(related.flatMap(e=>[e[1],e[2]]).filter(a=>role(a)===n.id)).size")
    js=js.replace('n.r=27+18*Math.sqrt', "n.labelAbove=n.id==='pool';n.r=27+18*Math.sqrt")
    js=js.replace('n.sideLabel?-4:n.r+29', 'n.sideLabel?-4:n.labelAbove?-n.r-28:n.r+29')
    js=js.replace('n.sideLabel?22:n.r+53', 'n.sideLabel?22:n.labelAbove?-n.r-6:n.r+53')
    js=js.replace('pools:330,operations:730,right:1010,other:550', 'pools:240,operations:790,right:1050,other:500')
    js=js.replace("sideLabel:key==='other'?'left':aa.length>=4?(key==='right'?'left':'right'):null", "labelAbove:key==='other',sideLabel:key==='pools'&&aa.length>=4?'left':key==='right'&&aa.length>=4?'left':null")
    # Dense transaction paths keep all edges and evidence, with fewer canvas labels.
    js=js.replace('model.edges.forEach(e=>{e.label=amounts(e.actual,2)})', "model.edges.forEach((e,i)=>{e.hideLabel=model.nodes.length>8&&i>=3;e.label=amounts(e.actual,2);if(e.label.length>42)e.label='Select edge for quantities'})")
    js=js.replace("const label=e.label||", "const label=e.hideLabel?'':e.label||")
    js=js.replace('Group by Gas EOA groups retain each execution boundary.', 'Grouped by gas-paying EOA; each execution boundary is retained.')
    js=js.replace('addresses edges', 'address edges')
    js=js.replace('Full ${u.included_transactions.length} transaction unit, net after recorded costs', '${u.included_transactions.length} transaction(s) in unit; net after recorded costs')
    raw=json.dumps(translated_payload(),ensure_ascii=False,separators=(',',':')).encode()
    js=js.replace('__PAYLOAD__',base64.b64encode(gzip.compress(raw,mtime=0)).decode())
    # English labels need more horizontal space than the previous short labels.
    css+='\n.fx{font-family:Arial,Helvetica,sans-serif}.fx .fx-node .fx-node-name{font-size:20px}.fx .fx-node .fx-node-sub{font-size:16px}.fx .fx-edge-label{font-size:16px}.fx .fx-presets button,.fx .fx-modes button{font-size:14px}.fx .fx-crumb{overflow-wrap:anywhere}\n'
    return css,markup,js
