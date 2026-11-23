"""Public-source teaching narrative surrounding the archived forensic results."""
from copy import deepcopy
from decimal import Decimal, localcontext
from pathlib import Path
import html
import json

ROOT=Path(__file__).resolve().parents[2]
PUBLIC={
 'mev':('Ethereum.org · MEV','https://ethereum.org/en/developers/docs/mev/'),
 'paper':('Daian et al. · Flash Boys 2.0 (2019)','https://arxiv.org/abs/1904.05234'),
 'flashbots':('Flashbots · 2020 创立说明','https://collective.flashbots.net/t/flashbots-frontrunning-the-mev-crisis/859'),
 'auction':('Flashbots Auction · 时间线与 Searcher','https://docs.flashbots.net/flashbots-auction/overview'),
 'merge':('Ethereum.org · The Merge','https://ethereum.org/en/roadmap/merge/'),
 'boost':('Flashbots · MEV-Boost Overview','https://docs.flashbots.net/flashbots-mev-boost/introduction'),
 'builder':('Flashbots · Block Builders','https://docs.flashbots.net/flashbots-mev-boost/block-builders'),
 'relay':('Flashbots · Relay Fundamentals','https://docs.flashbots.net/flashbots-mev-boost/relay'),
 'sandwich':('Uniswap Labs · Sandwich Attack','https://support.uniswap.org/hc/en-us/articles/19387081481741-What-is-a-sandwich-attack'),
 'pricing':('Uniswap · AMM Pricing','https://docs.uniswap.org/contracts/v2/concepts/advanced-topics/pricing'),
 'lamps':('Angus Lamps · Breakdown of the Hack','https://binance.lamps.works/?tab=breakdown'),
 'arbitrage_tx':('公开套利交易 0x5e1657…3ef4','https://eth.blockscout.com/tx/0x5e1657ef0e9be9bc72efefe59a2528d0d730d478cfc9e6cdd09af9f997bb3ef4'),
}
def esc(x):return html.escape(str(x))
def source(*keys):return '；'.join(PUBLIC[k][0]+' '+PUBLIC[k][1] for k in keys)
def link(key):return '<a href="'+PUBLIC[key][1]+'" target="_blank" rel="noopener">'+esc(PUBLIC[key][0])+'</a>'
def table(head,rows):return '<table><thead><tr>'+''.join('<th>'+x+'</th>' for x in head)+'</tr></thead><tbody>'+''.join('<tr>'+''.join('<td>'+str(x)+'</td>' for x in r)+'</tr>' for r in rows)+'</tbody></table>'
def call(text):return '<div class="call">'+text+'</div>'
def cols(a,b):return '<div class="cols"><div>'+a+'</div><div>'+b+'</div></div>'
def draw_sequence(items,kind='neutral'):
    return '<div class="story-sequence '+kind+'">'+''.join('<div><span>'+str(i+1).zfill(2)+'</span><h3>'+t+'</h3><p>'+d+'</p></div>' for i,(t,d) in enumerate(items))+'</div>'

def teaching_numbers():
    with localcontext() as c:
        c.prec=60
        D=Decimal;x=D(10);y=D(10000);k=x*y
        baseline=x-k/(y+1000)
        front=x-k/(y+500);x-=front;y+=500
        victim=x-k/(y+1000);x-=victim;y+=1000
        exit_usdc=y-k/(x+front)
        return {k:str(v) for k,v in {'initial_ETH':D(10),'initial_USDC':D(10000),'bot_input_USDC':D(500),'target_input_USDC':D(1000),'bot_front_ETH':front,'target_without_front_ETH':baseline,'target_with_front_ETH':victim,'bot_back_USDC':exit_usdc,'bot_gross_USDC':exit_usdc-500,'illustrative_cost_USDC':D(20),'bot_net_USDC':exit_usdc-520,'target_shortfall_ETH':baseline-victim,'minimum_out_ETH':D('.82')}.items()}

