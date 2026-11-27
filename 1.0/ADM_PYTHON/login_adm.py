# -- LOGIN DE ADMINISTRADOR, RECUPERAÇÃO SEGURA E ROTEAMENTO -- # Arquivo principal que controla login, recuperação de senha e troca de telas do admin
import os # Lida com caminhos de arquivos
import sys # Controla argumentos e saída do app
import re # Usa expressões regulares para limpar formatação (como deixar só números do CPF/SSN)
import mysql.connector # Conecta ao banco MySQL
from PyQt6 import QtWidgets, uic # Componentes visuais e carregador de .ui
from PyQt6.QtWidgets import QStackedWidget, QMessageBox # Pilha de telas e caixas de mensagem

# Importa as telas adicionais do sistema
from AdminRequests import AdminRequestsWindow # Tela de aprovar/rejeitar pedidos de admin
from changepassword import ChangePasswordWindow # Tela de alterar senha
from CadProduct import ProductRegistrationWindow  # Tela de cadastrar produtos
from InventoryWindow import InventoryWindow     # Tela de Consulta/Pesquisa (Índice 6) # Tela de busca de produtos
from InventoryControl import InventoryWindow as InventoryControlWindow # Tela de Controle de Estoque (Índice 7) # Tela de controle de estoque com cores

# =====================================================================
# 🔌 DATABASE CONFIGURATION & AUTO-MIGRATE
# =====================================================================

def conectar_bd(): # Função central de conexão com o banco
    return mysql.connector.connect( # Abre conexão com o MySQL local
        host='localhost',        # Servidor local
        user='root',             # Usuário padrão do XAMPP
        password='',             # Senha vazia do XAMPP
        database='db_farmax',    # Nome do banco do sistema
        port='3306'              # Porta padrão do MySQL
    )

def garantir_estrutura_banco(): # Garante que colunas e tabelas extras existam no banco
    """Garante automaticamente que todas as tabelas e colunas necessárias existem no MySQL""" # Explica o preparo automático do banco
    try: # Tenta rodar os comandos de ajuste de estrutura
        conexao = conectar_bd() # Conecta ao banco
        cursor = conexao.cursor() # Cria o cursor SQL
        
        cursor.execute("ALTER TABLE administrator ADD COLUMN IF NOT EXISTS ssn VARCHAR(50);") # Garante a coluna ssn na tabela administrator
        
        cursor.execute(""" # Cria a tabela clientRequest caso ainda não exista
            CREATE TABLE IF NOT EXISTS clientRequest ( # Nome da tabela de solicitações
                client_id INT PRIMARY KEY, # ID do cliente como chave primária
                full_name VARCHAR(100) NOT NULL, # Nome completo obrigatório
                email VARCHAR(100) NOT NULL UNIQUE, # E-mail único e obrigatório
                password VARCHAR(255) NOT NULL, # Senha obrigatória
                ssn VARCHAR(50) NOT NULL, # Documento/SSN obrigatório
                CONSTRAINT fk_client_request # Nome da chave estrangeira
                    FOREIGN KEY (client_id) # Liga client_id ao cliente
                    REFERENCES client(id) # Tabela de referência client
                    ON DELETE CASCADE # Se apagar o cliente, remove o pedido junto
            );
        """) # Fim do comando SQL de criação
        
        conexao.commit() # Salva as alterações no banco
        cursor.close() # Fecha o cursor
        conexao.close() # Fecha a conexão
    except Exception as e: # Se falhar (por exemplo, banco desligado na hora)
        print(f"Nota sobre a estrutura do banco: {e}") # Exibe aviso no terminal sem travar o app

