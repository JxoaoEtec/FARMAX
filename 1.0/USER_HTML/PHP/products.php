<?php

// Importa a conexão com o banco de dados.
require_once __DIR__ . "/connection.php";

// Define o formato da resposta.
header("Content-Type: application/json; charset=UTF-8");

// Aceita somente requisições GET.
if ($_SERVER["REQUEST_METHOD"] !== "GET") {
    http_response_code(405);

    echo json_encode([
        "error" => "Invalid request method."
    ]);

    exit;
}

// Recebe a categoria enviada pelo JavaScript.
$category = trim($_GET["category"] ?? "");

// Verifica se a categoria foi informada.
if ($category === "") {
    http_response_code(400);

    echo json_encode([
        "error" => "Category not specified."
    ]);

    exit;
}

// Consulta os produtos ativos e disponíveis da categoria.
$sql = "
    SELECT
        p.id,
        p.name,
        p.description,
        p.price,
        p.image,
        p.stock,
        c.name AS category

    FROM product p

    INNER JOIN category c
        ON p.category_id = c.id

    WHERE c.slug = ?
      AND p.active = 1
      AND p.stock > 0

    ORDER BY p.name ASC
";

// Prepara a consulta.
$stmt = mysqli_prepare($connect_db, $sql);

// Verifica se a consulta foi preparada.
if (!$stmt) {
    http_response_code(500);

    echo json_encode([
        "error" => "Error preparing the query."
    ]);

    exit;
}

// Vincula a categoria à consulta.
mysqli_stmt_bind_param($stmt, "s", $category);

// Executa a consulta.
if (!mysqli_stmt_execute($stmt)) {
    http_response_code(500);

    echo json_encode([
        "error" => "Error executing the query."
    ]);

    mysqli_stmt_close($stmt);
    exit;
}

// Obtém os resultados.
$result = mysqli_stmt_get_result($stmt);

// Define o endereço-base da pasta USER_HTML.
$baseUrl = str_replace(
    "\\",
    "/",
    dirname(dirname($_SERVER["SCRIPT_NAME"]))
);

// Remove barras finais desnecessárias.
$baseUrl = rtrim($baseUrl, "/");

// Armazena os produtos encontrados.
$products = [];

while ($row = mysqli_fetch_assoc($result)) {

    // Obtém o caminho relativo armazenado no banco.
    $imagePath = str_replace(
        "\\",
        "/",
        $row["image"]
    );

    // Aceita somente caminhos dentro da pasta de produtos.
    if (strpos($imagePath, "IMG/products/") === 0) {

        // Codifica os nomes dos arquivos sem remover as barras.
        $parts = explode("/", $imagePath);

        $imagePath = implode(
            "/",
            array_map("rawurlencode", $parts)
        );

        // Monta a URL pública da imagem.
        $row["image"] = $baseUrl . "/" . $imagePath;

    } else {

        // Evita utilizar caminhos locais ou externos inválidos.
        $row["image"] = "";

    }

    $products[] = $row;
}

// Retorna os produtos em formato JSON.
echo json_encode(
    $products,
    JSON_UNESCAPED_UNICODE | JSON_INVALID_UTF8_SUBSTITUTE
);

// Fecha a consulta e a conexão.
mysqli_stmt_close($stmt);
mysqli_close($connect_db);
