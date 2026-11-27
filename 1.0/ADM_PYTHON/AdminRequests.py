# -- TELA DE GESTÃO E APROVAÇÃO DE ADMINISTRADORES -- # Cabeçalho da tela que gerencia pedidos de acesso de admin
import sys # Mexe com argumentos e saída do programa
import os # Ajuda a achar caminhos de arquivos no computador
from PyQt6.QtWidgets import QApplication, QWidget, QMessageBox, QTableWidgetItem, QAbstractItemView, QHeaderView # Componentes visuais, alertas e tabela da tela
from PyQt6.uic import loadUi # Carrega o visual feito no Qt Designer
import mysql.connector # Conecta o Python com o banco MySQL

class AdminRequestsWindow(QWidget): # Cria a janela de pedidos de administrador
    def __init__(self, main_window=None): # Inicia a tela e recebe a janela principal se existir
        super().__init__() # Inicializa a base de widget do PyQt6
        self.main_window = main_window  # Guarda referência da janela principal para navegar
        
        # Carrega a interface do Qt Designer
        caminho_base = os.path.dirname(__file__) # Pega a pasta onde este arquivo está salvo
        loadUi(os.path.join(caminho_base, 'AdminRequests.ui'), self) # Junta a pasta com o arquivo .ui e monta a tela
        
        # Configurações visuais da tabela para preencher bem o espaço, esticar e selecionar por linha
        if hasattr(self, 'table_requests'): # Confere se a tabela existe na tela
            self.table_requests.setSelectionBehavior(QAbstractItemView.SelectionBehavior.SelectRows) # Seleciona a linha inteira ao clicar
            self.table_requests.setSelectionMode(QAbstractItemView.SelectionMode.SingleSelection) # Permite escolher só uma linha por vez
            self.table_requests.setEditTriggers(QAbstractItemView.EditTrigger.NoEditTriggers) # Bloqueia editar direto na célula
            self.table_requests.horizontalHeader().setSectionResizeMode(QHeaderView.ResizeMode.Stretch) # Estica as colunas para ocupar a largura toda
        
        # Conexões dos botões
        if hasattr(self, 'btn_approve'): # Confere se o botão de aprovar existe
            self.btn_approve.clicked.connect(self.approve_request) # Liga o clique do botão à função de aprovar
        if hasattr(self, 'btn_reject'): # Confere se o botão de rejeitar existe
            self.btn_reject.clicked.connect(self.reject_request) # Liga o clique do botão à função de rejeitar
            
        # 🔄 Conexão do novo botão de atualizar (update)
        if hasattr(self, 'btn_update_access'): # Confere se o botão de atualizar existe
            self.btn_update_access.clicked.connect(self.load_requests) # Liga o clique para recarregar os pedidos
            
        if hasattr(self, 'btn_back'): # Confere se o botão de voltar existe
            self.btn_back.clicked.connect(self.go_back) # Liga o clique para voltar ao painel
            
        # Carrega os dados ao abrir a tela
        self.load_requests() # Já busca os pedidos no banco assim que a tela abre
        
    def connect_db(self): # Função que abre a conexão com o banco
        """Estabelece a conexão com o banco de dados MySQL local (XAMPP)""" # Explica o objetivo da função
        try: # Tenta conectar sem derrubar o programa se falhar
            connection = mysql.connector.connect( # Abre a conexão com os dados locais do XAMPP
                host="localhost", # Servidor local no próprio PC
                user="root", # Usuário padrão do MySQL no XAMPP
                password="", # Senha vazia padrão do XAMPP
                database="db_farmax" # Nome do banco do projeto Farmax
            )
            return connection # Devolve a conexão pronta para usar
        except mysql.connector.Error as err: # Se der erro de banco, captura o erro
            QMessageBox.critical(self, "Database Error", f"Failed to connect to database: {err}") # Mostra janela de erro de conexão
            return None # Retorna vazio para avisar que não conectou

    def load_requests(self): # Função que preenche a tabela com os pedidos pendentes
        """Busca as solicitações diretamente da tabela clientRequest""" # Explica de onde vêm os dados
        connection = self.connect_db() # Chama a conexão com o banco
        if connection: # Só continua se conseguiu conectar
            try: # Tenta rodar a consulta no banco
                cursor = connection.cursor() # Cria o cursor para executar comandos SQL
                cursor.execute("SELECT client_id, full_name, email, ssn FROM clientRequest") # Busca os campos dos pedidos
                result = cursor.fetchall() # Pega todas as linhas retornadas pela consulta
                
                self.table_requests.setColumnCount(4) # Define 4 colunas na tabela
                self.table_requests.setHorizontalHeaderLabels(["Client ID", "Full Name", "Email", "SSN"]) # Coloca os títulos das colunas
                self.table_requests.horizontalHeader().setSectionResizeMode(QHeaderView.ResizeMode.Stretch) # Mantém as colunas esticadas
                
                self.table_requests.setRowCount(0) # Limpa as linhas antigas antes de inserir de novo
                for row_idx, row_data in enumerate(result): # Percorre cada pedido vindo do banco
                    self.table_requests.insertRow(row_idx) # Cria uma linha nova na tabela
                    for col_idx, data in enumerate(row_data): # Percorre cada coluna daquele pedido
                        self.table_requests.setItem(row_idx, col_idx, QTableWidgetItem(str(data))) # Coloca o texto na célula da tabela
                        
            except mysql.connector.Error as err: # Se der erro no SQL, captura aqui
                QMessageBox.critical(self, "Database Error", f"Error loading requests: {err}") # Mostra aviso de erro ao carregar
            finally: # Roda sempre no final, dando certo ou errado
                cursor.close() # Fecha o cursor para liberar memória
                connection.close() # Fecha a conexão com o banco

    def approve_request(self): # Função que transforma o pedido selecionado em administrador
        """Aprova o utilizador: insere na tabela administrator e remove da clientRequest""" # Resumo do que a aprovação faz
        selected_row = self.table_requests.currentRow() # Pega o número da linha selecionada na tabela
        if selected_row < 0: # Se nenhuma linha estiver selecionada
            QMessageBox.warning(self, "Selection Warning", "Please select a request from the table to approve.") # Pede para selecionar uma linha
            return # Para a função aqui

        client_id = self.table_requests.item(selected_row, 0).text() # Pega o ID do cliente da coluna 0
        client_name = self.table_requests.item(selected_row, 1).text() # Pega o nome da coluna 1
        client_email = self.table_requests.item(selected_row, 2).text() # Pega o e-mail da coluna 2
        client_ssn = self.table_requests.item(selected_row, 3).text() # Pega o documento/SSN da coluna 3

        connection = self.connect_db() # Conecta ao banco de dados
        if connection: # Se conectou com sucesso
            try: # Tenta aprovar o pedido no banco
                cursor = connection.cursor() # Cria o cursor SQL
                
                query_admin = "INSERT IGNORE INTO administrator (tax_id, password, full_name, ssn) VALUES (%s, '123', %s, %s)" # Prepara o insert na tabela de admin com senha inicial 123
                cursor.execute(query_admin, (client_email, client_name, client_ssn)) # Executa o cadastro do novo admin com segurança
                
                cursor.execute("DELETE FROM clientRequest WHERE client_id = %s", (client_id,)) # Remove o pedido já aprovado da fila
                
                connection.commit() # Salva definitivamente as alterações no banco
                QMessageBox.information(self, "Success", f"Administrator access approved for {client_name}!\nTemporary password: 123") # Mostra confirmação e senha provisória
                self.load_requests() # Atualiza a tabela tirando quem já foi aprovado
                
            except mysql.connector.Error as err: # Se der erro ao salvar no banco
                QMessageBox.critical(self, "Database Error", f"Error approving request: {err}") # Exibe mensagem de erro
            finally: # Sempre executa ao terminar
                cursor.close() # Fecha o cursor
                connection.close() # Fecha a conexão

    def reject_request(self): # Função que recusa um pedido pendente
        """Rejeita o pedido: apaga apenas de clientRequest, preservando a conta do cliente""" # Explica que a conta do cliente continua intacta
        selected_row = self.table_requests.currentRow() # Pega a linha marcada na tabela
        if selected_row < 0: # Se não tiver nenhuma linha marcada
            QMessageBox.warning(self, "Selection Warning", "Please select a request from the table to reject.") # Avisa para escolher um pedido
            return # Encerra a função

        client_id = self.table_requests.item(selected_row, 0).text() # Pega o ID do pedido selecionado

        connection = self.connect_db() # Abre conexão com o banco
        if connection: # Se conectou
            try: # Tenta apagar só a solicitação
                cursor = connection.cursor() # Cria o cursor SQL
                cursor.execute("DELETE FROM clientRequest WHERE client_id = %s", (client_id,)) # Apaga o pedido da tabela clientRequest
                connection.commit() # Confirma a exclusão no banco
                QMessageBox.information(self, "Success", "Request rejected! The client account remains safe.") # Confirma que foi recusado e a conta ficou segura
                self.load_requests() # Recarrega a tabela atualizada
            except mysql.connector.Error as err: # Se falhar no banco
                QMessageBox.critical(self, "Database Error", f"Error rejecting request: {err}") # Mostra erro na tela
            finally: # Finaliza a operação
                connection.close() # Fecha a conexão com o banco

    def go_back(self): # Função que volta para a tela anterior
        """Volta para o painel principal usando o QStackedWidget""" # Explica a troca de tela no empilhamento de páginas
        if self.main_window and hasattr(self.main_window, 'stacked_widget'): # Confere se existe o gerenciador de telas
            self.main_window.stacked_widget.setCurrentIndex(2) # Troca para a tela de índice 2 (painel principal)

if __name__ == "__main__": # Garante que o bloco abaixo só rode se abrir este arquivo direto
    app = QApplication(sys.argv) # Cria a aplicação PyQt6
    window = AdminRequestsWindow() # Instancia a janela de solicitações
    window.show() # Mostra a janela na tela
    sys.exit(app.exec()) # Mantém o programa rodando até fechar a janela