def assemble(research):
    r=deepcopy(research);out=[];numbers=teaching_numbers();n={k:Decimal(v) for k,v in numbers.items()}
    def add(title,body,note,src,chapter='MEV 基础',dark=False):out.append(dict(title=title,body=body,note=note,source=src,chapter=chapter,dark=dark))
    def use(i,title=None,body=None,note=None):
        s=deepcopy(r[i]);s['chapter']=s['chapter'].removeprefix('附录 · ')
        if title:s['title']=title
        if body:s['body']=body
        if note:s['note']=note
        out.append(s)
    add('谁从急迫兑换中获利？','<p class="deck">从 MEV 机制，到币安事件的套利收益分配</p><div class="coverline">FT565 · Group 12<br>DEX Arbitrage 为重点，Sandwich Attack 为机制与因果对照<br>中文演讲版 · 含宏观—微观交互图谱</div>',
        '本次汇报分三段。第一段先解释MEV、矿工、验证者、Builder和拍卖，让大家能读懂后面的资金图。第二段按老师提供的页面回顾币安事件，区分冻结、可移动和永久不可追回。第三段汇报我们怎样从链上数量识别套利、怎样核对费用，以及收益在不同环节之间怎样分配。',source('mev','lamps'),chapter='研究汇报',dark=True)
    add('今天回答三个问题',draw_sequence([('MEV 怎样产生？','排序为什么有价值？<br>套利与夹子有何不同？'),('币安事件发生了什么？','哪些资产被冻结？<br>哪些仍然可以移动？'),('我们的证据说明什么？','代码如何识别？<br>谁获得了多少价值？')])+call('教学算例、公开资料与项目实测分别标注，随后用真实交易和图谱连接起来。'),
        '基础机制先用简化数字讲清楚，再进入真实交易。教学算例不是事件实测。项目给出的美元参考价差、操作边界净留存和历史重放的输出变化也分别列示。',source('mev','sandwich')+'；项目归档研究结果',chapter='汇报路线')
    add('MEV：交易顺序也有经济价值',cols('<h3>Maximal Extractable Value</h3><p>区块生产者通过纳入、排除或调整交易顺序，可以创造或获取额外价值。</p><p>它超出常规区块奖励与通常的 Gas 收入这一基准。</p>',
        '<h3>为何 DeFi 容易出现？</h3><p>交易在待打包交易池（mempool）中等待；公开交易可被观察。</p><p>DEX 每执行一笔交易，池内余额和价格就会改变。</p><p>同样的买卖，排在前面或后面，拿到的数量可能不同。</p>')+call('Searcher 可以发现机会并交易；控制打包和排序的角色，通过竞争付款分享其中一部分。'),
        'MEV不是某一个机器人名字，也不是Gas高的同义词。交易先后会改变智能合约状态，因而改变可执行收益。Searcher发现这个机会并提交交易，掌握构建和出块环节的参与者则能影响它是否、何时被执行。常规区块奖励不能直接当作本研究的MEV收入。',source('mev'))
    add('从 Miner 到 Maximal：MEV 的发展脉络','<div class="story-history">'+''.join('<div><strong>'+year+'</strong><h3>'+title+'</h3><p>'+detail+'</p></div>' for year,title,detail in [
        ('2019','Flash Boys 2.0','系统研究 DEX 套利、优先 Gas 竞价与矿工可提取价值。'),
        ('2020','Flashbots 成立','研究公开 Gas 竞价的拥堵和排序风险。'),
        ('2021','私下提交 Bundle','Flashbots Auction Alpha 上线，表达交易组合与顺序偏好。'),
        ('2022','The Merge','9 月 15 日切换 PoS，矿工退场，验证者负责提议区块。')])+'</div>'+call('今天常用 Maximal 这一名称；本报告的拍卖示意采用 Ethereum 的 MEV-Boost 架构。'),
        '2019年的论文系统化讨论了矿工可提取价值及优先Gas竞价。Flashbots在2020年成立，2021年开放Auction Alpha。2022年9月15日Merge后，以太坊从PoW转到PoS，矿工不再为主网生产区块。MEV的经济机制仍存在，因此名称逐渐从Miner转向Maximal。这里讲的是以太坊背景，TRON的资源费用和共识不能照搬这张架构图。',source('paper','auction','merge'))
    add('谁负责找机会、打包、转发和出块？','<div class="role-table">'+table(['角色','通俗解释','在 MEV 中做什么'],[
        ['Miner 矿工','PoW 时代的出块竞争者','曾同时构建并竞争发布区块；Ethereum 主网已切换 PoS'],
        ['Searcher 搜索者','找交易机会的人或机器人','计算套利 / 夹子路线，提交交易或 Bundle'],
        ['Builder 构建者','组织整块交易的“打包者”','组合公开交易和 Bundle，优化顺序并向 Proposer 报价'],
        ['Relay 中继','核验与转发站','检查候选区块和付款，转发报价 / 报头，暂存完整区块'],
        ['Proposer 提议者','本 slot 被选中的 Validator','选择可接受的候选块，签名并提议给网络'],
        ['用户 / DEX / LP','兑换者 / 池合约 / 资金提供方','用户发起买卖；池执行；LP 承担库存变化并获得池内费用'],
        ])+'</div>'+call('Validator 是验证者；Proposer 是当期被选中提议区块的验证者。普通验证者还参与验证和投票。'),
        '矿工不是Builder的另一个名字。PoW时期矿工参与算力竞争；现在Ethereum是PoS。Builder负责构建执行负载，选中的Validator负责提议，Relay在两者间核验和转发。Searcher不需要自己成为验证者，也能通过套利获利。DEX池是按规则执行的合约，LP是提供资金的人，两者都不是默认的排序者。一个机构可能兼任角色，但链上地址标签不能自动证明机构最终所有权。',source('merge','builder','relay','boost'))
    auction_svg='''<svg class="auction-diagram" viewBox="0 0 1400 320" role="img" aria-label="Searcher 到 Builder 到 Relay 到 Proposer 的拍卖过程"><defs><marker id="auctionArrow" viewBox="0 0 10 10" refX="9" refY="5" markerWidth="5" markerHeight="5" orient="auto"><path d="M0 0 L10 5 L0 10z" fill="#126c7a"/></marker></defs><g fill="none" stroke="#126c7a" stroke-width="3" marker-end="url(#auctionArrow)"><path d="M230 110 H360"/><path d="M640 110 H760"/><path d="M1000 110 H1120"/></g><g text-anchor="middle"><text x="120" y="85" class="node-title">Searchers</text><text x="120" y="135" class="node-detail">交易 / Bundle</text><text x="500" y="85" class="node-title">Builders A / B</text><text x="500" y="135" class="node-detail">构建整块并报价</text><text x="880" y="85" class="node-title">Relay</text><text x="880" y="135" class="node-detail">核验并转发有效报价</text><text x="1250" y="85" class="node-title">Proposer</text><text x="1250" y="135" class="node-detail">签名并提议区块</text><text x="500" y="230" class="node-title">A：0.30 / B：0.40 ETH</text><text x="1100" y="230" class="node-title" style="fill:#c57b42">选择 B</text><text x="1100" y="276" class="node-detail">最高有效报价 0.40 ETH（教学设定）</text></g></svg>'''
    add('Auction：谁在向谁竞争出价？',auction_svg+cols('<h3>两层竞争</h3><p>Bundle 是带顺序条件的交易组合。Searcher 提交给 Builder；Builder 再为整块向 Proposer 出价。</p>',
        '<h3>付款怎样分配？</h3><p>教学设定：B 收入 0.50 ETH，付给 Proposer 0.40 ETH，余 0.10 ETH 为其他成本前余额。</p>')+call('Proposer 先选报头并签名，再取得完整负载。Builder 收款与 Proposer 收款是价值再分配，不能各算一次新增损失。'),
        'Searcher提交交易组合，Builder综合不同来源的交易和排序偏好。Relay核验区块有效性与承诺付款；MEV-Boost从接入Relay中选择有效报价。Proposer签署盲化区块后取得完整执行负载并向网络提议，网络验证者继续验证和投票。图中0.30和0.40ETH是假设报价，不是本事件的实际竞价记录。B的0.10ETH还没有扣除其他成本，不能称为企业精确利润。现实中的本地构块、超时和信任假设也可能影响选择。',source('builder','relay','boost'))
    add('DEX Arbitrage：两个池的价差怎样变成收益？',draw_sequence([('池 A 买入','支付 2,000 USDC<br>获得 1 ETH'),('池 B 卖出','卖出这 1 ETH<br>获得 2,100 USDC'),('扣费后留存','毛收益 100 USDC<br>−10 Gas −30 竞价付款<br><b>净收益 60 USDC</b>')],'arbitrage')+
        '<p class="example-label">教学算例：报价视为已含池费的可成交报价，另设折合 USDC 的 Gas 和竞价费用。</p>'+call('公开文档另列实际示例：Uniswap / Sushiswap 的 ETH–DAI 价差，使 1,000 ETH 变为约 1,045 ETH；这不是本页的教学利润。'),
        '套利者从报价较低的池买入，向报价较高的池卖出。本页假设这两个报价在所交易的规模上可成交且已包含池费，所以毛收益100USDC。再扣折合10USDC的Gas和30USDC竞价付款，留存60USDC。通常可以在同一原子交易中完成两腿，失败回滚，但Gas等执行成本仍需处理。不同池可以属于同一DEX，不要求品牌不同。官方文档链接里的1000到1045ETH是独立公开示例，不能把45ETH直接说成扣除所有成本后的净利润。',source('mev','arbitrage_tx'))
    normal=draw_sequence([('用户直接兑换','池初始：10 ETH / 10,000 USDC'),('支付 1,000 USDC',f'获得 <b>{n["target_without_front_ETH"]:.6f} ETH</b>'),('没有攻击者前后腿','本场景的夹子收益为 0')])
    attacked=draw_sequence([('机器人先买',f'500 USDC → {n["bot_front_ETH"]:.6f} ETH'),('用户再买',f'1,000 USDC → <b>{n["target_with_front_ETH"]:.6f} ETH</b>'),('机器人卖回',f'{n["bot_front_ETH"]:.6f} ETH → {n["bot_back_USDC"]:.6f} USDC')],'sandwich')
    add('Sandwich Attack：先抬价，再夹住用户成交','<div class="toy-toggle"><button onclick="setSandwich(\'normal\')" data-toy="normal">正常成交</button><button onclick="setSandwich(\'attack\')" data-toy="attack" class="chosen">夹击成交</button><span>教学池：10 ETH / 10,000 USDC，x × y = k，无池费，最低接收 0.82 ETH</span></div><div id="toy-normal" hidden>'+normal+'</div><div id="toy-attack">'+attacked+'</div>'+
        cols(f'<h3>用户同样支付 1,000 USDC</h3><p>正常：{n["target_without_front_ETH"]:.6f} ETH<br>夹击后：{n["target_with_front_ETH"]:.6f} ETH<br>少收：{n["target_shortfall_ETH"]:.6f} ETH</p>',f'<h3>机器人的收益</h3><p>{n["bot_back_USDC"]:.6f} − 500 = <b>{n["bot_gross_USDC"]:.6f} USDC</b><br>另设折合费用 20 USDC<br><b>净收益 {n["bot_net_USDC"]:.6f} USDC</b></p>')+
        call('关键是机器人把自己的交易排在用户前后，并使用户拿到更少的输出；“被两笔交易夹着”本身还不足以认定攻击。'),
        '机制依据Uniswap公开资料，数字由本项目的教学AMM公式计算，既不是文档原始案例数字，也不是币安事件实测。初始池10ETH和10000USDC，省略池费。机器人先用500USDC买入约0.476190ETH，用户的1000USDC因而只能换到约0.828157ETH；机器人随后卖出原先买到的ETH拿回597.065463USDC。毛收益97.065463USDC，另设20USDC成本后为77.065463USDC。用户少收ETH和机器人收益是不同数量。最低接收量0.82仍允许这笔用户交易执行。',source('sandwich','pricing'))
    add('两类 MEV：共同的排序价值，不同的获利路径',table(['比较项','DEX Arbitrage · 本研究重点','Sandwich Attack · 对照机制'],[
        ['获利来源','不同池 / 场所间的可执行价差','围绕目标交易改变成交顺序与价格'],
        ['典型交易结构','买低卖高，通常可在一笔交易内闭合','前置腿 — 目标交易 — 后置腿'],
        ['我们先核验','多池身份、资产闭合、扣费正收益','同池与先后、前后腿联系、实际盈余'],
        ['进一步的因果问题','收益有多少由本事件诱发？','移除前置腿后，目标输出改善多少？'],
        ])+call('两个不同池就可能存在套利，同一家 DEX 也可以；Gas 高低和 DEX 品牌数量都不是充分判据。'),
        '二者都涉及交易顺序的经济价值，但证据要求不同。DEX套利可以利用已有价格偏离，并不必然需要攻击某个用户。三明治主动把前后腿排到目标两侧。观察到套利盈余，与证明某笔目标造成这笔收益，是两个不同的问题。我们按老师建议重点研究DEX套利，三明治用于解释排序影响与历史重放方法。',source('mev','sandwich'))
    add('币安事件：冻结之前，资金被迅速兑换','<p class="example-label">老师指定资料：2026-10-29 币安热钱包事件，时间均为 UTC</p>'+draw_sequence([('20:24:23','首轮 Sweep 汇集多种资产<br>约 16 亿 USDT 等进入收集地址'),('20:30 起','资金拆分、转移并兑换<br>页面举例：1 亿 USDT<br>换得约 34,583 ETH'),('21:01 / 21:05','Tether / Circle 冻结收集地址<br>部分资金已转走或变成 ETH')])+call('急迫换成不受稳定币发行方冻结功能约束的资产，可能造成很差的 DEX 执行价格。'),
        '这里按老师链接的静态Breakdown回顾，而不是把入侵成因当作我们已经独立证明的结论。页面记录了10月29日资金汇集、拆分、兑换和发行方冻结的先后。我们关注后面的经济问题：急迫成交怎样推动池内价格，以及其他交易者怎样利用价差。页面有关签名层入侵的归因带有推断，我们没有据此推定具体攻击者身份。',source('lamps'),chapter='币安事件')
    add('冻结、可移动，与“永久无法追回”是三个口径',cols('<div class="big">约 27 亿<small>美元 · Frozen or seized</small></div><h3>页面给出的冻结 / 扣押估计</h3><p>包括多个链上的稳定币冻结和 Arbitrum 扣押。冻结不等于已经返还原持有人。</p>',
        '<div class="big">未给总额<small>永久无法追回的美元金额</small></div><h3>Gone or movable</h3><p>页面另列仍可移动的 ETH、BTC 等资产。可移动、未追回和永久不可追回不能互相替代。</p>')+
        call('来源是静态 Breakdown，页面估值使用 ETH 约 $2,250；引用的是页面原口径，不是截至今天的追回审计。'),
        '必须直接回答是多少钱无法追回：老师给的Breakdown没有发布一个永久不可追回的美元总额。它给出约27亿美元被冻结或扣押，并另列Gone or movable。冻结币是否返还、可移动币是否将来可追回，以及最终财务损失，都不由这个静态页面确定。因此本页不做总被盗额减去冻结额的减法，也不把我们计算的执行损失当作不可追回金额。页面估值的ETH约2250美元是其静态计价假设，不是今天行情。',source('lamps'),chapter='币安事件')
    add('研究重点：急迫兑换后的 DEX 套利与价值分配',cols('<h3>沿着老师建议聚焦</h3><p>识别被大额成交扰动的池，追踪后续交易者的交换路径与扣费收益。</p><p>进一步追踪操作地址、区块收款环节、LP 库存与订单承接的变化。</p>',
        '<h3>共同窗口与样本</h3><p>2026-10-29 20:30 至<br>10-30 07:00 UTC</p><p><b>834</b> 笔目标交易：ETH 链 818 + TRON 16<br><b>104,064</b> 笔唯一交易核验集</p>')+call('研究对象是市场执行与收益分配。统一账、严格闭合套利样本和图谱的覆盖范围分别标明。'),
        '冻结与追回是资产状态问题。我们把研究重点放在另一件事：在急迫兑换期间，DEX价差如何形成，谁实际拿到了什么资产，链上费用如何分配。统一账的共同窗口覆盖834笔目标和104064笔唯一交易。原有严格闭合套利目录覆盖3311区块，不完全等于新共同窗口；实际图谱又是有界证据集，不能把不同范围的数字相加。',source('lamps')+'；data/processed/event_allocation/summary.json',chapter='研究设计')
    add('方法：先重建交易，再判断套利与排序影响',cols('<h3>DEX 套利核验</h3><ol><li>解码 Swap、Transfer 和成功 trace。</li><li>核验 pool_key / 工厂 / V4 PoolKey。</li><li>重建操作边界，中间币与池侧对账。</li><li>扣除 Gas 和已识别付款，检查正收益。</li></ol>',
        '<h3>三明治与排序影响</h3><ol><li>筛选同池的前置、目标、后置结构。</li><li>核对地址联系、方向与实际收益。</li><li>先复现真实历史前缀，再移除指定前置腿。</li><li>输入不变且两边成功，才比较输出改善。</li></ol>')+call('同池关联用于发现候选；数量闭合支持套利盈余；历史干预支持指定排序变化的局部因果结论。'),
        '程序不使用单一isMEV开关。最底层是交易回执和成功调用轨迹，得到原币数量；第二层是池身份和操作边界；第三层计算收益与费用。对三明治，前后夹住只是结构候选，必须进一步检验删除前置腿是否改变了目标输出。原路径如果不能复现，或干预后输入改变、交易回滚，就不能把输出差直接当作损失。', 'src/decoding/extended_events.py；src/arbitrage/accounting.py；src/arbitrage/strategy_accounting.py；src/arbitrage/joint_front_replays.py',chapter='识别与归因')
    use(5)
    use(6,body=r[6]['body'].replace('<strong>交换 → 回到 ETH/WETH</strong>','<button class="inline-graph" onclick="openFlow(\'example\')">展开实际资金路径 ↗</button>'))
    cases=json.loads((ROOT/'data/processed/mev_full_window/victim_case_accounts.json').read_text());v=next(v for v in cases if v['block']==26301699)
    add('真实三明治样本：把收益和目标输出变化分开',draw_sequence([('前置交易 / index 0','0x8300d3…fb06'),('目标兑换 / index 2','0x662ff5…7c74'),('后置交易 / index 3','0x7890dd…3ac3')])+cols('<div class="result-number">+74.457361 ETH</div><h3>删除前置腿后的目标输出改善</h3><p>670.592051 → 745.049412 ETH<br>目标输入不变，两种场景均成功。</p>',
        '<div class="result-number">+2.035205 ETH</div><h3>前后腿操作边界实际净留存</h3><p>毛收益 92.622597 ETH<br>−间接付款 90.495703 −Gas 0.091689</p>')+call('<button class="inline-graph" onclick="openFlow(\'sandwich\')">展开前后腿真实路径 ↗</button>　这是固定历史调用的局部干预，不能外推为全事件均衡损失，也不等于机器人净利润。'),
        '这是项目归档的真实区块26301699，前腿序号0，目标序号2，后腿序号3。当前严格策略账给出的池侧及操作边界毛收益是92.6225974855ETH，扣已核验间接WETH付款90.4957032475和Gas0.0916889668后净留存2.0352052712ETH。历史重放中，删去指定前腿而保持目标调用，输入未变且两种场景都成功，目标收到的ETH从670.592051改善到745.049412，差额74.457361ETH。这个输出差与机器人的净利润、竞价付款是不同经济量，不能相加或互相代替。',
        'data/processed/mev_full_window/strategy_accounts_v4.json；victim_case_accounts.json；https://etherscan.io/tx/'+v['target']+'；https://etherscan.io/tx/'+v['front']+'；https://etherscan.io/tx/'+v['back'],chapter='真实证据')
    use(7)
    use(9)
    roles=json.loads((ROOT/'data/processed/event_allocation/allocation_by_role.json').read_text());vals={a['role']:Decimal(a['total_priced_USD']) for a in roles}
    items=[('库存 / 套利操作地址',vals['operating_address_incident_leg_reference_edge'],'#126c7a'),('区块收款环节',vals['block_recipient_receipts'],'#c57b42'),('LP / 协议池交易库存',vals['pool_trade_inventory'],'#72999f'),('订单承接操作边界',vals['known_order_operating_boundary_change'],'#344d65')]
    svg='<svg viewBox="0 0 1400 440" role="img" aria-label="四类主要参考价值分配"><text x="1320" y="30" class="axis" text-anchor="end">单位：百万美元 · 已定价部分</text>'
    for i,(label,value,color) in enumerate(items):
        value/=10**6;y=65+i*76;width=float(value)/60*840
        svg+=f'<text x="0" y="{y+31}" class="label">{label}</text><rect x="390" y="{y}" width="{width}" height="44" fill="{color}"/><text x="{width+405}" y="{y+32}" class="value">{value:.2f}</text>'
    add('参考价值流向哪些经济环节？',svg+'</svg>'+call('834 笔目标交易参考损失合计 $115.93M。图示四类不是全部分类，也不能全部称为已证实因果 MEV 或最终企业利润。'),
        '主预算显示后续库存和套利操作地址约5127万美元参考价差，区块收款环节约3588万美元，LP及池库存约1518万美元，订单承接边界约648万美元。四类不是全部预算分类。范围包含自然交易和部分未定价参与方资产，51.27M是已定价部分的参考价差，不是按历史成本和全市场对冲计算的最终利润。所有二次付款的主预算新增金额为零。','data/processed/event_allocation/allocation_by_role.json；summary.json',chapter='研究结论')
    reference_slide=out.pop()
    strict=[u for u in json.loads((ROOT/'data/processed/mev_full_window/strategy_accounts_v4.json').read_text()) if u['status']=='verified_cashflow_and_pool_closed_positive_cycle']
    total=lambda key:sum((Decimal(u[key]) for u in strict),Decimal(0))
    gross=total('gross_before_gas_direct_fee_recipient_ETH');net=total('net_joint_boundary_ETH');gas=total('gas_ETH');priority=total('priority_ETH');direct=total('direct_fee_recipient_ETH');indirect=total('indirect_fee_recipient_ETH')
    block=direct+indirect+priority;burn=gas-priority
    assert gross==net+block+burn
    dist={'units':len(strict),'gross_ETH':str(gross),'operating_boundary_retained_ETH':str(net),'block_recipient_ETH':str(block),'base_fee_burn_ETH':str(burn),'direct_payment_ETH':str(direct),'indirect_payment_ETH':str(indirect),'priority_ETH_included_in_block_recipient':str(priority),'execution_gas_ETH_including_priority':str(gas),'residual_ETH':str(gross-net-block-burn),'scope':'Original 3311-block strict inventory-closed catalogue, not the complete unified event window. Pool fees already embedded in observed proceeds. Proposer secondary payments are not extra extraction.'}
    flow='<svg class="strict-flow" viewBox="0 0 1400 440" role="img" aria-label="严格闭合套利毛盈余的实际分配"><defs><marker id="strictArrow" viewBox="0 0 10 10" refX="9" refY="5" markerWidth="5" markerHeight="5" orient="auto"><path d="M0 0 L10 5 L0 10z" fill="context-stroke"/></marker></defs><circle cx="220" cy="210" r="30" fill="#344d65"/><text x="220" y="280" class="label" text-anchor="middle">池侧复算毛盈余</text><text x="220" y="327" class="value" text-anchor="middle">'+f'{gross:,.6f}'+' ETH</text>'
    for y,title,value,color in [(75,'区块收款环节',block,'#c57b42'),(220,'操作边界净留存',net,'#126c7a'),(365,'基础费销毁',burn,'#79638f')]:
        flow+=f'<path d="M250 210 Q610 210 960 {y}" stroke="{color}" stroke-width="{3+float(value/gross)*22}" fill="none" marker-end="url(#strictArrow)"/><circle cx="990" cy="{y}" r="23" fill="{color}"/><text x="1040" y="{y-8}" class="label">{title}</text><text x="1040" y="{y+34}" class="value">{value:,.6f} ETH</text>'
    add('已核验闭合单元：毛盈余怎样分配？','<p class="example-label">2,483 个已验证闭合单元 · 原 3,311 区块目录 · 单位：ETH/WETH 计量</p>'+flow+'</svg>'+call('区块收款含直接 / 间接付款及 priority；Gas 余项是基础费销毁。Proposer 转付不新增损失，池费已内含。'),
        f'在同一组严格闭合单元中，可以直接核对毛盈余分配。毛盈余{gross}ETH，操作边界净留存{net}ETH，区块收款环节{block}ETH，基础费销毁{burn}ETH，精确相加无残差。区块收款中包含直接付款{direct}、间接付款{indirect}和priority {priority}。priority属于Gas，因此不能再在Gas之外多扣一次。这是接收环节而不是Builder企业最终净利润；后续转给Proposer是内部再分配。样本范围也不同于共同窗口的美元参考预算。',
        'data/processed/mev_full_window/strategy_accounts_v4.json；data/processed/presentation_graph/closed_cycle_distribution.json',chapter='研究结论')
    use(10)
    use(12,title='区块收款之后：怎样核对 Proposer 分配？')
    use(19,title='结论的证据范围：哪些金额能成立？')
    add('结论：套利可核验，分配要分层报告','<ol class="answers"><li><b>机制清楚</b><br>急迫兑换造成价格偏离，交易者通过跨池交易和库存成交获得执行价差。</li><li><b>收益可复算</b><br>严格闭合样本 2,483 个单元，扣费净留存 244.6188 ETH；更广的参考价差单列。</li><li><b>分配体现竞价竞争</b><br>同一样本约 81.6% 毛盈余进入区块收款环节；向 Proposer 转付属于再分配，收款不等于企业最终利润。</li></ol>'+call('本研究不给出未经证据支持的“永久无法追回总额”，也不把全部执行损失称为因果 MEV。'),
        '回到老师的问题。我们重点研究DEX套利，用池身份、原币数量闭合、实际费用和池侧桥接核验盈余。三明治用交易结构加历史重放检查指定排序影响。已经核验的严格样本有2483个闭合单元，净留存244.6188ETH。广义库存价差和LP库存变化按照共同价格时钟另列。区块付款向下游Proposer转移是再分配，不能每经过一个地址就再增加一笔损失。关于永久不可追回金额，老师提供的静态资料没有给出该总额，我们据实说明。','项目归档策略账、统一分配账与历史重放；'+source('lamps'),chapter='答辩结论',dark=True)
    main_count=len(out)
    for i in [15,17,8,16,11,13]:
        if i==11:
            reference_slide['chapter']='附录 · 共同窗口参考分配';out.append(reference_slide)
        use(i);out[-1]['chapter']='附录 · '+out[-1]['chapter']
    rows=[['MEV 定义与公开套利例',link('mev')+'<br>'+link('arbitrage_tx')],['MEV 历史',link('paper')+'<br>'+link('flashbots')],['矿工、验证者与 Merge',link('merge')],['Searcher、Builder、Relay 与拍卖',link('auction')+'<br>'+link('builder')+' / '+link('relay')],['三明治机制与 AMM 公式',link('sandwich')+'<br>'+link('pricing')],['币安事件与冻结口径',link('lamps')]]
    add('公开资料与案例来源','<div class="sources-table">'+table(['主题','原始 / 官方来源'],rows)+'</div>'+call('访问日期：2026-11-22。教学数字由公式计算；事件与实际收益采用归档证据，来源记录随项目保存。'),
        '这些链接用于核查定义、历史、角色与教学机制。Lamps是老师指定的静态事件分析，不是我们独立的全事件追回审计。公开套利交易示例由Ethereum官方文档引用；本项目的真实两池和三明治案例则各自给出Etherscan哈希与归档收据。所有教学数字都明确不是实际事件金额。',source('mev','paper','lamps'),chapter='附录 · 公开资料')
    use(20);out[-1]['chapter']='附录 · 代码与证据'
    # Keep the detailed evidence in the speaking sequence instead of appending a
    # second methods/results section after the conclusion.
    order=[*range(13),23,13,24,25,26,16,14,15,17,18,27,28,20,29,19,21,22,30,31]
    assert sorted(order)==list(range(len(out)))
    out=[out[i] for i in order]
    for i,s in enumerate(out):
        s['dark']=False
        s['chapter']=('研究汇报' if i==0 else '汇报路线' if i==1 else
                      'MEV 机制' if i<9 else '币安事件与研究问题' if i<12 else
                      '数据与识别方法' if i<19 else '真实链上案例' if i<21 else
                      '收益分配与研究结论' if i<30 else
                      '资料来源' if i==30 else '代码与证据')
        for field in ['title','body','note','source']:
            s[field]=s[field].replace('附录 · ','').replace('附录','')
    out[-1]['title']='代码与证据索引'
    out[1]['body']=out[1]['body'].replace('教学算例、公开资料与项目实测分别标注，随后用真实交易和图谱连接起来。','先讲机制，再界定事件范围；随后用识别方法、真实案例与收益分配回答研究问题。')
    out[8]['note']+='有了这两种机制，接着看币安事件为什么会产生集中兑换与套利机会。'
    out[11]['note']+='范围确定后，先逐项说明数据和判据，再进入两个真实案例。'
    out[18]['note']='先说明费用口径：priority是Gas的组成部分，直接付款已经反映在实际净流出中，不能重复扣除。接下来的两池案例priority为零，但实际付出了0.33427ETH直接付款，说明只看Gas竞价会遗漏真实支出。TRON使用回执实付费用，外部能源租赁未取得证据时不假设为零。'
    out[20]['note']+='两个真实案例说明判据怎样落到交易。下面汇总严格闭合样本，并与更宽的参考价差口径分列。'
    out[22]['note']+='接下来扩大到共同窗口的参考价值分配；样本与计价对象不同，不与本图相加。'
    out[26]['note']+='比较口径后，用图谱把角色、地址、交易与收益连接起来。'
    out[27]['note']+='图谱将前面的证据串起来，最后回到研究边界和核心结论。'
    main_count=len(out)
    output=ROOT/'data/processed/presentation_graph'
    (output/'closed_cycle_distribution.json').write_text(json.dumps(dist,ensure_ascii=False,indent=2))
    (output/'teaching_examples.json').write_text(json.dumps({'sandwich':numbers,'dex_arbitrage':{'buy_USDC':2000,'sell_USDC':2100,'gas_USDC':10,'auction_payment_USDC':30,'net_USDC':60},'auction':{'A_bid_ETH':'.30','B_bid_ETH':'.40','B_receipts_ETH':'.50','B_before_other_costs_ETH':'.10'},'all_numbers_are_teaching_assumptions':True},ensure_ascii=False,indent=2))
    (output/'public_sources.json').write_text(json.dumps({'access_date':'2026-11-22','sources':{k:{'title':v[0],'url':v[1]} for k,v in PUBLIC.items()},'lamps_static_freeze_seizure_estimate_USD':'approximately 2700000000','lamps_static_ETH_mark_USD':'approximately 2250','lamps_permanently_unrecoverable_total_USD':None,'slides':main_count,'theme':'beige','narrative':'mechanism, incident, methods, cases, distribution, conclusions, sources'},ensure_ascii=False,indent=2))
    return out,main_count

