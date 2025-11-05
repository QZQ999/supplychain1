"""
供应链网络构建与分析框架
Supply Chain Network Construction and Analysis Framework

基于ETO Chip Explorer数据库构建多层供应链网络
Building multi-layer supply chain networks from ETO Chip Explorer database
"""

import pandas as pd
import networkx as nx
import numpy as np
from typing import Dict, List, Tuple, Optional
import json


class SupplyChainNetworkBuilder:
    """供应链网络构建器"""

    def __init__(self, data_dir: str = "../data"):
        """
        初始化网络构建器

        Args:
            data_dir: CSV数据文件所在目录
        """
        self.data_dir = data_dir
        self.inputs_df = None
        self.providers_df = None
        self.provision_df = None
        self.sequence_df = None
        self.stages_df = None

        # 构建的网络图
        self.process_network = None  # 工艺流程网络
        self.bipartite_network = None  # 供应商-产品二部图
        self.country_network = None  # 国家层面网络

    def load_data(self):
        """加载所有CSV数据"""
        print("Loading data from CSV files...")
        self.inputs_df = pd.read_csv(f"{self.data_dir}/inputs.csv")
        self.providers_df = pd.read_csv(f"{self.data_dir}/providers.csv")
        self.provision_df = pd.read_csv(f"{self.data_dir}/provision.csv")
        self.sequence_df = pd.read_csv(f"{self.data_dir}/sequence.csv")
        self.stages_df = pd.read_csv(f"{self.data_dir}/stages.csv")

        print(f"✓ Loaded {len(self.inputs_df)} inputs")
        print(f"✓ Loaded {len(self.providers_df)} providers")
        print(f"✓ Loaded {len(self.provision_df)} provision relationships")
        print(f"✓ Loaded {len(self.sequence_df)} sequences")
        print(f"✓ Loaded {len(self.stages_df)} stages")

    def build_process_network(self) -> nx.DiGraph:
        """
        构建工艺流程网络 (Directed Acyclic Graph)

        Returns:
            NetworkX有向图对象
        """
        print("\n构建工艺流程网络...")
        G = nx.DiGraph()

        # 添加节点 (144个输入/工艺)
        for _, row in self.inputs_df.iterrows():
            G.add_node(
                row['input_id'],
                name=row['input_name'],
                type=row['type'],
                stage=row['stage_name'],
                stage_id=row['stage_id'],
                description=row['description']
            )

        # 添加边 (139条依赖关系)
        for _, row in self.sequence_df.iterrows():
            if pd.notna(row['input_id']) and pd.notna(row['goes_into_id']):
                G.add_edge(
                    row['input_id'],
                    row['goes_into_id'],
                    input_name=row['input_name'],
                    goes_into_name=row['goes_into_name']
                )

        self.process_network = G
        print(f"✓ 节点数: {G.number_of_nodes()}")
        print(f"✓ 边数: {G.number_of_edges()}")
        print(f"✓ 是否为DAG: {nx.is_directed_acyclic_graph(G)}")

        return G

    def build_bipartite_network(self) -> nx.Graph:
        """
        构建供应商-产品二部图网络

        Returns:
            NetworkX二部图对象
        """
        print("\n构建供应商-产品二部图...")
        G = nx.Graph()

        # 添加供应商节点
        for _, row in self.providers_df.iterrows():
            G.add_node(
                row['provider_id'],
                name=row['provider_name'],
                type='provider',
                provider_type=row['provider_type'],
                country=row.get('country', None),
                bipartite=0  # 二部图的一侧
            )

        # 添加产品/工艺节点
        for _, row in self.inputs_df.iterrows():
            G.add_node(
                row['input_id'],
                name=row['input_name'],
                type='input',
                input_type=row['type'],
                stage=row['stage_name'],
                bipartite=1  # 二部图的另一侧
            )

        # 添加供应关系边（带市场份额权重）
        for _, row in self.provision_df.iterrows():
            if pd.notna(row['provider_id']) and pd.notna(row['provided_id']):
                # 解析市场份额
                share = self._parse_market_share(row['share_provided'])
                G.add_edge(
                    row['provider_id'],
                    row['provided_id'],
                    weight=share,
                    share_provided=row['share_provided'],
                    year=row.get('year', None),
                    source=row.get('source', None)
                )

        self.bipartite_network = G

        # 分析二部图结构
        providers = {n for n, d in G.nodes(data=True) if d['bipartite'] == 0}
        inputs = {n for n, d in G.nodes(data=True) if d['bipartite'] == 1}

        print(f"✓ 供应商节点数: {len(providers)}")
        print(f"✓ 产品/工艺节点数: {len(inputs)}")
        print(f"✓ 供应关系数: {G.number_of_edges()}")
        print(f"✓ 是否为二部图: {nx.is_bipartite(G)}")

        return G

    def build_country_network(self) -> nx.DiGraph:
        """
        构建国家层面的加权有向网络

        国家通过共同供应同一产品而连接
        边权重 = 国家在该产品上的市场份额

        Returns:
            NetworkX有向图对象
        """
        print("\n构建国家层面网络...")
        G = nx.DiGraph()

        # 筛选国家级供应商
        country_providers = self.providers_df[
            self.providers_df['provider_type'] == 'country'
        ]

        # 添加国家节点
        for _, row in country_providers.iterrows():
            G.add_node(
                row['provider_name'],
                provider_id=row['provider_id'],
                type='country'
            )

        # 为每个产品创建国家之间的供应关系
        country_provisions = self.provision_df.merge(
            self.providers_df[['provider_id', 'provider_name', 'provider_type']],
            on='provider_id'
        )
        country_provisions = country_provisions[
            country_provisions['provider_type'] == 'country'
        ]

        # 按产品分组，分析国家间的竞争/互补关系
        for product_id, group in country_provisions.groupby('provided_id'):
            countries = group['provider_name'].tolist()
            shares = group['share_provided'].apply(self._parse_market_share).tolist()

            # 创建国家间的边（表示它们在同一产品市场中的关系）
            for i, country1 in enumerate(countries):
                for j, country2 in enumerate(countries):
                    if i != j:
                        # 边权重 = 源国家的市场份额
                        if G.has_edge(country1, country2):
                            G[country1][country2]['weight'] += shares[i]
                            G[country1][country2]['products'].append(product_id)
                        else:
                            G.add_edge(
                                country1,
                                country2,
                                weight=shares[i],
                                products=[product_id]
                            )

        self.country_network = G
        print(f"✓ 国家节点数: {G.number_of_nodes()}")
        print(f"✓ 国家间关系数: {G.number_of_edges()}")

        return G

    def _parse_market_share(self, share_str) -> float:
        """
        解析市场份额字符串为数值

        Args:
            share_str: 市场份额字符串 (e.g., "11.4", "Major", "negligible")

        Returns:
            float: 数值化的市场份额
        """
        if pd.isna(share_str):
            return 0.0

        share_str = str(share_str).strip()

        if share_str.lower() == 'major':
            return 50.0  # 假设Major表示主要供应商，设为50%
        elif share_str.lower() == 'negligible':
            return 1.0  # 可忽略的份额，设为1%
        else:
            try:
                return float(share_str)
            except ValueError:
                return 0.0

    def get_network_statistics(self) -> Dict:
        """
        计算所有网络的基本统计指标

        Returns:
            Dict: 包含各种网络统计指标
        """
        stats = {}

        # 工艺流程网络统计
        if self.process_network:
            G = self.process_network
            stats['process_network'] = {
                'nodes': G.number_of_nodes(),
                'edges': G.number_of_edges(),
                'density': nx.density(G),
                'is_dag': nx.is_directed_acyclic_graph(G),
                'avg_in_degree': np.mean([d for n, d in G.in_degree()]),
                'avg_out_degree': np.mean([d for n, d in G.out_degree()]),
            }

            # 如果是DAG，计算拓扑排序
            if nx.is_directed_acyclic_graph(G):
                stats['process_network']['topological_levels'] = len(
                    list(nx.topological_generations(G))
                )

        # 二部图网络统计
        if self.bipartite_network:
            G = self.bipartite_network
            providers = {n for n, d in G.nodes(data=True) if d['bipartite'] == 0}
            inputs = {n for n, d in G.nodes(data=True) if d['bipartite'] == 1}

            stats['bipartite_network'] = {
                'provider_nodes': len(providers),
                'input_nodes': len(inputs),
                'edges': G.number_of_edges(),
                'density': nx.density(G),
                'avg_provider_degree': np.mean([G.degree(n) for n in providers]),
                'avg_input_degree': np.mean([G.degree(n) for n in inputs]),
            }

        # 国家网络统计
        if self.country_network:
            G = self.country_network
            stats['country_network'] = {
                'nodes': G.number_of_nodes(),
                'edges': G.number_of_edges(),
                'density': nx.density(G),
                'avg_degree': np.mean([d for n, d in G.degree()]),
            }

        return stats


