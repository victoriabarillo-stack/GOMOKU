import streamlit as st
import csv
import os
import random
from datetime import datetime

TAMANHO = 15
ARQUIVO_STATS = "estatisticas_gomoku.csv"

st.set_page_config(page_title="Gomoku Single-Player", layout="wide")

# Tabuleiro 
st.markdown("""
<style>
    div[data-testid="stMainBlockContainer"], .block-container {
        max-width: 980px !important;
        padding-top: 2rem !important;
    }
    div[data-testid="stHorizontalBlock"] {
        gap: 3px !important;
    }
    div[data-testid="stColumn"], div[data-testid="column"] {
        min-width: 0 !important;
        flex: 1 1 0% !important;
        padding: 0 !important;
    }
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

# --- FUNÇÕES DO ARQUIVO CSV  ---

def iniciar_arquivo_csv():
    # Se o arquivo não existe ou está vazio, cria com o cabeçalho
    if not os.path.exists(ARQUIVO_STATS) or os.path.getsize(ARQUIVO_STATS) == 0:
        arquivo = open(ARQUIVO_STATS, "w", newline="", encoding="utf-8")
        escritor = csv.writer(arquivo)
        escritor.writerow(["Data_Hora", "Dificuldade", "Resultado", "Jogadas"])
        arquivo.close()

def salvar_partida(dificuldade, resultado, jogadas):
    iniciar_arquivo_csv()
    agora = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    arquivo = open(ARQUIVO_STATS, "a", newline="", encoding="utf-8")
    escritor = csv.writer(arquivo)
    escritor.writerow([agora, dificuldade, resultado, jogadas])
    arquivo.close()

def contar_placar():
    iniciar_arquivo_csv()
    vitorias = 0
    derrotas = 0
    empates = 0

    arquivo = open(ARQUIVO_STATS, "r", encoding="utf-8")
    leitor = csv.reader(arquivo)
    next(leitor, None)  # Pula a primeira linha (cabeçalho)

    for linha in leitor:
        if len(linha) >= 3:
            if linha[2] == "Vitória (Jogador)":
                vitorias = vitorias + 1
            elif linha[2] == "Derrota (Computador)":
                derrotas = derrotas + 1
            elif linha[2] == "Empate":
                empates = empates + 1

    arquivo.close()
    return vitorias, derrotas, empates

# --- FUNÇÕES DO JOGO E TABULEIRO ---

def criar_tabuleiro_vazio():
    tabuleiro = []
    for i in range(TAMANHO):
        linha = []
        for j in range(TAMANHO):
            linha.append(0)
        tabuleiro.append(linha)
    return tabuleiro

def verificar_vitoria(tab, linha_atual, col_atual, jogador):
    # As 4 direções possíveis: horizontal, vertical e duas diagonais
    direcoes = [(0, 1), (1, 0), (1, 1), (1, -1)]

    for d_linha, d_col in direcoes:
        contador = 1

        # Conta para um lado da peça
        l = linha_atual + d_linha
        c = col_atual + d_col
        while l >= 0 and l < TAMANHO and c >= 0 and c < TAMANHO and tab[l][c] == jogador:
            contador = contador + 1
            l = l + d_linha
            c = c + d_col

        # Conta para o lado oposto da peça
        l = linha_atual - d_linha
        c = col_atual - d_col
        while l >= 0 and l < TAMANHO and c >= 0 and c < TAMANHO and tab[l][c] == jogador:
            contador = contador + 1
            l = l - d_linha
            c = c - d_col

        if contador >= 5:
            return True

    return False

def buscar_casas_vizinhas(tab):
    casas_livres = []

    for r in range(TAMANHO):
        for c in range(TAMANHO):
            if tab[r][c] != 0:
                # Olha até 2 casas ao redor de cada peça já colocada
                for dr in range(-2, 3):
                    for dc in range(-2, 3):
                        nr = r + dr
                        nc = c + dc
                        if nr >= 0 and nr < TAMANHO and nc >= 0 and nc < TAMANHO:
                            if tab[nr][nc] == 0:
                                if (nr, nc) not in casas_livres:
                                    casas_livres.append((nr, nc))

    # Se o tabuleiro estiver vazio, joga no meio
    if len(casas_livres) == 0:
        meio = TAMANHO // 2
        casas_livres.append((meio, meio))

    return casas_livres

def calcular_pontos(tab, r, c, jogador):
    pontos = 0
    direcoes = [(0, 1), (1, 0), (1, 1), (1, -1)]

    for d_linha, d_col in direcoes:
        sequencia = 1
        pontas_livres = 0

        # Verifica um lado
        l = r + d_linha
        c_atual = c + d_col
        while l >= 0 and l < TAMANHO and c_atual >= 0 and c_atual < TAMANHO and tab[l][c_atual] == jogador:
            sequencia = sequencia + 1
            l = l + d_linha
            c_atual = c_atual + d_col
        if l >= 0 and l < TAMANHO and c_atual >= 0 and c_atual < TAMANHO and tab[l][c_atual] == 0:
            pontas_livres = pontas_livres + 1

        # Verifica o outro lado
        l = r - d_linha
        c_atual = c - d_col
        while l >= 0 and l < TAMANHO and c_atual >= 0 and c_atual < TAMANHO and tab[l][c_atual] == jogador:
            sequencia = sequencia + 1
            l = l - d_linha
            c_atual = c_atual - d_col
        if l >= 0 and l < TAMANHO and c_atual >= 0 and c_atual < TAMANHO and tab[l][c_atual] == 0:
            pontas_livres = pontas_livres + 1

        # Dá pontos conforme o tamanho da sequência formada
        if sequencia >= 5:
            pontos = pontos + 100000
        elif sequencia == 4:
            if pontas_livres == 2:
                pontos = pontos + 10000
            elif pontas_livres == 1:
                pontos = pontos + 1500
        elif sequencia == 3:
            if pontas_livres == 2:
                pontos = pontos + 1000
            elif pontas_livres == 1:
                pontos = pontos + 200
        elif sequencia == 2:
            if pontas_livres == 2:
                pontos = pontos + 100
            elif pontas_livres == 1:
                pontos = pontos + 20

    return pontos

 def draw_win_line(self, line):
        """Draw a green line over the winning sequence."""
        if not line or len(line) < 2:
            return
        start = self.dot_list[BOARD_SIZE * line[0][0] + line[0][1]]
        end = self.dot_list[BOARD_SIZE * line[-1][0] + line[-1][1]]
        start_pos = (int(start[0] + self.white.get_width() / 2), int(start[1] + self.white.get_height() / 2))
        end_pos = (int(end[0] + self.white.get_width() / 2), int(end[1] + self.white.get_height() / 2))
        pygame.draw.line(self.screen, (0, 255, 0), start_pos, end_pos, 6)

def escolher_jogada_ia(tab, dificuldade):
    opcoes = buscar_casas_vizinhas(tab)
    if len(opcoes) == 0:
        return None

    # No modo Fácil, tem 65% de chance de jogar em qualquer lugar perto
    if dificuldade == "Fácil":
        sorteio = random.random()
        if sorteio < 0.65:
            return random.choice(opcoes)

    # No modo Difícil, escolhe a casa com maior pontuação de ataque + defesa
    maior_nota = -1
    melhores_casas = []

    for r, c in opcoes:
        nota_ataque = calcular_pontos(tab, r, c, 2)
        nota_defesa = calcular_pontos(tab, r, c, 1)
        nota_total = (nota_ataque * 1.15) + nota_defesa

        if nota_total > maior_nota:
            maior_nota = nota_total
            melhores_casas = [(r, c)]
        elif nota_total == maior_nota:
            melhores_casas.append((r, c))

    return random.choice(melhores_casas)

# --- INICIALIZAÇÃO E INTERFACE STREAMLIT ---

if "tab" not in st.session_state:
    st.session_state.tab = criar_tabuleiro_vazio()
    st.session_state.ativo = True
    st.session_state.jogadas = 0
    st.session_state.msg = "Sua vez! Você joga com as pedras **Pretas (⚫)**."

st.title("⚫ Gomoku ⚪")

v, d, e = contar_placar()
st.markdown(f"📊 **Placar:** 🏆 Vitórias: **{v}** | 💀 Derrotas: **{d}** | 🤝 Empates: **{e}**")

col1, col2, col3 = st.columns([2, 1, 2])
dificuldade = col1.radio("Dificuldade:", ["Fácil", "Difícil"], index=1, horizontal=True)

if col2.button("🔄 Novo Jogo"):
    st.session_state.tab = criar_tabuleiro_vazio()
    st.session_state.ativo = True
    st.session_state.jogadas = 0
    st.session_state.msg = "Sua vez! Você joga com as pedras **Pretas (⚫)**."
    st.rerun()

arquivo_para_baixar = open(ARQUIVO_STATS, "r", encoding="utf-8")
conteudo_csv = arquivo_para_baixar.read()
arquivo_para_baixar.close()
col3.download_button("📥 Baixar CSV", data=conteudo_csv, file_name="estatisticas_gomoku.csv", mime="text/csv")

st.info(st.session_state.msg)

# Desenha o tabuleiro 15x15 na tela
for r in range(TAMANHO):
    cols = st.columns(TAMANHO)
    for c in range(TAMANHO):
        valor = st.session_state.tab[r][c]

        if valor == 1:
            texto_botao = "⚫"
        elif valor == 2:
            texto_botao = "⚪"
        else:
            texto_botao = " "

        clicou = cols[c].button(texto_botao, key=f"{r}_{c}")

        if clicou and st.session_state.ativo and valor == 0:
            # Jogada do jogador humano (1)
            st.session_state.tab[r][c] = 1
            st.session_state.jogadas = st.session_state.jogadas + 1

            if verificar_vitoria(st.session_state.tab, r, c, 1):
                salvar_partida(dificuldade, "Vitória (Jogador)", st.session_state.jogadas)
                st.session_state.ativo = False
                st.session_state.msg = "🏆 **Você venceu! (5 em linha)**"
            else:
                # Jogada do computador (2)
                jogada_pc = escolher_jogada_ia(st.session_state.tab, dificuldade)

                if jogada_pc is None:
                    salvar_partida(dificuldade, "Empate", st.session_state.jogadas)
                    st.session_state.ativo = False
                    st.session_state.msg = "🤝 **Empate!**"
                else:
                    ir = jogada_pc[0]
                    ic = jogada_pc[1]
                    st.session_state.tab[ir][ic] = 2
                    st.session_state.jogadas = st.session_state.jogadas + 1

                    if verificar_vitoria(st.session_state.tab, ir, ic, 2):
                        salvar_partida(dificuldade, "Derrota (Computador)", st.session_state.jogadas)
                        st.session_state.ativo = False
                        st.session_state.msg = "💀 **O Computador venceu!**"
                    else:
                        st.session_state.msg = f"Sua vez (⚫) — Última jogada da IA: Linha {ir + 1}, Coluna {ic + 1}"

            st.rerun()