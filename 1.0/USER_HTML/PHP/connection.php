<?php

// Dados da conexão
$server = "localhost";
$user = "root";
$password = "";
$bank = "db_farmax";

// Conecta ao banco de dados
$connect_db = mysqli_connect($server, $user, $password, $bank);

// Verifica a conexão
if (!$connect_db) {
    die("Connection error: " . mysqli_connect_error());}

// Define a codificação
mysqli_set_charset($connect_db, "utf8mb4");