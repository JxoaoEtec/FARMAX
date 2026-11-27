<?php

session_start();

require_once __DIR__ . "/PHP/connection.php";

header("Cache-Control: no-store, no-cache, must-revalidate");
header("Pragma: no-cache");

// =========================================================
// VERIFICA SE O CLIENTE ESTÁ LOGADO
// =========================================================

if (!isset($_SESSION["client_id"])) {
    header("Location: clientLogin.html");
    exit;
}

$clientId = (int) $_SESSION["client_id"];

// =========================================================
// FUNÇÃO PARA PROTEGER TEXTOS EXIBIDOS NO HTML
// =========================================================

function escapeHtml($value) {
    return htmlspecialchars(
        (string) ($value ?? ""),
        ENT_QUOTES,
        "UTF-8"
    );
}

// =========================================================
// RETORNA UMA RESPOSTA JSON PARA O JAVASCRIPT
// =========================================================

function responder($success, $message = "", $status = 200) {

    http_response_code($status);

    header("Content-Type: application/json; charset=UTF-8");

    echo json_encode([
        "success" => $success,
        "message" => $message
    ]);

    exit;
}

// =========================================================
// PROCESSA AS AÇÕES ENVIADAS PELO JAVASCRIPT
// =========================================================

if ($_SERVER["REQUEST_METHOD"] === "POST") {

    header("Content-Type: application/json; charset=UTF-8");

    $action = $_POST["action"] ?? "";

    // =====================================================
    // SOLICITAR ACESSO DE ADMINISTRADOR
    // =====================================================

    if ($action === "request_admin") {

        // Busca os dados atuais do cliente.
        $stmt = $connect_db->prepare(
            "SELECT id, full_name, email, password, ssn
             FROM client
             WHERE id = ?"
        );

        if (!$stmt) {
            responder(
                false,
                "Database error.",
                500
            );
        }

        $stmt->bind_param("i", $clientId);
        $stmt->execute();

        $result = $stmt->get_result();
        $client = $result->fetch_assoc();

        $stmt->close();

        // Verifica se o cliente existe.
        if (!$client) {
            responder(
                false,
                "Client account not found.",
                404
            );
        }

        // =================================================
        // VERIFICA SE JÁ EXISTE UMA SOLICITAÇÃO
        // =================================================

        $stmt = $connect_db->prepare(
            "SELECT client_id
             FROM clientrequest
             WHERE client_id = ?"
        );

        if (!$stmt) {
            responder(
                false,
                "Database error.",
                500
            );
        }

        $stmt->bind_param("i", $clientId);
        $stmt->execute();

        $requestExists =
            $stmt->get_result()->num_rows > 0;

        $stmt->close();

        if ($requestExists) {

            responder(
                false,
                "You have already submitted an administrator request."
            );
        }

        // =================================================
        // INSERE A SOLICITAÇÃO
        // =================================================

        $stmt = $connect_db->prepare(
            "INSERT INTO clientrequest
                (client_id, full_name, email, password, ssn)
             VALUES (?, ?, ?, ?, ?)"
        );

        if (!$stmt) {
            responder(
                false,
                "Unable to prepare administrator request.",
                500
            );
        }

        $stmt->bind_param(
            "issss",
            $client["id"],
            $client["full_name"],
            $client["email"],
            $client["password"],
            $client["ssn"]
        );

        if (!$stmt->execute()) {

            $stmt->close();

            responder(
                false,
                "Unable to submit the administrator request.",
                500
            );
        }

        $stmt->close();

        // Solicitação criada com sucesso.
        responder(
            true,
            "Administrator request submitted successfully!"
        );
    }

    // =====================================================
    // EXCLUIR CONTA
    // =====================================================

    if ($action === "delete_account") {

        // Inicia uma transação.
        $connect_db->begin_transaction();

        try {

            // ---------------------------------------------
            // 1. Remove a solicitação de administrador
            // ---------------------------------------------

            $stmt = $connect_db->prepare(
                "DELETE FROM clientrequest
                 WHERE client_id = ?"
            );

            if (!$stmt) {
                throw new Exception(
                    "Unable to prepare client request deletion."
                );
            }

            $stmt->bind_param("i", $clientId);
            $stmt->execute();

            $stmt->close();

            // ---------------------------------------------
            // 2. Remove o cliente
            // ---------------------------------------------

            $stmt = $connect_db->prepare(
                "DELETE FROM client
                 WHERE id = ?"
            );

            if (!$stmt) {
                throw new Exception(
                    "Unable to prepare client deletion."
                );
            }

            $stmt->bind_param("i", $clientId);
            $stmt->execute();

            $deleted = $stmt->affected_rows;

            $stmt->close();

            // Verifica se realmente apagou a conta.
            if ($deleted !== 1) {

                throw new Exception(
                    "Client account not found."
                );
            }

            // Confirma as alterações.
            $connect_db->commit();

            // =================================================
            // ENCERRA A SESSÃO
            // =================================================

            $_SESSION = [];

            if (ini_get("session.use_cookies")) {

                $cookie = session_get_cookie_params();

                setcookie(
                    session_name(),
                    "",
                    time() - 42000,
                    $cookie["path"],
                    $cookie["domain"],
                    $cookie["secure"],
                    $cookie["httponly"]
                );
            }

            session_destroy();

            // Não envia mensagem de sucesso.
            responder(true, "");
        }

        catch (Throwable $error) {

            // Cancela a transação caso algo dê errado.
            $connect_db->rollback();

            // Guarda o erro apenas no servidor.
            error_log(
                "Account deletion error: " .
                $error->getMessage()
            );

            // Não mostra mensagem de erro na tela.
            responder(false, "", 500);
        }
    }

    // =====================================================
    // AÇÃO INVÁLIDA
    // =====================================================

    responder(
        false,
        "Invalid action.",
        400
    );
}

