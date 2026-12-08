import streamlit as st
import pandas as pd
import os
import random
from datetime import datetime

TAMANHO = 15
ARQUIVO_STATS = "estatisticas_gomoku.csv"

# 1. Altera o layout para "wide" para dar espaço às 15 colunas sem cortar as pedras
st.set_page_config(page_title="Gomoku Single-Player", layout="wide")

# 2. CSS para ajustar o tamanho das células, remover bordas largas e dar visual de tabuleiro
st.markdown("""
<style>
    /* Alarga o container principal para comportar 15 colunas grandes (aprox. o dobro) */
    div[data-testid="stMainBlockContainer"], .block-container {
        max-width: 980px !important;
        padding-top: 2rem !important;
    }
    /* Aproxima as 15 colunas */
    div[data-testid="stHorizontalBlock"] {
        gap: 3px !important;
    }
    div[data-testid="stColumn"], div[data-testid="column"] {
        min-width: 0 !important;
        flex: 1 1 0% !important;
        padding: 0 !important;
    }
    /* Dobra o tamanho de cada casa para 58x58px e aplica visual de madeira */
    div[data-testid="stColumn"] button, div[data-testid="column"] button {
        width: 100% !important;
        min-width: 54px !important;
        height: 54px !important;
        padding: 0px !important;
        margin: 0px !important;
        background-color: #DEB887 !important;
        border: 1.5px solid #8B5A2B !important;
        border-radius: 4px !important;
        display: flex !important;
        align-items: center !important;
        justify-content: center !important;
    }
    /* Aumenta o tamanho da pedra (emoji) dentro do botão sem cortar */
    div[data-testid="stColumn"] button p, div[data-testid="column"] button p {
        font-size: 32px !important;
        line-height: 1 !important;
        margin: 0 !important;
        padding: 0 !important;
    }
    div[data-testid="stColumn"] button:hover, div[data-testid="column"] button:hover {
        background-color: #D2A679 !important;
        border-color: #5C3A18 !important;
    }
</style>
""", unsafe_allow_html=True)

def carregar_estatisticas():
    if not os.path.exists(ARQUIVO_STATS) or os.path.getsize(ARQUIVO_STATS) == 0:
        df = pd.DataFrame(columns=["Data_Hora", "Dificuldade", "Resultado", "Jogadas"])
        df.to_csv(ARQUIVO_STATS, index=False)
    return pd.read_csv(ARQUIVO_STATS)

def registrar_resultado(dificuldade, resultado, jogadas):
    df = carregar_estatisticas()
    nova_linha = pd.DataFrame([{
        "Data_Hora": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
        "Dificuldade": dificuldade,
        "Resultado": resultado,
        "Jogadas": jogadas
    }])
    df = pd.concat([df, nova_linha], ignore_index=True)
    df.to_csv(ARQUIVO_STATS, index=False)

def verificar_vitoria(tab, r, c, jogador):
    for dr, dc in [(0, 1), (1, 0), (1, 1), (1, -1)]:
        cont = 1
        for sinal in (1, -1):
            nr, nc = r + dr * sinal, c + dc * sinal
            while 0 <= nr < TAMANHO and 0 <= nc < TAMANHO and tab[nr][nc] == jogador:
                cont += 1
                nr += dr * sinal
                nc += dc * sinal
        if cont >= 5:
            return True
    return False

