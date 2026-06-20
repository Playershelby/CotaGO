    // Função para fechar mensagem flash manualmente
    function closeFlash(element) {
        const container = element.closest('.flash-container');
        if (container) {
            container.style.display = 'none';
        }
    }

    // Fechar automaticamente após 3 segundos
    setTimeout(function () {
        let flashContainers = document.querySelectorAll('.flash-container');
        flashContainers.forEach(function (container) {
            container.style.display = 'none';
        });
    }, 3000);

    // Alternativa: Fechar mensagens individuais
    setTimeout(function () {
        let flashMessages = document.querySelectorAll('.flash-message');
        flashMessages.forEach(function (message) {
            message.style.display = 'none';
        });
    }, 3000);

    // Funções para Modais de Alerta e Confirmação Personalizados
    function customConfirm(message, title = "Atenção") {
        return new Promise((resolve) => {
            const modal = document.createElement('div');
            // Inline styles to guarantee layout and prevent Tailwind JIT missing classes
            modal.style.position = 'fixed';
            modal.style.top = '0';
            modal.style.left = '0';
            modal.style.width = '100%';
            modal.style.height = '100%';
            modal.style.zIndex = '9999';
            modal.style.display = 'flex';
            modal.style.alignItems = 'center';
            modal.style.justifyContent = 'center';
            modal.style.padding = '1rem';
            modal.style.opacity = '0';
            modal.style.transition = 'opacity 0.3s ease';

            modal.innerHTML = `
                <div style="position: absolute; top: 0; left: 0; width: 100%; height: 100%; background: rgba(0,0,0,0.6); backdrop-filter: blur(8px); -webkit-backdrop-filter: blur(8px);"></div>
                <div style="position: relative; z-index: 10; background: rgba(255,255,255,0.05); backdrop-filter: blur(24px); -webkit-backdrop-filter: blur(24px); border: 1px solid rgba(255,255,255,0.2); padding: 1.5rem; border-radius: 1.5rem; box-shadow: 0 8px 32px rgba(31,38,135,0.37); max-width: 400px; width: 100%; text-align: center; transform: scale(0.95); transition: transform 0.3s ease;">
                    <h3 style="font-size: 1.25rem; font-weight: bold; color: white; margin-bottom: 0.5rem; font-family: 'Poppins', sans-serif;">${title}</h3>
                    <p style="color: #cbd5e1; margin-bottom: 1.5rem; font-family: 'Poppins', sans-serif;">${message}</p>
                    <div style="display: flex; justify-content: center; gap: 1rem;">
                        <button id="btn-cancel" class="btn-recusar">
                            <i class="fas fa-times"></i> Cancelar
                        </button>
                        <button id="btn-confirm" class="btn-aceitar">
                            <i class="fas fa-check"></i> Confirmar
                        </button>
                    </div>
                </div>
            `;

            document.body.appendChild(modal);

            requestAnimationFrame(() => {
                modal.style.opacity = '1';
                modal.children[1].style.transform = 'scale(1)';
            });

            const close = (result) => {
                modal.style.opacity = '0';
                modal.children[1].style.transform = 'scale(0.95)';
                setTimeout(() => modal.remove(), 300);
                resolve(result);
            };

            modal.querySelector('#btn-cancel').onclick = () => close(false);
            modal.querySelector('#btn-confirm').onclick = () => close(true);
        });
    }

    function customAlert(message, title = "Aviso") {
        return new Promise((resolve) => {
            const modal = document.createElement('div');
            // Inline styles to guarantee layout and prevent Tailwind JIT missing classes
            modal.style.position = 'fixed';
            modal.style.top = '0';
            modal.style.left = '0';
            modal.style.width = '100%';
            modal.style.height = '100%';
            modal.style.zIndex = '9999';
            modal.style.display = 'flex';
            modal.style.alignItems = 'center';
            modal.style.justifyContent = 'center';
            modal.style.padding = '1rem';
            modal.style.opacity = '0';
            modal.style.transition = 'opacity 0.3s ease';

            modal.innerHTML = `
                <div style="position: absolute; top: 0; left: 0; width: 100%; height: 100%; background: rgba(0,0,0,0.6); backdrop-filter: blur(8px); -webkit-backdrop-filter: blur(8px);"></div>
                <div style="position: relative; z-index: 10; background: rgba(255,255,255,0.05); backdrop-filter: blur(24px); -webkit-backdrop-filter: blur(24px); border: 1px solid rgba(255,255,255,0.2); padding: 1.5rem; border-radius: 1.5rem; box-shadow: 0 8px 32px rgba(31,38,135,0.37); max-width: 400px; width: 100%; text-align: center; transform: scale(0.95); transition: transform 0.3s ease;">
                    <h3 style="font-size: 1.25rem; font-weight: bold; color: white; margin-bottom: 0.5rem; font-family: 'Poppins', sans-serif;">${title}</h3>
                    <p style="color: #cbd5e1; margin-bottom: 1.5rem; font-family: 'Poppins', sans-serif;">${message}</p>
                    <div style="display: flex; justify-content: center;">
                        <button id="btn-ok" class="btn-aceitar">
                            <i class="fas fa-check"></i> OK
                        </button>
                    </div>
                </div>
            `;

            document.body.appendChild(modal);

            requestAnimationFrame(() => {
                modal.style.opacity = '1';
                modal.children[1].style.transform = 'scale(1)';
            });

            const close = () => {
                modal.style.opacity = '0';
                modal.children[1].style.transform = 'scale(0.95)';
                setTimeout(() => modal.remove(), 300);
                resolve();
            };

            modal.querySelector('#btn-ok').onclick = close;
        });
    }

    // Funções para o Modal de Cotação (Glassmorphism)
    function openQuoteModal(id) {
        const modal = document.getElementById('modal-' + id);
        const backdrop = document.getElementById('modal-backdrop-' + id);
        const content = document.getElementById('modal-content-' + id);

        if (modal) {
            // Remove hidden
            modal.classList.remove('hidden');
            if (backdrop) backdrop.classList.remove('hidden');

            // Força um reflow para a transição funcionar
            void modal.offsetWidth;

            // Adiciona classes para mostrar e animar
            modal.classList.remove('opacity-0');
            modal.classList.add('opacity-100');
            if (backdrop) {
                backdrop.classList.remove('opacity-0');
                backdrop.classList.add('opacity-100');
            }

            if (content) {
                content.classList.remove('scale-95');
                content.classList.add('scale-100');
            }

            // Impede rolagem do body principal, mas permite scroll do modal
            document.body.style.overflow = 'hidden';
            modal.style.overflowY = 'auto'; // Garante que o prorpio modal role caso seja muito grande
        }
    }

    async function closeQuoteModal(id) {
        const modal = document.getElementById('modal-' + id);
        const backdrop = document.getElementById('modal-backdrop-' + id);
        const content = document.getElementById('modal-content-' + id);

        if (modal) {
            // Se a cotação foi aceita e o cotador está fechando sem enviar,
            // perguntar se quer desistir (devolver para outros cotadores)
            if (modal.dataset.accepted === 'true') {
                const confirmed = await customConfirm('Você aceitou esta cotação. Deseja desistir e devolvê-la para outros cotadores?');
                if (confirmed) {
                    cancelarCotacaoAceita(id);
                    return;
                } else {
                    return; // Mantém o modal aberto
                }
            }

            // Remove classes de visualização
            modal.classList.remove('opacity-100');
            modal.classList.add('opacity-0');
            if (backdrop) {
                backdrop.classList.remove('opacity-100');
                backdrop.classList.add('opacity-0');
            }

            if (content) {
                content.classList.remove('scale-100');
                content.classList.add('scale-95');
            }

            // Espera a transição terminar antes de ocultar
            setTimeout(() => {
                modal.classList.add('hidden');
                if (backdrop) backdrop.classList.add('hidden');
                document.body.style.overflow = '';
            }, 300);
        }
    }

    function openUploadModal(id) {
        // Valida apenas o campo de valor base antes de abrir o modal
        const valorInput = document.querySelector('#form-quote-' + id + ' input[name="valor_base"]');
        if (valorInput && !valorInput.reportValidity()) return;

        const modal = document.getElementById('modal-upload-' + id);
        const content = document.getElementById('modal-upload-content-' + id);
        if (modal) {
            modal.classList.remove('hidden');
            void modal.offsetWidth;
            modal.classList.remove('opacity-0');
            modal.classList.add('opacity-100');
            if (content) {
                content.classList.remove('scale-95');
                content.classList.add('scale-100');
            }
        }
    }

    function closeUploadModal(id) {
        const modal = document.getElementById('modal-upload-' + id);
        const content = document.getElementById('modal-upload-content-' + id);
        if (modal) {
            modal.classList.remove('opacity-100');
            modal.classList.add('opacity-0');
            if (content) {
                content.classList.remove('scale-100');
                content.classList.add('scale-95');
            }
            setTimeout(() => {
                modal.classList.add('hidden');
            }, 300);
        }
    }

    //Menu Dropdown
    document.addEventListener('DOMContentLoaded', function () {
        localStorage.setItem('last_dashboard', window.location.href);
        const icon = document.getElementById('icon_down');
        const linksNav = document.querySelector('.links-nav');

        icon.addEventListener('click', function () {
            // Alterna a visibilidade do menu
            const isVisible = linksNav.classList.contains('visible');

            if (isVisible) {
                // Se está visível, oculta
                linksNav.classList.remove('visible');
                linksNav.style.display = 'none';
                icon.classList.remove('bi-caret-up-square');
                icon.classList.add('bi-caret-down-square');
            } else {
                // Se está oculto, exibe
                linksNav.classList.add('visible');
                linksNav.style.display = 'block';
                icon.classList.remove('bi-caret-down-square');
                icon.classList.add('bi-caret-up-square');
            }
        });
        // Fechar o menu ao clicar fora dele
        document.addEventListener('click', function (event) {
            if (!icon.contains(event.target) && !linksNav.contains(event.target) && linksNav.classList.contains('visible')) {
                linksNav.classList.remove('visible');
                linksNav.style.display = 'none';
                icon.classList.remove('bi-caret-up-square');
                icon.classList.add('bi-caret-down-square');
            }
        });

        // Prevenir que o clique no menu feche o próprio menu
        linksNav.addEventListener('click', function (event) {
            event.stopPropagation();
        });
    });

    // ==========================================
    // Aceitar / Recusar Cotação (SPA)
    // ==========================================
    function removerCardComAnimacao(cotacaoId) {
        const card = document.getElementById('card-' + cotacaoId);
        if (card) {
            card.style.transition = 'opacity 0.4s ease, transform 0.4s ease, max-height 0.5s ease 0.2s';
            card.style.opacity = '0';
            card.style.transform = 'translateX(60px)';
            card.style.maxHeight = card.scrollHeight + 'px';
            // Force reflow
            void card.offsetWidth;
            card.style.maxHeight = '0';
            card.style.overflow = 'hidden';
            card.style.paddingTop = '0';
            card.style.paddingBottom = '0';
            card.style.borderWidth = '0';
            setTimeout(() => card.remove(), 600);
        }
        // Remove associated modals
        const modal = document.getElementById('modal-' + cotacaoId);
        if (modal) modal.remove();
        const uploadModal = document.getElementById('modal-upload-' + cotacaoId);
        if (uploadModal) uploadModal.remove();

        // Update counter after animation
        setTimeout(atualizarContador, 650);
    }

    function atualizarContador() {
        const inboxList = document.getElementById('inbox-list');
        const cards = inboxList ? inboxList.querySelectorAll('[id^="card-"]') : [];
        const counterSpan = document.querySelector('#inbox-cotacoes .badge-novas');
        if (counterSpan) {
            if (cards.length > 0) {
                counterSpan.textContent = cards.length + ' Novas';
            } else {
                counterSpan.remove();
            }
        }
        // Show empty state if no cards left
        if (cards.length === 0 && inboxList) {
            const container = inboxList.parentElement;
            container.innerHTML = `
                <div class="p-16 text-center flex flex-col items-center justify-center">
                    <div class="w-24 h-24 bg-gray-900 rounded-full flex items-center justify-center mb-6 border border-gray-800 shadow-inner">
                        <i class="fas fa-inbox text-5xl text-gray-700"></i>
                    </div>
                    <h3 class="text-xl font-bold text-white mb-2">Caixa de entrada vazia</h3>
                    <p class="text-silver-400">Nenhuma solicitação de cotação pendente no momento.</p>
                    <p class="text-silver-500 text-sm mt-2">Quando uma agência solicitar cotações, elas aparecerão aqui.</p>
                </div>`;
        }
    }

    async function desistirCotacao(id) {
        const confirmed = await customConfirm('Deseja desistir dessa cotação e devolvê-la para os outros cotadores? Você perderá 1 de XP.');
        if (confirmed) {
            cancelarCotacaoAceita(id);
        }
    }

    function cancelarCotacaoAceita(id) {
        fetch('/user/cancelar_cotacao_aceita/' + id, { method: 'POST' })
            .then(res => res.json())
            .then(data => {
                if (data.success) {
                    // Atualiza e anima a barra de XP
                    if (data.new_xp !== undefined) {
                        const fill = document.getElementById('xp-bar-fill');
                        if (fill) {
                            fill.classList.add('cutting');
                            setTimeout(() => {
                                const xpContainer = document.getElementById('xp-container');
                                if (xpContainer) {
                                    xpContainer.style.setProperty('--progress', (data.new_xp % 100) + '%');

                                    const xpText = document.getElementById('xp-text');
                                    if (xpText) xpText.innerHTML = `<span>${data.new_xp % 100}</span> / 100 XP para o nível ${data.new_level + 1}`;

                                    const xpTotalText = document.getElementById('xp-total-text');
                                    if (xpTotalText) xpTotalText.textContent = `${data.new_xp} XP Total`;

                                    const xpLevelText = document.getElementById('xp-level-text');
                                    if (xpLevelText) xpLevelText.textContent = `Nível ${data.new_level}`;

                                    const headerSpans = xpContainer.querySelectorAll('.flex.justify-between.items-center span');
                                    if (headerSpans.length >= 2) {
                                        headerSpans[0].innerText = `NÍVEL ${data.new_level}`;
                                        headerSpans[1].innerText = `${data.new_xp} XP Total`;
                                    }
                                    const levelText = document.getElementById('LevelText');
                                    if (levelText) levelText.innerText = `Nível ${data.new_level}`;
                                    else if (perfilLevel) perfilLevel.innerText = `Nível ${data.new_level}`;
                                }
                                setTimeout(() => fill.classList.remove('cutting'), 500);
                            }, 300);
                        }
                    }

                    // Fechar o modal sem perguntar novamente
                    const modal = document.getElementById('modal-' + id);
                    if (modal) {
                        modal.dataset.accepted = ''; // limpa flag
                        modal.classList.remove('opacity-100');
                        modal.classList.add('opacity-0');
                        const backdrop = document.getElementById('modal-backdrop-' + id);
                        if (backdrop) {
                            backdrop.classList.remove('opacity-100');
                            backdrop.classList.add('opacity-0');
                        }
                        const content = document.getElementById('modal-content-' + id);
                        if (content) {
                            content.classList.remove('scale-100');
                            content.classList.add('scale-95');
                        }
                        setTimeout(() => {
                            modal.classList.add('hidden');
                            if (backdrop) backdrop.classList.add('hidden');
                            modal.remove();
                            if (backdrop) backdrop.remove();
                            document.body.style.overflow = '';
                        }, 300);
                    }
                    // Remove upload modal too
                    const upModal = document.getElementById('modal-upload-' + id);
                    if (upModal) upModal.remove();

                    // Remove the card from the inbox
                    removerCardComAnimacao(id);
                } else {
                    customAlert(data.msg || 'Erro ao cancelar cotação.');
                }
            })
            .catch(err => {
                console.error(err);
                customAlert('Erro de conexão.');
            });
    }

    async function aceitarCotacao(id) {
        console.log("Executando aceitarCotacao para o ID: ", id);

        fetch('/user/aceitar_cotacao/' + id, { method: 'POST' })
            .then(res => res.json())
            .then(data => {
                if (data.success) {
                    // Remove only the card from inbox (keep modals for response)
                    const card = document.getElementById('card-' + id);
                    if (card) {
                        card.style.transition = 'opacity 0.4s ease, transform 0.4s ease, max-height 0.5s ease 0.2s';
                        card.style.opacity = '0';
                        card.style.transform = 'translateX(60px)';
                        card.style.maxHeight = card.scrollHeight + 'px';
                        void card.offsetWidth;
                        card.style.maxHeight = '0';
                        card.style.overflow = 'hidden';
                        card.style.paddingTop = '0';
                        card.style.paddingBottom = '0';
                        card.style.borderWidth = '0';
                        setTimeout(() => card.remove(), 600);
                    }
                    setTimeout(atualizarContador, 650);
                    // Mark modal as accepted so close triggers cancel prompt
                    const modal = document.getElementById('modal-' + id);
                    if (modal) modal.dataset.accepted = 'true';
                    // Open the quote modal so the user can start working on the response
                    setTimeout(() => openQuoteModal(id), 700);
                } else {
                    customAlert(data.msg || 'Erro ao aceitar cotação.');
                }
            })
            .catch(err => {
                console.error(err);
                customAlert('Erro de conexão ao aceitar cotação.');
            });
    }

    async function recusarCotacao(id) {
        console.log("Executando recusarCotacao para o ID: ", id);
        const confirmed = await customConfirm('Recusar esta cotação? Ela desaparecerá apenas do seu inbox.', 'Recusar Cotação');
        if (!confirmed) return;

        fetch('/user/recusar_cotacao/' + id, { method: 'POST' })
            .then(res => res.json())
            .then(data => {
                if (data.success) {
                    removerCardComAnimacao(id);
                } else {
                    customAlert(data.msg || 'Erro ao recusar cotação.');
                }
            })
            .catch(err => {
                console.error(err);
                customAlert('Erro de conexão ao recusar cotação.');
            });
    }

    function buscarCotacoes() {
        const resultados = document.getElementById('resultados');
        resultados.classList.remove('hidden');
        resultados.scrollIntoView({ behavior: 'smooth' });

        // Simular carregamento
        setTimeout(() => {
            // Aqui viria a lógica real de busca de cotações
            console.log('Buscando cotações...');
        }, 1000);
    }

    // ==========================================
    // Radar Automático de Cotações (Ao Vivo SPA)
    // ==========================================
    function playDingSound() {
        try {
            const audioCtx = new (window.AudioContext || window.webkitAudioContext)();
            const osc = audioCtx.createOscillator();
            const gainNode = audioCtx.createGain();
            osc.type = 'sine';
            osc.frequency.setValueAtTime(800, audioCtx.currentTime);
            osc.frequency.exponentialRampToValueAtTime(1400, audioCtx.currentTime + 0.1);
            gainNode.gain.setValueAtTime(0, audioCtx.currentTime);
            gainNode.gain.linearRampToValueAtTime(0.4, audioCtx.currentTime + 0.05);
            gainNode.gain.exponentialRampToValueAtTime(0.001, audioCtx.currentTime + 0.6);
            osc.connect(gainNode);
            gainNode.connect(audioCtx.destination);
            osc.start();
            osc.stop(audioCtx.currentTime + 0.6);
        } catch (e) { console.log(e); }
    }

    function checkNovasCotacoes() {
        // Não faz fetch se um modal está aberto (protege dados em digitação)
        if (document.querySelector('.fixed:not(.hidden)')) return;

        fetch(window.location.href)
            .then(res => res.text())
            .then(html => {
                const parser = new DOMParser();
                const doc = parser.parseFromString(html, "text/html");

                const newInboxList = doc.getElementById('inbox-list');
                const newModalsContainer = doc.getElementById('modals-container');
                const currentInboxList = document.getElementById('inbox-list');
                const currentModalsContainer = document.getElementById('modals-container');
                const inboxContainer = document.querySelector('#inbox-cotacoes .bg-black');

                let adicionouAlgo = false;

                // --- CASO 1: Tela vazia agora, mas servidor tem cards ---
                if (!currentInboxList && newInboxList && inboxContainer) {
                    // Substitui o conteúdo "vazio" pelo inbox-list do servidor
                    inboxContainer.innerHTML = newInboxList.parentElement.innerHTML;
                    // Injeta os modais associados
                    if (newModalsContainer && currentModalsContainer) {
                        currentModalsContainer.innerHTML = newModalsContainer.innerHTML;
                    }
                    adicionouAlgo = true;
                }

                // --- CASO 2: Tela tem cards, servidor também tem cards ---
                if (newInboxList && currentInboxList) {
                    // Coletar IDs do servidor virtual
                    const newCardIds = new Set();
                    Array.from(newInboxList.children).forEach(el => {
                        if (el.id && el.id.startsWith('card-')) newCardIds.add(el.id);
                    });

                    // INJETAR cards novos que não existem na tela
                    newCardIds.forEach(cardId => {
                        if (!document.getElementById(cardId)) {
                            const newCard = doc.getElementById(cardId);
                            if (newCard) {
                                const cloned = newCard.cloneNode(true);
                                cloned.style.opacity = '0';
                                cloned.style.transform = 'translateY(-20px)';
                                currentInboxList.appendChild(cloned);
                                // Animação de entrada
                                requestAnimationFrame(() => {
                                    cloned.style.transition = 'opacity 0.5s ease, transform 0.5s ease';
                                    cloned.style.opacity = '1';
                                    cloned.style.transform = 'translateY(0)';
                                });
                                adicionouAlgo = true;

                                // Injetar modais associados
                                const cotId = cardId.replace('card-', '');
                                if (newModalsContainer && currentModalsContainer) {
                                    ['modal-', 'modal-upload-'].forEach(prefix => {
                                        const modalEl = doc.getElementById(prefix + cotId);
                                        if (modalEl && !document.getElementById(prefix + cotId)) {
                                            currentModalsContainer.appendChild(modalEl.cloneNode(true));
                                        }
                                    });
                                }
                            }
                        }
                    });

                    // REMOVER cards que sumiram do servidor (aceitas/respondidas por outros)
                    Array.from(currentInboxList.querySelectorAll('[id^="card-"]')).forEach(card => {
                        if (!newCardIds.has(card.id)) {
                            card.style.transition = 'opacity 0.4s ease, transform 0.4s ease, max-height 0.5s ease 0.2s';
                            card.style.opacity = '0';
                            card.style.transform = 'translateX(60px)';
                            card.style.maxHeight = card.scrollHeight + 'px';
                            void card.offsetWidth;
                            card.style.maxHeight = '0';
                            card.style.overflow = 'hidden';
                            setTimeout(() => {
                                card.remove();
                                // Remove modais associados
                                const cotId = card.id.replace('card-', '');
                                ['modal-', 'modal-upload-'].forEach(prefix => {
                                    const m = document.getElementById(prefix + cotId);
                                    if (m) m.remove();
                                });
                                atualizarContador();
                            }, 600);
                        }
                    });
                }

                // --- CASO 3: Tela tem cards, mas servidor retornou vazio ---
                if (!newInboxList && currentInboxList) {
                    Array.from(currentInboxList.querySelectorAll('[id^="card-"]')).forEach(card => {
                        card.style.transition = 'opacity 0.4s ease';
                        card.style.opacity = '0';
                        setTimeout(() => card.remove(), 400);
                    });
                    setTimeout(atualizarContador, 500);
                }

                // --- NOVO: Atualizar Barra de XP em tempo real ---
                const newXpContainer = doc.getElementById('xp-container');
                const currentXpContainer = document.getElementById('xp-container');
                if (newXpContainer && currentXpContainer && newXpContainer.innerHTML !== currentXpContainer.innerHTML) {
                    currentXpContainer.innerHTML = newXpContainer.innerHTML;
                    // Sincronizar atributos (especialmente a variável CSS --progress)
                    Array.from(newXpContainer.attributes).forEach(attr => {
                        currentXpContainer.setAttribute(attr.name, attr.value);
                    });
                }

                // Toca o som e mostra toast apenas se adicionou algo novo
                if (adicionouAlgo) {
                    playDingSound();
                    atualizarContador();
                    const totalCards = document.querySelectorAll('#inbox-list [id^="card-"]').length;
                    showToast('new-quote', '🔔 Nova Cotação!', `Você tem ${totalCards} cotação(ões) aguardando resposta.`);
                }
            })
            .catch(err => console.error("Radar falhou silenciosamente:", err));
    }

    function toggleRanking() {
        const sidebar = document.getElementById('sidebarRanking');
        const icon = document.getElementById('iconRanking');

        sidebar.classList.toggle('open');

        if (sidebar.classList.contains('open')) {
            icon.classList.remove('fa-chevron-left');
            icon.classList.add('fa-chevron-right');
        } else {
            icon.classList.remove('fa-chevron-right');
            icon.classList.add('fa-chevron-left');
        }
    }

    document.addEventListener('DOMContentLoaded', function () {
        console.log('SPA Engine & Radar Iniciados.');

        // Garantir que o toast-container exista no DOM
        if (!document.getElementById('toast-container')) {
            const tc = document.createElement('div');
            tc.id = 'toast-container';
            tc.className = 'toast-container';
            document.body.appendChild(tc);
        }

        // Fallback: garantir que showToast exista
        if (typeof showToast === 'undefined') {
            window.showToast = function (type, title, message) {
                const container = document.getElementById('toast-container');
                if (!container) return;
                const icons = {
                    'new-quote': 'fas fa-bell',
                    'completed': 'fas fa-check-double',
                    'accepted': 'fas fa-handshake',
                    'cancelled': 'fas fa-exclamation-triangle'
                };
                const toast = document.createElement('div');
                toast.className = 'toast toast-' + type;
                toast.style.position = 'relative';
                toast.innerHTML = '<div class="toast-icon"><i class="' + (icons[type] || 'fas fa-info-circle') + '"></i></div>' +
                    '<div class="toast-body"><div class="toast-title">' + title + '</div>' +
                    '<p class="toast-message">' + message + '</p></div>' +
                    '<div class="toast-progress"><div class="toast-progress-bar"></div></div>';
                toast.addEventListener('click', function () {
                    toast.classList.add('toast-exit');
                    setTimeout(function () { toast.remove(); }, 400);
                });
                container.appendChild(toast);
                setTimeout(function () {
                    if (toast.parentElement) {
                        toast.classList.add('toast-exit');
                        setTimeout(function () { toast.remove(); }, 400);
                    }
                }, 5000);
            };
        }

        setInterval(checkNovasCotacoes, 10000);

        // Inicializa o Check-in diário
        initCheckinDiario();
    });

    // --- Sistema de Check-in Diário ---
    function updateXpUI(newXp, newLevel) {
        const xpContainer = document.getElementById('xp-container');
        if (!xpContainer) return;

        xpContainer.style.setProperty('--progress', (newXp % 100) + '%');

        const xpText = document.getElementById('xp-text');
        if (xpText) xpText.innerHTML = `<span>${newXp % 100}</span> / 100 XP para o nível ${newLevel + 1}`;

        const xpTotalText = document.getElementById('xp-total-text');
        if (xpTotalText) xpTotalText.textContent = `${newXp} XP Total`;

        const xpLevelText = document.getElementById('xp-level-text');
        if (xpLevelText) xpLevelText.textContent = `Nível ${newLevel}`;

        const levelText = document.getElementById('LevelText');
        if (levelText) levelText.innerText = `${newLevel}`;
    }

    function openWeeklyBonusModal(bonusXp) {
        const modal = document.getElementById('weekly-bonus-modal');
        if (!modal) return;

        const txt = document.getElementById('weekly-bonus-text');
        if (txt) txt.textContent = `Loot recebido: +${bonusXp} XP na sua barra!`;

        modal.style.display = 'flex';

        const closeBtn = document.getElementById('weekly-bonus-close');
        const closeFn = () => {
            modal.style.display = 'none';
            if (closeBtn) closeBtn.removeEventListener('click', closeFn);
        };

        if (closeBtn) closeBtn.addEventListener('click', closeFn);
    }

    function loadConfettiIfNeededAndFire() {
        const fire = () => {
            confetti({
                particleCount: 150,
                spread: 70,
                origin: { y: 0.6 },
                colors: ['#FFD700', '#C0C0C0', '#cd7f32', '#428bca', '#5cb85c']
            });
        };

        if (typeof confetti === 'function') {
            fire();
        } else {
            const script = document.createElement('script');
            script.src = "https://cdn.jsdelivr.net/npm/canvas-confetti@1.6.0/dist/confetti.browser.min.js";
            script.onload = fire;
            document.head.appendChild(script);
        }
    }

    function initCheckinDiario() {
        const today = new Date();
        let currentDayOfWeek = today.getDay();
        let checkinDayIndex = currentDayOfWeek === 0 ? 7 : currentDayOfWeek;

        const monday = new Date(today);
        monday.setDate(today.getDate() - checkinDayIndex + 1);

        const monthNames = ["Jan", "Fev", "Mar", "Abr", "Mai", "Jun", "Jul", "Ago", "Set", "Out", "Nov", "Dez"];
        const dayNames = ["Segunda", "Terça", "Quarta", "Quinta", "Sexta", "Sábado", "Domingo"];
        const dailyRewards = [5, 5, 5, 5, 5, 10, 20];

        for (let i = 1; i <= 7; i++) {
            const itemDate = new Date(monday);
            itemDate.setDate(monday.getDate() + (i - 1));

            const dateString = `${itemDate.getDate()} ${monthNames[itemDate.getMonth()]}`;
            const checkinItem = document.querySelector(`.checkin-item:nth-child(${i})`);

            if (!checkinItem) continue;

            const dateEl = checkinItem.querySelector('.checkin-date');
            const infoEl = checkinItem.querySelector('.checkin-info');
            const btn = checkinItem.querySelector('.checkin-btn');

            if (dateEl) dateEl.textContent = dateString;
            if (infoEl) infoEl.textContent = `${dayNames[i - 1]} • ${dailyRewards[i - 1]} XP`;
            if (!btn) continue;

            if (i < checkinDayIndex) {
                btn.disabled = true;
                btn.textContent = "Expirado";
                continue;
            }

            if (i > checkinDayIndex) {
                btn.disabled = true;
                btn.textContent = "Bloqueado";
                continue;
            }

            // Dia atual: permite resgate no backend
            btn.disabled = false;
            btn.textContent = "Check-in";

            btn.onclick = function () {
                fetch('/user/api/ticket-diario/resgatar', { method: 'POST' })
                    .then(async (res) => {
                        const data = await res.json();
                        if (!res.ok || !data.success) {
                            if (data && data.already_claimed_today) {
                                btn.disabled = true;
                                btn.textContent = "Resgatado";
                                btn.classList.add("claimed");
                                customAlert(data.msg || 'Ticket já resgatado hoje.');
                                return null;
                            }
                            throw new Error((data && data.msg) || 'Falha ao resgatar ticket diário.');
                        }
                        return data;
                    })
                    .then((data) => {
                        if (!data) return;

                        btn.disabled = true;
                        btn.textContent = "Resgatado";
                        btn.classList.add("claimed");

                        updateXpUI(data.xp, data.level);

                        if (typeof showToast !== 'undefined') {
                            showToast('completed', 'Ticket Diário Resgatado', `+${data.daily_xp} XP adicionado imediatamente!`);
                        }

                        const audio = new Audio("{{ url_for('static', filename='audio/Avião_sound_effects.mp3') }}");
                        audio.play().catch(e => console.error("Erro ao tocar áudio:", e));

                        loadConfettiIfNeededAndFire();

                        if (data.weekly_bonus_awarded) {
                            openWeeklyBonusModal(data.bonus_xp || 0);
                            if (typeof showToast !== 'undefined') {
                                showToast('accepted', 'Bônus Semanal', `Loot especial: +${data.bonus_xp || 0} XP!`);
                            }
                        }
                    })
                    .catch((err) => {
                        console.error(err);
                        customAlert(err.message || 'Erro ao resgatar ticket diário.');
                    });
            };
        }
    }

    // Lógica para marcar/desmarcar "Todas" as companhias no modal de resposta
    document.addEventListener('change', function (e) {
        if (e.target.matches('input[name="consolidadoras"]')) {
            const container = e.target.closest('.airline-options-container');
            if (!container) return;

            const todasCheckbox = container.querySelector('input[value="Todas"]');
            if (!todasCheckbox) return;

            const otherCheckboxes = Array.from(container.querySelectorAll('input[name="consolidadoras"]:not([value="Todas"])'));

            if (e.target === todasCheckbox) {
                // Se clicou em "Todas", aplica o estado para todas as outras
                otherCheckboxes.forEach(cb => cb.checked = todasCheckbox.checked);
            } else {
                // Se clicou em qualquer outra
                if (!e.target.checked) {
                    todasCheckbox.checked = false;
                } else {
                    const allChecked = otherCheckboxes.every(cb => cb.checked);
                    todasCheckbox.checked = allChecked;
                }
            }
        }
    });