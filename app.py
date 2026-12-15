import streamlit as st
import random
import csv
import os
from datetime import datetime

# 1. Mude para layout="wide" para caberem as 15 colunas sem espremer os botões
st.set_page_config(page_title="Gomoku POO", page_icon="⚫", layout="wide")

# 2. CSS corrigido para forçar colunas compactas e centralizar as pedras
st.markdown("""
<style>
    /* Limita a largura máxima da página e centraliza o conjunto */
    .block-container {
        max-width: 720px !important;
        padding-top: 2rem !important;
        margin: 0 auto !important;
    }

    /* Remove o espaçamento (gap) entre as 15 colunas do tabuleiro */
    div[data-testid="stHorizontalBlock"] {
        gap: 2px !important;
    }

    /* Força cada coluna do tabuleiro a encolher até caber na linha */
    div[data-testid="stColumn"] {
        min-width: 0px !important;
        flex: 1 1 0px !important;
    }

    /* Estilo quadrado e centralizado dos botões do tabuleiro */
    div[data-testid="stHorizontalBlock"] button {
        background-color: #DEB887 !important;
        border: 1px solid #8B5A2B !important;
        border-radius: 4px !important;
        width: 100% !important;
        height: 36px !important;
        min-height: 36px !important;
        padding: 0px !important;
        margin: -6px 0px !important;
        display: flex !important;
        align-items: center !important;
        justify-content: center !important;
        font-size: 18px !important;
        line-height: 1 !important;
        color: black !important;
    }

    div[data-testid="stHorizontalBlock"] button:hover {
        background-color: #D2A679 !important;
        border-color: #5C3A21 !important;
    }

    /* Destaque verde para a linha vencedora */
    div[data-testid="stHorizontalBlock"] button[kind="primary"] {
        background-color: #4CAF50 !important;
        border: 2px solid #1B5E20 !important;
    }

    /* Restaura o estilo normal apenas para os botões do topo (Novo Jogo / Baixar CSV) */
    div[data-testid="stHorizontalBlock"]:first-of-type button {
        background-color: #F0F2F6 !important;
        border: 1px solid #CCCCCC !important;
        height: auto !important;
        min-height: 38px !important;
        padding: 0.4rem 0.75rem !important;
        font-size: 16px !important;
        margin: 0px !important;
    }
</style>
""", unsafe_allow_html=True)


# =====================================================================
# CLASSE 1: GERENCIADOR DE DADOS E ESTATÍSTICAS (CSV)
# =====================================================================
class GerenciadorEstatisticas:
    def __init__(self, nome_arquivo="estatisticas_gomoku.csv"):
        self.arquivo = nome_arquivo
        self.inicializar_arquivo()

    def inicializar_arquivo(self):
        if not os.path.exists(self.arquivo) or os.path.getsize(self.arquivo) == 0:
            f = open(self.arquivo, "w", newline="", encoding="utf-8-sig")
            escritor = csv.writer(f, delimiter=";")
            escritor.writerow(["Data_Hora", "Dificuldade", "Resultado", "Jogadas"])
            f.close()

    def salvar_partida(self, dificuldade, resultado, total_jogadas):
        data_atual = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        f = open(self.arquivo, "a", newline="", encoding="utf-8-sig")
        escritor = csv.writer(f, delimiter=";")
        escritor.writerow([data_atual, dificuldade, resultado, total_jogadas])
        f.close()

    def contar_placar(self):
        vitorias = 0
        derrotas = 0
        empates = 0

        if os.path.exists(self.arquivo):
            f = open(self.arquivo, "r", encoding="utf-8-sig")
            leitor = csv.reader(f, delimiter=";")
            next(leitor, None)  # Pula o cabeçalho
            for linha in leitor:
                if len(linha) >= 3:
                    if linha[2] == "Vitória (Jogador)":
                        vitorias = vitorias + 1
                    elif linha[2] == "Derrota (Computador)":
                        derrotas = derrotas + 1
                    elif linha[2] == "Empate":
                        empates = empates + 1
            f.close()

        return vitorias, derrotas, empates

    def ler_conteudo_download(self):
        f = open(self.arquivo, "r", encoding="utf-8-sig")
        conteudo = f.read()
        f.close()
        return conteudo.encode("utf-8-sig")