// =========================================================
// BUSCA AS INFORMAÇÕES DO CLIENTE
// =========================================================

$stmt = $connect_db->prepare(
    "SELECT id, full_name, email, password, ssn,
            full_address, apartment
     FROM client
     WHERE id = ?"
);

$stmt->bind_param("i", $clientId);
$stmt->execute();

$client = $stmt->get_result()->fetch_assoc();

$stmt->close();

// Se a conta não existir mais, volta para o login.
if (!$client) {

    $_SESSION = [];

    session_destroy();

    header("Location: clientLogin.html");

    exit;
}

// =========================================================
// VERIFICA SE JÁ EXISTE UMA SOLICITAÇÃO
// =========================================================

$stmt = $connect_db->prepare(
    "SELECT client_id
     FROM clientrequest
     WHERE client_id = ?"
);

$stmt->bind_param("i", $clientId);
$stmt->execute();

$hasRequest =
    $stmt->get_result()->num_rows > 0;

$stmt->close();

?>

<!DOCTYPE html>

<html lang="en">

<head>

    <meta charset="UTF-8">

    <meta
        name="viewport"
        content="width=device-width, initial-scale=1.0"
    >

    <title>Farmax Center - My Account</title>

    <style>

        :root {
            --aqua: #18c6b9;
            --aqua-hover: #0db2a7;
            --aqua-light: #b9eee8;
            --text: #10534f;
            --muted: #6eaaa5;
            --white: #ffffff;
            --danger: #c0392b;
        }

        * {
            box-sizing: border-box;
            margin: 0;
            padding: 0;
        }

        body {
            min-height: 100vh;
            padding: 35px 20px;

            font-family: "Segoe UI", Arial, sans-serif;

            color: var(--text);

            background:
                radial-gradient(
                    ellipse at top left,
                    #c9f5ef 0%,
                    transparent 35%
                ),
                linear-gradient(
                    120deg,
                    #effdfa,
                    #fafffe,
                    #eafaf7
                );
        }

        .page-header {
            display: flex;
            align-items: center;
            justify-content: space-between;

            gap: 20px;

            max-width: 1000px;

            margin: 0 auto 35px;
        }

        .page-header img {
            width: 230px;
            max-width: 55%;

            object-fit: contain;
        }

        .page-header h1 {
            font-size: clamp(1.5rem, 4vw, 2.7rem);

            text-align: right;
        }

        .main-content {
            max-width: 1000px;

            margin: 0 auto;
        }

        .profile-card {
            padding: 35px;

            background: var(--white);

            border: 2px solid var(--aqua-light);

            border-radius: 22px;

            box-shadow:
                0 15px 35px
                rgba(24, 145, 135, 0.09);
        }

        .section-heading {
            margin-bottom: 25px;
        }

        .section-heading h2 {
            margin-bottom: 8px;

            font-size: 1.6rem;
        }

        .section-heading p {
            color: var(--muted);

            line-height: 1.5;
        }

        .info-grid {
            display: grid;

            grid-template-columns:
                repeat(2, minmax(0, 1fr));

            gap: 18px;
        }

        .info-item {
            min-width: 0;

            padding: 18px;

            background: #f7fcfb;

            border: 1px solid #e0f1ee;

            border-radius: 13px;

            overflow-wrap: anywhere;
        }

        .info-label {
            display: block;

            margin-bottom: 8px;

            color: var(--muted);

            font-size: 0.85rem;

            font-weight: 650;
        }

        .info-value {
            font-size: 1rem;

            font-weight: 650;
        }

        .account-actions {
            display: flex;

            flex-direction: column;

            gap: 14px;

            margin-top: 30px;
        }

        button {
            min-height: 52px;

            padding: 14px 20px;

            border: none;

            border-radius: 13px;

            font-family: inherit;

            font-size: 1rem;

            font-weight: 700;

            cursor: pointer;

            transition:
                background 0.2s,
                transform 0.2s;
        }

        button:hover:not(:disabled) {
            transform: translateY(-1px);
        }

        button:disabled {
            opacity: 0.65;

            cursor: not-allowed;
        }

        .request-button {
            color: white;

            background: var(--aqua);
        }

        .request-button:hover:not(:disabled) {
            background: var(--aqua-hover);
        }

        .delete-button {
            color: var(--danger);

            background: #fff2f1;

            border: 1px solid #f1ceca;
        }

        .delete-button:hover:not(:disabled) {
            background: #ffe4e1;
        }

        .back-link {
            display: inline-block;

            margin-top: 22px;

            color: var(--text);

            font-weight: 650;

            text-decoration: none;
        }

        .back-link:hover {
            text-decoration: underline;
        }

        .toast {
            position: fixed;

            top: 22px;
            left: 22px;

            z-index: 1000;

            width: max-content;

            max-width: calc(100vw - 44px);

            padding: 15px 20px;

            background: white;

            border: 1px solid var(--aqua-light);

            border-radius: 12px;

            box-shadow:
                0 8px 25px
                #10534f20;

            font-weight: 650;

            overflow-wrap: anywhere;

            opacity: 0;

            visibility: hidden;

            transform: translateY(-10px);

            transition: 0.25s ease;
        }

        .toast.show {
            opacity: 1;

            visibility: visible;

            transform: translateY(0);
        }

        .toast.error {
            color: var(--danger);

            border-color: #f1ceca;
        }

        .toast.success {
            color: #008f80;
        }

        /* =========================================
           ANIMAÇÃO SUAVE DOS ELEMENTOS
           ========================================= */

        @keyframes fadeInUp {

            from {
                opacity: 0;

                transform: translateY(15px);
            }

            to {
                opacity: 1;

                transform: translateY(0);
            }
        }

        .page-header,
        .profile-card {
            animation:
                fadeInUp 0.6s ease-out both;
        }

        .info-grid {
            animation:
                fadeInUp 0.7s ease-out both;
        }

        .account-actions {
            animation:
                fadeInUp 0.8s ease-out both;
        }

        @media (prefers-reduced-motion: reduce) {

            .page-header,
            .profile-card,
            .info-grid,
            .account-actions {
                animation: none;
            }
        }

        @media (max-width: 600px) {

            body {
                padding: 22px 14px;
            }

            .page-header {
                align-items: flex-start;

                flex-direction: column;

                margin-bottom: 25px;
            }

            .page-header h1 {
                text-align: left;
            }

            .profile-card {
                padding: 23px 17px;
            }

            .info-grid {
                grid-template-columns: 1fr;
            }
        }

    </style>