# =====================================================================
# 🚀 MAIN APPLICATION WINDOW (QStackedWidget Router)
# =====================================================================
class MainApp(QtWidgets.QMainWindow): # Janela principal que segura todas as telas
    def __init__(self): # Inicializa a aplicação principal
        super().__init__() # Inicia o QMainWindow
        
        garantir_estrutura_banco() # Verifica/prepara a estrutura do banco ao iniciar
        
        self.logged_admin_email = None # Guarda quem está logado no momento (começa vazio)
        
        self.stacked_widget = QStackedWidget() # Cria o container que alterna entre várias telas no mesmo lugar
        self.setCentralWidget(self.stacked_widget) # Define o QStackedWidget como centro da janela
        
        caminho_base = os.path.dirname(__file__) # Pega a pasta deste arquivo
        
        # 1. Carrega a Interface Visual de Login (Índice 0)
        self.pagina_login = QtWidgets.QWidget() # Cria o widget da tela de login
        uic.loadUi(os.path.join(caminho_base, 'LoginAdm.ui'), self.pagina_login) # Carrega o visual de LoginAdm.ui
        
        # 2. Carrega a Interface Visual de Recuperação de Senha (Índice 1)
        self.pagina_recuperacao = QtWidgets.QWidget() # Cria o widget da tela de recuperação
        uic.loadUi(os.path.join(caminho_base, 'forgotPassword.ui'), self.pagina_recuperacao) # Carrega o visual de forgotPassword.ui
        
        # 3. Carrega a Interface Visual do Painel Administrativo (Índice 2)
        self.pagina_Admin = QtWidgets.QWidget() # Cria o widget do painel principal
        uic.loadUi(os.path.join(caminho_base, 'PanelAdmin.ui'), self.pagina_Admin) # Carrega o visual de PanelAdmin.ui

        # 4. Carrega a Tela de Gestão de Solicitações (Índice 3)
        self.pagina_AdminRequests = AdminRequestsWindow(self) # Instancia a tela de solicitações passando a janela principal

        # 5. Carrega a Tela de Alteração de Senha (Índice 4)
        self.pagina_ChangePassword = ChangePasswordWindow(self) # Instancia a tela de alterar senha

        # 6. Carrega a Tela de Cadastro de Produtos (Índice 5)
        self.pagina_cad_product = ProductRegistrationWindow(self) # Instancia a tela de cadastro de produto

        # 7. Carrega a Tela de Consulta/Pesquisa de Produtos (Índice 6) 👈 (Botão CONSULT)
        self.pagina_inventory = InventoryWindow(self) # Instancia a tela de pesquisa de produtos

        # 8. Carrega a Tela de Controle de Estoque (Índice 7) 👈 (Botão ENTER)
        self.pagina_inventory_control = InventoryControlWindow(self) # Instancia a tela de controle de estoque
        
        # Adiciona na ordem exata dos índices no QStackedWidget
        self.stacked_widget.addWidget(self.pagina_login)               # [0] Login # Índice 0: Login
        self.stacked_widget.addWidget(self.pagina_recuperacao)         # [1] Recuperação # Índice 1: Recuperar senha
        self.stacked_widget.addWidget(self.pagina_Admin)                 # [2] Painel Admin # Índice 2: Painel do admin
        self.stacked_widget.addWidget(self.pagina_AdminRequests)         # [3] Requests # Índice 3: Solicitações de admin
        self.stacked_widget.addWidget(self.pagina_ChangePassword)        # [4] Change Password # Índice 4: Trocar senha
        self.stacked_widget.addWidget(self.pagina_cad_product)           # [5] Cadastro de Produtos # Índice 5: Cadastrar produto
        self.stacked_widget.addWidget(self.pagina_inventory)             # [6] Consulta (CONSULT) # Índice 6: Consultar produtos
        self.stacked_widget.addWidget(self.pagina_inventory_control)     # [7] Controle (ENTER) # Índice 7: Controle de estoque
        
        self.resize(1100, 750) # Define o tamanho inicial da janela
        self.setWindowTitle('FARMAX - Panel Administrative') # Define o título exibido na barra da janela
        
        # =================================================================
        # 🔗 ROUTING & EVENT LISTENERS
        # =================================================================
        
        # --- TELA 0: LOGIN ---
        if hasattr(self.pagina_login, 'lbl_forg_password'): # Se existe o texto clicável de "esqueceu a senha"
            self.pagina_login.lbl_forg_password.mousePressEvent = lambda event: self.stacked_widget.setCurrentIndex(1) # Ao clicar, vai para a tela de recuperação (índice 1)
            
        if hasattr(self.pagina_login, 'btn_enter'): # Se existe o botão entrar na tela de login
            self.pagina_login.btn_enter.clicked.connect(self.autenticar_no_banco) # Ao clicar, valida login no banco

        # --- TELA 1: RECUPERAÇÃO DE SENHA ---
        if hasattr(self.pagina_recuperacao, 'btn_back_login'): # Se existe botão voltar para login
            self.pagina_recuperacao.btn_back_login.clicked.connect(lambda: self.stacked_widget.setCurrentIndex(0)) # Volta para o login (índice 0)
            
        if hasattr(self.pagina_recuperacao, 'btn_back'): # Se existe outro botão voltar nessa tela
            self.pagina_recuperacao.btn_back.clicked.connect(lambda: self.stacked_widget.setCurrentIndex(0)) # Também volta para o login (índice 0)

        if hasattr(self.pagina_recuperacao, 'btn_email'): # Se existe botão de confirmar recuperação
            self.pagina_recuperacao.btn_email.clicked.connect(self.enviar_recuperacao) # Chama a função de recuperação de senha

        if hasattr(self.pagina_recuperacao, 'txt_ssn'): # Se existe o campo de CPF/SSN na recuperação
            self.pagina_recuperacao.txt_ssn.setMaxLength(14) # Limita ao tamanho máximo de CPF formatado (000.000.000-00)
            self.pagina_recuperacao.txt_ssn.textEdited.connect(self.aplicar_mascara_cpf) # Formata automaticamente enquanto digita

        # --- TELA 2: PAINEL ADMINISTRADOR ---
        if hasattr(self.pagina_Admin, 'btn_back'): # Botão de sair/voltar do painel
            self.pagina_Admin.btn_back.clicked.connect(lambda: self.stacked_widget.setCurrentIndex(0)) # Volta para a tela de login (índice 0)
            
        if hasattr(self.pagina_Admin, 'btn_manage_requests'): # Botão de gerenciar pedidos de admin
            self.pagina_Admin.btn_manage_requests.clicked.connect(lambda: self.stacked_widget.setCurrentIndex(3)) # Abre a tela de solicitações (índice 3)

        if hasattr(self.pagina_Admin, 'lbl_change_password'): # Opção de alterar senha
            self.pagina_Admin.lbl_change_password.mousePressEvent = lambda event: self.stacked_widget.setCurrentIndex(4) # Abre a tela de alterar senha (índice 4)

        if hasattr(self.pagina_Admin, 'btn_create'): # Botão de criar/cadastrar produto
            self.pagina_Admin.btn_create.clicked.connect(lambda: self.stacked_widget.setCurrentIndex(5)) # Abre a tela de cadastro de produto (índice 5)

        # 👈 Botão CONSULT (Esquerda) abre a Tela de Consulta/Pesquisa (Índice 6)
        if hasattr(self.pagina_Admin, 'btn_consult'): # Botão de consultar produtos
            self.pagina_Admin.btn_consult.clicked.connect(lambda: self.stacked_widget.setCurrentIndex(6)) # Abre a tela de consulta (índice 6)

        # 👈 Botão ENTER (Direita) abre a Tela de Controle de Estoque (Índice 7)
        if hasattr(self.pagina_Admin, 'btn_enter'): # Botão de controle de estoque
            self.pagina_Admin.btn_enter.clicked.connect(lambda: self.stacked_widget.setCurrentIndex(7)) # Abre a tela de controle de estoque (índice 7)

        # --- TELA 5: CADASTRO DE PRODUTOS ---
        if hasattr(self.pagina_cad_product, 'btn_back'): # Botão voltar da tela de cadastro
            self.pagina_cad_product.btn_back.clicked.connect(lambda: self.stacked_widget.setCurrentIndex(2)) # Volta ao painel admin (índice 2)

        # --- TELA 6: CONSULTA DE PRODUTOS ---
        if hasattr(self.pagina_inventory, 'btn_back'): # Botão voltar da tela de consulta
            self.pagina_inventory.btn_back.clicked.connect(lambda: self.stacked_widget.setCurrentIndex(2)) # Volta ao painel admin (índice 2)

        # --- TELA 7: CONTROLE DE ESTOQUE ---
        if hasattr(self.pagina_inventory_control, 'btn_back'): # Botão voltar da tela de controle de estoque
            self.pagina_inventory_control.btn_back.clicked.connect(lambda: self.stacked_widget.setCurrentIndex(2)) # Volta ao painel admin (índice 2)

    # =====================================================================
    # ⌨️ MÁSCARA AUTOMÁTICA DE CPF/SSN
    # =====================================================================
    def aplicar_mascara_cpf(self, texto): # Formata o CPF/SSN conforme o usuário digita
        numeros = re.sub(r'\D', '', texto)[:11] # Remove tudo que não é dígito e limita a 11 números
        tamanho = len(numeros) # Conta quantos números foram digitados
        
        if tamanho > 9: # A partir do 10º número, coloca pontos e traço completos
            formatado = f"{numeros[:3]}.{numeros[3:6]}.{numeros[6:9]}-{numeros[9:]}" # Formato 000.000.000-00
        elif tamanho > 6: # Entre 7 e 9 números, coloca dois pontos
            formatado = f"{numeros[:3]}.{numeros[3:6]}.{numeros[6:]}" # Formato 000.000.000
        elif tamanho > 3: # Entre 4 e 6 números, coloca o primeiro ponto
            formatado = f"{numeros[:3]}.{numeros[3:]}" # Formato 000.000
        else: # Até 3 números, deixa puro
            formatado = numeros # Sem pontuação ainda
            
        self.pagina_recuperacao.txt_ssn.blockSignals(True) # Pausa o sinal para não criar loop infinito ao alterar o texto
        self.pagina_recuperacao.txt_ssn.setText(formatado) # Atualiza o campo com a máscara aplicada
        self.pagina_recuperacao.txt_ssn.blockSignals(False) # Reativa os sinais do campo

    # =====================================================================
    # 🛡️ AUTHENTICATION LOGIC
    # =====================================================================
    def autenticar_no_banco(self): # Valida login do administrador no banco
        usuario = self.pagina_login.txt_taxid.text().strip() # Pega o login/tax_id digitado
        senha = self.pagina_login.txt_password.text().strip() # Pega a senha digitada

        if not usuario or not senha: # Se algum campo estiver em branco
            QMessageBox.warning(self, "Attention", "Fill in all the fields before continuing!") # Pede para preencher login e senha
            return # Para a função

        try: # Tenta consultar o administrador no banco
            conexao = conectar_bd() # Abre conexão com o banco
            cursor = conexao.cursor() # Cria o cursor SQL

            comando = "SELECT * FROM administrator WHERE tax_id = %s AND password = %s" # Consulta conferindo usuário e senha
            cursor.execute(comando, (usuario, senha)) # Executa a busca com parâmetros seguros
            resultado = cursor.fetchall() # Pega os resultados encontrados

            cursor.close() # Fecha o cursor
            conexao.close() # Fecha a conexão

            if len(resultado) > 0: # Se encontrou algum administrador com esses dados
                self.logged_admin_email = usuario   # Salva o usuário logado na sessão
                self.stacked_widget.setCurrentIndex(2) # Abre o painel administrativo (índice 2)
            else: # Se não encontrou nenhum registro correspondente
                QMessageBox.critical(self, "Error", "Incorrect Tax ID or password!") # Mostra erro de login inválido

        except Exception as e: # Se der erro de conexão ou consulta
            QMessageBox.critical(self, "Connection Notice", f"Error communicating with the database:\n{e}") # Informa o problema ao falar com o banco

    # =====================================================================
    # 🔑 SECURE PASSWORD RECOVERY LOGIC
    # =====================================================================
    def enviar_recuperacao(self): # Confere e-mail e CPF/SSN para redefinir senha temporária
        email = self.pagina_recuperacao.txt_email.text().strip() # Pega o e-mail/identificador digitado
        ssn_digitado = self.pagina_recuperacao.txt_ssn.text().strip() # Pega o CPF/SSN digitado

        if not email or not ssn_digitado: # Se faltar algum dos dois campos
            QMessageBox.warning(self, "Attention", "Please enter both your Email and SSN/CPF!") # Pede para preencher os dois
            return # Interrompe a função

        try: # Tenta validar os dados no banco
            conexao = conectar_bd() # Conecta ao banco
            cursor = conexao.cursor() # Cria o cursor SQL

            cursor.execute("SELECT tax_id, ssn FROM administrator WHERE tax_id = %s", (email,)) # Busca o admin pelo e-mail/tax_id
            resultado = cursor.fetchone() # Pega o registro encontrado

            match_encontrado = False # Começa assumindo que ainda não validou
            if resultado: # Se achou o registro no banco
                db_email, db_ssn = resultado # Separa o e-mail e o ssn salvos no banco
                if db_ssn: # Se existe ssn salvo no banco
                    aplanado_db_ssn = re.sub(r'\D', '', str(db_ssn)) # Deixa só os números do ssn salvo no banco
                    aplanado_digitado = re.sub(r'\D', '', str(ssn_digitado)) # Deixa só os números do ssn digitado
                    
                    if aplanado_db_ssn == aplanado_digitado: # Compara os números ignorando pontos e traço
                        match_encontrado = True # Marca que os dados conferem

            if match_encontrado: # Se e-mail e documento bateram
                senha_temporaria = "123" # Define a senha temporária padrão
                cursor.execute("UPDATE administrator SET password = %s WHERE tax_id = %s", (senha_temporaria, email)) # Atualiza a senha no banco
                conexao.commit() # Salva a alteração

                QMessageBox.information( # Mostra aviso confirmando a redefinição
                    self,  # Janela principal
                    "Password Reset Successful",  # Título do aviso
                    f"Identity verified successfully!\n\nYour temporary password is now: {senha_temporaria}\nPlease log in and update your password." # Exibe a senha temporária e orienta trocar depois
                )
                
                self.pagina_recuperacao.txt_email.clear() # Limpa o campo de e-mail
                self.pagina_recuperacao.txt_ssn.clear() # Limpa o campo de CPF/SSN
                self.stacked_widget.setCurrentIndex(0) # Volta para a tela de login (índice 0)
            else: # Se não encontrou ou o documento não bateu
                QMessageBox.critical(self, "Verification Failed", "The provided Email and SSN/CPF do not match any administrator record!") # Informa que os dados não conferem

            cursor.close() # Fecha o cursor
            conexao.close() # Fecha a conexão

        except Exception as e: # Se acontecer algum erro inesperado
            QMessageBox.critical(self, "Error", f"An unexpected error occurred:\n{e}") # Mostra o erro na tela

# =====================================================================
# ⚡ APPLICATION BOOTSTRAP
# =====================================================================
if __name__ == '__main__': # Roda apenas quando este arquivo é o ponto de partida
    app = QtWidgets.QApplication(sys.argv) # Cria a aplicação PyQt6
    app.setStyle('Fusion') # Aplica o estilo visual Fusion no app
    
    app_principal = MainApp() # Cria a janela principal do sistema
    app_principal.show() # Exibe a janela na tela
    
    sys.exit(app.exec()) # Inicia o loop principal da aplicação