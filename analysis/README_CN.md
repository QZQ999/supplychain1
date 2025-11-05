# 供应链网络分析框架使用指南

## 📚 概述

这是一个基于ETO Chip Explorer半导体供应链数据库的网络分析框架。该框架提供了完整的工具来构建、分析和可视化供应链网络，适合用于学术研究和论文实验。

## 🗂️ 数据结构

### 可用数据文件（位于 `/data/` 目录）

1. **inputs.csv** (144行)
   - 供应链中的节点：工艺、工具、材料、资源
   - 包含描述、市场规模等信息

2. **providers.csv** (397行)
   - 供应商：国家和企业
   - 包含供应商类型、所属国家等

3. **provision.csv** (1,305行)
   - 供应关系：供应商→产品
   - 包含市场份额数据

4. **sequence.csv** (139行)
   - 工艺依赖关系：定义供应链流程
   - 形成有向无环图(DAG)

5. **stages.csv** (3行)
   - 制造阶段：设计、制造、封装测试

## 🚀 快速开始

### 1. 安装依赖

```bash
cd /home/user/supplychain1/analysis
pip install -r requirements.txt
```

### 2. 运行基础网络构建

```bash
python network_construction.py
```

这将：
- 加载所有CSV数据
- 构建三种网络（工艺流程网络、二部图网络、国家网络）
- 计算网络统计指标
- 导出网络文件（.gexf格式，可用Gephi打开）

### 3. 运行完整实验

```bash
python experiments.py
```

这将运行5个完整的实验，生成所有图表和数据文件。

## 📊 可构建的网络类型

### 1. 工艺流程网络 (Process Network)
- **节点**: 144个工艺/产品/资源
- **边**: 139个依赖关系
- **类型**: 有向无环图(DAG)
- **用途**: 分析供应链流程、识别关键节点、路径分析

### 2. 供应商-产品二部图 (Bipartite Network)
- **节点**: 397个供应商 + 144个产品
- **边**: 1,305个供应关系（带市场份额权重）
- **类型**: 二部图
- **用途**: 分析供应商多样性、产品依赖性、匹配模式

### 3. 国家层面网络 (Country Network)
- **节点**: 14个国家
- **边**: 国家间的市场竞争/互补关系
- **类型**: 加权有向图
- **用途**: 地缘政治分析、国家供应能力评估

## 🔬 实验设计

框架提供了5个预设实验，涵盖常见的供应链网络研究问题：

### 实验1: 网络拓扑特征分析
**研究问题**:
- 供应链网络的结构特征是什么？
- 度分布是否符合幂律分布（无标度网络）？
- 网络是否具有小世界特性？

**分析指标**:
- 节点数、边数、网络密度
- 度分布（入度/出度）
- 平均聚类系数
- 平均最短路径长度、网络直径

**输出**:
- `results/exp1_degree_distribution.png` - 度分布图

### 实验2: 关键节点识别与中心性分析
**研究问题**:
- 哪些节点在供应链中最关键？
- 不同中心性指标是否识别出不同类型的关键节点？
- 关键节点的类型分布如何？

**分析指标**:
- 度中心性 (Degree Centrality)
- 介数中心性 (Betweenness Centrality)
- 接近中心性 (Closeness Centrality)
- 特征向量中心性 (Eigenvector Centrality)

**输出**:
- `results/exp2_centrality_analysis.png` - 中心性分析图
- `results/exp2_centrality_full.csv` - 完整中心性数据

### 实验3: 供应链集中度与风险分析
**研究问题**:
- 哪些产品/工艺的供应链最集中？
- 供应集中度与产品类型是否相关？
- 高集中度产品对整体供应链的影响？

**分析指标**:
- 赫芬达尔-赫希曼指数 (HHI)
- 供应商数量
- 集中度分类（高/中/低）

**输出**:
- `results/exp3_supply_concentration.png` - 集中度分析图
- `results/exp3_concentration_full.csv` - 完整集中度数据

### 实验4: 供应链中断模拟
**研究问题**:
- 关键节点失效对供应链的影响有多大？
- 哪些国家的供应中断影响最严重？
- 供应链的韧性如何？