class SupplyChainAnalyzer:
    """供应链网络分析器"""

    def __init__(self, builder: SupplyChainNetworkBuilder):
        """
        初始化分析器

        Args:
            builder: 已构建网络的SupplyChainNetworkBuilder对象
        """
        self.builder = builder

    def analyze_centrality(self, network_type: str = 'process') -> pd.DataFrame:
        """
        计算网络中心性指标

        Args:
            network_type: 'process', 'bipartite', 或 'country'

        Returns:
            DataFrame: 包含各节点的中心性指标
        """
        if network_type == 'process':
            G = self.builder.process_network
        elif network_type == 'bipartite':
            G = self.builder.bipartite_network.to_undirected()
        elif network_type == 'country':
            G = self.builder.country_network
        else:
            raise ValueError(f"Unknown network type: {network_type}")

        if G is None:
            raise ValueError(f"Network '{network_type}' has not been built yet")

        # 计算各种中心性
        results = []

        # 度中心性
        degree_cent = nx.degree_centrality(G)

        # 介数中心性
        betweenness_cent = nx.betweenness_centrality(G)

        # 接近中心性
        closeness_cent = nx.closeness_centrality(G)

        # 特征向量中心性 (对于有向图使用PageRank)
        if G.is_directed():
            eigenvector_cent = nx.pagerank(G)
        else:
            try:
                eigenvector_cent = nx.eigenvector_centrality(G, max_iter=1000)
            except:
                eigenvector_cent = {n: 0 for n in G.nodes()}

        for node in G.nodes():
            results.append({
                'node': node,
                'name': G.nodes[node].get('name', ''),
                'degree_centrality': degree_cent[node],
                'betweenness_centrality': betweenness_cent[node],
                'closeness_centrality': closeness_cent[node],
                'eigenvector_centrality': eigenvector_cent[node]
            })

        df = pd.DataFrame(results)
        return df.sort_values('betweenness_centrality', ascending=False)

    def identify_critical_nodes(self, top_k: int = 10) -> Dict:
        """
        识别供应链中的关键节点

        Args:
            top_k: 返回前k个关键节点

        Returns:
            Dict: 按不同标准识别的关键节点
        """
        G = self.builder.process_network
        if G is None:
            raise ValueError("Process network has not been built yet")

        critical_nodes = {}

        # 1. 最高入度节点（被很多工艺依赖）
        in_degrees = dict(G.in_degree())
        critical_nodes['highest_in_degree'] = sorted(
            in_degrees.items(), key=lambda x: x[1], reverse=True
        )[:top_k]

        # 2. 最高出度节点（依赖很多其他工艺）
        out_degrees = dict(G.out_degree())
        critical_nodes['highest_out_degree'] = sorted(
            out_degrees.items(), key=lambda x: x[1], reverse=True
        )[:top_k]

        # 3. 最高介数中心性节点（瓶颈节点）
        betweenness = nx.betweenness_centrality(G)
        critical_nodes['highest_betweenness'] = sorted(
            betweenness.items(), key=lambda x: x[1], reverse=True
        )[:top_k]

        # 4. 关键路径上的节点
        if nx.is_directed_acyclic_graph(G):
            # 找到最长路径（关键路径）
            longest_path = nx.dag_longest_path(G)
            critical_nodes['critical_path'] = longest_path

        return critical_nodes

    def analyze_supply_concentration(self) -> pd.DataFrame:
        """
        分析供应链集中度

        Returns:
            DataFrame: 每个产品的供应集中度信息
        """
        results = []

        for _, input_row in self.builder.inputs_df.iterrows():
            input_id = input_row['input_id']
            input_name = input_row['input_name']

            # 获取该产品的所有供应商
            suppliers = self.builder.provision_df[
                self.builder.provision_df['provided_id'] == input_id
            ]

            # 分离国家和组织供应商
            supplier_with_type = suppliers.merge(
                self.builder.providers_df[['provider_id', 'provider_type']],
                on='provider_id'
            )

            country_suppliers = supplier_with_type[
                supplier_with_type['provider_type'] == 'country'
            ]
            org_suppliers = supplier_with_type[
                supplier_with_type['provider_type'] == 'organization'
            ]

            # 计算市场份额
            country_shares = country_suppliers['share_provided'].apply(
                self.builder._parse_market_share
            )

            results.append({
                'input_id': input_id,
                'input_name': input_name,
                'total_suppliers': len(suppliers),
                'country_suppliers': len(country_suppliers),
                'org_suppliers': len(org_suppliers),
                'herfindahl_index': self._calculate_hhi(country_shares),
                'top_supplier_share': country_shares.max() if len(country_shares) > 0 else 0,
                'concentration_level': self._classify_concentration(len(country_suppliers))
            })

        return pd.DataFrame(results)

    def _calculate_hhi(self, shares: pd.Series) -> float:
        """
        计算赫芬达尔-赫希曼指数 (Herfindahl-Hirschman Index)

        HHI = Σ(market_share_i)^2

        Args:
            shares: 市场份额序列

        Returns:
            float: HHI值 (0-10000)
        """
        if len(shares) == 0:
            return 0

        # 归一化市场份额使其总和为100
        total = shares.sum()
        if total == 0:
            return 0

        normalized_shares = (shares / total) * 100
        hhi = (normalized_shares ** 2).sum()

        return hhi

    def _classify_concentration(self, num_suppliers: int) -> str:
        """
        根据供应商数量分类集中度

        Args:
            num_suppliers: 供应商数量

        Returns:
            str: 集中度分类
        """
        if num_suppliers <= 2:
            return "High"
        elif num_suppliers <= 4:
            return "Medium"
        else:
            return "Low"

    def simulate_disruption(
        self,
        removed_nodes: List[str],
        network_type: str = 'process'
    ) -> Dict:
        """
        模拟供应链中断的影响

        Args:
            removed_nodes: 要移除的节点列表
            network_type: 'process' 或 'country'

        Returns:
            Dict: 中断影响分析结果
        """
        if network_type == 'process':
            G = self.builder.process_network.copy()
        elif network_type == 'country':
            G = self.builder.country_network.copy()
        else:
            raise ValueError(f"Unsupported network type: {network_type}")

        # 原始网络统计
        original_stats = {
            'nodes': G.number_of_nodes(),
            'edges': G.number_of_edges(),
            'density': nx.density(G),
        }

        # 移除节点
        G.remove_nodes_from(removed_nodes)

        # 中断后统计
        disrupted_stats = {
            'nodes': G.number_of_nodes(),
            'edges': G.number_of_edges(),
            'density': nx.density(G),
        }

        # 计算影响
        impact = {
            'removed_nodes': removed_nodes,
            'original_stats': original_stats,
            'disrupted_stats': disrupted_stats,
            'nodes_lost': original_stats['nodes'] - disrupted_stats['nodes'],
            'edges_lost': original_stats['edges'] - disrupted_stats['edges'],
            'density_change': disrupted_stats['density'] - original_stats['density'],
        }

        # 对于工艺网络，检查是否影响到最终产品
        if network_type == 'process' and nx.is_directed_acyclic_graph(G):
            # 找到ultimate_output节点
            output_nodes = [
                n for n, d in G.nodes(data=True)
                if d.get('type') == 'ultimate_output'
            ]

            # 检查还有多少输出节点可达
            impact['affected_outputs'] = len(output_nodes)

        return impact

    def export_network(
        self,
        network_type: str,
        output_path: str,
        format: str = 'gexf'
    ):
        """
        导出网络到文件

        Args:
            network_type: 'process', 'bipartite', 或 'country'
            output_path: 输出文件路径
            format: 导出格式 ('gexf', 'graphml', 'gml', 'json')
        """
        if network_type == 'process':
            G = self.builder.process_network
        elif network_type == 'bipartite':
            G = self.builder.bipartite_network
        elif network_type == 'country':
            G = self.builder.country_network
        else:
            raise ValueError(f"Unknown network type: {network_type}")

        if G is None:
            raise ValueError(f"Network '{network_type}' has not been built yet")

        if format == 'gexf':
            nx.write_gexf(G, output_path)
        elif format == 'graphml':
            nx.write_graphml(G, output_path)
        elif format == 'gml':
            nx.write_gml(G, output_path)
        elif format == 'json':
            from networkx.readwrite import json_graph
            data = json_graph.node_link_data(G)
            with open(output_path, 'w') as f:
                json.dump(data, f, indent=2)
        else:
            raise ValueError(f"Unsupported format: {format}")

        print(f"✓ Network exported to {output_path}")


