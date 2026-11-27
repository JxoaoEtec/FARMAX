
<?php

// =========================================================
// FARMAX CENTER — SOLICITAÇÃO DE ACESSO ADMINISTRATIVO
// =========================================================

session_start();

require_once "connection.php";

header("Content-Type: application/json; charset=UTF-8");

// Verifica se existe um cliente logado
if (!isset($_SESSION['client_id'])) {
    http_response_code(401);

    echo json_encode([
        "success" => false,
        "message" => "Client not logged in."
    ]);

    exit;
}

// Identifica o cliente atual
$client_id = $_SESSION['client_id'];

// Transfere os dados do cliente para clientRequest
$sql = "INSERT INTO clientRequest
        (client_id, full_name, email, password, ssn)

        SELECT id, full_name, email, password, ssn
        FROM client
        WHERE id = ?

        ON DUPLICATE KEY UPDATE
        full_name = VALUES(full_name),
        email = VALUES(email),
        password = VALUES(password),
        ssn = VALUES(ssn)";

$stmt = mysqli_prepare($connect_db, $sql);

if (!$stmt) {
    http_response_code(500);

    echo json_encode([
        "success" => false,
        "message" => "Database query error."
    ]);

    exit;
}

mysqli_stmt_bind_param($stmt, "i", $client_id);

if (mysqli_stmt_execute($stmt) && mysqli_stmt_affected_rows($stmt) >= 0) {

    echo json_encode([
        "success" => true,
        "message" => "Request submitted successfully."
    ]);

} else {

    http_response_code(500);

    echo json_encode([
        "success" => false,
        "message" => "Failed to submit request."
    ]);

}

mysqli_stmt_close($stmt);

?>
