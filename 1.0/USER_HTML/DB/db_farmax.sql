-- 1. Cria e seleciona o banco de dados
CREATE DATABASE IF NOT EXISTS db_farmax;
USE db_farmax;

-- 2. Tabela de clientes
CREATE TABLE IF NOT EXISTS client (
    id INT AUTO_INCREMENT PRIMARY KEY,
    full_name VARCHAR(100) NOT NULL,
    email VARCHAR(100) NOT NULL UNIQUE,
    password VARCHAR(255) NOT NULL,
    ssn VARCHAR(50) NOT NULL,
    full_address TEXT NOT NULL,
    apartment VARCHAR(100)
);

-- 3. Tabela de administradores
CREATE TABLE IF NOT EXISTS administrator (
    id INT AUTO_INCREMENT PRIMARY KEY,
    tax_id VARCHAR(50) NOT NULL UNIQUE,
    password VARCHAR(255) NOT NULL,
    full_name VARCHAR(100) NOT NULL
);

-- Insere o administrador padrão apenas uma vez
INSERT IGNORE INTO administrator (tax_id, password, full_name) 
VALUES ('admin123', '123', 'João Alípio de Carvalho');

-- 4. Tabela de categorias
CREATE TABLE IF NOT EXISTS category (
    id INT AUTO_INCREMENT PRIMARY KEY,
    name VARCHAR(100) NOT NULL,
    slug VARCHAR(100) NOT NULL UNIQUE
);

-- 5. Tabela de produtos (Atualizada e sincronizada com o Python)
CREATE TABLE IF NOT EXISTS product (
    id INT AUTO_INCREMENT PRIMARY KEY,
    name VARCHAR(150) NOT NULL,
    description TEXT,
    price DECIMAL(10,2) NOT NULL,
    image VARCHAR(255) NOT NULL,
    stock INT NOT NULL DEFAULT 0,
    category_id INT NOT NULL,
    active TINYINT(1) DEFAULT 1,
    FOREIGN KEY (category_id) REFERENCES category(id)
);

-- 6. Categorias padrão
INSERT IGNORE INTO category (name, slug) VALUES 
('Medicines', 'medicines'),
('Personal Care', 'personal-care'),
('Beauty', 'beauty'),
('Baby', 'baby'),
('Dermocosmetics', 'dermocosmetics');

-- 7. Requisição para Admin
CREATE TABLE IF NOT EXISTS clientRequest (
    client_id INT PRIMARY KEY,
    full_name VARCHAR(100) NOT NULL,
    email VARCHAR(100) NOT NULL UNIQUE,
    password VARCHAR(255) NOT NULL,
    ssn VARCHAR(50) NOT NULL,

    CONSTRAINT fk_client_request
        FOREIGN KEY (client_id)
        REFERENCES client(id)
);