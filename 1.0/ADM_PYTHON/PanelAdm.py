# -- PAINEL DE ADMINISTRADOR -- # Classe base/auxiliar da janela do painel de administrador
import sys # Controla argumentos e encerramento do programa
import os # Manipula caminhos de pastas e arquivos
from PyQt6 import QtWidgets, uic # Componentes visuais e carregador de arquivo .ui
from PyQt6.QtWidgets import QWidget, QApplication # Base de janela e gerenciador do aplicativo

class PanelAdminWindow(QWidget): # Janela do painel administrativo
    def __init__(self, main_window=None): # Construtor da tela
        super().__init__() # Inicializa o QWidget
        self.main_window = main_window # Guarda referência da janela anterior/principal
        
        caminho_base = os.path.dirname(__file__) # Pega a pasta onde este arquivo está
        uic.loadUi(os.path.join(caminho_base, 'PanelAdmin.ui'), self) # Carrega o visual PanelAdmin.ui
        
        # Conexão do botão de voltar, se houver
        if hasattr(self, 'btn_back'): # Se o botão voltar existir na tela
            self.btn_back.clicked.connect(self.go_back) # Liga o clique do botão à função go_back

    def go_back(self): # Fecha esta tela e volta para a janela anterior
        self.close() # Fecha a janela atual
        if self.main_window: # Se existe uma janela principal associada
            self.main_window.show() # Mostra a janela principal novamente

if __name__ == '__main__': # Executa apenas se rodar este arquivo direto
    app = QApplication(sys.argv) # Cria a aplicação
    window = PanelAdminWindow() # Cria a janela do painel
    window.show() # Exibe a janela na tela
    sys.exit(app.exec()) # Inicia o loop da aplicação