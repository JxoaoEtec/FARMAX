<?php

// Inicia a sessão do cliente
session_start();

// Impede o acesso sem autenticação
if (!isset($_SESSION["client_id"])) {
    header("Location: clientLogin.html");
    exit;
}
?>

<!DOCTYPE html>
<html lang="en">

<head>
    <!-- Define a codificação de caracteres -->
    <meta charset="UTF-8">

    <!-- Ajusta a página para diferentes tamanhos de tela -->
    <meta name="viewport" content="width=device-width, initial-scale=1.0">

    <!-- Título da página exibido na aba do navegador -->
    <title>Farmax Center</title>

    <!-- Chamando o arquivo CSS -->
    <link rel="stylesheet" href="CSS/clientHome.css">

    <!-- Chamando o arquivo JavaScript -->
    <script src="JS/clientHome.js" defer></script>
</head>

<body>

    <!-- Barra superior de navegação -->
    <header class="header">

        <!-- Logo da farmácia -->
        <a href="main.html" class="logo" aria-label="Farmax Home">
            <img src="IMG/clientHome/farmaxBrightLogo.png" alt="Farmax Drugstore">
        </a>

        <!-- Campo de pesquisa -->
        <form class="search-bar" role="search" action="#" method="get">
            <img src="IMG/icons/search.png" alt="" class="search-icon">

            <input type="search" name="search" placeholder="What are you looking for today?" aria-label="Search products">
        </form>

        <!-- Opções de navegação do cliente -->
        <nav class="navigation" aria-label="Main navigation">

            <!-- Acesso à conta do cliente -->
            <a href="accountInfo.php" class="navigation-item">
                <img src="IMG/clientHome/account.png" alt="">
                <span>My Account</span>
            </a>

            <!-- Acesso ao carrinho de compras -->
            <a href="#" class="navigation-item">
                <img src="IMG/clientHome/cart.png" alt="">
                <span>Cart</span>
            </a>

            <!-- Acesso aos produtos favoritos -->
            <a href="#" class="navigation-item">
                <img src="IMG/clientHome/favorites.png" alt="">
                <span>Favorites</span>
            </a>

        </nav>

    </header>

    <!-- Conteúdo principal da página -->
    <main class="main">

        <!-- Banner promocional principal -->
        <section class="banner">

            <!-- Área de textos do banner -->
            <div class="banner-content">

                <!-- Título principal da promoção -->
                <h1 class="banner-title">
                    Your health in good hands.
                </h1>

                <!-- Subtítulo da promoção -->
                <h2 class="banner-subtitle">
                    Fast delivery in up to 1 hour.
                </h2>

                <!-- Botão para visualizar as ofertas -->
                <button class="offers-button" type="button" onclick="changeScreen('offers')">
                    <span>See Offers</span>
                    <!-- <span class="offers-arrow" aria-hidden="true">⟶</span> -->
                </button>

            </div>

            <!-- Imagem promocional do banner -->
            <div class="banner-image">
                <img src="IMG/clientHome/handByhand.png" alt="Farmax promotional products">
            </div>

        </section>

        <!-- Seção de categorias populares -->
        <section class="categories">

            <!-- Título da seção -->
            <h2 class="categories-title">
                Popular Categories
            </h2>

            <!-- Lista de categorias disponíveis -->
            <div class="categories-list">

                <a href="#products-section" class="category-card" data-category="medicines">
                    <img src="IMG/clientHome/medicines.png" alt="">
                    <h3>Medicines</h3>
                </a>

                <a href="#products-section" class="category-card" data-category="personal-care">
                    <img src="IMG/clientHome/personalCare.png" alt="">
                    <h3>Personal Care</h3>
                </a>

                <a href="#products-section" class="category-card" data-category="beauty">
                    <img src="IMG/clientHome/beauty.png" alt="">
                    <h3>Beauty</h3>
                </a>

                <a href="#products-section" class="category-card" data-category="baby">
                    <img src="IMG/clientHome/baby.png" alt="">
                    <h3>Baby</h3>
                </a>

                <a href="#products-section" class="category-card" data-category="dermocosmetics">
                    <img src="IMG/clientHome/dermocosmetics.png" alt="">
                    <h3>Dermocosmetics</h3>
                </a>
            </div>

        </section>
        
        <!-- Produtos carregados do banco de dados -->
        <section class="products-section" id="products-section">

            <h2 id="products-title">
                Select a category
            </h2>

            <div class="products-list" id="products-list">

                <!-- Os produtos serão inseridos aqui pelo JavaScript -->
            </div>

        </section>

    </main>

</body>

</html>