def obter_candidatos(tab):
    candidatos = set()
    for r in range(TAMANHO):
        for c in range(TAMANHO):
            if tab[r][c] != 0:
                for dr in range(-2, 3):
                    for dc in range(-2, 3):
                        nr, nc = r + dr, c + dc
                        if 0 <= nr < TAMANHO and 0 <= nc < TAMANHO and tab[nr][nc] == 0:
                            candidatos.add((nr, nc))
    return list(candidatos) if candidatos else [(TAMANHO // 2, TAMANHO // 2)]

def avaliar_posicao(tab, r, c, jogador):
    score = 0
    for dr, dc in [(0, 1), (1, 0), (1, 1), (1, -1)]:
        seq, abertos = 1, 0
        for sinal in (1, -1):
            nr, nc = r + dr * sinal, c + dc * sinal
            while 0 <= nr < TAMANHO and 0 <= nc < TAMANHO and tab[nr][nc] == jogador:
                seq += 1
                nr += dr * sinal
                nc += dc * sinal
            if 0 <= nr < TAMANHO and 0 <= nc < TAMANHO and tab[nr][nc] == 0:
                abertos += 1
        if seq >= 5: score += 100000
        elif seq == 4: score += 10000 if abertos == 2 else (1500 if abertos == 1 else 0)
        elif seq == 3: score += 1000 if abertos == 2 else (200 if abertos == 1 else 0)
        elif seq == 2: score += 100 if abertos == 2 else (20 if abertos == 1 else 0)
    return score

def jogada_ia(tab, dificuldade):
    candidatos = obter_candidatos(tab)
    if not candidatos: return None
    if dificuldade == "Fácil" and random.random() < 0.65:
        return random.choice(candidatos)
    melhor_score, melhores = -1, []
    for r, c in candidatos:
        total = avaliar_posicao(tab, r, c, 2) * 1.15 + avaliar_posicao(tab, r, c, 1)
        if total > melhor_score:
            melhor_score, melhores = total, [(r, c)]
        elif total == melhor_score:
            melhores.append((r, c))
    return random.choice(melhores)

if "tab" not in st.session_state:
    st.session_state.tab = [[0] * TAMANHO for _ in range(TAMANHO)]
    st.session_state.ativo = True
    st.session_state.jogadas = 0
    st.session_state.msg = "Sua vez! Você joga com as pedras **Pretas (⚫)**."

st.title("⚫ Gomoku (5 em Linha) ⚪")
df_stats = carregar_estatisticas()
v = len(df_stats[df_stats["Resultado"] == "Vitória (Jogador)"])
d = len(df_stats[df_stats["Resultado"] == "Derrota (Computador)"])
e = len(df_stats[df_stats["Resultado"] == "Empate"])
st.markdown(f"📊 **Placar:** 🏆 Vitórias: **{v}** | 💀 Derrotas: **{d}** | 🤝 Empates: **{e}**")

col1, col2, col3 = st.columns([2, 1, 2])
dificuldade = col1.radio("Dificuldade:", ["Fácil", "Difícil"], index=1, horizontal=True)
if col2.button("🔄 Novo Jogo"):
    st.session_state.tab = [[0] * TAMANHO for _ in range(TAMANHO)]
    st.session_state.ativo = True
    st.session_state.jogadas = 0
    st.session_state.msg = "Sua vez! Você joga com as pedras **Pretas (⚫)**."
    st.rerun()
col3.download_button("📥 Baixar CSV", data=df_stats.to_csv(index=False), file_name="estatisticas_gomoku.csv", mime="text/csv")

st.info(st.session_state.msg)

for r in range(TAMANHO):
    cols = st.columns(TAMANHO)
    for c in range(TAMANHO):
        val = st.session_state.tab[r][c]
        label = "⚫" if val == 1 else ("⚪" if val == 2 else " ")
        if cols[c].button(label, key=f"{r}_{c}") and st.session_state.ativo and val == 0:
            st.session_state.tab[r][c] = 1
            st.session_state.jogadas += 1
            if verificar_vitoria(st.session_state.tab, r, c, 1):
                registrar_resultado(dificuldade, "Vitória (Jogador)", st.session_state.jogadas)
                st.session_state.ativo = False
                st.session_state.msg = "🏆 **Você venceu! (5 em linha)**"
            else:
                pos_ia = jogada_ia(st.session_state.tab, dificuldade)
                if not pos_ia:
                    registrar_resultado(dificuldade, "Empate", st.session_state.jogadas)
                    st.session_state.ativo = False
                    st.session_state.msg = "🤝 **Empate!**"
                else:
                    ir, ic = pos_ia
                    st.session_state.tab[ir][ic] = 2
                    st.session_state.jogadas += 1
                    if verificar_vitoria(st.session_state.tab, ir, ic, 2):
                        registrar_resultado(dificuldade, "Derrota (Computador)", st.session_state.jogadas)
                        st.session_state.ativo = False
                        st.session_state.msg = "💀 **O Computador venceu!**"
                    else:
                        st.session_state.msg = f"Sua vez (⚫) — Última jogada da IA: Linha {ir+1}, Coluna {ic+1}"
            st.rerun()