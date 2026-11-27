<?php

// =========================================================
// LOGIN DE CLIENTES
// Verifica o e-mail e a senha informados.
// =========================================================

session_start();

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
    responder(false, "Invalid request.", 405);
}

// Recebe os dados do formulário
$email = trim($_POST["clientEmail"] ?? "");
$senha = $_POST["clientPass"] ?? "";

// Verifica se os campos foram preenchidos
if ($email === "" || $senha === "") {
    responder(false, "Fill in all fields.", 400);
}

// Procura o cliente pelo e-mail
$stmt = $connect_db->prepare(
    "SELECT id, password FROM client WHERE email = ?"
);

$stmt->bind_param("s", $email);
$stmt->execute();

$resultado = $stmt->get_result();
$cliente = $resultado->fetch_assoc();

$stmt->close();

// Verifica se o cliente existe e se a senha está correta
// Esta comparação corresponde ao cadastro atual,
// que armazena a senha sem criptografia.
if (!$cliente || !hash_equals($cliente["password"], $senha)) {
    responder(false, "Incorrect email or password.", 401);
}

// Registra o cliente autenticado na sessão
session_regenerate_id(true);

$_SESSION["client_id"] = $cliente["id"];

// Informa que o login foi realizado
responder(true, "Login successful!");