**模拟场景**:
- 单节点中断影响
- 累积中断影响（逐个移除关键节点）
- 国家层面供应中断

**输出**:
- `results/exp4_disruption_simulation.png` - 中断模拟图
- `results/exp4_node_disruption.csv` - 节点中断数据
- `results/exp4_cumulative_impact.csv` - 累积影响数据
- `results/exp4_country_disruption.csv` - 国家中断数据

### 实验5: 供应商-产品二部图网络分析
**研究问题**:
- 供应商的产品多样性如何？
- 哪些产品依赖最多的供应商？
- 供应商和产品的匹配模式？

**分析内容**:
- 供应商产品多样性分布
- 产品供应商数量分布
- 不同类型供应商的特征

**输出**:
- `results/exp5_bipartite_analysis.png` - 二部图分析图
- `results/exp5_provider_diversity.csv` - 供应商多样性数据
- `results/exp5_product_dependency.csv` - 产品依赖性数据

## 📈 自定义实验

### 示例：添加新的分析

```python
from network_construction import SupplyChainNetworkBuilder, SupplyChainAnalyzer

# 1. 加载和构建网络
builder = SupplyChainNetworkBuilder(data_dir="../data")
builder.load_data()
builder.build_process_network()

# 2. 创建分析器
analyzer = SupplyChainAnalyzer(builder)

# 3. 进行自定义分析
G = builder.process_network

# 例如：分析特定阶段的网络特征
design_nodes = [n for n, d in G.nodes(data=True)
                if d.get('stage') == 'Design']
design_subgraph = G.subgraph(design_nodes)

print(f"设计阶段节点数: {design_subgraph.number_of_nodes()}")
print(f"设计阶段边数: {design_subgraph.number_of_edges()}")
```

### 示例：自定义中断场景

```python
# 模拟特定节点组合的中断
critical_materials = ['N10', 'N15', 'N20']  # 替换为实际节点ID
impact = analyzer.simulate_disruption(critical_materials, 'process')

print(f"损失边数: {impact['edges_lost']}")
print(f"密度变化: {impact['density_change']}")
```

## 📁 输出文件说明

运行实验后，`results/` 目录将包含：

### 图表文件 (.png)
- `exp1_degree_distribution.png` - 度分布
- `exp2_centrality_analysis.png` - 中心性分析
- `exp3_supply_concentration.png` - 供应集中度
- `exp4_disruption_simulation.png` - 中断模拟
- `exp5_bipartite_analysis.png` - 二部图分析

### 数据文件 (.csv)
- `exp2_centrality_full.csv` - 所有节点的中心性指标
- `exp3_concentration_full.csv` - 所有产品的集中度数据
- `exp4_*.csv` - 各种中断场景的影响数据
- `exp5_*.csv` - 供应商和产品的特征数据

### 网络文件 (.gexf)
- `process_network.gexf` - 工艺流程网络
- `bipartite_network.gexf` - 二部图网络
- `country_network.gexf` - 国家网络

