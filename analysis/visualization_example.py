"""
供应链网络可视化示例
Supply Chain Network Visualization Example

展示如何创建供应链网络的基本可视化
Demonstrates how to create basic visualizations of supply chain networks
"""

import matplotlib.pyplot as plt
import networkx as nx
from network_construction import SupplyChainNetworkBuilder
import warnings
warnings.filterwarnings('ignore')


def visualize_process_network_simple():
    """简单的工艺流程网络可视化"""

    print("加载数据并构建网络...")
    builder = SupplyChainNetworkBuilder(data_dir="../data")
    builder.load_data()
    builder.build_process_network()

    G = builder.process_network

    print(f"网络规模: {G.number_of_nodes()} 节点, {G.number_of_edges()} 边")

    # 创建图形
    fig, axes = plt.subplots(2, 2, figsize=(16, 12))

    # ============= 图1: 基本网络结构 =============
    ax1 = axes[0, 0]
    pos = nx.spring_layout(G, k=0.5, iterations=50, seed=42)

    # 按节点类型着色
    node_colors = []
    color_map = {
        'process': '#FF6B6B',
        'tool_resource': '#4ECDC4',
        'material_resource': '#45B7D1',
        'design_resource': '#FFA07A',
        'ultimate_output': '#98D8C8'
    }

    for node in G.nodes():
        node_type = G.nodes[node].get('type', 'unknown')
        node_colors.append(color_map.get(node_type, '#CCCCCC'))

    nx.draw_networkx_nodes(G, pos, node_color=node_colors,
                          node_size=100, alpha=0.8, ax=ax1)
    nx.draw_networkx_edges(G, pos, alpha=0.3, arrows=True,
                          arrowsize=10, width=0.5, ax=ax1)

    ax1.set_title('工艺流程网络拓扑结构', fontsize=14, fontweight='bold')
    ax1.axis('off')

    # 添加图例
    legend_elements = [plt.scatter([], [], c=color, s=100, label=label, alpha=0.8)
                      for label, color in color_map.items()]
    ax1.legend(handles=legend_elements, loc='upper left', fontsize=8)

    # ============= 图2: 按阶段的网络 =============
    ax2 = axes[0, 1]

    # 按制造阶段着色
    stage_colors = []
    stage_color_map = {
        'Design': '#E74C3C',
        'Fabrication': '#3498DB',
        'Assembly, Test and Packaging (ATP)': '#2ECC71'
    }

    for node in G.nodes():
        stage = G.nodes[node].get('stage', 'Unknown')
        stage_colors.append(stage_color_map.get(stage, '#95A5A6'))

    nx.draw_networkx_nodes(G, pos, node_color=stage_colors,
                          node_size=100, alpha=0.8, ax=ax2)
    nx.draw_networkx_edges(G, pos, alpha=0.3, arrows=True,
                          arrowsize=10, width=0.5, ax=ax2)

    ax2.set_title('按制造阶段分类的网络', fontsize=14, fontweight='bold')
    ax2.axis('off')

    # 添加图例
    legend_elements = [plt.scatter([], [], c=color, s=100, label=label, alpha=0.8)
                      for label, color in stage_color_map.items()]
    ax2.legend(handles=legend_elements, loc='upper left', fontsize=8)

    # ============= 图3: 按度中心性大小 =============
    ax3 = axes[1, 0]

    # 计算度中心性
    degree_centrality = nx.degree_centrality(G)

    # 节点大小按度中心性缩放
    node_sizes = [degree_centrality[node] * 3000 + 50 for node in G.nodes()]

    nx.draw_networkx_nodes(G, pos, node_color='#9B59B6',
                          node_size=node_sizes, alpha=0.7, ax=ax3)
    nx.draw_networkx_edges(G, pos, alpha=0.2, arrows=True,
                          arrowsize=10, width=0.5, ax=ax3)

    # 标注前5个最重要的节点
    top_nodes = sorted(degree_centrality.items(), key=lambda x: x[1], reverse=True)[:5]
    labels = {node: G.nodes[node].get('name', '')[:15] for node, _ in top_nodes}
    nx.draw_networkx_labels(G, pos, labels, font_size=7, ax=ax3)

    ax3.set_title('节点大小表示度中心性', fontsize=14, fontweight='bold')
    ax3.axis('off')

    # ============= 图4: 按介数中心性大小 =============
    ax4 = axes[1, 1]

    # 计算介数中心性
    betweenness_centrality = nx.betweenness_centrality(G)

    # 节点大小按介数中心性缩放
    node_sizes = [betweenness_centrality[node] * 5000 + 50 for node in G.nodes()]

    nx.draw_networkx_nodes(G, pos, node_color='#E67E22',
                          node_size=node_sizes, alpha=0.7, ax=ax4)
    nx.draw_networkx_edges(G, pos, alpha=0.2, arrows=True,
                          arrowsize=10, width=0.5, ax=ax4)

    # 标注前5个最重要的节点
    top_nodes = sorted(betweenness_centrality.items(), key=lambda x: x[1], reverse=True)[:5]
    labels = {node: G.nodes[node].get('name', '')[:15] for node, _ in top_nodes}
    nx.draw_networkx_labels(G, pos, labels, font_size=7, ax=ax4)

    ax4.set_title('节点大小表示介数中心性（瓶颈节点）', fontsize=14, fontweight='bold')
    ax4.axis('off')

    plt.tight_layout()
    plt.savefig('results/network_visualization.png', dpi=300, bbox_inches='tight')
    print("\n✓ 可视化已保存到 results/network_visualization.png")


