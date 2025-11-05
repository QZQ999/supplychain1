"""
快速入门示例
Quick Start Example

演示如何快速使用供应链网络分析框架
Demonstrates how to quickly use the supply chain network analysis framework
"""

from network_construction import SupplyChainNetworkBuilder, SupplyChainAnalyzer
import pandas as pd


def quick_example():
    """快速示例：5分钟了解供应链网络"""

    print("="*70)
    print("供应链网络分析 - 快速入门")
    print("Supply Chain Network Analysis - Quick Start")
    print("="*70)

    # 第1步：构建网络
    print("\n第1步：加载数据并构建网络...")
    builder = SupplyChainNetworkBuilder(data_dir="../data")
    builder.load_data()
    builder.build_process_network()
    builder.build_bipartite_network()

    # 第2步：查看网络基本信息
    print("\n第2步：网络基本统计信息")
    print("-"*70)
    stats = builder.get_network_statistics()

    print("\n工艺流程网络 (Process Network):")
    for key, value in stats['process_network'].items():
        print(f"  {key}: {value}")

    print("\n供应商-产品网络 (Bipartite Network):")
    for key, value in stats['bipartite_network'].items():
        print(f"  {key}: {value}")

    # 第3步：识别关键节点
    print("\n第3步：识别Top 5关键节点")
    print("-"*70)
    analyzer = SupplyChainAnalyzer(builder)
    critical = analyzer.identify_critical_nodes(top_k=5)

    print("\n最高介数中心性节点（瓶颈节点）:")
    for node_id, centrality in critical['highest_betweenness']:
        G = builder.process_network
        node_name = G.nodes[node_id].get('name', node_id)
        node_type = G.nodes[node_id].get('type', 'unknown')
        print(f"  {node_name}")
        print(f"    - ID: {node_id}")
        print(f"    - 类型: {node_type}")
        print(f"    - 介数中心性: {centrality:.4f}")

    # 第4步：分析供应集中度
    print("\n第4步：供应集中度分析")
    print("-"*70)
    concentration_df = analyzer.analyze_supply_concentration()

    # 找出最集中的5个产品
    top_concentrated = concentration_df.nlargest(5, 'herfindahl_index')
    print("\n供应链最集中的5个产品/工艺:")
    for idx, row in top_concentrated.iterrows():
        print(f"\n  {row['input_name']}")
        print(f"    - HHI指数: {row['herfindahl_index']:.2f}")
        print(f"    - 国家供应商数: {row['country_suppliers']}")
        print(f"    - 集中度等级: {row['concentration_level']}")

    # 第5步：模拟中断
    print("\n第5步：供应链中断模拟")
    print("-"*70)

    # 获取最关键的节点
    top_critical_node = critical['highest_betweenness'][0][0]
    G = builder.process_network
    node_name = G.nodes[top_critical_node].get('name', top_critical_node)

    print(f"\n模拟移除最关键节点: {node_name} ({top_critical_node})")

    impact = analyzer.simulate_disruption([top_critical_node], 'process')

    print(f"\n中断影响:")
    print(f"  原始网络:")
    print(f"    - 节点数: {impact['original_stats']['nodes']}")
    print(f"    - 边数: {impact['original_stats']['edges']}")
    print(f"    - 密度: {impact['original_stats']['density']:.4f}")

    print(f"\n  中断后网络:")
    print(f"    - 节点数: {impact['disrupted_stats']['nodes']}")
    print(f"    - 边数: {impact['disrupted_stats']['edges']}")
    print(f"    - 密度: {impact['disrupted_stats']['density']:.4f}")

    print(f"\n  影响:")
    print(f"    - 损失节点数: {impact['nodes_lost']}")
    print(f"    - 损失边数: {impact['edges_lost']}")
    print(f"    - 密度变化: {impact['density_change']:.4f}")

    # 第6步：查看供应商多样性
    print("\n第6步：供应商产品多样性")
    print("-"*70)

    # 分析供应商
    G_bi = builder.bipartite_network
    providers = {n for n, d in G_bi.nodes(data=True) if d['bipartite'] == 0}

    provider_products = []
    for provider in providers:
        num_products = len(list(G_bi.neighbors(provider)))
        if num_products > 0:
            provider_data = builder.providers_df[
                builder.providers_df['provider_id'] == provider
            ]
            if not provider_data.empty:
                provider_products.append({
                    'provider': provider_data.iloc[0]['provider_name'],
                    'type': provider_data.iloc[0]['provider_type'],
                    'num_products': num_products
                })

    provider_df = pd.DataFrame(provider_products)
    if not provider_df.empty:
        top_providers = provider_df.nlargest(5, 'num_products')

        print("\n供应产品种类最多的5个供应商:")
        for idx, row in top_providers.iterrows():
            print(f"  {row['provider']} ({row['type']})")
            print(f"    - 供应产品数: {row['num_products']}")

    # 总结
    print("\n" + "="*70)
    print("快速入门完成！")
    print("="*70)
    print("\n接下来您可以:")
    print("  1. 运行 experiments.py 进行完整的5个实验")
    print("  2. 查看 README_CN.md 了解更多功能")
    print("  3. 自定义您自己的分析脚本")
    print("  4. 使用Gephi可视化导出的网络文件")
    print("\n祝研究顺利！")


if __name__ == "__main__":
    quick_example()
