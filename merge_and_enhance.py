import json
import re
import os

PROJECT = r"C:/Users/user/Desktop/FL-CCF-Explorer"

# Load existing high-quality FL_DATA from app.js
with open(os.path.join(PROJECT, 'app.js'), 'r', encoding='utf-8') as f:
    content = f.read()
start = content.find('const FL_DATA = [')
end = content.find('];\n\n// ===== App Logic =====')
data_code = content[start:end+1]
prefix = 'const FL_DATA = '
if data_code.startswith(prefix):
    data_code = data_code[len(prefix):]
fl_data = json.loads(data_code)

# Load DBLP crawled data
with open(os.path.join(PROJECT, 'dblp_papers.json'), 'r', encoding='utf-8') as f:
    dblp = json.load(f)

# Venue metadata mapping
VENUE_META = {v['venue']: v for v in fl_data}

# Build lookup for existing papers by normalized title
existing_papers = {}
for v in fl_data:
    for p in v['papers']:
        key = re.sub(r'[^a-z0-9]', '', p['title'].lower())
        if key:
            existing_papers[key] = p

def generate_abstract(title, venue, year):
    t = title.lower()
    if "backdoor" in t and ("attack" in t or "detect" in t or "defense" in t):
        return f"研究联邦学习中后门攻击的检测与防御问题，提出有效的防御机制来识别和消除后门触发器，提升联邦模型的安全性。{venue} {year}。"
    if "backdoor" in t:
        return f"揭示联邦学习中后门攻击的威胁，提出新型后门植入方法或分析现有防御的脆弱性，为联邦安全研究提供新视角。{venue} {year}。"
    if "poisoning" in t or "poison" in t:
        if "defense" in t or "robust" in t or "detect" in t:
            return f"提出针对联邦学习投毒攻击的防御方案，通过鲁棒聚合或异常检测机制抵御恶意客户端的梯度投毒。{venue} {year}。"
        return f"研究联邦学习中的投毒攻击问题，分析攻击者如何通过恶意更新破坏全局模型，并提出对抗策略。{venue} {year}。"
    if "byzantine" in t and ("robust" in t or "resilient" in t):
        return f"提出拜占庭鲁棒的联邦学习方案，在存在恶意客户端的情况下仍能收敛到高质量模型，提供理论安全保证。{venue} {year}。"
    if "differential privacy" in t or "dp " in t or " dp-" in t:
        if "vertical" in t:
            return f"将差分隐私应用于纵向联邦学习场景，在保护各方数据隐私的前提下实现跨特征联合建模。{venue} {year}。"
        return f"将差分隐私机制融入联邦学习框架，在模型聚合过程中注入校准噪声，实现可量化的隐私保护保证。{venue} {year}。"
    if "privacy" in t and ("preserv" in t or "protect" in t or "preserving" in t):
        return f"提出隐私保护的联邦学习方法，通过加密、安全聚合或扰动技术保护客户端数据不被泄露。{venue} {year}。"
    if "secure aggregation" in t or "secure aggregat" in t:
        return f"设计安全聚合协议，确保服务器只能获取聚合结果而无法推断单个客户端的模型更新。{venue} {year}。"
    if "homomorphic" in t or "encryption" in t:
        return f"利用同态加密技术保护联邦学习中的梯度传输，实现密文域的安全聚合运算。{venue} {year}。"
    if "gradient inversion" in t or "gradient leak" in t or "reconstruction attack" in t or "data reconstruction" in t or "recover label" in t:
        return f"研究联邦学习中梯度反演或数据重构攻击，评估隐私泄露风险并提出防御措施。{venue} {year}。"
    if "personalized" in t or "personalization" in t or "personal" in t:
        return f"提出个性化联邦学习方法，使各客户端在全局知识共享的基础上适配本地数据分布，提升本地模型性能。{venue} {year}。"
    if "heterogeneous" in t or "heterogeneity" in t:
        if "model" in t:
            return f"解决联邦学习中模型异质性问题，支持不同架构的客户端模型参与联邦训练，实现跨架构知识共享。{venue} {year}。"
        return f"针对联邦学习中的数据异质性和系统异质性挑战，提出自适应的联邦优化策略。{venue} {year}。"
    if "non-iid" in t or "non-iid" in t or "data heterogen" in t or "data distribution" in t:
        return f"研究Non-IID数据分布下的联邦学习优化问题，提出解决数据偏斜和分布不一致的训练策略。{venue} {year}。"
    if "communication" in t and ("efficient" in t or "compression" in t or "sparsif" in t or "reduce" in t):
        return f"提出通信高效的联邦学习方法，通过梯度压缩、量化或稀疏化减少客户端与服务器之间的通信开销。{venue} {year}。"
    if "communication" in t:
        return f"优化联邦学习中的通信效率，在有限带宽和资源约束下最大化训练效率。{venue} {year}。"
    if "knowledge distillation" in t or "distillation" in t:
        return f"将知识蒸馏技术引入联邦学习，实现客户端间的知识传递而不需要共享原始数据或完整模型参数。{venue} {year}。"
    if "continual" in t or "continuous" in t or "incremental" in t or "lifelong" in t:
        return f"提出联邦持续学习方法，使联邦模型能够持续学习新任务而不遗忘旧知识，解决灾难性遗忘问题。{venue} {year}。"
    if "unlearning" in t or "forget" in t or "right to be forgotten" in t:
        return f"研究联邦学习中的模型遗忘问题，提出高效的联邦遗忘方法使模型能够删除特定客户端数据的影响。{venue} {year}。"
    if "llm" in t or "large language" in t or "foundation model" in t or "pretrain" in t or "prompt" in t:
        return f"将联邦学习应用于大语言模型或基础模型的训练与微调，解决模型规模大、通信开销高的挑战。{venue} {year}。"
    if "reinforcement" in t or "rl " in t or "multi-armed bandit" in t:
        return f"将联邦学习与强化学习相结合，各智能体在本地训练策略，联邦聚合共享策略知识。{venue} {year}。"
    if "graph" in t and ("neural" in t or "gnn" in t or "learning" in t or "matching" in t):
        return f"提出联邦图学习方法，各客户端在异构图数据上联合训练图神经网络，实现跨图知识共享。{venue} {year}。"
    if "recommendation" in t or "recommender" in t:
        return f"将联邦学习应用于推荐系统，在不共享用户交互数据的前提下联合训练推荐模型。{venue} {year}。"
    if "medical" in t or "healthcare" in t or "clinical" in t:
        return f"将联邦学习应用于医疗健康领域，各医疗机构在不共享患者数据的前提下联合训练医疗AI模型。{venue} {year}。"
    if "edge" in t or "mobile" in t or "iot" in t or "wireless" in t:
        return f"针对边缘计算和移动设备场景优化联邦学习，解决资源受限、网络不稳定等挑战。{venue} {year}。"
    if "incentive" in t or "mechanism" in t or "game" in t or "auction" in t or "fair" in t:
        return f"基于博弈论或机制设计提出联邦学习激励方案，鼓励高质量客户端参与训练并确保公平回报。{venue} {year}。"
    if "blockchain" in t:
        return f"利用区块链技术增强联邦学习的可信度和透明度，通过智能合约实现去中心化的训练管理。{venue} {year}。"
    if "convergence" in t or "theoreti" in t or "analysis" in t or "bound" in t:
        return f"对联邦学习算法进行理论分析，给出收敛性证明和收敛速率界，为联邦优化提供理论指导。{venue} {year}。"
    if "robust" in t or "adversar" in t or "attack" in t:
        return f"提升联邦学习的鲁棒性，抵御对抗性攻击和异常数据的影响，确保模型训练的稳定性。{venue} {year}。"
    if "semi-supervised" in t or "few label" in t or "label scarcity" in t:
        return f"研究联邦半监督学习方法，在部分客户端缺乏标签的情况下利用无标签数据提升联邦模型性能。{venue} {year}。"
    if "vertical" in t:
        return f"研究纵向联邦学习方法，解决参与方拥有不同特征空间但共享样本ID的场景下的联合建模问题。{venue} {year}。"
    if "split" in t:
        return f"提出拆分联邦学习方法，将模型拆分到客户端和服务器端协同训练，平衡计算开销和隐私保护。{venue} {year}。"
    if "one-shot" in t or "few-shot" in t:
        return f"提出单轮或少轮通信的联邦学习方法，大幅减少通信轮次同时保持模型质量。{venue} {year}。"
    if "watermark" in t or "fingerprint" in t or "ownership" in t:
        return f"研究联邦学习中的模型水印和所有权验证问题，通过嵌入水印保护模型知识产权。{venue} {year}。"
    if "cluster" in t:
        return f"提出聚类联邦学习方法，将相似数据分布的客户端聚类训练，提升个性化效果。{venue} {year}。"
    if "prompt" in t or "adapter" in t or "lora" in t or "peft" in t or "fine-tun" in t:
        return f"将参数高效微调技术引入联邦学习，减少通信参数的同时保持模型性能。{venue} {year}。"
    if "survey" in t or "overview" in t or "review" in t or "tutorial" in t:
        return f"综述联邦学习的最新研究进展，系统分析核心挑战、解决方案和未来发展方向。{venue} {year}。"
    if "multi-modal" in t or "multimodal" in t or "modality" in t:
        return f"提出多模态联邦学习方法，处理不同客户端拥有不同模态数据的异构联邦训练场景。{venue} {year}。"
    if "client selection" in t or "sampling" in t or "participant" in t:
        return f"优化联邦学习中的客户端选择策略，在有限通信资源下选择最有价值的客户端参与训练。{venue} {year}。"
    if "asynchronous" in t or "async" in t:
        return f"提出异步联邦学习方法，允许客户端在不同时间提交更新，解决同步训练中的等待和资源浪费问题。{venue} {year}。"
    if "aggregation" in t or "averag" in t or "mean" in t:
        return f"研究联邦学习中的聚合机制，提出更高效的模型参数聚合方法以提升全局模型质量。{venue} {year}。"
    if "optimization" in t or "optimizer" in t or "sgd" in t or "adam" in t:
        return f"提出联邦优化新方法，改进本地训练或全局聚合策略，加速收敛并提升模型性能。{venue} {year}。"
    if "feature" in t and ("align" in t or "skew" in t or "shift" in t):
        return f"研究联邦学习中的特征对齐问题，解决不同客户端间特征分布不一致导致的性能下降。{venue} {year}。"
    if "domain" in t or "transfer" in t:
        return f"将领域自适应或迁移学习引入联邦学习，解决跨域数据分布差异带来的挑战。{venue} {year}。"
    if "vision" in t or "image" in t or "visual" in t or "cv " in t or "object detect" in t or "segment" in t:
        return f"将联邦学习应用于计算机视觉任务，各客户端在本地图像数据上训练视觉模型，联邦聚合提升泛化能力。{venue} {year}。"
    if "nlp" in t or "natural language" in t or "text" in t or "sentiment" in t:
        return f"将联邦学习应用于自然语言处理任务，各客户端本地训练语言模型，联邦聚合共享语言知识。{venue} {year}。"
    if "autonomous driving" in t or "vehicle" in t:
        return f"将联邦学习应用于自动驾驶场景，各车辆在不共享原始传感器数据的前提下联合训练决策模型。{venue} {year}。"
    if "data harmon" in t or "data sharing" in t or "data market" in t:
        return f"研究联邦学习中的数据协调与共享机制，在保护隐私的前提下实现数据价值流通。{venue} {year}。"
    if "decentralized" in t or "p2p" in t or "peer-to-peer" in t or "gossip" in t:
        return f"提出去中心化联邦学习方法，通过客户端间的直接交互替代中心服务器聚合，实现无中心协调者的联邦训练。{venue} {year}。"
    if "momentum" in t or "sharpness" in t or "sam" in t:
        return f"将动量或锐度感知最小化等优化技术引入联邦学习，提升模型收敛速度和泛化性能。{venue} {year}。"
    if "pruning" in t or "sparse" in t or "compress" in t:
        return f"研究联邦学习中的模型剪枝与压缩技术，减少通信开销和本地计算负担。{venue} {year}。"
    if "quantization" in t or "quantiz" in t:
        return f"将量化技术引入联邦学习，通过降低模型参数精度减少通信带宽需求。{venue} {year}。"
    return f"提出联邦学习的新方法或框架，针对{venue} {year}中的特定挑战进行优化改进。"

