# -- INVENTORY CONTROL WINDOW -- # Tela de controle de estoque com cores por quantidade
import os # Lida com caminhos de arquivos
import mysql.connector # Conecta com o banco MySQL
from PyQt6 import QtWidgets, uic # Componentes visuais e carregador de interface .ui
from PyQt6.QtWidgets import QWidget, QTableWidgetItem, QMessageBox, QAbstractItemView # Widgets básicos, itens da tabela, alertas e seleção
from PyQt6.QtGui import QColor # Define cores de fundo e texto das células

class InventoryWindow(QWidget): # Janela de controle de estoque
    def __init__(self, main_window=None): # Inicia a tela (aceita main_window ou main_app)
        super().__init__() # Inicializa o QWidget
        self.main_app = main_window # Guarda referência da janela principal
        
        caminho_base = os.path.dirname(__file__) # Pega a pasta deste arquivo
        uic.loadUi(os.path.join(caminho_base, 'InventoryControl.ui'), self) # Carrega o layout InventoryControl.ui
        
        self.tableWidget.setSelectionBehavior(QAbstractItemView.SelectionBehavior.SelectRows) # Seleciona a linha completa ao clicar
        self.tableWidget.setSelectionMode(QAbstractItemView.SelectionMode.SingleSelection) # Permite selecionar apenas uma linha por vez
        self.tableWidget.setEditTriggers(QAbstractItemView.EditTrigger.NoEditTriggers) # Impede editar direto na tabela
        self.tableWidget.horizontalHeader().setSectionResizeMode(QtWidgets.QHeaderView.ResizeMode.Stretch) # Estica as colunas para preencher a tabela
        
        if hasattr(self, 'btn_refresh'): # Se o botão de atualizar existe
            self.btn_refresh.clicked.connect(self.load_inventory_data) # Recarrega os dados do estoque ao clicar
            
        if hasattr(self, 'btn_back'): # Se o botão de voltar existe
            self.btn_back.clicked.connect(self.go_back_to_admin) # Volta para o painel admin ao clicar
            
        self.load_inventory_data() # Carrega os produtos e cores assim que abre a tela

    def connect_db(self): # Abre a conexão com o MySQL
        return mysql.connector.connect( # Retorna a conexão configurada
            host='localhost', # Servidor local
            user='root', # Usuário padrão
            password='', # Senha vazia do XAMPP
            database='db_farmax', # Banco do projeto
            port='3306' # Porta padrão do MySQL
        )

    def load_inventory_data(self): # Busca os produtos e pinta a coluna de estoque conforme a quantidade
        """Busca os produtos no MySQL e aplica as cores condicionais corretas no estoque""" # Explica a regra de cores no estoque
        try: # Tenta buscar os dados e montar a tabela
            connection = self.connect_db() # Conecta ao banco
            cursor = connection.cursor() # Cria o cursor SQL
            
            query = "SELECT id, name, price, stock FROM product ORDER BY id ASC" # Busca id, nome, preço e estoque ordenado por id
            cursor.execute(query) # Executa a consulta
            result = cursor.fetchall() # Pega todas as linhas retornadas
            
            cursor.close() # Fecha o cursor
            connection.close() # Fecha a conexão
            
            self.tableWidget.setRowCount(0) # Limpa a tabela antes de preencher
            self.tableWidget.setColumnCount(4) # Define 4 colunas
            self.tableWidget.setHorizontalHeaderLabels(["Product ID", "Product Name", "Price ($)", "Stock Quantity"]) # Define os cabeçalhos
            self.tableWidget.horizontalHeader().setSectionResizeMode(QtWidgets.QHeaderView.ResizeMode.Stretch) # Estica as colunas
            
            for row_index, row_data in enumerate(result): # Percorre cada produto retornado
                self.tableWidget.insertRow(row_index) # Insere uma linha nova na tabela
                
                # Pega a quantidade real do estoque (coluna 3)
                stock_value = int(row_data[3]) if len(row_data) > 3 else 0 # Converte a quantidade em estoque para inteiro
                
                for col_index, cell_data in enumerate(row_data): # Percorre cada coluna da linha
                    item = QTableWidgetItem(str(cell_data)) # Cria o item visual com o valor da coluna
                    
                    # 🎨 Aplica a cor condicional exata na coluna de estoque (col_index == 3)
                    if col_index == 3: # Só aplica a cor na coluna de estoque
                        if stock_value < 50: # Se o estoque estiver abaixo de 50
                            item.setBackground(QColor(254, 226, 226)) # Vermelho suave (< 50) # Fundo vermelho claro para alerta crítico
                            item.setForeground(QColor(153, 27, 27)) # Texto vermelho escuro para contraste
                        elif stock_value < 100: # Se estiver entre 50 e 99
                            item.setBackground(QColor(254, 243, 199)) # Amarelo suave (50 a 99) # Fundo amarelo claro para atenção
                            item.setForeground(QColor(146, 64, 14)) # Texto marrom/amarelo escuro para leitura
                        else: # Se for 100 ou mais
                            item.setBackground(QColor(209, 250, 229)) # Verde suave (>= 100) # Fundo verde claro indicando estoque bom
                            item.setForeground(QColor(6, 95, 70)) # Texto verde escuro para leitura
                            
                    self.tableWidget.setItem(row_index, col_index, item) # Coloca o item pronto na célula da tabela
                    
        except Exception as e: # Se acontecer qualquer erro ao carregar
            QMessageBox.critical(self, "Database Error", f"Failed to load inventory data:\n{e}") # Mostra alerta com o erro

    def go_back_to_admin(self): # Volta para o painel principal
        if self.main_app and hasattr(self.main_app, 'stacked_widget'): # Confere se existe o stacked_widget
            self.main_app.stacked_widget.setCurrentIndex(2) # Muda para a tela do painel admin (índice 2)