// ==========================================
// Funções Comuns Globais
// ==========================================

/**
 * Sistema Global de Som para Notificações Flash
 */
document.addEventListener('DOMContentLoaded', function () {
    const hasFlashMessage = document.querySelector('.flash-container');
    if (hasFlashMessage) {
        try {
            const audioCtx = new (window.AudioContext || window.webkitAudioContext)();
            const osc = audioCtx.createOscillator();
            const gainNode = audioCtx.createGain();
            
            osc.type = 'sine';
            osc.frequency.setValueAtTime(800, audioCtx.currentTime);
            osc.frequency.exponentialRampToValueAtTime(1200, audioCtx.currentTime + 0.1);
            
            gainNode.gain.setValueAtTime(0, audioCtx.currentTime);
            gainNode.gain.linearRampToValueAtTime(0.4, audioCtx.currentTime + 0.05);
            gainNode.gain.exponentialRampToValueAtTime(0.001, audioCtx.currentTime + 0.6);
            
            osc.connect(gainNode);
            gainNode.connect(audioCtx.destination);
            
            osc.start();
            osc.stop(audioCtx.currentTime + 0.6);
        } catch (e) {
            console.log('Notificação silenciosa (interaja mais com a tela para habilitar autoplay na sessão)');
        }
    }
});

/**
 * Sistema Global de Toast Notifications
 */
function showToast(type, title, message) {
    const container = document.getElementById('toast-container');
    if (!container) return;

    const icons = {
        'new-quote': 'fas fa-bell',
        'completed': 'fas fa-check-double',
        'accepted': 'fas fa-handshake',
        'cancelled': 'fas fa-exclamation-triangle'
    };

    const toast = document.createElement('div');
    toast.className = `toast toast-${type}`;
    toast.style.position = 'relative';
    toast.innerHTML = `
        <div class="toast-icon">
            <i class="${icons[type] || 'fas fa-info-circle'}"></i>
        </div>
        <div class="toast-body">
            <div class="toast-title">${title}</div>
            <p class="toast-message">${message}</p>
        </div>
        <div class="toast-progress">
            <div class="toast-progress-bar"></div>
        </div>
    `;

    // Click to dismiss early
    toast.addEventListener('click', () => {
        toast.style.animation = 'slideOutRight 0.3s ease-in-out forwards';
        setTimeout(() => toast.remove(), 300);
    });

    container.appendChild(toast);

    // Auto-dismiss after 5 seconds
    setTimeout(() => {
        if (toast.parentNode) {
            toast.style.animation = 'slideOutRight 0.3s ease-in-out forwards';
            setTimeout(() => toast.remove(), 300);
        }
    }, 5000);
}

/**
 * Alterna a visibilidade genérica de campo de senha
 */
function toggleVisibility(inputId, iconElement) {
    const input = document.getElementById(inputId);
    if (!input) return;

    if (input.type === 'password') {
        input.type = 'text';
        iconElement.classList.remove('fa-eye');
        iconElement.classList.add('fa-eye-slash');
    } else {
        input.type = 'password';
        iconElement.classList.remove('fa-eye-slash');
        iconElement.classList.add('fa-eye');
    }
}

/**
 * Função auxiliar para mostrar mensagens (compatibilidade com redirect)
 */
function showMessage(message, type) {
    console.log(`[${type.toUpperCase()}] ${message}`);
    // Poderia integrar com showToast se necessário
}

/**
 * Função para guardar o dashboard atual no localStorage
 */
function saveDashboardLocation(location) {
    localStorage.setItem('last_dashboard', location);
}

/**
 * Função para obter o dashboard salvo
 */
function getDashboardLocation() {
    return localStorage.getItem('last_dashboard') || '';
}

/**
 * Função para determinar qual dashboard abrir baseado no histórico
 */
function getDestinationDashboard() {
    const lastDashboard = getDashboardLocation();
    
    if (lastDashboard.includes('dashagencia')) {
        return '/user/dashagencia';
    } else if (lastDashboard.includes('dashboard')) {
        return '/user/dashboard';
    }
    
    return '/user/dashboard';
}

/**
 * Salva localização quando redirecionando para dashboard da agência
 */
function abrirRelatorios(e) {
    e.preventDefault();
    const btn = e.currentTarget;
    btn.style.transform = 'scale(0.95)';
    saveDashboardLocation('dashagencia');
    setTimeout(() => {
        btn.style.transform = 'translateY(-2px)';
        window.location.href = '/user/relatorios_agencia';
    }, 150);
}

/**
 * Salva localização quando redirecionando para relatorio do cotador
 */
function abrirRelatoriosCotador(e) {
    e.preventDefault();
    const btn = e.currentTarget;
    btn.style.transform = 'scale(0.95)';
    saveDashboardLocation('dashboard');
    setTimeout(() => {
        btn.style.transform = 'translateY(-2px)';
        window.location.href = '/user/relatorio_cotador';
    }, 150);
}

/**
 * Verifica modo (agência vs cotador) ao abrir configurações
 */
document.addEventListener('DOMContentLoaded', function () {
    const btnBack = document.getElementById('btn-back');
    if (btnBack) {
        const lastDashboard = getDashboardLocation();
        let destino = '/user/settings';

        if (lastDashboard.includes('dashagencia')) {
            destino = '/user/dashagencia';
        } else if (lastDashboard.includes('dashboard')) {
            destino = '/user/dashboard';
        }

        btnBack.addEventListener('click', function (e) {
            e.preventDefault();
            window.location.href = destino;
        });
    }

    // Alterna visibilidade de seções baseado no último dashboard
    const lastDashboard = getDashboardLocation();
    const btnAgencia = document.querySelector('.funcionalidades-header:not(.cotador)');
    const btnCotador = document.querySelector('.funcionalidades-header.cotador');

    if (lastDashboard.includes('dashagencia')) {
        if (btnAgencia) btnAgencia.style.display = 'block';
        if (btnCotador) btnCotador.style.display = 'none';
    } else {
        if (btnAgencia) btnAgencia.style.display = 'none';
        if (btnCotador) btnCotador.style.display = 'block';
    }
});
