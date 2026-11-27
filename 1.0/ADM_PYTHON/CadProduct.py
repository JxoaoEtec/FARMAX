# -- TELA DE CADASTRO DE PRODUTOS DO ADMIN -- # Tela usada pelo admin para cadastrar produtos com foto
import sys # Controla argumentos e encerramento do app
import os # Lida com pastas e caminhos de arquivos
import requests # Envia os dados e a imagem por requisição HTTP para o PHP
from decimal import Decimal, InvalidOperation # Trabalha com preço exato sem erro de arredondamento de float
from PyQt6.QtWidgets import ( # Importa elementos visuais do PyQt6
    QApplication, # Gerencia o ciclo do aplicativo
    QWidget, # Base para a janela
    QMessageBox, # Janelinhas de alerta, erro e sucesso
    QFileDialog # Janela para escolher imagem no computador
)
from PyQt6.QtGui import QPixmap # Carrega e manipula imagens na interface
from PyQt6.QtCore import Qt # Constantes de alinhamento e ajuste visual
from PyQt6.uic import loadUi # Carrega o layout feito no Qt Designer

class ProductRegistrationWindow(QWidget): # Classe da tela de cadastro de produto

    # Endereço do servidor que hospeda o FARMAX.
    SERVER_URL = "http://localhost/FARMAX" # URL base do sistema rodando no servidor local

    API_URL = ( # Monta o caminho completo do script PHP que salva o produto
        SERVER_URL # Endereço base localhost/FARMAX
        + "/ADM_PYTHON/PHP/save_product.php" # Caminho do arquivo PHP que recebe os dados
    )

    def __init__(self, main_window=None): # Construtor da tela
        super().__init__() # Inicia o QWidget

        self.main_window = main_window # Guarda referência da janela principal
        self.image_path = "" # Começa sem nenhuma imagem escolhida

        # Carrega a interface do Qt Designer
        caminho_base = os.path.dirname(os.path.abspath(__file__)) # Pega o caminho absoluto da pasta atual
        loadUi( # Carrega o visual da tela
            os.path.join(caminho_base, "CadProduct.ui"), # Arquivo de layout CadProduct.ui
            self # Aplica os widgets nesta janela
        )

        # Conecta os botões da interface
        if hasattr(self, "btn_save_product"): # Se o botão de salvar existe
            self.btn_save_product.clicked.connect(self.save_product) # Ao clicar, chama a função de salvar produto

        if hasattr(self, "btn_clear"): # Se o botão de limpar existe
            self.btn_clear.clicked.connect(self.clear_fields) # Ao clicar, limpa os campos da tela

        if hasattr(self, "btn_back"): # Se o botão de voltar existe
            self.btn_back.clicked.connect(self.go_back) # Ao clicar, volta para a tela anterior

        # Configura o campo de seleção e visualização da imagem no QLabel
        if hasattr(self, "txt_img"): # Se o espaço da imagem existe no .ui
            self.txt_img.setText("Click to select\nproduct image") # Texto inicial convidando a escolher foto
            self.txt_img.setAlignment(Qt.AlignmentFlag.AlignCenter) # Centraliza o texto no quadro
            self.txt_img.setStyleSheet(""" # Aplica estilo visual no quadro da imagem
                QLabel#txt_img { # Estiliza especificamente o txt_img
                    background-color: #E8F8F5; # Fundo verde bem claro
                    border: 2px dashed #00A896; # Borda tracejada verde
                    border-radius: 8px; # Cantos arredondados
                    color: #007366; # Cor do texto
                    font-weight: bold; # Texto em negrito
                }
            """) # Fecha o estilo CSS/Qt
            self.txt_img.mousePressEvent = self.selecionar_imagem # Faz o clique no quadro abrir o seletor de imagem

    def selecionar_imagem(self, event): # Função chamada ao clicar no quadro de imagem
        arquivo, _ = QFileDialog.getOpenFileName( # Abre a janela para escolher arquivo de imagem
            self, # Janela dona do diálogo
            "Select Product Image", # Título da janela
            "", # Pasta inicial padrão
            "Image Files (*.png *.jpg *.jpeg *.webp)" # Tipos de imagem aceitos
        )

        if not arquivo: # Se o usuário cancelou e não escolheu nada
            return # Sai sem fazer nada

        pixmap = QPixmap(arquivo) # Tenta carregar a imagem escolhida
        if pixmap.isNull(): # Se o arquivo estiver corrompido ou inválido
            QMessageBox.warning( # Mostra aviso de erro na imagem
                self, # Janela atual
                "Image Error", # Título do alerta
                "The selected image could not be loaded." # Mensagem explicando a falha
            )
            return # Interrompe aqui

        self.image_path = arquivo # Salva o caminho da imagem válida

        imagem = pixmap.scaled( # Redimensiona a imagem para caber no quadro
            self.txt_img.width(), # Largura do quadro
            self.txt_img.height(), # Altura do quadro
            Qt.AspectRatioMode.KeepAspectRatio, # Mantém a proporção sem distorcer
            Qt.TransformationMode.SmoothTransformation # Deixa o redimensionamento mais suave
        )

        self.txt_img.setPixmap(imagem) # Mostra a prévia da imagem dentro do QLabel

    def save_product(self): # Função que valida e envia o produto para o servidor
        name = self.txt_product_name.text().strip() # Pega o nome do produto sem espaços extras nas pontas
        description = self.txt_description.toPlainText().strip() # Pega a descrição do campo de texto longo
        price_text = self.txt_price.text().strip().replace(",", ".") # Pega o preço e troca vírgula por ponto
        stock_text = self.txt_stock.text().strip() # Pega a quantidade em estoque como texto
        category = self.cmb_category.currentText().strip() if hasattr(self, "cmb_category") else "" # Pega a categoria selecionada no combo

        # Validação inicial dos campos
        if not all([name, description, price_text, stock_text, category, self.image_path]): # Confere se algum campo ou a foto ficou vazio
            QMessageBox.warning( # Exibe alerta pedindo preenchimento completo
                self, # Janela atual
                "Validation Warning", # Título do aviso
                "Please fill in all fields and select a product image." # Mensagem orientando o usuário
            )
            return # Cancela o envio

        try: # Tenta converter preço e estoque para números válidos
            price = Decimal(price_text) # Converte o preço para Decimal
            stock = int(stock_text) # Converte o estoque para número inteiro

            if not price.is_finite() or price < 0 or stock < 0: # Impede número inválido ou negativo
                raise ValueError # Força cair no bloco de validação de erro

        except (InvalidOperation, ValueError): # Se digitar letra ou valor negativo
            QMessageBox.warning( # Mostra alerta de valor inválido
                self, # Janela atual
                "Validation Warning", # Título do aviso
                "Enter a valid price and a non-negative integer stock." # Explica o formato esperado
            )
            return # Interrompe o cadastro

        dados = { # Monta os campos de texto que serão enviados no POST
            "name": name, # Nome do produto
            "description": description, # Descrição do produto
            "price": str(price), # Preço formatado em texto
            "stock": str(stock), # Estoque em texto
            "category": category # Categoria escolhida
        }

        try: # Tenta enviar os dados e a imagem para o PHP
            with open(self.image_path, "rb") as imagem: # Abre o arquivo de imagem em modo leitura binária
                arquivos = { # Prepara o arquivo para ir no envio multipart
                    "image": ( # Nome do campo esperado pelo PHP
                        os.path.basename(self.image_path), # Nome original do arquivo de imagem
                        imagem # Conteúdo binário aberto do arquivo
                    )
                }

                resposta = requests.post( # Faz a requisição POST para o save_product.php
                    self.API_URL, # URL do endpoint PHP
                    data=dados, # Envia os campos do produto
                    files=arquivos, # Envia o arquivo de imagem
                    timeout=30 # Espera no máximo 30 segundos pela resposta
                )

            # Imprime o erro exato no terminal do VS Code caso o PHP falhe
            print("RESPOSTA CRUA DO PHP:", resposta.text) # Ajuda a debugar no terminal o que o PHP respondeu

            try: # Tenta ler a resposta do PHP como JSON
                resultado = resposta.json() # Converte a resposta JSON em dicionário Python
            except ValueError: # Se o PHP devolveu algo que não é JSON (ex.: erro HTML)
                raise Exception(f"Server error or invalid JSON response. Check VS Code terminal.\n\nRaw output: {resposta.text[:200]}") # Lança erro mostrando parte da resposta

            if not resposta.ok or not resultado.get("success"): # Se a requisição falhou ou o PHP disse que não deu certo
                QMessageBox.warning( # Mostra mensagem de erro no cadastro
                    self, # Janela atual
                    "Registration Error", # Título do erro
                    resultado.get("message", "Could not register the product.") # Mostra a mensagem do PHP ou padrão
                )
                return # Para aqui sem limpar os campos

            QMessageBox.information( # Mostra aviso de cadastro concluído
                self, # Janela atual
                "Success", # Título de sucesso
                "Product successfully registered!" # Mensagem confirmando o cadastro
            )
            self.clear_fields() # Limpa os campos para cadastrar outro produto se quiser

        except requests.Timeout: # Se demorou mais que o tempo limite
            QMessageBox.critical(self, "Connection Error", "The server took too long to respond.") # Avisa que o servidor demorou demais
        except requests.RequestException as erro: # Se não conseguiu falar com o servidor/Apache
            QMessageBox.critical(self, "Connection Error", f"Could not connect to the server: {erro}") # Mostra erro de rede/conexão
            print(f"Detalhe do erro de requisição: {erro}") # Registra o detalhe no console
        except Exception as erro: # Qualquer outro erro inesperado
            QMessageBox.critical(self, "Error", str(erro)) # Mostra o erro em uma janela

    def clear_fields(self): # Função que reseta todos os campos da tela
        self.txt_product_name.clear() # Limpa o campo do nome
        self.txt_price.clear() # Limpa o campo do preço
        self.txt_stock.clear() # Limpa o campo do estoque
        self.txt_description.clear() # Limpa o campo da descrição
        self.txt_img.clear() # Remove a imagem exibida
        self.txt_img.setText("Click to select\nproduct image") # Volta o texto padrão de seleção
        self.image_path = "" # Apaga o caminho da imagem salva
        if hasattr(self, "cmb_category"): # Se existe combobox de categoria
            self.cmb_category.setCurrentIndex(0) # Volta para a primeira opção
        self.txt_product_name.setFocus() # Coloca o cursor de volta no campo de nome

    def go_back(self): # Função para voltar à tela anterior
        if self.main_window and hasattr(self.main_window, "stacked_widget"): # Se faz parte do QStackedWidget principal
            self.main_window.stacked_widget.setCurrentIndex(2) # Vai para a tela de índice 2
        else: # Se foi aberta isolada
            self.close() # Fecha esta janela

if __name__ == "__main__": # Executa apenas quando roda este arquivo diretamente
    app = QApplication(sys.argv) # Cria a aplicação
    window = ProductRegistrationWindow() # Cria a janela de cadastro de produto
    window.show() # Exibe a janela
    sys.exit(app.exec()) # Inicia o loop da interface