def visualize_bipartite_network():
    """二部图网络可视化"""

    print("\n加载供应商-产品二部图...")
    builder = SupplyChainNetworkBuilder(data_dir="../data")
    builder.load_data()
    builder.build_bipartite_network()

    G = builder.bipartite_network

    # 获取两侧节点
    providers = {n for n, d in G.nodes(data=True) if d['bipartite'] == 0}
    inputs = {n for n, d in G.nodes(data=True) if d['bipartite'] == 1}

    print(f"供应商: {len(providers)}, 产品: {len(inputs)}, 关系: {G.number_of_edges()}")

    # 由于节点太多，我们只可视化部分
    # 选择度数最高的供应商和产品
    provider_degrees = [(n, G.degree(n)) for n in providers]
    top_providers = [n for n, _ in sorted(provider_degrees, key=lambda x: x[1], reverse=True)[:20]]

    input_degrees = [(n, G.degree(n)) for n in inputs]
    top_inputs = [n for n, _ in sorted(input_degrees, key=lambda x: x[1], reverse=True)[:20]]

    # 创建子图
    selected_nodes = set(top_providers + top_inputs)
    subgraph = G.subgraph(selected_nodes)

    # 重新获取两侧节点
    sub_providers = {n for n, d in subgraph.nodes(data=True) if d['bipartite'] == 0}
    sub_inputs = {n for n, d in subgraph.nodes(data=True) if d['bipartite'] == 1}

    # 创建二部图布局
    pos = {}
    # 左侧：供应商
    for i, node in enumerate(sub_providers):
        pos[node] = (0, i)
    # 右侧：产品
    for i, node in enumerate(sub_inputs):
        pos[node] = (2, i)

    plt.figure(figsize=(14, 10))

    # 绘制节点
    nx.draw_networkx_nodes(subgraph, pos,
                          nodelist=sub_providers,
                          node_color='#3498DB',
                          node_shape='s',
                          node_size=300,
                          label='供应商',
                          alpha=0.8)

    nx.draw_networkx_nodes(subgraph, pos,
                          nodelist=sub_inputs,
                          node_color='#E74C3C',
                          node_shape='o',
                          node_size=300,
                          label='产品/工艺',
                          alpha=0.8)

    # 绘制边
    nx.draw_networkx_edges(subgraph, pos, alpha=0.2, width=0.5)

    # 添加标签
    labels = {}
    for node in subgraph.nodes():
        node_name = subgraph.nodes[node].get('name', '')
        labels[node] = node_name[:20] if len(node_name) > 20 else node_name

    nx.draw_networkx_labels(subgraph, pos, labels, font_size=6)

    plt.title(f'供应商-产品二部图网络 (Top 20供应商 × Top 20产品)',
             fontsize=14, fontweight='bold')
    plt.legend(loc='upper right', fontsize=10)
    plt.axis('off')
    plt.tight_layout()

    plt.savefig('results/bipartite_network_visualization.png', dpi=300, bbox_inches='tight')
    print("✓ 二部图可视化已保存到 results/bipartite_network_visualization.png")


def visualize_country_network():
    """国家网络可视化"""

    print("\n加载国家层面网络...")
    builder = SupplyChainNetworkBuilder(data_dir="../data")
    builder.load_data()
    builder.build_country_network()

    G = builder.country_network

    if G.number_of_nodes() == 0:
        print("警告: 国家网络为空")
        return

    print(f"国家: {G.number_of_nodes()}, 关系: {G.number_of_edges()}")

    plt.figure(figsize=(12, 10))

    # 使用圆形布局
    pos = nx.circular_layout(G)

    # 计算节点大小（基于总市场份额）
    node_sizes = []
    for node in G.nodes():
        total_weight = sum([G[node][neighbor]['weight']
                          for neighbor in G.neighbors(node)])
        node_sizes.append(total_weight * 10 + 500)

    # 绘制节点
    nx.draw_networkx_nodes(G, pos, node_color='#2ECC71',
                          node_size=node_sizes, alpha=0.8)

    # 绘制边（权重越大越粗）
    edges = G.edges()
    weights = [G[u][v]['weight'] for u, v in edges]
    max_weight = max(weights) if weights else 1

    nx.draw_networkx_edges(G, pos,
                          width=[w / max_weight * 5 for w in weights],
                          alpha=0.3,
                          arrows=True,
                          arrowsize=15,
                          edge_color='#34495E')

    # 添加标签
    nx.draw_networkx_labels(G, pos, font_size=10, font_weight='bold')

    plt.title('国家层面供应链网络\n(节点大小表示总市场份额，边粗细表示竞争强度)',
             fontsize=14, fontweight='bold')
    plt.axis('off')
    plt.tight_layout()

    plt.savefig('results/country_network_visualization.png', dpi=300, bbox_inches='tight')
    print("✓ 国家网络可视化已保存到 results/country_network_visualization.png")


def main():
    """运行所有可视化示例"""

    import os
    os.makedirs('results', exist_ok=True)

    # 设置中文字体
    plt.rcParams['font.sans-serif'] = ['SimHei', 'DejaVu Sans']
    plt.rcParams['axes.unicode_minus'] = False

    print("="*70)
    print("供应链网络可视化示例")
    print("="*70)

    # 1. 工艺流程网络可视化
    visualize_process_network_simple()

    # 2. 二部图网络可视化
    visualize_bipartite_network()

    # 3. 国家网络可视化
    visualize_country_network()

    print("\n" + "="*70)
    print("所有可视化完成！")
    print("请查看 results/ 目录中的图片文件")
    print("="*70)


if __name__ == "__main__":
    main()
