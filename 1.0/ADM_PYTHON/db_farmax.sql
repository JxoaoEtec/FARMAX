-- =====================================================================
-- 🏥 PROJETO FARMAX - SISTEMA DE GESTÃO E BANCO DE DADOS
-- =====================================================================

-- 1. Cria o banco de dados caso ele ainda não exista e seleciona para uso
CREATE DATABASE IF NOT EXISTS db_farmax;
USE db_farmax;

-- =====================================================================
-- 👤 TABELA: client (Clientes da Farmácia)
-- =====================================================================
CREATE TABLE IF NOT EXISTS client (
    id INT AUTO_INCREMENT PRIMARY KEY,         -- Identificador único do cliente
    full_name VARCHAR(100) NOT NULL,           -- Nome completo do cliente
    email VARCHAR(100) NOT NULL UNIQUE,        -- E-mail de login (único)
    password VARCHAR(255) NOT NULL,            -- Senha de acesso do cliente
    ssn VARCHAR(50) NOT NULL,                  -- CPF/SSN para validação de segurança
    full_address TEXT NOT NULL,                -- Endereço completo de entrega
    apartment VARCHAR(100)                     -- Complemento/Apartamento (opcional)
);

-- =====================================================================
-- 🛡️ TABELA: administrator (Administradores do Sistema)
-- =====================================================================
CREATE TABLE IF NOT EXISTS administrator (
    id INT AUTO_INCREMENT PRIMARY KEY,         -- Identificador único do admin
    tax_id VARCHAR(50) NOT NULL UNIQUE,        -- E-mail/Login do administrador
    password VARCHAR(255) NOT NULL,            -- Senha de acesso
    full_name VARCHAR(100) NOT NULL,           -- Nome completo do administrador
    ssn VARCHAR(50)                             -- SSN mantido para permitir a recuperação de senha
);

-- Insere o administrador padrão da aplicação
INSERT IGNORE INTO administrator (tax_id, password, full_name, ssn)
VALUES ('admin123', '123', 'João Alípio de Carvalho', '000.000.000-00');

-- =====================================================================
-- 📩 TABELA: clientRequest (Requisições de Acesso Admin - Modelo do Colega)
-- =====================================================================
-- Guarda os dados enviados pelo cliente no formulário de solicitação de admin.
-- Como tem as colunas próprias, não perde os dados se a solicitação for gerida de forma independente.
CREATE TABLE IF NOT EXISTS clientRequest (
    client_id INT PRIMARY KEY,                  -- ID do cliente (FK que aponta para a tabela client)
    full_name VARCHAR(100) NOT NULL,           -- Nome enviado na requisição
    email VARCHAR(100) NOT NULL UNIQUE,        -- E-mail enviado na requisição
    password VARCHAR(255) NOT NULL,            -- Senha atual enviada na requisição
    ssn VARCHAR(50) NOT NULL,                  -- SSN enviado na requisição

    -- Restrição de chave estrangeira ligando ao cadastro do cliente
    CONSTRAINT fk_client_request
        FOREIGN KEY (client_id)
        REFERENCES client(id)
        ON DELETE CASCADE                       -- Se o cliente for excluído, a requisição é limpa automaticamente
);

-- =====================================================================
-- 📦 TABELA: category (Categorias de Produtos)
-- =====================================================================
CREATE TABLE IF NOT EXISTS category (
    id INT AUTO_INCREMENT PRIMARY KEY,
    name VARCHAR(100) NOT NULL,
    slug VARCHAR(100) NOT NULL UNIQUE
);

INSERT IGNORE INTO category (name, slug) VALUES
('Medicines', 'medicines'),
('Personal Care', 'personal-care'),
('Beauty', 'beauty'),
('Baby', 'baby'),
('Dermocosmetics', 'dermocosmetics');

-- =====================================================================
-- 💊 TABELA: product (Catálogo de Produtos)
-- =====================================================================
CREATE TABLE IF NOT EXISTS product (
    id INT AUTO_INCREMENT PRIMARY KEY,
    name VARCHAR(150) NOT NULL,
    description TEXT,
    price DECIMAL(10,2) NOT NULL,
    image VARCHAR(255) NOT NULL,
    stock INT NOT NULL DEFAULT 0,
    category_id INT NOT NULL,
    active TINYINT(1) DEFAULT 1,

    FOREIGN KEY (category_id)
    REFERENCES category(id)
);