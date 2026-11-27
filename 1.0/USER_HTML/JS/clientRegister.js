/* =========================================================
   CADASTRO DE CLIENTE
   Mantém a página sem recarregá-la
   ========================================================= */

document.addEventListener("DOMContentLoaded", () => {
    const registerForm = document.getElementById(
        "client-register-form"
    );

    const toast = document.getElementById("toast-popup");
    const toastMessage = document.getElementById("toast-message");

    // Exibe mensagens de sucesso e erro
    function showToast(message, success = false) {

        toastMessage.textContent = message;

        toast.classList.remove("success", "error");
        toast.classList.add(
            success ? "success" : "error"
        );

            // Exibe o toast com a animação
            toast.classList.add("show");
    }

    // Gerencia o formulário de cadastro
    registerForm.addEventListener("submit", async (event) => {

        // Impede que o navegador mude de página
        event.preventDefault();

        const formData = new FormData(registerForm);

        try {
            // Envia os dados do cadastro para o PHP
            const response = await fetch(
                registerForm.action,
                {
                    method: "POST",
                    body: formData
                }
            );

            const data = await response.json();

            // Exibe a resposta do PHP
            showToast(data.message, data.success);

            // Limpa o formulário somente após um cadastro bem-sucedido
            if (data.success) {
                registerForm.reset();
            }

        } catch (error) {
            console.error("Erro no cadastro:", error);

            showToast(
                "Não foi possível conectar ao servidor. Tente novamente."
            );
        }
    });

});

// Abre a janela dos termos
const modal = document.getElementById("terms-modal");

document.getElementById("open-terms").addEventListener("click", function(event) {
    event.preventDefault();
    modal.style.display = "flex";
});

// Fecha a janela
document.getElementById("close-terms").addEventListener("click", function() {
    modal.style.display = "none";
});

// Fecha a janela ao clicar fora da caixa
modal.addEventListener("click", function(event) {
    if (event.target === modal) {
        modal.style.display = "none";
    }
});