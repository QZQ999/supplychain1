"""
供应链网络实验脚本
Supply Chain Network Experiments

包含多种可用于论文的实验场景
Contains various experimental scenarios for research papers
"""

import pandas as pd
import networkx as nx
import matplotlib.pyplot as plt
import seaborn as sns
from network_construction import SupplyChainNetworkBuilder, SupplyChainAnalyzer
import numpy as np
from typing import List, Dict
import warnings
warnings.filterwarnings('ignore')


class SupplyChainExperiments:
    """供应链网络实验类"""

    def __init__(self, builder: SupplyChainNetworkBuilder):
        self.builder = builder
        self.analyzer = SupplyChainAnalyzer(builder)
        self.results = {}

    def experiment_1_network_topology(self):
        """
        实验1: 供应链网络拓扑特征分析

        研究问题:
        - 供应链网络的结构特征是什么？
        - 度分布是否符合幂律分布（无标度网络）？
        - 网络是否具有小世界特性？
        """
        print("\n" + "="*80)
        print("实验1: 网络拓扑特征分析")
        print("="*80)

        G = self.builder.process_network

        # 1.1 基本拓扑指标
        metrics = {
            '节点数': G.number_of_nodes(),
            '边数': G.number_of_edges(),
            '平均度': sum(dict(G.degree()).values()) / G.number_of_nodes(),
            '网络密度': nx.density(G),
            '平均聚类系数': nx.average_clustering(G.to_undirected()),
        }

        # 1.2 度分布分析
        in_degrees = [d for n, d in G.in_degree()]
        out_degrees = [d for n, d in G.out_degree()]

        metrics['最大入度'] = max(in_degrees)
        metrics['最大出度'] = max(out_degrees)
        metrics['平均入度'] = np.mean(in_degrees)
        metrics['平均出度'] = np.mean(out_degrees)

        # 1.3 路径分析
        # 转换为无向图进行连通性分析
        G_undirected = G.to_undirected()
        if nx.is_connected(G_undirected):
            metrics['平均最短路径长度'] = nx.average_shortest_path_length(G_undirected)
            metrics['网络直径'] = nx.diameter(G_undirected)
        else:
            # 如果不连通，计算最大连通分量
            largest_cc = max(nx.connected_components(G_undirected), key=len)
            subgraph = G_undirected.subgraph(largest_cc)
            metrics['最大连通分量大小'] = len(largest_cc)
            metrics['平均最短路径长度（最大连通分量）'] = nx.average_shortest_path_length(subgraph)
            metrics['网络直径（最大连通分量）'] = nx.diameter(subgraph)

        print("\n基本拓扑指标:")
        for key, value in metrics.items():
            print(f"  {key}: {value:.4f}" if isinstance(value, float) else f"  {key}: {value}")

        # 1.4 度分布可视化
        fig, axes = plt.subplots(1, 2, figsize=(12, 4))

        axes[0].hist(in_degrees, bins=20, edgecolor='black', alpha=0.7)
        axes[0].set_xlabel('入度 (In-degree)')
        axes[0].set_ylabel('频数 (Frequency)')
        axes[0].set_title('入度分布')
        axes[0].grid(True, alpha=0.3)

        axes[1].hist(out_degrees, bins=20, edgecolor='black', alpha=0.7)
        axes[1].set_xlabel('出度 (Out-degree)')
        axes[1].set_ylabel('频数 (Frequency)')
        axes[1].set_title('出度分布')
        axes[1].grid(True, alpha=0.3)

        plt.tight_layout()
        plt.savefig('results/exp1_degree_distribution.png', dpi=300)
        print("\n✓ 度分布图已保存到 results/exp1_degree_distribution.png")

        self.results['experiment_1'] = metrics
        return metrics

    def experiment_2_centrality_analysis(self):
        """
        实验2: 关键节点识别与中心性分析

        研究问题:
        - 哪些节点在供应链中最关键？
        - 不同中心性指标是否识别出不同类型的关键节点？
        - 关键节点的类型分布如何？
        """
        print("\n" + "="*80)
        print("实验2: 关键节点识别与中心性分析")
        print("="*80)

        # 2.1 计算中心性指标
        centrality_df = self.analyzer.analyze_centrality('process')

        # 2.2 分析Top 10关键节点
        top10 = centrality_df.head(10)
        print("\nTop 10 关键节点 (按介数中心性):")
        print(top10[['name', 'betweenness_centrality', 'degree_centrality']].to_string())

        # 2.3 按节点类型分析中心性
        G = self.builder.process_network

        # 添加节点类型信息
        centrality_df['type'] = centrality_df['node'].apply(
            lambda x: G.nodes[x].get('type', 'unknown')
        )

        type_centrality = centrality_df.groupby('type').agg({
            'degree_centrality': 'mean',
            'betweenness_centrality': 'mean',
            'closeness_centrality': 'mean',
            'eigenvector_centrality': 'mean'
        })

        print("\n按节点类型的平均中心性:")
        print(type_centrality.to_string())

        # 2.4 可视化中心性分布
        fig, axes = plt.subplots(2, 2, figsize=(12, 10))

        # 介数中心性 vs 度中心性
        axes[0, 0].scatter(
            centrality_df['degree_centrality'],
            centrality_df['betweenness_centrality'],
            alpha=0.6
        )
        axes[0, 0].set_xlabel('度中心性 (Degree Centrality)')
        axes[0, 0].set_ylabel('介数中心性 (Betweenness Centrality)')
        axes[0, 0].set_title('介数中心性 vs 度中心性')
        axes[0, 0].grid(True, alpha=0.3)

        # 按类型的箱线图
        centrality_df.boxplot(column='betweenness_centrality', by='type', ax=axes[0, 1])
        axes[0, 1].set_xlabel('节点类型')
        axes[0, 1].set_ylabel('介数中心性')
        axes[0, 1].set_title('不同类型节点的介数中心性分布')
        plt.sca(axes[0, 1])
        plt.xticks(rotation=45, ha='right')

        # Top 20节点的中心性比较
        top20 = centrality_df.head(20)
        x = np.arange(len(top20))
        width = 0.35

        axes[1, 0].barh(x, top20['betweenness_centrality'], width, label='介数中心性')
        axes[1, 0].barh(x + width, top20['degree_centrality'], width, label='度中心性')
        axes[1, 0].set_xlabel('中心性值')
        axes[1, 0].set_ylabel('节点排名')
        axes[1, 0].set_title('Top 20 节点的中心性比较')
        axes[1, 0].legend()
        axes[1, 0].invert_yaxis()

        # 中心性热图
        top20_centrality = top20[['degree_centrality', 'betweenness_centrality',
                                   'closeness_centrality', 'eigenvector_centrality']].values
        sns.heatmap(top20_centrality.T, ax=axes[1, 1], cmap='YlOrRd',
                   xticklabels=False, yticklabels=['度', '介数', '接近', '特征向量'])
        axes[1, 1].set_xlabel('节点')
        axes[1, 1].set_title('Top 20 节点的中心性热图')

        plt.tight_layout()
        plt.savefig('results/exp2_centrality_analysis.png', dpi=300)
        print("\n✓ 中心性分析图已保存到 results/exp2_centrality_analysis.png")

        # 保存完整结果
        centrality_df.to_csv('results/exp2_centrality_full.csv', index=False)
        print("✓ 完整中心性数据已保存到 results/exp2_centrality_full.csv")

        self.results['experiment_2'] = centrality_df
        return centrality_df

    def experiment_3_supply_concentration(self):
        """
        实验3: 供应链集中度与风险分析

        研究问题:
        - 哪些产品/工艺的供应链最集中？
        - 供应集中度与产品类型是否相关？
        - 高集中度产品对整体供应链的影响？
        """
        print("\n" + "="*80)
        print("实验3: 供应链集中度与风险分析")
        print("="*80)

        # 3.1 计算供应集中度
        concentration_df = self.analyzer.analyze_supply_concentration()

        # 3.2 统计分析
        print("\n集中度统计:")
        print(f"  平均HHI指数: {concentration_df['herfindahl_index'].mean():.2f}")
        print(f"  HHI标准差: {concentration_df['herfindahl_index'].std():.2f}")
        print(f"  高集中度产品数: {len(concentration_df[concentration_df['concentration_level'] == 'High'])}")
        print(f"  中集中度产品数: {len(concentration_df[concentration_df['concentration_level'] == 'Medium'])}")
        print(f"  低集中度产品数: {len(concentration_df[concentration_df['concentration_level'] == 'Low'])}")

        # 3.3 最高集中度产品
        print("\nTop 10 最高集中度产品:")
        top_concentrated = concentration_df.nlargest(10, 'herfindahl_index')
        print(top_concentrated[['input_name', 'country_suppliers',
                                 'herfindahl_index', 'concentration_level']].to_string())

        # 3.4 可视化
        fig, axes = plt.subplots(2, 2, figsize=(14, 10))

        # HHI分布直方图
        axes[0, 0].hist(concentration_df['herfindahl_index'].dropna(),
                       bins=30, edgecolor='black', alpha=0.7)
        axes[0, 0].set_xlabel('HHI指数')
        axes[0, 0].set_ylabel('频数')
        axes[0, 0].set_title('供应集中度分布 (HHI)')
        axes[0, 0].axvline(concentration_df['herfindahl_index'].mean(),
                          color='red', linestyle='--', label='平均值')
        axes[0, 0].legend()
        axes[0, 0].grid(True, alpha=0.3)

        # 供应商数量 vs HHI
        axes[0, 1].scatter(concentration_df['country_suppliers'],
                          concentration_df['herfindahl_index'], alpha=0.6)
        axes[0, 1].set_xlabel('国家供应商数量')
        axes[0, 1].set_ylabel('HHI指数')
        axes[0, 1].set_title('供应商数量 vs 集中度')
        axes[0, 1].grid(True, alpha=0.3)

        # 集中度水平饼图
        concentration_counts = concentration_df['concentration_level'].value_counts()
        axes[1, 0].pie(concentration_counts, labels=concentration_counts.index,
                      autopct='%1.1f%%', startangle=90)
        axes[1, 0].set_title('集中度水平分布')

        # Top 20高集中度产品条形图
        top20_concentrated = concentration_df.nlargest(20, 'herfindahl_index')
        y_pos = np.arange(len(top20_concentrated))
        axes[1, 1].barh(y_pos, top20_concentrated['herfindahl_index'])
        axes[1, 1].set_yticks(y_pos)
        axes[1, 1].set_yticklabels(top20_concentrated['input_name'], fontsize=6)
        axes[1, 1].set_xlabel('HHI指数')
        axes[1, 1].set_title('Top 20 高集中度产品')
        axes[1, 1].invert_yaxis()

        plt.tight_layout()
        plt.savefig('results/exp3_supply_concentration.png', dpi=300)
        print("\n✓ 集中度分析图已保存到 results/exp3_supply_concentration.png")

        concentration_df.to_csv('results/exp3_concentration_full.csv', index=False)
        print("✓ 完整集中度数据已保存到 results/exp3_concentration_full.csv")

        self.results['experiment_3'] = concentration_df
        return concentration_df

    def experiment_4_disruption_simulation(self):
        """
        实验4: 供应链中断模拟

        研究问题:
        - 关键节点失效对供应链的影响有多大？
        - 哪些国家的供应中断影响最严重？
        - 供应链的韧性如何？
        """
        print("\n" + "="*80)
        print("实验4: 供应链中断模拟")
        print("="*80)

        # 4.1 识别关键节点
        critical_nodes_dict = self.analyzer.identify_critical_nodes(top_k=10)
        critical_nodes = [node for node, _ in critical_nodes_dict['highest_betweenness'][:5]]

        print(f"\n模拟移除Top 5关键节点: {critical_nodes}")

        # 4.2 单节点中断影响
        single_node_impacts = []
        for node in critical_nodes:
            impact = self.analyzer.simulate_disruption([node], 'process')
            G = self.builder.process_network
            node_name = G.nodes[node].get('name', node)

            single_node_impacts.append({
                'node': node,
                'node_name': node_name,
                'edges_lost': impact['edges_lost'],
                'density_change': impact['density_change']
            })

        impact_df = pd.DataFrame(single_node_impacts)
        print("\n单节点中断影响分析:")
        print(impact_df.to_string())

        # 4.3 累积中断影响
        cumulative_impacts = []
        for i in range(1, len(critical_nodes) + 1):
            impact = self.analyzer.simulate_disruption(critical_nodes[:i], 'process')
            cumulative_impacts.append({
                'nodes_removed': i,
                'edges_lost': impact['edges_lost'],
                'edges_lost_pct': (impact['edges_lost'] / impact['original_stats']['edges']) * 100,
                'density_change': impact['density_change']
            })

        cumulative_df = pd.DataFrame(cumulative_impacts)
        print("\n累积中断影响:")
        print(cumulative_df.to_string())

        # 4.4 国家层面中断模拟
        print("\n\n国家层面供应中断模拟:")

        # 获取主要供应国
        country_providers = self.builder.providers_df[
            self.builder.providers_df['provider_type'] == 'country'
        ]['provider_name'].tolist()

        # 模拟主要国家中断
        major_countries = ['United States', 'China', 'Taiwan', 'South Korea', 'Japan']
        major_countries = [c for c in major_countries if c in country_providers]

        country_impacts = []
        for country in major_countries:
            impact = self.analyzer.simulate_disruption([country], 'country')
            country_impacts.append({
                'country': country,
                'edges_lost': impact['edges_lost'],
                'density_change': impact['density_change']
            })

        country_impact_df = pd.DataFrame(country_impacts)
        print(country_impact_df.to_string())

        # 4.5 可视化
        fig, axes = plt.subplots(2, 2, figsize=(14, 10))

        # 单节点中断影响
        axes[0, 0].bar(range(len(impact_df)), impact_df['edges_lost'])
        axes[0, 0].set_xticks(range(len(impact_df)))
        axes[0, 0].set_xticklabels([name[:20] for name in impact_df['node_name']],
                                   rotation=45, ha='right', fontsize=8)
        axes[0, 0].set_ylabel('损失边数')
        axes[0, 0].set_title('单节点中断对网络连接的影响')
        axes[0, 0].grid(True, alpha=0.3)

        # 累积中断影响
        axes[0, 1].plot(cumulative_df['nodes_removed'],
                       cumulative_df['edges_lost_pct'], marker='o')
        axes[0, 1].set_xlabel('移除节点数')
        axes[0, 1].set_ylabel('损失边数百分比 (%)')
        axes[0, 1].set_title('累积中断影响曲线')
        axes[0, 1].grid(True, alpha=0.3)

        # 国家中断影响
        if len(country_impacts) > 0:
            axes[1, 0].bar(range(len(country_impact_df)), country_impact_df['edges_lost'])
            axes[1, 0].set_xticks(range(len(country_impact_df)))
            axes[1, 0].set_xticklabels(country_impact_df['country'],
                                      rotation=45, ha='right')
            axes[1, 0].set_ylabel('损失边数')
            axes[1, 0].set_title('国家层面供应中断影响')
            axes[1, 0].grid(True, alpha=0.3)

        # 密度变化对比
        axes[1, 1].scatter(impact_df['edges_lost'], impact_df['density_change'], s=100, alpha=0.6)
        for idx, row in impact_df.iterrows():
            axes[1, 1].annotate(row['node_name'][:15],
                               (row['edges_lost'], row['density_change']),
                               fontsize=7, alpha=0.7)
        axes[1, 1].set_xlabel('损失边数')
        axes[1, 1].set_ylabel('网络密度变化')
        axes[1, 1].set_title('边数损失 vs 密度变化')
        axes[1, 1].grid(True, alpha=0.3)

        plt.tight_layout()
        plt.savefig('results/exp4_disruption_simulation.png', dpi=300)
        print("\n✓ 中断模拟图已保存到 results/exp4_disruption_simulation.png")

        # 保存数据
        impact_df.to_csv('results/exp4_node_disruption.csv', index=False)
        cumulative_df.to_csv('results/exp4_cumulative_impact.csv', index=False)
        if len(country_impacts) > 0:
            country_impact_df.to_csv('results/exp4_country_disruption.csv', index=False)

        self.results['experiment_4'] = {
            'single_node': impact_df,
            'cumulative': cumulative_df,
            'country': country_impact_df if len(country_impacts) > 0 else None
        }

        return impact_df, cumulative_df

    def experiment_5_bipartite_analysis(self):
        """
        实验5: 供应商-产品二部图网络分析

        研究问题:
        - 供应商的产品多样性如何？
        - 哪些产品依赖最多的供应商？
        - 供应商和产品的匹配模式？
        """
        print("\n" + "="*80)
        print("实验5: 供应商-产品二部图网络分析")
        print("="*80)

        G = self.builder.bipartite_network

        # 分离两侧节点
        providers = {n for n, d in G.nodes(data=True) if d['bipartite'] == 0}
        inputs = {n for n, d in G.nodes(data=True) if d['bipartite'] == 1}

        # 5.1 供应商多样性分析
        provider_diversity = []
        for provider in providers:
            products = list(G.neighbors(provider))
            provider_data = self.builder.providers_df[
                self.builder.providers_df['provider_id'] == provider
            ].iloc[0]

            provider_diversity.append({
                'provider_id': provider,
                'provider_name': provider_data['provider_name'],
                'provider_type': provider_data['provider_type'],
                'num_products': len(products),
                'total_market_share': sum([G[provider][p].get('weight', 0) for p in products])
            })

        diversity_df = pd.DataFrame(provider_diversity)
        diversity_df = diversity_df.sort_values('num_products', ascending=False)

        print("\nTop 10 供应商 (按产品多样性):")
        print(diversity_df.head(10)[['provider_name', 'provider_type',
                                      'num_products', 'total_market_share']].to_string())

        # 5.2 产品依赖性分析
        product_dependency = []
        for input_node in inputs:
            suppliers = list(G.neighbors(input_node))
            input_data = self.builder.inputs_df[
                self.builder.inputs_df['input_id'] == input_node
            ].iloc[0]

            # 计算总市场份额
            total_share = sum([G[s][input_node].get('weight', 0) for s in suppliers])

            product_dependency.append({
                'input_id': input_node,
                'input_name': input_data['input_name'],
                'input_type': input_data['type'],
                'num_suppliers': len(suppliers),
                'total_market_share': total_share
            })

        dependency_df = pd.DataFrame(product_dependency)
        dependency_df = dependency_df.sort_values('num_suppliers', ascending=False)

        print("\nTop 10 产品 (按供应商数量):")
        print(dependency_df.head(10)[['input_name', 'input_type',
                                       'num_suppliers', 'total_market_share']].to_string())

        # 5.3 可视化
        fig, axes = plt.subplots(2, 2, figsize=(14, 10))

        # 供应商产品多样性分布
        axes[0, 0].hist(diversity_df['num_products'], bins=30, edgecolor='black', alpha=0.7)
        axes[0, 0].set_xlabel('供应的产品数量')
        axes[0, 0].set_ylabel('供应商数量')
        axes[0, 0].set_title('供应商产品多样性分布')
        axes[0, 0].set_yscale('log')
        axes[0, 0].grid(True, alpha=0.3)

        # 产品供应商数量分布
        axes[0, 1].hist(dependency_df['num_suppliers'], bins=30, edgecolor='black', alpha=0.7)
        axes[0, 1].set_xlabel('供应商数量')
        axes[0, 1].set_ylabel('产品数量')
        axes[0, 1].set_title('产品供应商数量分布')
        axes[0, 1].grid(True, alpha=0.3)

        # 按供应商类型的产品多样性
        diversity_df.boxplot(column='num_products', by='provider_type', ax=axes[1, 0])
        axes[1, 0].set_xlabel('供应商类型')
        axes[1, 0].set_ylabel('产品数量')
        axes[1, 0].set_title('不同类型供应商的产品多样性')
        plt.sca(axes[1, 0])
        plt.xticks(rotation=0)

        # Top 20供应商的产品数量
        top20_providers = diversity_df.head(20)
        axes[1, 1].barh(range(len(top20_providers)), top20_providers['num_products'])
        axes[1, 1].set_yticks(range(len(top20_providers)))
        axes[1, 1].set_yticklabels([name[:25] for name in top20_providers['provider_name']],
                                   fontsize=7)
        axes[1, 1].set_xlabel('供应的产品数量')
        axes[1, 1].set_title('Top 20 供应商产品多样性')
        axes[1, 1].invert_yaxis()

        plt.tight_layout()
        plt.savefig('results/exp5_bipartite_analysis.png', dpi=300)
        print("\n✓ 二部图分析图已保存到 results/exp5_bipartite_analysis.png")

        diversity_df.to_csv('results/exp5_provider_diversity.csv', index=False)
        dependency_df.to_csv('results/exp5_product_dependency.csv', index=False)
        print("✓ 供应商多样性数据已保存到 results/exp5_provider_diversity.csv")
        print("✓ 产品依赖性数据已保存到 results/exp5_product_dependency.csv")

        self.results['experiment_5'] = {
            'diversity': diversity_df,
            'dependency': dependency_df
        }

        return diversity_df, dependency_df

    def generate_summary_report(self):
        """生成实验总结报告"""
        print("\n" + "="*80)
        print("实验总结报告")
        print("="*80)

        report = []
        report.append("# 供应链网络分析实验总结报告\n")
        report.append(f"生成时间: {pd.Timestamp.now()}\n\n")

        report.append("## 数据概况\n")
        report.append(f"- 节点数: {self.builder.process_network.number_of_nodes()}\n")
        report.append(f"- 边数: {self.builder.process_network.number_of_edges()}\n")
        report.append(f"- 供应商数: {len(self.builder.providers_df)}\n")
        report.append(f"- 供应关系数: {len(self.builder.provision_df)}\n\n")

        report.append("## 主要发现\n\n")

        # 从各实验提取关键发现
        if 'experiment_1' in self.results:
            report.append("### 实验1: 网络拓扑\n")
            exp1 = self.results['experiment_1']
            report.append(f"- 网络密度: {exp1.get('网络密度', 'N/A'):.4f}\n")
            report.append(f"- 平均聚类系数: {exp1.get('平均聚类系数', 'N/A'):.4f}\n\n")

        if 'experiment_2' in self.results:
            report.append("### 实验2: 关键节点\n")
            exp2 = self.results['experiment_2']
            top_node = exp2.iloc[0]
            report.append(f"- 最关键节点: {top_node['name']}\n")
            report.append(f"- 介数中心性: {top_node['betweenness_centrality']:.4f}\n\n")

        if 'experiment_3' in self.results:
            report.append("### 实验3: 供应集中度\n")
            exp3 = self.results['experiment_3']
            report.append(f"- 平均HHI: {exp3['herfindahl_index'].mean():.2f}\n")
            high_concentration = len(exp3[exp3['concentration_level'] == 'High'])
            report.append(f"- 高集中度产品数: {high_concentration}\n\n")

        # 保存报告
        report_text = ''.join(report)
        with open('results/summary_report.md', 'w', encoding='utf-8') as f:
            f.write(report_text)

        print(report_text)
        print("✓ 总结报告已保存到 results/summary_report.md")


def main():
    """运行所有实验"""
    import os

    # 创建结果目录
    os.makedirs('results', exist_ok=True)

    # 设置matplotlib中文字体
    plt.rcParams['font.sans-serif'] = ['SimHei', 'DejaVu Sans']  # 用于显示中文
    plt.rcParams['axes.unicode_minus'] = False  # 用于显示负号

    print("开始构建供应链网络...")

    # 1. 构建网络
    builder = SupplyChainNetworkBuilder(data_dir="../data")
    builder.load_data()
    builder.build_process_network()
    builder.build_bipartite_network()
    builder.build_country_network()

    # 2. 创建实验对象
    experiments = SupplyChainExperiments(builder)

    # 3. 运行所有实验
    print("\n开始运行实验...")

    experiments.experiment_1_network_topology()
    experiments.experiment_2_centrality_analysis()
    experiments.experiment_3_supply_concentration()
    experiments.experiment_4_disruption_simulation()
    experiments.experiment_5_bipartite_analysis()

    # 4. 生成总结报告
    experiments.generate_summary_report()

    print("\n" + "="*80)
    print("所有实验完成！")
    print("结果已保存到 'results/' 目录")
    print("="*80)


if __name__ == "__main__":
    main()