# =====================================================================
# CLASSE 2: INTELIGÊNCIA ARTIFICIAL HEURÍSTICA
# =====================================================================
class InteligenciaArtificial:
    def __init__(self, tamanho_tabuleiro=15):
        self.tamanho = tamanho_tabuleiro
        self.direcoes = [(0, 1), (1, 0), (1, 1), (1, -1)]

    def buscar_casas_vizinhas(self, grade):
        casas_livres = []

        for r in range(self.tamanho):
            for c in range(self.tamanho):
                if grade[r][c] != 0:
                    for dr in range(-2, 3):
                        for dc in range(-2, 3):
                            nr = r + dr
                            nc = c + dc
                            if 0 <= nr < self.tamanho and 0 <= nc < self.tamanho:
                                if grade[nr][nc] == 0:
                                    if (nr, nc) not in casas_livres:
                                        casas_livres.append((nr, nc))

        if len(casas_livres) == 0:
            meio = self.tamanho // 2
            casas_livres.append((meio, meio))

        return casas_livres

    def calcular_pontos(self, grade, r, c, jogador):
        pontos = 0

        for d_linha, d_col in self.direcoes:
            sequencia = 1
            pontas_livres = 0

            # Verifica um lado
            l = r + d_linha
            c_atual = c + d_col
            while 0 <= l < self.tamanho and 0 <= c_atual < self.tamanho and grade[l][c_atual] == jogador:
                sequencia = sequencia + 1
                l = l + d_linha
                c_atual = c_atual + d_col
            if 0 <= l < self.tamanho and 0 <= c_atual < self.tamanho and grade[l][c_atual] == 0:
                pontas_livres = pontas_livres + 1

            # Verifica o outro lado
            l = r - d_linha
            c_atual = c - d_col
            while 0 <= l < self.tamanho and 0 <= c_atual < self.tamanho and grade[l][c_atual] == jogador:
                sequencia = sequencia + 1
                l = l - d_linha
                c_atual = c_atual - d_col
            if 0 <= l < self.tamanho and 0 <= c_atual < self.tamanho and grade[l][c_atual] == 0:
                pontas_livres = pontas_livres + 1

            # Pontuação estratégica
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

    def escolher_jogada(self, grade, dificuldade):
        opcoes = self.buscar_casas_vizinhas(grade)
        if len(opcoes) == 0:
            return None

        # Modo Fácil: 65% de chance de jogar aleatoriamente perto das peças
        if dificuldade == "Fácil":
            if random.random() < 0.65:
                return random.choice(opcoes)

        # Modo Difícil: avalia ataque (IA = 2) vs defesa (Jogador = 1)
        maior_nota = -1
        melhores_casas = []

        for r, c in opcoes:
            nota_ataque = self.calcular_pontos(grade, r, c, 2)
            nota_defesa = self.calcular_pontos(grade, r, c, 1)
            nota_total = (nota_ataque * 1.15) + nota_defesa

            if nota_total > maior_nota:
                maior_nota = nota_total
                melhores_casas = [(r, c)]
            elif nota_total == maior_nota:
                melhores_casas.append((r, c))

        return random.choice(melhores_casas)


# =====================================================================
# CLASSE 3: ESTADO E REGRAS DA PARTIDA DE GOMOKU
# =====================================================================
class PartidaGomoku:
    def __init__(self, tamanho=15):
        self.tamanho = tamanho
        self.direcoes = [(0, 1), (1, 0), (1, 1), (1, -1)]
        self.reiniciar()

    def reiniciar(self):
        self.grade = []
        for i in range(self.tamanho):
            self.grade.append([0] * self.tamanho)
        self.ativo = True
        self.jogadas = 0
        self.linha_vencedora = []
        self.mensagem = "Sua vez! Você joga com as pedras **Pretas (⚫)**."

    def fazer_jogada(self, linha, col, jogador):
        if self.ativo and self.grade[linha][col] == 0:
            self.grade[linha][col] = jogador
            self.jogadas = self.jogadas + 1
            return True
        return False

    def verificar_vitoria(self, r, c, jogador):
        for d_linha, d_col in self.direcoes:
            casas_alinhadas = [(r, c)]

            # Avança em um sentido
            l = r + d_linha
            c_atual = c + d_col
            while 0 <= l < self.tamanho and 0 <= c_atual < self.tamanho and self.grade[l][c_atual] == jogador:
                casas_alinhadas.append((l, c_atual))
                l = l + d_linha
                c_atual = c_atual + d_col

            # Avança no sentido oposto
            l = r - d_linha
            c_atual = c - d_col
            while 0 <= l < self.tamanho and 0 <= c_atual < self.tamanho and self.grade[l][c_atual] == jogador:
                casas_alinhadas.append((l, c_atual))
                l = l - d_linha
                c_atual = c_atual - d_col

            if len(casas_alinhadas) >= 5:
                self.linha_vencedora = casas_alinhadas
                self.ativo = False
                return True

        return False

    def tabuleiro_cheio(self):
        return self.jogadas >= (self.tamanho * self.tamanho)


