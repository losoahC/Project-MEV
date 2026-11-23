"""Offline macro-to-micro evidence network; transfers and associations stay distinct.

Run with the research venv: PYTHONPATH=new python -m src.reporting.build_mev_flow_explorer
"""
from __future__ import annotations
import base64
import gzip
import json
import sys
from collections import defaultdict
from decimal import Decimal
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))
from src.decoding.events import transfer, integer, WETH
from src.arbitrage.accounting import native_flows, DEPOSIT, WITHDRAWAL

OUT = ROOT / 'reports/presentation/mev_defense_html'
ASSETS = Path(__file__).with_name('flow_explorer_assets')
PAYLOAD = ROOT / 'data/processed/presentation_graph/graph_payload.json.gz'
EXAMPLE = '0xb7122cf480699c94bccc161f147dfde4fc207e0db0e6da0249fff284af47c5b6'

def read(path):
    p = ROOT / path
    raw = p.read_bytes()
    return json.loads(gzip.decompress(raw) if p.suffix == '.gz' else raw)

def build_data():
    import pandas as pd
    p = 'data/processed/mev_full_window/'
    units = [u for u in read(p+'strategy_accounts_v4.json')
             if u['status'] == 'verified_cashflow_and_pool_closed_positive_cycle']
    assert len(units) == 2483
    assert sum((Decimal(u['net_joint_boundary_ETH']) for u in units), Decimal(0)) == Decimal('244.618801770585241269')
    hashes = {h for u in units for h in u['included_transactions']}
    routes = {r['tx_hash']: r for r in read(p+'full_ordered_routes.json') if r['tx_hash'] in hashes}
    registry = read('data/processed/historical_pricebook.json')['registry']
    wallet_registry = read('data/processed/wallet_registry.json')
    entities = read('data/processed/entities.json')
    nodes, tokens, txs, edges, conversions = {}, {}, {}, {}, {}
    def node(a, role='other', label=None):
        if a not in nodes: nodes[a] = {'role': role, 'label': label or a[:8]+'…'+a[-4:]}
        elif role != 'other': nodes[a].update(role=role, label=label or nodes[a]['label'])
        elif label: nodes[a]['label']=label
    def token(chain, address, symbol=None, decimals=None):
        key = chain+':'+address
        if key not in tokens:
            m = registry.get(address, {})
            d = decimals if decimals is not None else m.get('decimals')
            s = symbol or m.get('symbol') or address[:10]
            if address == WETH: s, d = 'WETH', 18
            if address == 'native:eth': s, d = 'ETH', 18
            if address == 'native:trx': s, d = 'TRX', 6
            tokens[key] = {'symbol': s, 'decimals': int(d) if d is not None else None, 'address': address, 'chain': chain}
        return key
    def edge(h, chain, s, t, asset, raw, location, evidence, symbol=None, decimals=None, usd=None, kind='transfer'):
        if not int(raw): return
        if location.startswith('trace:['):
            location = 'trace:'+json.dumps(json.loads(location[6:]),separators=(',',':'))
        key = chain+':'+h+':'+location
        k = token(chain, asset, symbol, decimals)
        d = tokens[k]['decimals']
        q = str(Decimal(raw) / Decimal(10)**d) if d is not None else None
        v = [h, s, t, k, str(raw), q, location, evidence, usd, kind]
        if kind=='wrapper_conversion':
            conversions[key]=v;node(s);node(t);return
        if key in edges:
            assert edges[key][1:5] == v[1:5], ('Conflicting transfer identity', key)
            return
        edges[key] = v
        node(s); node(t)
    original = pd.read_parquet(ROOT/'data/processed/fund_flow_graph_edges.parquet')
    original = original.astype(object).where(pd.notnull(original), None)
    for r in original.to_dict('records'):
        h = r['tx_hash']; chain = r['chain']
        txs.setdefault(h, {'chain': chain, 'block': int(r['block_number']), 'index': int(r['transaction_index']) if r['transaction_index'] is not None else None, 'timestamp': int(r['timestamp']), 'origin': '原资金流证据集'})
        edge(h, chain, r['sender'], r['recipient'], r['token'], r['amount_raw'], r['event_location'], r['evidence_path'], r['symbol'], r['decimals'], r['usd_value'])
    for a, role in entities.items():
        if role == 'exchange_hot_wallet_reported': node(a, 'exchange', '交易所标注地址 '+a[:8])
        elif role == 'swap_event_emitter': node(a, 'pool', 'Swap 事件合约 '+a[:8])
    for w in wallet_registry:
        confidence = w['identity_confidence']
        node(w['address'], 'incident', '事件地址 '+str(w['number'])+(' · 已佐证' if confidence=='independently_corroborated' else ' · 线索'))
        nodes[w['address']]['identity_confidence'] = confidence
    blocks = {}
    for u in units:
        for t in u['transaction_evidence']:
            b = blocks.setdefault(t['block'], {'evidence': t['evidence'], 'txs': set()})
            b['txs'].add(t['tx_hash'])
    for n, (block, item) in enumerate(sorted(blocks.items())):
        evidence = item['evidence']
        receipts = read(evidence['receipts'])
        if isinstance(receipts, dict): receipts = receipts['result']
        receipts = {r['transactionHash']: r for r in receipts}
        traces = read(evidence['traces'])
        if isinstance(traces, dict): traces = traces['result']
        bytx = defaultdict(list)
        for tr in traces: bytx[tr.get('transactionHash')].append(tr)
        header = read(evidence['header'])
        if isinstance(header, dict) and 'result' in header: header = header['result']
        fee = header.get('miner', header.get('author')).lower()
        node(fee, 'block', '区块收款 '+fee[:8])
        for h in item['txs']:
            r = receipts[h]
            assert integer(r['status']) == 1
            txs[h] = {'chain': 'ethereum', 'block': block, 'index': integer(r['transactionIndex']), 'timestamp': integer(header['timestamp']), 'sender': r['from'].lower(), 'fee_recipient': fee, 'evidence': evidence, 'origin': '严格闭合套利实际回执 / trace'}
            for log in r['logs']:
                f = transfer(log)
                if f: edge(h, 'ethereum', f['sender'], f['recipient'], f['token'], f['amount_raw'], 'log:'+str(f['log_index']), evidence['receipts'])
                topics=log.get('topics',[])
                if log['address'].lower()==WETH and len(topics)==2 and topics[0].lower() in [DEPOSIT,WITHDRAWAL]:
                    actor='0x'+topics[1][-40:].lower();deposit=topics[0].lower()==DEPOSIT
                    edge(h,'ethereum',WETH if deposit else actor,actor if deposit else WETH,WETH,str(integer(log['data'])),'conversion:log:'+str(integer(log['logIndex'])),evidence['receipts'],kind='wrapper_conversion')
            for f in native_flows(bytx[h]):
                loc = 'trace:'+json.dumps(f['trace_address'],separators=(',',':'))
                edge(h, 'ethereum', f['sender'], f['recipient'], 'native:eth', f['amount_raw'], loc, evidence['traces'])
            gas = integer(r['gasUsed'])*integer(r['effectiveGasPrice'])
            burn = integer(r['gasUsed'])*integer(header.get('baseFeePerGas',0))
            node('protocol:base_fee_burn', 'protocol', '基础费销毁')
            edge(h, 'ethereum', r['from'].lower(), 'protocol:base_fee_burn', 'native:eth', str(burn), 'gas:burn', evidence['receipts'], kind='receipt_fee')
            edge(h, 'ethereum', r['from'].lower(), fee, 'native:eth', str(gas-burn), 'gas:priority', evidence['receipts'], kind='receipt_fee')
        if n % 100 == 0: print('Decoded strict-cycle blocks', n, '/', len(blocks), flush=True)
    compact_units = []
    for u in units:
        for a in u['boundary']: node(a, 'operator', ('支付 Gas 的 EOA ' if a==u['sender'] else '执行合约 ')+a[:8])
        compact_units.append({k:u[k] for k in ['unit_id','sender','boundary','included_transactions','target_hashes','net_joint_boundary_ETH','gross_before_gas_direct_fee_recipient_ETH','gas_ETH','priority_ETH','direct_fee_recipient_ETH','indirect_fee_recipient_ETH','distinct_pool_keys']})
    compact_routes = {}
    for h,r in routes.items():
        steps = []
        for s in r['ordered_swaps']:
            addr = s['pool']
            node(addr, 'pool', (s['DEX'] or '未命名池')+' '+addr[:8])
            item = {k:s[k] for k in ['number','log_index','pool','pool_key','DEX','identity_verified','inputs','outputs']}
            for side in ['inputs','outputs']:
                item[side] = [{k:a[k] for k in ['address','raw','quantity','symbol','decimals']} for a in s[side]]
                for a in item[side]:
                    if a['address']==WETH:a['symbol']='WETH'
            steps.append(item)
        compact_routes[h] = {'steps': steps, 'associations': r['associations'], 'executor': r['executor']}
    for a in read('data/processed/crosschain_graph_entities.json'): node(a, 'thorchain', 'THORChain / 出站地址 '+a[:8])
    # TRON edges are re-read from the same solidified receipt sources as the journal.
    # Net journal entries are never paired to invent sender -> recipient edges.
    from src.arbitrage.tron_collect import encode_addr, decode_addr
    from src.decoding.events import TRANSFER
    tr_meta = {r['token_hex']:r for r in read('data/processed/mev_tron/token_metadata_current.json')}
    roots = read('data/processed/event_allocation/tron_root_transactions.json')['rows']
    tr_count = 0
    def ta(a): return '41'+a.removeprefix('0x')[-40:].lower()
    with gzip.open(ROOT/'data/processed/event_allocation/tron_journal.jsonl.gz','rt') as rows:
        for line in rows:
            j=json.loads(line);h=j['tx_hash'];ev=j['evidence'];receipt=read(ev['receipt']);receipt=receipt.get('response',receipt)
            assert receipt['id']==h
            txs[h]={'chain':'tron','block':j['block'],'index':j['index'],'timestamp':j['timestamp'],'sender':j['sender'],'evidence':ev,'origin':'TRON 完整共同窗口回执'}
            node(j['sender'],'incident' if j['association']=='target' else 'operator',('TRON 目标地址 ' if j['association']=='target' else 'TRON 交易地址 ')+encode_addr(j['sender'])[:8])
            if j['success']:
                root=roots.get(h)
                if root:
                    raw=integer(root['transaction']['value'])
                    edge(h,'tron',j['sender'],j['entrypoint'],'native:trx',str(raw),'root:value',ev['transaction'])
                for i,tr in enumerate(receipt.get('internal_transactions',[])):
                    if tr.get('rejected'):continue
                    note=bytes.fromhex(tr.get('note','')).decode(errors='replace')
                    if note not in ['call','create','suicide']:continue
                    raw=sum(int(v.get('callValue',0)) for v in tr.get('callValueInfo',[]) if not v.get('tokenId'))
                    edge(h,'tron',ta(tr['caller_address']),ta(tr['transferTo_address']),'native:trx',str(raw),'internal:'+str(i),ev['receipt'])
                for i,log in enumerate(receipt.get('log',[])):
                    topics=log.get('topics',[]);data=log.get('data','')
                    if len(topics)==3 and topics[0].lower()==TRANSFER[2:] and len(data)==64:
                        asset=ta(log['address']);m=tr_meta.get(asset,{})
                        edge(h,'tron',ta(topics[1]),ta(topics[2]),asset,str(int(data,16)),'log:'+str(i),ev['receipt'],m.get('symbol'),m.get('decimals'))
                    w='41891cdb91d149f23b1a45d9c5ca78a88d0cb44c18';zero='410000000000000000000000000000000000000000'
                    if ta(log['address'])==w and len(topics)==2 and topics[0].lower() in [DEPOSIT[2:],WITHDRAWAL[2:]] and len(data)==64:
                        actor=ta(topics[1]);raw=int(data,16);deposit=topics[0].lower()==DEPOSIT[2:]
                        already=any(ta(l['address'])==w and len(l.get('topics',[]))==3 and l['topics'][0].lower()==TRANSFER[2:] and int(l.get('data','0'),16)==raw and (ta(l['topics'][1])==zero and ta(l['topics'][2])==actor if deposit else ta(l['topics'][1])==actor and ta(l['topics'][2])==zero) for l in receipt.get('log',[]))
                        if not already:edge(h,'tron',w if deposit else actor,actor if deposit else w,w,str(raw),'conversion:log:'+str(i),ev['receipt'],'WTRX',6,kind='wrapper_conversion')
                for s in j['swap_events']:node(s['pool'],'pool','TRON Swap / PoolId '+encode_addr(s['pool'])[:8])
            node('protocol:tron_resource_fee','protocol','TRON 实付资源费用')
            edge(h,'tron',j['sender'],'protocol:tron_resource_fee','native:trx',j['gas_raw'],'fee:receipt',ev['receipt'],kind='receipt_fee')
            tr_count+=1
    for a,v in nodes.items():
        if a.startswith('41') and len(a)==42:v['display_address']=encode_addr(a)
    tr_case=next(r for r in read('data/processed/mev_tron/named_bot_accounting.json') if r['tx_hash'].startswith('45e73a31'))
    tr_case['boundary_hex']=[decode_addr(a) for a in tr_case['boundary']]
    for a in tr_case['boundary_hex']:node(a,'operator','TRON 案例操作地址 '+encode_addr(a)[:8])
    node(WETH,'other','WETH 包装合约')
    node('41891cdb91d149f23b1a45d9c5ca78a88d0cb44c18','other','WTRX 包装合约')
    # Independent numerical bridge: visualized ETH/WETH flows + receipt fees must
    # reproduce every strict unit, including wrapping claims without Transfer logs.
    byhash=defaultdict(list)
    for e in [*edges.values(),*conversions.values()]:byhash[e[0]].append(e)
    for u in compact_units:
        boundary=set(u['boundary']);net=0
        for h in u['included_transactions']:
            for e in byhash[h]:
                if e[3] in ['ethereum:native:eth','ethereum:'+WETH]:
                    net+=int(e[4])*((e[2] in boundary)-(e[1] in boundary))
        assert Decimal(net)/Decimal(10)**18==Decimal(u['net_joint_boundary_ETH']),('Graph / cashflow mismatch',u['unit_id'],str(Decimal(net)/Decimal(10)**18),u['net_joint_boundary_ETH'])
    result = {'meta': {'original_transfer_edges': len(original), 'decoded_strict_units': len(units), 'decoded_strict_transactions': len(hashes), 'decoded_blocks': len(blocks), 'tron_transactions':tr_count,'net_ETH': '244.618801770585241269', 'edge_count':len(edges), 'window_note':'实际图谱包含原资金流证据、原 3,311 区块严格闭合套利样本及共同窗口 19,142 笔 TRON 回执。默认 10-29 20:20 至 10-30 07:00 UTC；11 月跨链补充不并入 10 月 MEV。', 'edge_columns':['tx_hash','sender','recipient','asset_key','amount_raw','quantity','event_location','evidence_path','reference_USD_or_null','kind']}, 'nodes':nodes,'tokens':tokens,'txs':txs,'edges':list(edges.values()),'units':compact_units,'routes':compact_routes,'reference':read('data/processed/event_allocation/allocation_graph.json'),'example':EXAMPLE,'tron_case':tr_case}
    PAYLOAD.parent.mkdir(parents=True,exist_ok=True)
    tr_boundary=set(tr_case['boundary_hex']);tr_net=defaultdict(int)
    for e in byhash[tr_case['tx_hash']]:
        tr_net[e[3]]+=int(e[4])*((e[2] in tr_boundary)-(e[1] in tr_boundary))
    trx=tr_net['tron:native:trx']+tr_net['tron:41891cdb91d149f23b1a45d9c5ca78a88d0cb44c18']
    assert Decimal(trx)/10**6==Decimal(tr_case['combined_TRX_WTRX_before_fee'])-Decimal(tr_case['fee_TRX'])
    assert Decimal(tr_net['tron:41a614f803b6fd780986a42c78ec9c7f77e6ded13c'])/10**6==Decimal(tr_case['USDT_net'])
    result['conversions']=list(conversions.values())
    result['meta']['wrapper_conversion_events']=len(conversions)
    result['meta']['independent_ETH_unit_flow_reconciliation_passed']=len(compact_units)
    raw=json.dumps(result,ensure_ascii=False,separators=(',',':'),allow_nan=False).encode()
    PAYLOAD.write_bytes(gzip.compress(raw,mtime=0))
    (PAYLOAD.parent/'validation.json').write_text(json.dumps({'actual_transfer_and_fee_rows':len(edges),'wrapper_conversion_rows_separate':len(conversions),'strict_ETH_units_independently_reconciled':len(compact_units),'strict_net_ETH':str(sum((Decimal(u['net_joint_boundary_ETH']) for u in compact_units),Decimal(0))),'TRON_example_native_plus_wrapped_and_USDT_reconciled':True,'actual_edge_identifiers_deduplicated':True},indent=2))
    print(json.dumps({'edges':len(edges),'units':len(units),'transactions':len(txs),'raw_bytes':len(raw),'gzip_bytes':PAYLOAD.stat().st_size}))