def main():
    """主函数：演示如何使用"""

    print("=" * 60)
    print("供应链网络构建与分析")
    print("Supply Chain Network Construction and Analysis")
    print("=" * 60)

    # 1. 构建网络
    builder = SupplyChainNetworkBuilder(data_dir="../data")
    builder.load_data()

    # 构建三种网络
    builder.build_process_network()
    builder.build_bipartite_network()
    builder.build_country_network()

    # 2. 输出网络统计
    print("\n" + "=" * 60)
    print("网络统计信息")
    print("=" * 60)
    stats = builder.get_network_statistics()
    for network_name, network_stats in stats.items():
        print(f"\n{network_name}:")
        for key, value in network_stats.items():
            print(f"  {key}: {value}")

    # 3. 分析网络
    analyzer = SupplyChainAnalyzer(builder)

    # 中心性分析
    print("\n" + "=" * 60)
    print("工艺网络中心性分析 (Top 10)")
    print("=" * 60)
    centrality_df = analyzer.analyze_centrality('process')
    print(centrality_df.head(10).to_string())

    # 关键节点识别
    print("\n" + "=" * 60)
    print("关键节点识别")
    print("=" * 60)
    critical = analyzer.identify_critical_nodes(top_k=5)
    for category, nodes in critical.items():
        print(f"\n{category}:")
        if isinstance(nodes, list):
            for node_id, value in nodes:
                node_name = builder.process_network.nodes[node_id].get('name', '')
                print(f"  {node_id} ({node_name}): {value:.4f}")
        else:
            print(f"  {nodes}")

    # 供应集中度分析
    print("\n" + "=" * 60)
    print("供应集中度分析 (Top 10 最集中的产品)")
    print("=" * 60)
    concentration_df = analyzer.analyze_supply_concentration()
    top_concentrated = concentration_df.nlargest(10, 'herfindahl_index')
    print(top_concentrated[['input_name', 'country_suppliers',
                             'herfindahl_index', 'concentration_level']].to_string())

    # 4. 导出网络
    print("\n" + "=" * 60)
    print("导出网络文件")
    print("=" * 60)
    analyzer.export_network('process', '../analysis/process_network.gexf', 'gexf')
    analyzer.export_network('bipartite', '../analysis/bipartite_network.gexf', 'gexf')
    analyzer.export_network('country', '../analysis/country_network.gexf', 'gexf')

    print("\n✓ 分析完成！")
    print("您可以使用Gephi等工具打开.gexf文件进行可视化")


if __name__ == "__main__":
    main()
