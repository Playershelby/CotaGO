function ShowAlerta() {
    startLoading();
}

function startLoading() {
    // Exibe o indicador de carregamento
    const loadingElement = document.getElementById('loading');
    loadingElement.style.display = 'block';
    
    fetch('/user/process')
        .then(response => {
            // Verifica se a resposta foi bem-sucedida (status 200-299)
            if (!response.ok) {
                throw new Error(`Erro HTTP! status: ${response.status}`);
            }
            return response.json(); // Converte a resposta para JSON
        })
        .then(data => {
            // Oculta o indicador de carregamento
            loadingElement.style.display = 'none';
            
            // Exibe mensagem de sucesso (se a função existir)
            if (typeof showMessage === 'function') {
                showMessage(data.message || 'Processamento concluído!', 'success');
            }
            
            // Redireciona após 3 segundos para dar tempo de ver a mensagem
            setTimeout(redirect, 3000);
        })
        .catch(error => {
            console.error('Error:', error);
            loadingElement.style.display = 'none';
            
            // Exibe mensagem de erro (se a função existir)
            if (typeof showMessage === 'function') {
                showMessage('Ocorreu um erro durante o processamento.', 'error');
            }
        });
}

function redirect() {
    window.location.href = '/';
}

window.onload = ShowAlerta;