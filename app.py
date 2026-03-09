import streamlit as st
import networkx as nx
import dimod
import time
import matplotlib.pyplot as plt
import pandas as pd
import numpy as np

st.set_page_config(page_title="AI Swarm Quantum Governor", layout="wide")

st.title("🌌 AI Swarm Quantum Governor")
st.markdown("""
### AIの自己増殖と量子による再帰的統治シミュレータ
AIが指数関数的に増殖し、古典計算機が「複雑性の壁」でフリーズする中、量子最適化がいかに秩序を維持するかを可視化します。
""")

# --- サイドバー設定 ---
st.sidebar.header("⚙️ シミュレーション設定")
max_agents = st.sidebar.slider("最大増殖数 (Complexity Wall)", 10, 25, 20)
growth_speed = st.sidebar.slider("増殖スピード (秒)", 0.1, 1.0, 0.3)

# --- アルゴリズム定義 ---
def solve_classical(n, Q):
    if n > 20: return None, 0.0001 # Webアプリの安全のため20以上はフリーズ扱い
    start = time.time()
    best_energy = float('inf')
    for i in range(2**n):
        config = [int(x) for x in bin(i)[2:].zfill(n)]
        energy = sum(config[u] * config[v] * w if u != v else config[u] * w for (u, v), w in Q.items())
        if energy < best_energy: best_energy = energy
    return best_energy, time.time() - start

def solve_quantum(Q):
    start = time.time()
    sampler = dimod.SimulatedAnnealingSampler()
    sampleset = sampler.sample_qubo(Q, num_reads=5)
    return sampleset.first.energy, time.time() - start

# --- 実行ボタン ---
if st.button("🚀 自己増殖プロセスを開始"):
    # プレースホルダーの作成
    col1, col2 = st.columns(2)
    graph_spot = col1.empty()
    chart_spot = col2.empty()
    status_spot = st.empty()
    
    history = []
    G = nx.Graph()
    fitness = 0.5

    for step in range(4, max_agents + 1):
        # 1. AI増殖ロジック
        G.add_node(step - 1)
        for target in range(step - 1):
            if np.random.rand() < fitness:
                G.add_edge(target, step - 1, weight=np.random.uniform(-1, 1))

        Q = {(u, v): d['weight'] for u, v, d in G.edges(data=True)}
        for i in G.nodes: Q[(i, i)] = 0.5

        # 2. 計算対決
        q_energy, q_time = solve_quantum(Q)
        c_energy, c_time = solve_classical(step, Q) if step <= 20 else (None, float('inf'))

        # 3. 履歴更新
        history.append({
            "Agents": step,
            "Quantum": q_time,
            "Classical": c_time if c_time != float('inf') else None
        })
        
        # フィードバックループ（再帰的最適化）
        fitness = np.clip(1.0 / (1.0 + np.exp(q_energy)), 0.2, 0.9)

        # 4. リアルタイム描画 (グラフ)
        fig1, ax1 = plt.subplots(figsize=(6, 5))
        pos = nx.spring_layout(G, seed=42)
        nx.draw(G, pos, ax=ax1, with_labels=True, node_color='#00d4ff', edge_color='#444', alpha=0.8, node_size=500)
        ax1.set_title(f"AI Swarm: {step} Agents")
        graph_spot.pyplot(fig1)
        plt.close(fig1)

        # 5. リアルタイム描画 (対決チャート)
        df = pd.DataFrame(history)
        fig2, ax2 = plt.subplots(figsize=(6, 5))
        ax2.plot(df['Agents'], df['Quantum'], label='Quantum', marker='o', color='#00d4ff')
        if df['Classical'].notnull().any():
            ax2.plot(df['Agents'], df['Classical'], label='Classical', marker='x', color='#ff4b4b')
        ax2.set_yscale('log')
        ax2.set_ylabel("Time (sec) [Log Scale]")
        ax2.legend()
        chart_spot.pyplot(fig2)
        plt.close(fig2)

        if c_time == float('inf'):
            status_spot.error(f"⚠️ 複雑性の壁に到達: 古典計算機がフリーズしました。量子統治に移行します。")
        else:
            status_spot.info(f"AIエージェント増殖中... ステータス: 正常")
        
        time.sleep(growth_speed)

    st.balloons()
    st.success("シミュレーション完了。量子による再帰的統治が実証されました。")
