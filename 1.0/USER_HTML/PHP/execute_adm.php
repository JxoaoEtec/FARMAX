
<?php

// =========================================================
// FARMAX CENTER — EXECUTAR LOGIN DO ADMINISTRADOR
// =========================================================

// Verifica se o sistema operacional é Windows
if (PHP_OS_FAMILY !== "Windows") {
    die("Error: This script requires Windows.");
}

// Caminho da pasta principal do projeto
$pasta_base = dirname(dirname(__DIR__));

// Caminho do arquivo Python
$arquivo_python = $pasta_base . DIRECTORY_SEPARATOR .
                  "ADM_PYTHON" . DIRECTORY_SEPARATOR .
                  "login_adm.py";

// Caminho do executável Python
$python = "python";

// Verifica se o arquivo existe
if (!file_exists($arquivo_python)) {
    die("Error: File not found: " . $arquivo_python);
}

// Escapa os caminhos para evitar problemas com espaços
$python_escapado = escapeshellarg($python);
$arquivo_escapado = escapeshellarg($arquivo_python);

// Abre o Python em uma nova janela do Windows
$comando = 'start "" ' . $python_escapado . ' ' .
           $arquivo_escapado;

// Executa o comando
pclose(popen($comando, "r"));

// Retorna para a página de seleção de conta
header("Location: ../accountType.html");
exit;
