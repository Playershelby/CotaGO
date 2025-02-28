function ShowAlerta() {
    alert("Redirecionando para a página principal...");
    startLoading();
    setTimeout(redirect, 2000); // Redirect after 2 seconds
    }

    function startLoading() {
        document.getElementById('loading').style.display = 'block';
        fetch('/process')
            .then(response => {
                if (!response.ok) throw new Error('Network response was not ok');
                return response.text();
            })
            .then(data => {
                document.getElementById('loading').style.display = 'none';
                alert(data);
            })
            .catch(error => {
                console.error('Error:', error);
                alert('Ocorreu um erro durante o processamento');
            });
    }

    function redirect() {
        window.location.href = '/';
    }

    window.onload = ShowAlerta;