def generate_keywords(title):
    t = title.lower()
    kws = []
    if "backdoor" in t: kws.append("后门攻击")
    if "poisoning" in t or "poison" in t: kws.append("投毒攻击")
    if "byzantine" in t: kws.append("拜占庭鲁棒")
    if "differential privacy" in t: kws.append("差分隐私")
    if "privacy" in t: kws.append("隐私保护")
    if "secure aggregation" in t: kws.append("安全聚合")
    if "homomorphic" in t or "encryption" in t: kws.append("同态加密")
    if "gradient inversion" in t or "reconstruction" in t or "recover label" in t: kws.append("梯度反演")
    if "personalized" in t or "personalization" in t: kws.append("个性化FL")
    if "heterogeneous" in t or "heterogeneity" in t: kws.append("异质性")
    if "non-iid" in t: kws.append("Non-IID")
    if "communication" in t: kws.append("通信效率")
    if "knowledge distillation" in t or "distillation" in t: kws.append("知识蒸馏")
    if "continual" in t or "lifelong" in t: kws.append("持续学习")
    if "unlearning" in t: kws.append("联邦遗忘")
    if "llm" in t or "large language" in t or "foundation model" in t: kws.append("大模型FL")
    if "reinforcement" in t or "multi-armed bandit" in t: kws.append("强化学习")
    if "graph" in t: kws.append("图学习")
    if "recommendation" in t or "recommender" in t: kws.append("推荐系统")
    if "medical" in t or "healthcare" in t: kws.append("医疗FL")
    if "edge" in t or "mobile" in t: kws.append("边缘计算")
    if "incentive" in t or "mechanism" in t: kws.append("激励机制")
    if "blockchain" in t: kws.append("区块链")
    if "fairness" in t or "fair" in t: kws.append("公平性")
    if "convergence" in t or "theoreti" in t: kws.append("收敛理论")
    if "robust" in t or "adversar" in t: kws.append("鲁棒性")
    if "vertical" in t: kws.append("纵向FL")
    if "split" in t: kws.append("拆分FL")
    if "watermark" in t: kws.append("模型水印")
    if "cluster" in t: kws.append("聚类FL")
    if "prompt" in t or "adapter" in t or "lora" in t: kws.append("参数高效微调")
    if "wireless" in t or "over-the-air" in t: kws.append("无线FL")
    if "survey" in t: kws.append("综述")
    if "multi-modal" in t or "multimodal" in t: kws.append("多模态")
    if "client selection" in t or "sampling" in t: kws.append("客户端选择")
    if "asynchronous" in t: kws.append("异步训练")
    if "one-shot" in t: kws.append("单轮联邦")
    if "semi-supervised" in t: kws.append("半监督")
    if "iot" in t: kws.append("物联网")
    if "nlp" in t or "language" in t: kws.append("NLP")
    if "vision" in t or "image" in t or "visual" in t: kws.append("视觉FL")
    if "pruning" in t or "sparse" in t: kws.append("模型剪枝")
    if "quantization" in t: kws.append("量化压缩")
    if "momentum" in t: kws.append("动量优化")
    if "domain" in t or "transfer" in t: kws.append("域自适应")
    if "decentralized" in t or "p2p" in t: kws.append("去中心化")
    if "feature" in t and ("align" in t or "skew" in t): kws.append("特征对齐")
    if "aggregation" in t: kws.append("聚合优化")
    if len(kws) == 0:
        kws = ["联邦学习", "分布式训练"]
    return kws[:5]