# =====================================================================
# INTERFACE STREAMLIT (ORQUESTRAÇÃO DOS OBJETOS)
# =====================================================================
stats = GerenciadorEstatisticas()
ia = InteligenciaArtificial(tamanho_tabuleiro=15)

# Guarda o objeto inteiro 'PartidaGomoku' dentro da sessão do Streamlit
if "jogo" not in st.session_state:
    st.session_state.jogo = PartidaGomoku(tamanho=15)

jogo = st.session_state.jogo

st.title("⚫ Gomoku ⚪")

v, d, e = stats.contar_placar()
st.markdown(f"📊 **Placar:** 🏆 Vitórias: **{v}** | 💀 Derrotas: **{d}** | 🤝 Empates: **{e}**")

col1, col2, col3 = st.columns([2, 1, 2])
dificuldade = col1.radio("Dificuldade:", ["Fácil", "Difícil"], index=1, horizontal=True)

if col2.button("🔄 Novo Jogo"):
    jogo.reiniciar()
    st.rerun()

col3.download_button(
    "📥 Baixar CSV",
    data=stats.ler_conteudo_download(),
    file_name="estatisticas_gomoku.csv",
    mime="text/csv"
)

st.info(jogo.mensagem)

# --- RENDERIZAÇÃO DO TABULEIRO 15x15 ---
for r in range(jogo.tamanho):
    colunas = st.columns(jogo.tamanho)
    for c in range(jogo.tamanho):
        valor = jogo.grade[r][c]
        simbolo = " "
        if valor == 1:
            simbolo = "⚫"
        elif valor == 2:
            simbolo = "⚪"

        tipo_botao = "primary" if (r, c) in jogo.linha_vencedora else "secondary"

        if colunas[c].button(simbolo, key=f"btn_{r}_{c}", type=tipo_botao):
            # 1. Turno do Jogador Humano
            if jogo.fazer_jogada(r, c, 1):
                if jogo.verificar_vitoria(r, c, 1):
                    jogo.mensagem = "🎉 **Parabéns! Você venceu a partida!**"
                    stats.salvar_partida(dificuldade, "Vitória (Jogador)", jogo.jogadas)
                elif jogo.tabuleiro_cheio():
                    jogo.ativo = False
                    jogo.mensagem = "🤝 **Empate! O tabuleiro ficou cheio.**"
                    stats.salvar_partida(dificuldade, "Empate", jogo.jogadas)
                else:
                    # 2. Turno da Inteligência Artificial
                    jogada_ia = ia.escolher_jogada(jogo.grade, dificuldade)
                    if jogada_ia is not None:
                        ia_r, ia_c = jogada_ia
                        jogo.fazer_jogada(ia_r, ia_c, 2)

                        if jogo.verificar_vitoria(ia_r, ia_c, 2):
                            jogo.mensagem = "💀 **Fim de jogo! O Computador venceu.**"
                            stats.salvar_partida(dificuldade, "Derrota (Computador)", jogo.jogadas)
                        elif jogo.tabuleiro_cheio():
                            jogo.ativo = False
                            jogo.mensagem = "🤝 **Empate! O tabuleiro ficou cheio.**"
                            stats.salvar_partida(dificuldade, "Empate", jogo.jogadas)
                        else:
                            jogo.mensagem = f"O computador jogou na linha {ia_r + 1}, coluna {ia_c + 1}. Sua vez!"

                st.rerun()