def components():
    css=(ASSETS/'explorer.css').read_text()
    markup=(ASSETS/'explorer.html').read_text()
    js=(ASSETS/'explorer.js').read_text().replace('__PAYLOAD__',base64.b64encode(PAYLOAD.read_bytes()).decode())
    return css,markup,js

def slide_preview():
    """A clickable, bounded preview of the same actual USDT transfer graph."""
    from datetime import datetime,timezone
    from html import escape
    d=json.loads(gzip.decompress(PAYLOAD.read_bytes()))
    lo=int(datetime(2026,10,29,20,20,tzinfo=timezone.utc).timestamp())
    hi=int(datetime(2026,10,30,7,tzinfo=timezone.utc).timestamp())
    roles={'exchange':'交易所标注地址','incident':'事件地址','pool':'池 / 协议','operator':'交易操作地址','block':'区块收款','protocol':'实付费用','thorchain':'跨链服务','other':'其他地址'}
    pos={'exchange':(110,195),'incident':(350,195),'pool':(650,80),'operator':(960,195),'block':(1250,80),'protocol':(1250,360),'thorchain':(960,360),'other':(650,360)}
    colors={'exchange':'#627b8a','incident':'#c87966','pool':'#126c7a','operator':'#258a73','block':'#bd8048','protocol':'#79638f','other':'#627b8a','thorchain':'#79638f'}
    groups=defaultdict(Decimal);counts=defaultdict(int)
    for e in d['edges']:
        t=d['txs'][e[0]]
        if t['chain']!='ethereum' or not lo<=t['timestamp']<hi or e[3]!='ethereum:0xdac17f958d2ee523a2206206994597c13d831ec7':continue
        a=d['nodes'][e[1]]['role'];b=d['nodes'][e[2]]['role']
        if a==b:continue
        groups[(a,b)]+=Decimal(e[5] or 0);counts[(a,b)]+=1
    pairs=sorted(groups,key=groups.get,reverse=True)[:9]
    ids={a for pair in pairs for a in pair}
    svg='<svg class="flow-preview" viewBox="0 0 1400 460" aria-label="实际 USDT 转账角色图；点击节点下钻"><defs><marker id="previewArrow" viewBox="0 0 10 10" refX="9" refY="5" markerWidth="5" markerHeight="5" orient="auto-start-reverse"><path d="M0 0 L10 5 L0 10z" fill="context-stroke"/></marker></defs>'
    for a,b in pairs:
        x,y=pos[a];xx,yy=pos[b];dx,dy=xx-x,yy-y;ln=(dx*dx+dy*dy)**.5;ux,uy=dx/ln,dy/ln;sx,sy=x+ux*30,y+uy*30;tx,ty=xx-ux*34,yy-uy*34;cx=(sx+tx)/2-dy*.12;cy=(sy+ty)/2+dx*.12
        value=groups[(a,b)];v=f'{value/1000000:,.2f}M' if value>=1000000 else f'{value:,.0f}'
        offset=18*(1 if cx>(sx+tx)/2 else -1) if abs(dy)>abs(dx)*2 else 0
        anchor=('start' if offset>0 else 'end') if offset else 'middle'
        svg+=f'<g onclick="openFlow(\'macro\')" style="cursor:pointer"><path d="M{sx} {sy} Q{cx} {cy} {tx} {ty}" fill="none" stroke="{colors[a]}" stroke-width="4" opacity=".75" marker-end="url(#previewArrow)"/><text x="{sx*.25+cx*.5+tx*.25+offset}" y="{sy*.25+cy*.5+ty*.25-8}" text-anchor="{anchor}" style="font-size:22px;paint-order:stroke;stroke:#f6f4ef;stroke-width:7px;fill:#203f4e">{v} USDT</text></g>'
    for a in sorted(ids):
        x,y=pos[a]
        svg+=f'<g onclick="openFlow(\'role\',\'{a}\')" style="cursor:pointer"><circle cx="{x}" cy="{y}" r="25" fill="{colors[a]}"/><text x="{x}" y="{y+54}" text-anchor="middle" style="font-size:26px;font-weight:600">{escape(roles[a])}</text></g>'
    return svg+'</svg>'

def write_html():
    css,markup,js=components()
    OUT.mkdir(parents=True,exist_ok=True)
    page='<!doctype html><html lang="zh-CN"><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>宏观—微观套利资金图谱</title><style>html,body{margin:0;height:100%;background:#f6f4ef}'+css+'</style>'+markup+'<script>'+js+'</script></html>'
    (OUT/'宏观微观套利图谱.html').write_text(page)
    print('Saved',OUT/'宏观微观套利图谱.html')

if __name__=='__main__':
    if '--data-only' in sys.argv: build_data()
    elif '--reuse-data' in sys.argv: write_html()
    else: build_data();write_html()
