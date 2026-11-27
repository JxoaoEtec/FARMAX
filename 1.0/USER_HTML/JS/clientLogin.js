// =========================================================
// LOGIN DE CLIENTES
// Envia os dados ao PHP sem recarregar a página.
// =========================================================

document.addEventListener("DOMContentLoaded", () => {
    const loginForm = document.getElementById("client-login-form");
    const toast = document.getElementById("toast-popup");
    const toastMessage = document.getElementById("toast-message");

    // Exibe mensagens de sucesso e erro
    function showToast(message, success = false) {
        if (!toast || !toastMessage) {
            console.error("Toast elements not found in HTML.");
            return;
        }

        toastMessage.textContent = message;

        toast.classList.remove("success", "error", "show");
        toast.classList.add(success ? "success" : "error");

        // Reinicia a animação do popup
        void toast.offsetWidth;

        toast.classList.add("show");

        console.log("Toast displayed:", message);
    }

    // Gerencia o envio do formulário
    loginForm.addEventListener("submit", async (event) => {
        event.preventDefault();

        const formData = new FormData(loginForm);

        try {
            // Envia os dados do login para o PHP
            const response = await fetch(loginForm.action, {
                method: "POST",
                body: formData
            });

            const data = await response.json();

            // Redireciona após o login bem-sucedido
            if (data.success) {
                window.location.href = "clientHome.php";
            } else {
                // Exibe a mensagem de erro retornada pelo PHP
                showToast(data.message);
            }

        } catch (error) {
            console.error("Login error:", error);

            // Exibe uma mensagem caso não seja possível conectar ao servidor
            showToast(
                "Unable to connect to the server. Please try again."
            );
        }
    });
});