可以使用 [Gephi](https://gephi.org/) 打开 .gexf 文件进行交互式可视化。

### 报告文件 (.md)
- `summary_report.md` - 实验总结报告

## 🛠️ 核心类和方法

### SupplyChainNetworkBuilder
网络构建器，负责从CSV数据构建各种网络。

**主要方法**:
- `load_data()` - 加载CSV数据
- `build_process_network()` - 构建工艺流程网络
- `build_bipartite_network()` - 构建二部图网络
- `build_country_network()` - 构建国家网络
- `get_network_statistics()` - 计算网络统计指标

### SupplyChainAnalyzer
网络分析器，提供各种分析方法。

**主要方法**:
- `analyze_centrality(network_type)` - 中心性分析
- `identify_critical_nodes(top_k)` - 识别关键节点
- `analyze_supply_concentration()` - 供应集中度分析
- `simulate_disruption(nodes, network_type)` - 中断模拟
- `export_network(network_type, output_path, format)` - 导出网络

### SupplyChainExperiments
实验执行器，包含预设的实验流程。

**主要方法**:
- `experiment_1_network_topology()` - 实验1
- `experiment_2_centrality_analysis()` - 实验2
- `experiment_3_supply_concentration()` - 实验3
- `experiment_4_disruption_simulation()` - 实验4
- `experiment_5_bipartite_analysis()` - 实验5
- `generate_summary_report()` - 生成总结报告

## 💡 论文研究建议

### 适合的研究主题

1. **供应链网络结构研究**
   - 半导体供应链的拓扑特征
   - 与其他产业供应链的对比分析
   - 网络演化（如果有历史数据）

2. **关键节点与脆弱性研究**
   - 识别供应链中的关键瓶颈
   - 单点故障分析
   - 韧性评估

3. **地缘政治与供应链**
   - 国家在供应链中的角色
   - 供应链的地理集中度
   - 贸易政策影响模拟

4. **供应链风险管理**
   - 集中度风险评估
   - 多元化策略建议
   - 中断应对方案

5. **供应商网络研究**
   - 供应商竞争与合作
   - 市场结构分析
   - 供应商选择策略

### 方法论建议

1. **网络分析方法**
   - 使用NetworkX进行图论分析
   - 结合社会网络分析理论
   - 应用复杂网络理论

2. **统计分析方法**
   - 描述性统计
   - 相关性分析
   - 回归分析（如集中度与市场规模的关系）

3. **模拟方法**
   - 中断场景模拟
   - 蒙特卡洛模拟（随机中断）
   - 敏感性分析

4. **可视化方法**
   - 网络可视化（Gephi）
   - 统计图表（matplotlib, seaborn）
   - 交互式可视化（plotly）

## 🔧 常见问题

### Q: 如何处理中文字体显示问题？

A: 在experiments.py中已经设置了中文字体：
```python
plt.rcParams['font.sans-serif'] = ['SimHei', 'DejaVu Sans']
```
如果仍有问题，可以下载并安装中文字体，或者将所有标签改为英文。

### Q: 如何导出网络到其他格式？

A: 使用 `export_network()` 方法：
```python
analyzer.export_network('process', 'network.graphml', 'graphml')
analyzer.export_network('process', 'network.json', 'json')
```

### Q: 如何筛选特定类型的节点？

A: 示例代码：
```python
G = builder.process_network

# 筛选特定类型
tool_nodes = [n for n, d in G.nodes(data=True)
              if d.get('type') == 'tool_resource']

# 筛选特定阶段
fab_nodes = [n for n, d in G.nodes(data=True)
             if d.get('stage') == 'Fabrication']
```

### Q: 如何计算更多网络指标？

A: NetworkX提供了丰富的网络分析函数：
```python
import networkx as nx

G = builder.process_network

# 连通性
nx.is_connected(G.to_undirected())

# K-核分解
k_core = nx.k_core(G.to_undirected())

# 社区检测
from networkx.algorithms import community
communities = community.greedy_modularity_communities(G.to_undirected())
```

## 📚 参考文献

### 数据来源
- CSET Report: "The Semiconductor Supply Chain: Assessing National Competitiveness" (2021)
- ETO Chip Explorer: https://chipexplorer.eto.tech

### 方法参考
- Newman, M. E. J. (2018). *Networks: An Introduction*. Oxford University Press.
- Borgatti, S. P., et al. (2018). *Analyzing Social Networks*. SAGE Publications.
- Barabási, A.-L. (2016). *Network Science*. Cambridge University Press.

### NetworkX文档
- Official Documentation: https://networkx.org/documentation/stable/

## 📞 支持

如有问题，请查阅：
1. NetworkX官方文档
2. 项目原始代码：`/home/user/supplychain1/`
3. 数据说明：`/home/user/supplychain1/data/technical_notes.md`

## 🎯 下一步

1. ✅ 安装依赖包
2. ✅ 运行 `network_construction.py` 验证环境
3. ✅ 运行 `experiments.py` 生成所有实验结果
4. ✅ 使用Gephi可视化网络
5. ✅ 根据研究问题定制实验
6. ✅ 撰写论文，引用分析结果

祝研究顺利！🚀
