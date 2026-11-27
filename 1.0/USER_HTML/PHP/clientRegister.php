<?php

// =========================================================
// CADASTRO DE CLIENTES
// Recebe os dados do formulário e retorna uma resposta JSON.
// =========================================================

require_once __DIR__ . "/connection.php";

header("Content-Type: application/json; charset=UTF-8");

// Retorna uma resposta JSON
function responder($sucesso, $mensagem, $codigo = 200) {
    http_response_code($codigo);

    echo json_encode([
        "success" => $sucesso,
        "message" => $mensagem
    ]);

    exit;
}

// Permite apenas requisições POST
if ($_SERVER["REQUEST_METHOD"] !== "POST") {
    responder(false, "Método não permitido.", 405);
}

// Recebe os dados do formulário
$nome = trim($_POST["fullName"] ?? "");
$email = trim($_POST["email"] ?? "");
$senha = $_POST["txt_passwordReg"] ?? "";
$confirmarSenha = $_POST["txt_confirmPass"] ?? "";
$ssn = trim($_POST["ssn"] ?? "");
$endereco = trim($_POST["txt_address"] ?? "");

// Verifica os campos obrigatórios
if (
    empty($nome) ||
    empty($email) ||
    empty($senha) ||
    empty($confirmarSenha) ||
    empty($ssn) ||
    empty($endereco)
) {
    responder(false, "Fill in all fields.", 400);
}

// Valida o e-mail
if (!filter_var($email, FILTER_VALIDATE_EMAIL)) {
    responder(false, "E-mail inválido.", 400);
}

// Verifica o tamanho da senha
if (strlen($senha) < 8) {
    responder(false, "The password must be at least 8 characters long.", 400);
}

// Confirma se as senhas são iguais
if ($senha !== $confirmarSenha) {
    responder(false, "The passwords do not match.", 400);
}

// Valida o formato do SSN
if (!preg_match("/^\d{3}-\d{2}-\d{4}$/", $ssn)) {
    responder(false, "invalid SSN.", 400);
}

// Verifica se os termos foram aceitos
if (!isset($_POST["terms"])) {
    responder(false, "Please accept the terms to continue.", 400);
}

// Verifica se o e-mail já está cadastrado
$stmt = $connect_db->prepare(
    "SELECT id FROM client WHERE email = ?"
);

$stmt->bind_param("s", $email);
$stmt->execute();
$stmt->store_result();

if ($stmt->num_rows > 0) {
    $stmt->close();
    responder(false, "This email is already registered.", 409);
}

$stmt->close();

// Armazena a senha sem criptografia, conforme solicitado
$senhaBanco = $senha;

// Insere o cliente no banco de dados
$stmt = $connect_db->prepare(
    "INSERT INTO client
    (full_name, email, password, ssn, full_address)
    VALUES (?, ?, ?, ?, ?)"
);

$stmt->bind_param(
    "sssss",
    $nome,
    $email,
    $senhaBanco,
    $ssn,
    $endereco
);

// Executa o cadastro
if ($stmt->execute()) {
    $stmt->close();
    responder(true, "Registration completed successfully!", 201);
}

$stmt->close();

responder(false, "Error registering.", 500);
