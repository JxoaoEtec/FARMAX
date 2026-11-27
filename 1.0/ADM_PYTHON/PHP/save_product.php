<?php

// Importa a conexão com o banco.
require_once "connection.php";

header("Content-Type: application/json; charset=UTF-8");

// Retorna uma resposta padronizada para o Python.
function responder($sucesso, $mensagem, $codigo = 200) {
    http_response_code($codigo);

    echo json_encode([
        "success" => $sucesso,
        "message" => $mensagem
    ], JSON_UNESCAPED_UNICODE);

    exit;
}

// Aceita somente requisições POST.
if ($_SERVER["REQUEST_METHOD"] !== "POST") {
    responder(false, "Invalid request method.", 405);
}

// Recebe os dados enviados pelo Python.
$name = trim($_POST["name"] ?? "");
$description = trim($_POST["description"] ?? "");
$price = str_replace(",", ".", $_POST["price"] ?? "");
$stock = $_POST["stock"] ?? "";
$category = trim($_POST["category"] ?? "");

// Verifica se todos os campos obrigatórios foram enviados.
if (
    $name === "" ||
    $description === "" ||
    $price === "" ||
    $stock === "" ||
    $category === ""
) {
    responder(false, "All fields are required.", 400);
}

// Valida o preço e o estoque.
if (!preg_match('/^\d+(\.\d{1,2})?$/', $price)) {
    responder(false, "Invalid product price.", 400);
}

if (
    filter_var($stock, FILTER_VALIDATE_INT) === false ||
    (int)$stock < 0
) {
    responder(false, "Invalid product stock.", 400);
}

if ((float)$price < 0) {
    responder(false, "Invalid product price.", 400);
}

// Verifica se a imagem foi enviada corretamente.
if (!isset($_FILES["image"])) {
    responder(false, "Product image was not received.", 400);
}

if ($_FILES["image"]["error"] !== UPLOAD_ERR_OK) {
    responder(false, "Error receiving the product image.", 400);
}

// Limita o tamanho da imagem a 5 MB.
if ($_FILES["image"]["size"] > 5 * 1024 * 1024) {
    responder(false, "Image size must not exceed 5 MB.", 400);
}

// Verifica o formato real do arquivo.
$finfo = new finfo(FILEINFO_MIME_TYPE);

$tipo = $finfo->file(
    $_FILES["image"]["tmp_name"]
);

// Aceita somente os formatos utilizados pelo sistema.
$formatos = [
    "image/jpeg" => "jpg",
    "image/png" => "png",
    "image/webp" => "webp"
];

if (!isset($formatos[$tipo])) {
    responder(
        false,
        "Only JPG, PNG and WEBP images are allowed.",
        400
    );
}

// Confirma que o arquivo recebido é uma imagem válida.
if (
    getimagesize($_FILES["image"]["tmp_name"]) === false
) {
    responder(false, "Invalid image file.", 400);
}

// Busca a categoria pelo nome recebido do Python.
$sql = "
    SELECT id
    FROM category
    WHERE name = ?
    LIMIT 1
";

$stmt = mysqli_prepare($connect_db, $sql);

if (!$stmt) {
    responder(false, "Error preparing category query.", 500);
}

mysqli_stmt_bind_param($stmt, "s", $category);

mysqli_stmt_execute($stmt);

mysqli_stmt_bind_result($stmt, $category_id);

$categoriaEncontrada = mysqli_stmt_fetch($stmt);

mysqli_stmt_close($stmt);

if (!$categoriaEncontrada) {
    responder(false, "Selected category was not found.", 400);
}

// Localiza a pasta principal do FARMAX.
// Este arquivo está em FARMAX/ADM_PYTHON/PHP.
$raizProjeto = dirname(__DIR__, 2);

// Define a pasta compartilhada com o site do cliente.
$pasta = $raizProjeto . "/USER_HTML/IMG/products/";

// Cria a pasta caso ela ainda não exista.
if (
    !is_dir($pasta) &&
    !mkdir($pasta, 0755, true) &&
    !is_dir($pasta)
) {
    responder(false, "Could not create the image folder.", 500);
}

// Gera um nome aleatório para evitar arquivos duplicados.
try {
    $nomeImagem = bin2hex(random_bytes(16))
        . "."
        . $formatos[$tipo];

} catch (Exception $erro) {
    responder(false, "Could not generate image name.", 500);
}

// Define o caminho relativo que será armazenado no MySQL.
$caminhoImagem = "IMG/products/" . $nomeImagem;

// Salva o arquivo na pasta do site do cliente.
if (!move_uploaded_file(
    $_FILES["image"]["tmp_name"],
    $pasta . $nomeImagem
)) {
    responder(false, "Could not save the product image.", 500);
}

// Prepara o cadastro do produto.
$sql = "
    INSERT INTO product (
        name,
        description,
        price,
        image,
        stock,
        category_id,
        active
    )
    VALUES (?, ?, ?, ?, ?, ?, 1)
";

$stmt = mysqli_prepare($connect_db, $sql);

if (!$stmt) {
    unlink($pasta . $nomeImagem);

    responder(false, "Error preparing product query.", 500);
}

// Converte os valores para os tipos esperados pelo banco.
$price = (float)$price;
$stock = (int)$stock;
$category_id = (int)$category_id;

// Vincula os dados à consulta.
mysqli_stmt_bind_param(
    $stmt,
    "ssdsii",
    $name,
    $description,
    $price,
    $caminhoImagem,
    $stock,
    $category_id
);

// Executa o cadastro no banco.
if (mysqli_stmt_execute($stmt)) {

    mysqli_stmt_close($stmt);
    mysqli_close($connect_db);

    responder(
        true,
        "Product successfully registered."
    );
}

// Remove a imagem caso o cadastro no banco falhe.
mysqli_stmt_close($stmt);

if (file_exists($pasta . $nomeImagem)) {
    unlink($pasta . $nomeImagem);
}

mysqli_close($connect_db);

responder(false, "Could not register the product.", 500);