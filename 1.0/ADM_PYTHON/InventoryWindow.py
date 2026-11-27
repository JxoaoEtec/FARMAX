import os # Lida com caminhos de pastas e arquivos
import sys # Controla argumentos e encerramento do programa
import mysql.connector # Conecta ao banco MySQL
from PyQt6.QtCore import Qt # Constantes de alinhamento
from PyQt6.QtWidgets import QApplication, QWidget, QTableWidgetItem, QHeaderView, QAbstractItemView, QMessageBox # Elementos de interface e tabela
from PyQt6.uic import loadUi # Carrega o arquivo .ui do Qt Designer

class InventoryWindow(QWidget): # Tela de consulta e busca de produtos

    def __init__(self, main_window=None): # Construtor da tela
        super().__init__() # Inicializa o QWidget
        self.main_window = main_window # Guarda referência da janela principal

        # Carrega o arquivo .ui da interface
        caminho_base = os.path.dirname(os.path.abspath(__file__)) # Pega o caminho absoluto da pasta atual
        loadUi(os.path.join(caminho_base, "InventoryWindow.ui"), self) # Carrega o layout InventoryWindow.ui

        # Ajusta o cabeçalho da tabela para esticar de ponta a ponta
        if hasattr(self, "tableWidget"): # Se a tabela existe na tela
            header = self.tableWidget.horizontalHeader() # Pega o cabeçalho horizontal da tabela
            header.setSectionResizeMode(QHeaderView.ResizeMode.Stretch) # Faz as colunas ocuparem toda a largura

            # 🛠️ CORREÇÃO: Trava a edição por clique duplo e seleciona a linha inteira!
            self.tableWidget.setEditTriggers(QAbstractItemView.EditTrigger.NoEditTriggers) # Bloqueia edição direta nas células
            self.tableWidget.setSelectionBehavior(QAbstractItemView.SelectionBehavior.SelectRows) # Seleciona a linha inteira
            self.tableWidget.setSelectionMode(QAbstractItemView.SelectionMode.SingleSelection) # Permite selecionar uma linha por vez

        # Conecta os botões e eventos
        if hasattr(self, "btn_refresh"): # Se o botão atualizar existe
            self.btn_refresh.clicked.connect(self.load_products) # Recarrega a lista de produtos ao clicar

        if hasattr(self, "btn_back"): # Se o botão voltar existe
            self.btn_back.clicked.connect(self.go_back) # Volta para o painel principal ao clicar

        # Conecta a barra de pesquisa para filtrar em tempo real
        if hasattr(self, "lineEdit"): # Se o campo de busca existe
            self.lineEdit.textChanged.connect(self.filter_products) # Filtra a tabela conforme o usuário digita

        # Carrega os dados do banco assim que a tela abre
        self.load_products() # Busca os produtos logo ao abrir a janela

    def connect_db(self): # Abre conexão com o banco MySQL
        """Conecta ao banco de dados MySQL do XAMPP""" # Explica a conexão local
        try: # Tenta conectar ao banco
            return mysql.connector.connect( # Devolve a conexão aberta
                host="localhost", # Servidor local
                user="root", # Usuário padrão
                password="", # Senha vazia do XAMPP
                database="db_farmax" # Banco de dados do sistema
            )
        except mysql.connector.Error as err: # Se der erro de conexão
            print(f"Erro de conexão com o banco: {err}") # Mostra o erro no terminal
            return None # Retorna None para indicar falha

    def load_products(self): # Busca os produtos e preenche a tabela
        """Puxa todos os produtos do MySQL e preenche a tabela""" # Resume o carregamento da tabela
        conn = self.connect_db() # Conecta ao banco
        if not conn: # Se não conseguiu conectar
            return # Sai da função

        try: # Tenta consultar os produtos
            cursor = conn.cursor() # Cria o cursor SQL
            cursor.execute("SELECT id, name, price, stock FROM product") # Seleciona id, nome, preço e estoque dos produtos
            result = cursor.fetchall() # Pega todos os registros retornados

            if hasattr(self, "tableWidget"): # Confere se a tabela existe
                self.tableWidget.setRowCount(len(result)) # Define o número de linhas igual à quantidade de produtos

                for row_idx, row_data in enumerate(result): # Percorre cada produto
                    for col_idx, data in enumerate(row_data): # Percorre cada coluna do produto
                        # Formata o preço com duas casas decimais
                        if col_idx == 2: # Coluna 2 é o preço
                            texto = f"$ {float(data):.2f}" # Formata com 2 casas decimais e cifrão
                        else: # Demais colunas (id, nome, estoque)
                            texto = str(data) # Converte o valor para texto

                        item = QTableWidgetItem(texto) # Cria o item da tabela
                        item.setTextAlignment( # Alinha o texto dentro da célula
                            Qt.AlignmentFlag.AlignCenter | Qt.AlignmentFlag.AlignVCenter # Centraliza horizontal e verticalmente
                        )
                        self.tableWidget.setItem(row_idx, col_idx, item) # Insere o item na posição correta da tabela

            cursor.close() # Fecha o cursor
            conn.close() # Fecha a conexão
        except Exception as e: # Se ocorrer qualquer erro durante a leitura
            print(f"Erro ao carregar produtos do banco: {e}") # Exibe o erro no terminal

    def filter_products(self, text): # Esconde ou mostra linhas conforme a busca
        """Filtra as linhas da tabela com base no texto digitado""" # Explica a busca em tempo real
        if not hasattr(self, "tableWidget"): # Se a tabela não existir
            return # Encerra a função

        for row in range(self.tableWidget.rowCount()): # Percorre todas as linhas da tabela
            item = self.tableWidget.item(row, 1)  # Coluna 1 é o Product Name # Pega a célula com o nome do produto
            if item: # Se a célula existir
                if text.lower() in item.text().lower(): # Compara ignorando maiúsculas/minúsculas
                    self.tableWidget.setRowHidden(row, False) # Mostra a linha se combinar com a busca
                else: # Se não combinar com o texto digitado
                    self.tableWidget.setRowHidden(row, True) # Esconde a linha da tabela

    def go_back(self): # Volta para a tela anterior
        """Volta para o painel principal""" # Indica para onde o botão leva
        if self.main_window and hasattr(self.main_window, "stacked_widget"): # Se faz parte do QStackedWidget principal
            self.main_window.stacked_widget.setCurrentIndex(2) # Vai para a tela de índice 2
        else: # Se estiver rodando sozinha
            self.close() # Fecha a janela

if __name__ == "__main__": # Roda apenas se este arquivo for executado diretamente
    app = QApplication(sys.argv) # Cria a aplicação
    window = InventoryWindow() # Cria a janela de consulta de produtos
    window.show() # Mostra na tela
    sys.exit(app.exec()) # Mantém o app aberto até fechar