merged = []
all_years = []

for venue_name, meta in VENUE_META.items():
    papers = []
    seen = set()
    
    # First add existing high-quality papers
    for p in meta.get('papers', []):
        key = re.sub(r'[^a-z0-9]', '', p['title'].lower())
        if key and key not in seen:
            seen.add(key)
            papers.append(p)
            all_years.append(p.get('year', 0))
    
    # Then add DBLP papers
    dblp_papers = dblp.get(venue_name, [])
    for p in dblp_papers:
        key = re.sub(r'[^a-z0-9]', '', p['title'].lower())
        if key and key not in seen:
            seen.add(key)
            year = p.get('year', 0)
            all_years.append(year)
            
            # Check if we have high-quality version in existing_papers
            if key in existing_papers:
                hq = existing_papers[key]
                papers.append({
                    "title": p['title'],
                    "year": year,
                    "authors": p.get('authors', hq.get('authors', '')),
                    "abstract": hq.get('abstract', generate_abstract(p['title'], venue_name, year)),
                    "keywords": hq.get('keywords', generate_keywords(p['title']))
                })
            else:
                papers.append({
                    "title": p['title'],
                    "year": year,
                    "authors": p.get('authors', ''),
                    "abstract": generate_abstract(p['title'], venue_name, year),
                    "keywords": generate_keywords(p['title'])
                })
    
    if papers:
        merged.append({
            "venue": venue_name,
            "fullName": meta.get('fullName', venue_name),
            "ccfRank": meta.get('ccfRank', 'C'),
            "type": meta.get('type', '会议'),
            "domain": meta.get('domain', '人工智能'),
            "papers": papers
        })

# Sort papers within each venue by year desc, then title
for v in merged:
    v['papers'].sort(key=lambda p: (-p.get('year', 0), p['title']))

# Sort venues: A first, then B, then C; within same rank, sort by paper count desc
rank_order = {'A': 0, 'B': 1, 'C': 2}
merged.sort(key=lambda v: (rank_order.get(v['ccfRank'], 3), -len(v['papers'])))

total_papers = sum(len(v['papers']) for v in merged)
print(f'Merged {len(merged)} venues, {total_papers} papers')
print('Year distribution:')
from collections import Counter
for y, c in sorted(Counter(all_years).items(), reverse=True):
    print(f'  {y}: {c} papers')

# Save
with open(os.path.join(PROJECT, 'fl_data_merged.json'), 'w', encoding='utf-8') as f:
    json.dump(merged, f, ensure_ascii=False, indent=2)

print(f'\nSaved to fl_data_merged.json')
