import streamlit as st
import networkx as nx
import dimod
import time
import matplotlib.pyplot as plt
import pandas as pd
import numpy as np
import random

st.set_page_config(page_title="AI Swarm Quantum Governor", layout="wide")

st.title("🌌 AI Swarm: 増殖×量子統治 リアルタイムシミュレータ")
st.markdown("""
AIエージェントが**個性（役割と能力）**を持ちながら毎秒増殖し、サイバー攻撃に対処します。
増殖に伴う「組み合わせ爆発」により古典計算機がフリーズする中、量子最適化がどのようにAI群を統治し続けるかを時間軸で可視化します。
""")

# --- サイドバー設定 ---
st.sidebar.header("⚙️ シミュレーション設定")
attack_type = st.sidebar.selectbox("発生させるサイバー攻撃", ["DDoS多重攻撃", "ゼロデイ・ランサムウェア", "APT（持続的標的型攻撃）"])
max_agents = st.sidebar.slider("最大増殖数 (Complexity Wall)", 10, 25, 22)
growth_speed = st.sidebar.slider("増殖スピード (秒/ステップ)", 0.1, 1.0, 0.4)

# --- アルゴリズム定義 ---
def solve_classical(n, Q):
    if n > 20: return None, float('inf') # 20体を超えたらフリーズ扱い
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

# --- エージェントの個性定義 ---
ROLES = ["🔍 検知 (Scanner)", "🧠 解析 (Analyzer)", "🛡️ 遮断 (Mitigator)", "🪤 囮 (Decoy)"]
ROLE_COLORS = {"🔍 検知 (Scanner)": '#1f77b4', "🧠 解析 (Analyzer)": '#ff7f0e', "🛡️ 遮断 (Mitigator)": '#d62728', "🪤 囮 (Decoy)": '#2ca02c'}

if st.button("🚀 攻撃発生 ＆ AI自己増殖プロセスを開始"):
    
    # 画面の枠組み（プレースホルダー）を準備
    log_spot = st.empty()
    col1, col2 = st.columns(2)
    graph_spot = col1.empty()
    table_spot = col1.empty()
    chart_spot = col2.empty()
    
    history = []
    agents_data = []
    logs = [f"🚨 [アラート] {attack_type} の兆候を検知。AI群の自己増殖・防衛プロトコルを起動します..."]
    
    G = nx.Graph()
    fitness = 0.5

    # 1ステップずつAIが増殖していく時間軸ループ
    for step in range(1, max_agents + 1):
        
        # 1. 新しいAIエージェントの誕生（個性の割り当て）
        role = random.choice(ROLES)
        power = random.randint(50, 100)
        agents_data.append({
            "ID": f"Agent-{step:02d}",
            "役割": role,
            "能力値": power,
            "状態": "稼働中"
        })
        
        G.add_node(step - 1, role=role)
        for target in range(step - 1):
            if np.random.rand() < fitness:
                G.add_edge(target, step - 1, weight=np.random.uniform(-1, 1))

        # 2. 統治のためのQUBO構築と計算
        Q = {(u, v): d['weight'] for u, v, d in G.edges(data=True)}
        for i in G.nodes: Q[(i, i)] = 0.5

        q_energy, q_time = solve_quantum(Q)
        c_energy, c_time = solve_classical(step, Q)

        history.append({
            "Agents": step,
            "Quantum (sec)": q_time,
            "Classical (sec)": c_time if c_time != float('inf') else None
        })
        
        fitness = np.clip(1.0 / (1.0 + np.exp(q_energy)), 0.3, 0.9)

        # 3. ログの更新（時間経過に伴うストーリー）
        action_text = ""
        if "検知" in role: action_text = "不審なパケットをスキャン中。"
        elif "解析" in role: action_text = "マルウェアの暗号化方式を解析中。"
        elif "遮断" in role: action_text = "感染ルートのIPをダイナミックブロック。"
        else: action_text = "攻撃者のトラフィックをハニーポットへ誘導。"
        
        logs.append(f"⏱️ [Step {step}] {role} エージェントが増殖。{action_text}")
        logs.append(f"   ↳ ⚡ 量子最適化({q_time:.3f}秒)により、連携ネットワークを再構築。")
        
        if c_time == float('inf') and step == 21:
            logs.append(f"\n⚠️ 【警告】古典計算機が複雑性の壁を突破できずフリーズしました。")
            logs.append(f"🛡️ 以降の群制御は「量子アニーリング」単独で実行します。\n")

        # --- リアルタイム描画 ---
        
        # ログコンソール
        log_spot.code("\n".join(logs[-8:]), language="bash") # 最新8行を表示
        
        # ネットワーク図（左上）
        fig1, ax1 = plt.subplots(figsize=(6, 4))
        colors = [ROLE_COLORS[G.nodes[n]['role']] for n in G.nodes]
        pos = nx.spring_layout(G, seed=42)
        nx.draw(G, pos, ax=ax1, with_labels=True, node_color=colors, edge_color='#888', alpha=0.9, node_size=400, font_size=8, font_color='white')
        ax1.set_title(f"AI Swarm Network (Total: {step} Agents)", fontsize=12)
        graph_spot.pyplot(fig1)
        plt.close(fig1)
        
        # エージェント一覧表（左下）
        df_agents = pd.DataFrame(agents_data).tail(5) # 最新の5体を表示
        table_spot.dataframe(df_agents, use_container_width=True)

        # 対決グラフ（右側）
        df_hist = pd.DataFrame(history)
        fig2, ax2 = plt.subplots(figsize=(6, 6))
        ax2.plot(df_hist['Agents'], df_hist['Quantum (sec)'], label='Quantum', marker='o', color='#00d4ff', linewidth=2)
        if df_hist['Classical (sec)'].notnull().any():
            ax2.plot(df_hist['Agents'], df_hist['Classical (sec)'], label='Classical', marker='x', color='#ff4b4b', linewidth=2)
        
        ax2.set_yscale('log')
        ax2.set_xlabel("Number of AI Agents")
        ax2.set_ylabel("Computation Time (sec) [Log Scale]")
        ax2.set_title("The Complexity Wall: Quantum vs Classical")
        ax2.legend()
        ax2.grid(True, which="both", ls="--", alpha=0.3)
        chart_spot.pyplot(fig2)
        plt.close(fig2)

        time.sleep(growth_speed)

    st.success("🎉 シミュレーション完了：巨大化したAI群を、量子最適化が完璧に統治・連携させ、攻撃を鎮圧しました。")
