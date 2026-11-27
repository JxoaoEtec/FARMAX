# -- TELA DE ALTERAÇÃO DE SENHA -- # Tela para o admin trocar a própria senha
import sys # Módulo padrão do sistema
import os # Manipula caminhos de arquivos
from PyQt6.QtWidgets import QWidget, QMessageBox # Base de tela e caixas de alerta
from PyQt6.uic import loadUi # Carrega o layout .ui no Python
import mysql.connector # Conecta com o banco MySQL

class ChangePasswordWindow(QWidget): # Janela de troca de senha
    def __init__(self, main_window=None): # Inicia a tela
        super().__init__() # Inicializa o QWidget
        self.main_window = main_window  # Guarda a referência da janela principal (onde fica o admin logado e o stacked_widget)
        
        # Carrega o layout visual do changepassword.ui
        caminho_base = os.path.dirname(__file__) # Pega a pasta do arquivo atual
        loadUi(os.path.join(caminho_base, 'changepassword.ui'), self) # Carrega a interface visual da troca de senha
        
        # Conexão do botão de Voltar (conforme o ID no teu .ui: btn_back_panel_adm)
        if hasattr(self, 'btn_back_panel_adm'): # Verifica se o botão voltar existe
            self.btn_back_panel_adm.clicked.connect(self.go_back) # Liga o clique para voltar ao painel

        # Conexão do botão de Confirmar Nova Senha (conforme o ID no teu .ui: btn_confirm_password)
        if hasattr(self, 'btn_confirm_password'): # Verifica se o botão confirmar existe
            self.btn_confirm_password.clicked.connect(self.update_password_db) # Liga o clique para atualizar a senha no banco

    def connect_db(self): # Conecta ao MySQL local
        """Estabelece a conexão com o banco de dados MySQL local (XAMPP)""" # Explica a conexão local
        try: # Tenta conectar ao banco
            connection = mysql.connector.connect( # Abre a conexão com o banco db_farmax
                host="localhost", # Endereço local
                user="root", # Usuário do banco
                password="", # Senha vazia do XAMPP
                database="db_farmax" # Banco do projeto
            )
            return connection # Retorna a conexão aberta
        except mysql.connector.Error as err: # Se falhar a conexão
            QMessageBox.critical(self, "Database Error", f"Failed to connect to database: {err}") # Mostra erro na tela
            return None # Retorna None em caso de falha

    def update_password_db(self): # Função principal que valida e salva a nova senha
        """Valida a senha atual e grava a nova senha no banco de dados""" # Resume o processo de troca de senha
        # Mapeamento exato dos campos do teu changepassword.ui:
        # txt_email -> Campo da Senha Atual (Current Password)
        # txt_ssn -> Campo da Nova Senha (New Password)
        current_pass = self.txt_email.text().strip() # Lê o que foi digitado como senha atual
        new_pass = self.txt_ssn.text().strip() # Lê o que foi digitado como nova senha

        # Validação preventiva contra campos vazios
        if not current_pass or not new_pass: # Se algum dos dois campos estiver vazio
            QMessageBox.warning(self, "Attention", "Please fill in all fields!") # Pede para preencher os dois campos
            return # Para a execução aqui

        # Recupera o e-mail do administrador logado na sessão
        admin_email = getattr(self.main_window, 'logged_admin_email', None) # Pega o login/e-mail salvo quando o admin entrou
        if not admin_email: # Se não houver ninguém logado na sessão
            QMessageBox.critical(self, "Session Error", "No active administrator session found. Please log in again.") # Avisa para fazer login novamente
            return # Interrompe a troca de senha

        connection = self.connect_db() # Conecta ao banco de dados
        if connection: # Se a conexão deu certo
            try: # Tenta validar a senha atual e atualizar no banco
                cursor = connection.cursor() # Cria o cursor para rodar comandos SQL

                # 1. Verifica se a senha atual está correta para este administrador
                cursor.execute("SELECT * FROM administrator WHERE tax_id = %s AND password = %s", (admin_email, current_pass)) # Busca o admin conferindo usuário e senha atual
                resultado = cursor.fetchone() # Pega o registro encontrado (ou None se não bateu)

                if resultado: # Se a senha atual confere
                    # 2. Executa o UPDATE para a nova senha
                    cursor.execute("UPDATE administrator SET password = %s WHERE tax_id = %s", (new_pass, admin_email)) # Atualiza a senha no banco
                    connection.commit() # Salva a alteração permanentemente

                    QMessageBox.information( # Mostra mensagem de sucesso
                        self,  # Janela atual
                        "Success",  # Título do aviso
                        "Password updated successfully!\nPlease log in again with your new password." # Informa que a senha mudou e pede novo login
                    )
                    
                    # Limpa os campos de texto
                    self.txt_email.clear() # Limpa o campo da senha atual
                    self.txt_ssn.clear() # Limpa o campo da nova senha
                    
                    # Retorna para a tela de login (Índice 0) para forçar novo login seguro
                    if self.main_window and hasattr(self.main_window, 'stacked_widget'): # Confere se há gerenciador de telas
                        self.main_window.stacked_widget.setCurrentIndex(0) # Volta para a tela inicial de login (índice 0)
                else: # Se a senha atual digitada estiver errada
                    QMessageBox.critical(self, "Error", "Incorrect current password!") # Mostra erro de senha atual incorreta

            except mysql.connector.Error as err: # Se acontecer erro durante o SQL
                QMessageBox.critical(self, "Database Error", f"Error updating password: {err}") # Mostra erro do banco
            finally: # Executa ao final
                cursor.close() # Fecha o cursor
                connection.close() # Fecha a conexão

    def go_back(self): # Volta para o painel do administrador
        """Volta para o painel administrativo (Índice 2)""" # Indica o índice do painel principal
        if self.main_window and hasattr(self.main_window, 'stacked_widget'): # Confere se o stacked_widget existe
            self.main_window.stacked_widget.setCurrentIndex(2) # Muda para a tela do painel admin (índice 2)