EXTRA_CSS='''
.strict-flow{height:400px;max-height:400px}.story-sequence{display:flex;gap:44px;margin:22px 0 24px}.story-sequence>div{flex:1;border-top:3px solid #126c7a;padding:18px 0 0;min-width:0}.story-sequence span{font-size:28px;color:#91aeb4}.story-sequence h3{margin:10px 0 12px;font-size:31px}.story-sequence p{font-size:27px;line-height:1.6;margin:8px 0}.story-sequence.sandwich>div{border-color:#c57b42}.story-history{display:grid;grid-template-columns:repeat(4,1fr);gap:36px;margin:38px 0 44px}.story-history>div{border-top:3px solid #126c7a;padding-top:24px}.story-history strong{font-size:60px;color:#126c7a}.story-history h3{font-size:29px;margin:25px 0 14px}.story-history p{font-size:26px;line-height:1.7}.role-table table{font-size:24px;line-height:1.5}.role-table td{padding:12px 15px}.role-table th:first-child{width:24%}.role-table th:nth-child(2){width:27%}.auction-diagram{height:300px;max-height:300px}.auction-diagram .node-title{font-size:31px;font-weight:650}.auction-diagram .node-detail{font-size:24px}.example-label{font-size:23px;color:#637d87;margin:15px 0}.toy-toggle{display:flex;align-items:center;gap:16px;margin:0 0 18px}.toy-toggle button,.inline-graph,.flow-actions button{font-family:inherit;font-size:24px;line-height:1.4;border:1px solid #126c7a;color:#126c7a;padding:7px 18px;background:transparent;cursor:pointer}.toy-toggle .chosen{background:#126c7a;color:white}.toy-toggle span{font-size:22px;color:#637d87}.result-number{font-size:52px;line-height:1.3;color:#126c7a;font-weight:650;margin:12px 0 16px}.sources-table table{font-size:23px;line-height:1.45}.sources-table td{padding:10px 15px}.sources-table td a{font-size:22px}.sources-table th:first-child{width:30%}.source a{color:inherit}.dark .call{color:#efc99d}.dark .source a{color:#a5c8d1}.overview button{font-family:inherit;font-size:22px;line-height:1.5}.toy-toggle button:focus-visible,.inline-graph:focus-visible{outline:3px solid #c57b42}.dark .call+.answers{margin:10px 0}.nav #section1,.nav #section2,.nav #section3{color:#90d7cb}
html,body{background:#f6f4ef}.coverline{color:#566f78}.answers b{color:#126c7a}pre{background:#eee9df}.nav{color:#355562;background:#eee9dff2;border:1px solid #d4d2c6}.nav button:hover{color:#126c7a}.nav #section1,.nav #section2,.nav #section3,.nav #section4{color:#126c7a}.notes{background:#f6f4ef;border:1px solid #d4d2c6;box-shadow:0 8px 40px #17334326}.overview{background:#f6f4effa}.overview button{background:#eee9df;border:1px solid #d4d2c6}.overview button:hover{background:#e4e9df}
'''
EXTRA_JS='''
function setSandwich(mode){document.querySelector('#toy-normal').hidden=mode!=='normal';document.querySelector('#toy-attack').hidden=mode!=='attack';document.querySelectorAll('[data-toy]').forEach(b=>b.classList.toggle('chosen',b.dataset.toy===mode))}
document.querySelector('#section1').onclick=()=>show(2);document.querySelector('#section2').onclick=()=>show(9);document.querySelector('#section3').onclick=()=>show(12);document.querySelector('#section4').onclick=()=>show(21);
'''