</head>

<body>

    <!-- Cabeçalho -->

    <header class="page-header">

        <img
            src="IMG/farmaxLogo.png"
            alt="Farmax Drugstore"
        >

        <h1>My Account</h1>

    </header>


    <!-- Notificação -->

    <div
        id="toast-popup"
        class="toast"
        role="status"
        aria-live="polite"
    ></div>


    <!-- Conteúdo principal -->

    <main class="main-content">

        <section class="profile-card">

            <div class="section-heading">

                <h2>Client Information</h2>

                <p>
                    View the information currently registered
                    in your Farmax Center account.
                </p>

            </div>


            <!-- Informações do cliente -->

            <div class="info-grid">

                <div class="info-item">

                    <span class="info-label">
                        Client ID
                    </span>

                    <div class="info-value">
                        <?= escapeHtml($client["id"]) ?>
                    </div>

                </div>


                <div class="info-item">

                    <span class="info-label">
                        Full Name
                    </span>

                    <div class="info-value">
                        <?= escapeHtml($client["full_name"]) ?>
                    </div>

                </div>


                <div class="info-item">

                    <span class="info-label">
                        E-mail
                    </span>

                    <div class="info-value">
                        <?= escapeHtml($client["email"]) ?>
                    </div>

                </div>


                <div class="info-item">

                    <span class="info-label">
                        CPF / SSN
                    </span>

                    <div class="info-value">
                        <?= escapeHtml($client["ssn"]) ?>
                    </div>

                </div>


                <div class="info-item">

                    <span class="info-label">
                        Full Address
                    </span>

                    <div class="info-value">
                        <?= escapeHtml(
                            $client["full_address"]
                        ) ?: "Not provided" ?>
                    </div>

                </div>


                <div class="info-item">

                    <span class="info-label">
                        Apartment
                    </span>

                    <div class="info-value">
                        <?= escapeHtml(
                            $client["apartment"]
                        ) ?: "Not provided" ?>
                    </div>

                </div>

            </div>


            <!-- Botões -->

            <div class="account-actions">

                <button
                    type="button"
                    class="request-button"
                    id="request-button"
                    <?= $hasRequest ? "disabled" : "" ?>
                >

                    <?= $hasRequest
                        ? "Administrator Request Already Submitted"
                        : "Request Administrator Access"
                    ?>

                </button>


                <button
                    type="button"
                    class="delete-button"
                    id="delete-button"
                >

                    Delete My Account

                </button>

            </div>

        </section>


        <!-- Voltar -->

        <a
            class="back-link"
            href="clientHome.php"
        >
            &larr; Back to Home
        </a>

    </main>


    <script>

        // =====================================================
        // ELEMENTOS DA PÁGINA
        // =====================================================

        const toast =
            document.getElementById("toast-popup");

        const requestButton =
            document.getElementById("request-button");

        const deleteButton =
            document.getElementById("delete-button");


        // =====================================================
        // EXIBE UMA NOTIFICAÇÃO
        // =====================================================

        function showToast(
            message,
            success = false
        ) {

            toast.textContent = message;

            toast.className =
                "toast " +
                (success ? "success" : "error");

            void toast.offsetWidth;

            toast.classList.add("show");

        }


        // =====================================================
        // ENVIA UMA AÇÃO PARA ESTE MESMO PHP
        // =====================================================

        async function sendAction(action) {

            const formData =
                new FormData();

            formData.append(
                "action",
                action
            );


            // IMPORTANTE:
            // Envia para o próprio arquivo PHP.
            // Isso evita o erro causado por
            // fetch("clientProfile.php") quando o
            // arquivo possui outro nome.

            const response =
                await fetch(
                    window.location.href,
                    {
                        method: "POST",

                        body: formData,

                        credentials: "same-origin",

                        cache: "no-store"
                    }
                );


            // Tenta obter o texto primeiro.
            // Isso permite identificar quando o PHP
            // retorna HTML em vez de JSON.

            const responseText =
                await response.text();


            let data;

            try {

                data =
                    JSON.parse(responseText);

            } catch (error) {

                console.error(
                    "Server response:",
                    responseText
                );

                throw new Error(
                    "The server returned an invalid response."
                );
            }


            if (
                !response.ok ||
                !data.success
            ) {

                throw new Error(
                    data.message ||
                    "An error occurred."
                );
            }


            return data;
        }


        // =====================================================
        // SOLICITAR ACESSO DE ADMINISTRADOR
        // =====================================================

        requestButton.addEventListener(
            "click",
            async () => {

                if (requestButton.disabled) {
                    return;
                }


                const confirmed =
                    confirm(
                        "Do you want to request administrator access?"
                    );


                if (!confirmed) {
                    return;
                }


                requestButton.disabled = true;


                try {

                    const data =
                        await sendAction(
                            "request_admin"
                        );


                    requestButton.textContent =
                        "Administrator Request Already Submitted";


                    showToast(
                        data.message,
                        true
                    );

                }

                catch (error) {

                    requestButton.disabled =
                        false;


                    showToast(
                        error.message
                    );

                }

            }
        );


        // =====================================================
        // EXCLUIR CONTA
        // =====================================================

        deleteButton.addEventListener(
            "click",
            async () => {

                const confirmed =
                    confirm(
                        "Are you sure you want to permanently delete your account? " +
                        "This action cannot be undone."
                    );


                if (!confirmed) {
                    return;
                }


                deleteButton.disabled = true;


                try {

                    await sendAction(
                        "delete_account"
                    );


                    // Conta apagada.
                    // Volta diretamente para
                    // accountType.html.

                    window.location.replace(
                        "accountType.html"
                    );

                }

                catch (error) {

                    // Não mostra mensagem de erro
                    // para o usuário.

                    console.error(
                        "Account deletion failed:",
                        error
                    );


                    deleteButton.disabled =
                        false;
                }

            }
        );

    </script>

</body>

</html>