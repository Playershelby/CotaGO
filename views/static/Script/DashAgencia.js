    // ==== MENU DO USUÁRIO ====
    document.addEventListener('DOMContentLoaded', function () {
        localStorage.setItem('last_dashboard', window.location.href);

        const icon = document.getElementById('icon_down');
        const linksNav = document.querySelector('.links-nav');

        if (!icon || !linksNav) return;

        icon.addEventListener('click', function () {
            const visible = linksNav.classList.toggle('visible');
            linksNav.style.display = visible ? 'block' : 'none';
            icon.classList.toggle('bi-caret-up-square', visible);
            icon.classList.toggle('bi-caret-down-square', !visible);
        });

        // fechar ao clicar fora
        document.addEventListener('click', function (e) {
            if (!icon.contains(e.target) && !linksNav.contains(e.target) && linksNav.classList.contains('visible')) {
                linksNav.classList.remove('visible');
                linksNav.style.display = 'none';
                icon.classList.remove('bi-caret-up-square');
                icon.classList.add('bi-caret-down-square');
            }
        });

        // impedir que clique interno feche o menu
        linksNav.addEventListener('click', e => e.stopPropagation());
    });

    // dropdown pop-up filter
    document.addEventListener('DOMContentLoaded', function () {
        const iconFilter = document.getElementById("icon_filter");
        const filterBox = document.querySelector(".filter-box");

        if (!iconFilter || !filterBox) return;

        function openFilter() {
            filterBox.classList.remove("hidden");
        }

        function closeFilter() {
            filterBox.classList.add("hidden");
        }

        function isOpen() {
            return !filterBox.classList.contains("hidden");
        }

        iconFilter.addEventListener("click", (e) => {
            e.stopPropagation();
            isOpen() ? closeFilter() : openFilter();
        });

        // clicar dentro do popup nao fecha
        filterBox.addEventListener("click", (e) => {
            e.stopPropagation();
        });

        // clicar fora fecha
        document.addEventListener("click", (e) => {
            if (!isOpen()) return;

            const clickedOutside =
                !filterBox.contains(e.target) && e.target !== iconFilter;

            if (clickedOutside) closeFilter();
        });

        // opcional: ESC fecha
        document.addEventListener("keydown", (e) => {
            if (e.key === "Escape") closeFilter();
        });
    });

    // Buscar Cotações
    function buscarCotacoes() {
        const resultados = document.getElementById('resultados');
        resultados.classList.remove('hidden');
        resultados.scrollIntoView({ behavior: 'smooth' });

        setTimeout(() => console.log('Buscando cotações...'), 1000);
    }

    document.addEventListener('DOMContentLoaded', () => {
        console.log('Dashboard carregado');

        // ==== CHECKBOX MÚLTIPLOS AEROPORTOS ====
        const chkMult = document.getElementById('chk-mult');
        const divalters = document.querySelectorAll('.mult-airports');

        if (chkMult && divalters.length > 0) {
            chkMult.addEventListener('change', function () {
                if (this.checked) {
                    divalters[0].removeAttribute('hidden');
                } else {
                    divalters[0].setAttribute('hidden', '');
                }
                // Recalcular preço ao mudar múltiplos aeroportos
                if (typeof calcularPrecoCotacao === 'function') {
                    calcularPrecoCotacao();
                }
            });
        }

        // ==== CHECKBOX MÚLTIPLOS DESTINOS ====
        const chkMultDest = document.getElementById('chk-mult-dest');
        const divmultdest = document.querySelector('.mult-destinos');

        if (chkMultDest && divmultdest) {
            chkMultDest.addEventListener('change', function () {
                if (this.checked) {
                    divmultdest.removeAttribute('hidden');
                } else {
                    divmultdest.setAttribute('hidden', '');
                }
                // Recalcular preço ao mudar múltiplos destinos
                if (typeof calcularPrecoCotacao === 'function') {
                    calcularPrecoCotacao();
                }
            });
        }

        // ==== CHECKBOX MÚLTIPLOS AEROPORTOS (VOLTA) ====
        const chkMultVolta = document.getElementById('chk-mult-volta');
        const divAltersVolta = document.querySelector('.mult-airports-volta');

        if (chkMultVolta && divAltersVolta) {
            chkMultVolta.addEventListener('change', function () {
                if (this.checked) {
                    divAltersVolta.removeAttribute('hidden');
                } else {
                    divAltersVolta.setAttribute('hidden', '');
                }
                // Recalcular preço ao mudar múltiplos aeroportos (volta)
                if (typeof calcularPrecoCotacao === 'function') {
                    calcularPrecoCotacao();
                }
            });
        }

        // ==== CHECKBOX MÚLTIPLOS DESTINOS (VOLTA) ====
        const chkMultDestVolta = document.getElementById('chk-mult-dest-volta');
        const divMultDestVolta = document.querySelector('.mult-destinos-volta');

        if (chkMultDestVolta && divMultDestVolta) {
            chkMultDestVolta.addEventListener('change', function () {
                if (this.checked) {
                    divMultDestVolta.removeAttribute('hidden');
                } else {
                    divMultDestVolta.setAttribute('hidden', '');
                }
                // Recalcular preço ao mudar múltiplos destinos (volta)
                if (typeof calcularPrecoCotacao === 'function') {
                    calcularPrecoCotacao();
                }
            });
        }

        // ==== CHECKBOX "TODAS" (Consolidadoras) ====
        const checkboxesConsolidadoras = document.querySelectorAll('input[name="consolidadoras"]');
        const chkTodas = Array.from(checkboxesConsolidadoras).find(chk => chk.value === 'Todas');

        if (chkTodas) {
            chkTodas.addEventListener('change', function () {
                const status = this.checked;
                checkboxesConsolidadoras.forEach(chk => {
                    if (chk !== chkTodas) {
                        chk.checked = status;
                    }
                });
            });

            // Se o usuário desmarcar uma opção individual, desmarcar "Todas"
            checkboxesConsolidadoras.forEach(chk => {
                if (chk !== chkTodas) {
                    chk.addEventListener('change', function () {
                        if (!this.checked) {
                            chkTodas.checked = false;
                        }
                    });
                }
            });
        }

        // ==== CÁLCULO DE PREÇO DA CLASSE ====
        window.calcularPrecoCotacao = function () {
            const classeSelect = document.querySelector('select[name="classe"]');
            if (!classeSelect) return;

            const classeTexto = (classeSelect.options[classeSelect.selectedIndex]?.textContent || '').trim();
            let valorClasse = 0;

            if (classeTexto.includes('Todas as classes')) {
                valorClasse = 3;
            } else if (
                classeTexto.includes('Econômica') ||
                classeTexto.includes('Executiva') ||
                classeTexto.includes('Primeira Classe')
            ) {
                valorClasse = 1;
            }

            // Campo oculto para envio/uso posterior
            let inputValorClasse = document.getElementById('valor-classe-calculado');
            if (!inputValorClasse) {
                inputValorClasse = document.createElement('input');
                inputValorClasse.type = 'hidden';
                inputValorClasse.id = 'valor-classe-calculado';
                inputValorClasse.name = 'valor_classe_calculado';
                classeSelect.form?.appendChild(inputValorClasse);
            }
            inputValorClasse.value = valorClasse;
        };

        const classeSelect = document.querySelector('select[name="classe"]');
        if (classeSelect) {
            classeSelect.addEventListener('change', function () {
                if (typeof calcularPrecoCotacao === 'function') {
                    calcularPrecoCotacao();
                }
            });

            // cálculo inicial ao carregar
            if (typeof calcularPrecoCotacao === 'function') {
                calcularPrecoCotacao();
            }
        }
    });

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

    // Expandable rows logic
    function toggleDetails(id) {
        const detailsRow = document.getElementById(id);
        const icon = document.getElementById('icon-' + id);
        if (detailsRow.classList.contains('hidden')) {
            detailsRow.classList.remove('hidden');
            if (icon) icon.classList.add('rotate-90');
        } else {
            detailsRow.classList.add('hidden');
            if (icon) icon.classList.remove('rotate-90');
        }
    }

    // Passenger selector logic
    const counts = {
        adultos: 1,
        criancas: 0,
        bebes: 0
    };

    const dropdownBtn = document.getElementById('btn-passenger-dropdown');
    const dropdownMenu = document.getElementById('passenger-dropdown-menu');
    const btnConfirmar = document.getElementById('btn-confirmar-passengers');

    // Toggle dropdown visibility
    if (dropdownBtn && dropdownMenu) {
        dropdownBtn.addEventListener('click', function (e) {
            e.preventDefault();
            const isHidden = dropdownMenu.style.display === 'none';
            dropdownMenu.style.display = isHidden ? 'block' : 'none';
        });

        // Close when clicking Confirmar
        if (btnConfirmar) {
            btnConfirmar.addEventListener('click', function () {
                dropdownMenu.style.display = 'none';
            });
        }

        // Close when clicking outside
        document.addEventListener('click', function (e) {
            const container = document.querySelector('.passenger-container');
            if (container && !container.contains(e.target)) {
                dropdownMenu.style.display = 'none';
            }
        });
    }

    // Function to update passengers
    window.updatePassenger = function (type, delta) {
        // Enforce minimum values
        if (type === 'adultos' && delta === -1 && counts.adultos <= 1) return;
        if ((type === 'criancas' || type === 'bebes') && delta === -1 && counts[type] <= 0) return;

        counts[type] += delta;

        // Update counts in DOM
        const countEl = document.getElementById(`count-${type}`);
        const inputEl = document.getElementById(`input-${type}`);
        if (countEl) countEl.textContent = counts[type];
        if (inputEl) inputEl.value = counts[type];

        // Disable '-' buttons appropriately
        const minusBtn = document.getElementById(`btn-minus-${type}`);
        if (minusBtn) {
            if (type === 'adultos') {
                minusBtn.disabled = counts.adultos <= 1;
            } else {
                minusBtn.disabled = counts[type] <= 0;
            }
        }

        updateSummary();

        // Dispara o cálculo contábil imediato do lado de fora do escopo se existir
        if (typeof calcularPrecoCotacao === 'function') {
            calcularPrecoCotacao();
        }
    };

    function updateSummary() {
        const summaryEl = document.getElementById('passenger-summary');
        if (!summaryEl) return;

        let text = `${counts.adultos} Adulto${counts.adultos > 1 ? 's' : ''}`;
        if (counts.criancas > 0) {
            text += `, ${counts.criancas} Criança${counts.criancas > 1 ? 's' : ''}`;
        }
        if (counts.bebes > 0) {
            text += `, ${counts.bebes} Bebê${counts.bebes > 1 ? 's' : ''}`;
        }
        summaryEl.textContent = text;
    }

    // Initial state setup to enable/disable minus buttons properly
    if (document.getElementById('passenger-summary')) {
        updatePassenger('adultos', 0);
        updatePassenger('criancas', 0);
        updatePassenger('bebes', 0);
    }


    // ==============================================
    // Controle do Modal de Margem de Lucro
    // ==============================================
    function openMarginModal(id) {
        const modal = document.getElementById('modal-margin-' + id);
        const content = document.getElementById('modal-margin-content-' + id);
        if (modal) {
            modal.classList.remove('hidden');
            void modal.offsetWidth; // Trigger reflow
            modal.classList.remove('opacity-0');
            modal.classList.add('opacity-100');
            if (content) {
                content.classList.remove('scale-95');
                content.classList.add('scale-100');
            }
        }
    }

    function closeMarginModal(id) {
        const modal = document.getElementById('modal-margin-' + id);
        const content = document.getElementById('modal-margin-content-' + id);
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

    function salvarMargem(id) {
        const inputMargem = document.querySelector(`#form-margin-${id} input[name="margem_lucro"]`);
        if (inputMargem) {
            const valor = inputMargem.value;
            // Animação de botãozinho salvo com sucesso
            const formMargin = document.getElementById(`form-margin-${id}`);
            const originalBtn = formMargin.querySelectorAll('button')[1]; // O segundo botão é o Aplicar
            if (originalBtn) {
                const originalText = originalBtn.innerText;
                originalBtn.innerHTML = '<i class="fas fa-check mr-2"></i> Salvo!';
                originalBtn.style.setProperty('background-color', '#10b981', 'important'); // Verde esmeralda escuro
                setTimeout(() => {
                    closeMarginModal(id);
                    // Reseta depois que fechar
                    setTimeout(() => {
                        originalBtn.innerText = originalText;
                        originalBtn.style.setProperty('background-color', '#0fff67', 'important'); // Volta pro verde claro
                    }, 400);
                }, 1000);
            } else {
                closeMarginModal(id);
            }
        }
    }

    // ==========================================
    // Radar Automático - Dashboard Agência (SPA)
    // ==========================================
    function playNotificationSound() {
        try {
            const ctx = new (window.AudioContext || window.webkitAudioContext)();
            // Acorde agradável (duas notas)
            [523, 659].forEach((freq, i) => {
                const osc = ctx.createOscillator();
                const gain = ctx.createGain();
                osc.type = 'sine';
                osc.frequency.setValueAtTime(freq, ctx.currentTime + i * 0.15);
                gain.gain.setValueAtTime(0, ctx.currentTime + i * 0.15);
                gain.gain.linearRampToValueAtTime(0.3, ctx.currentTime + i * 0.15 + 0.05);
                gain.gain.exponentialRampToValueAtTime(0.001, ctx.currentTime + i * 0.15 + 0.5);
                osc.connect(gain);
                gain.connect(ctx.destination);
                osc.start(ctx.currentTime + i * 0.15);
                osc.stop(ctx.currentTime + i * 0.15 + 0.5);
            });
        } catch (e) { console.log(e); }
    }

    function radarAgencia() {
        // Não atualiza se um modal está aberto (protege formulários em edição)
        if (document.querySelector('.fixed:not(.hidden)')) return;

        fetch(window.location.href)
            .then(res => res.text())
            .then(html => {
                const parser = new DOMParser();
                const doc = parser.parseFromString(html, "text/html");
                let houveNovidade = false;

                // --- 1. Atualizar seção "Minhas Cotações" (status badges + novas respostas) ---
                const currentCotacoes = document.querySelector('#minhas-cotacoes .grid');
                const newCotacoes = doc.querySelector('#minhas-cotacoes .grid');

                if (currentCotacoes && newCotacoes) {
                    // Para cada card de cotação no servidor
                    const newCards = newCotacoes.querySelectorAll('.flight-card-bg-gray-900');
                    const currentCards = currentCotacoes.querySelectorAll('.flight-card-bg-gray-900');

                    // Se a quantidade de cards mudou (nova cotação enviada), substituir todo o grid
                    if (newCards.length !== currentCards.length) {
                        currentCotacoes.innerHTML = newCotacoes.innerHTML;
                        houveNovidade = true;
                    } else {
                        // Mesma quantidade: checar se algum status mudou
                        newCards.forEach((newCard, index) => {
                            const currentCard = currentCards[index];
                            if (!currentCard) return;

                            // Comparar status badge
                            const newBadge = newCard.querySelector('span[class*="rounded text-xs font-bold uppercase"]');
                            const currentBadge = currentCard.querySelector('span[class*="rounded text-xs font-bold uppercase"]');

                            if (newBadge && currentBadge && newBadge.textContent.trim() !== currentBadge.textContent.trim()) {
                                // Status mudou! Atualizar o badge com animação
                                const newStatus = newBadge.textContent.trim();
                                currentBadge.style.transition = 'opacity 0.3s ease';
                                currentBadge.style.opacity = '0';
                                setTimeout(() => {
                                    currentBadge.className = newBadge.className;
                                    currentBadge.innerHTML = newBadge.innerHTML;
                                    currentBadge.style.opacity = '1';
                                }, 300);

                                // Atualizar também a mensagem de subtexto do status
                                const newSubP = newCard.querySelector('p[class*="text-xs"][class*="flex"]');
                                const currentSubP = currentCard.querySelector('p[class*="text-xs"][class*="flex"]');
                                if (newSubP && currentSubP) {
                                    currentSubP.innerHTML = newSubP.innerHTML;
                                    currentSubP.className = newSubP.className;
                                } else if (newSubP && !currentSubP) {
                                    currentBadge.parentElement.appendChild(newSubP.cloneNode(true));
                                }

                                // Toast específico por tipo de mudança
                                if (newStatus.includes('Aceita')) {
                                    showToast('accepted', '✈️ Cotação Aceita!', 'Um cotador aceitou sua cotação e está trabalhando nela.');
                                } else if (newStatus.includes('Pendente')) {
                                    showToast('cancelled', '⚠️ Cotador Desistiu', 'Procurando outro cotador para sua cotação...');
                                }
                                houveNovidade = true;
                            }

                            // Comparar conteúdo de respostas (se o cotador respondeu)
                            const newRespostas = newCard.querySelectorAll('.border.border-gray-700');
                            const currentRespostas = currentCard.querySelectorAll('.border.border-gray-700');

                            if (newRespostas.length > currentRespostas.length) {
                                // Nova resposta! Substituir o conteúdo inteiro do card
                                currentCard.innerHTML = newCard.innerHTML;
                                // Flash de destaque
                                currentCard.style.transition = 'box-shadow 0.5s ease';
                                currentCard.style.boxShadow = '0 0 20px rgba(99, 102, 241, 0.4)';
                                setTimeout(() => {
                                    currentCard.style.boxShadow = '';
                                }, 2000);
                                houveNovidade = true;
                                showToast('completed', '✅ Cotação Respondida!', 'Um cotador finalizou sua cotação. Confira os resultados abaixo!');
                            }
                        });
                    }
                }

                // --- 2. Atualizar o saldo na navbar ---
                const newSaldo = doc.querySelector('.saldo span');
                const currentSaldo = document.querySelector('.saldo span');
                if (newSaldo && currentSaldo && newSaldo.textContent !== currentSaldo.textContent) {
                    currentSaldo.style.transition = 'color 0.3s ease';
                    currentSaldo.style.color = '#4ade80'; // Verde flash
                    currentSaldo.textContent = newSaldo.textContent;
                    setTimeout(() => {
                        currentSaldo.style.color = '';
                    }, 1500);
                }



                // Toca som se houve novidade
                if (houveNovidade) {
                    playNotificationSound();
                }
            })
            .catch(err => console.error("Radar Agência falhou silenciosamente:", err));
    }

    document.addEventListener('DOMContentLoaded', function () {
        console.log('SPA Engine Agência Iniciado.');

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

        setInterval(radarAgencia, 10000);

        // Inicializar Tom Select em todos os selects de aeroporto
        document.querySelectorAll('select[data-airport-select]').forEach(function (el) {
            new TomSelect(el, {
                create: false,
                sortField: {
                    field: "text",
                    direction: "asc"
                },
                placeholder: 'Digite para buscar o aeroporto...',
                render: {
                    no_results: function (data, escape) {
                        return '<div class="no-results" style="padding: 10px; color: #9CA3AF;">Nenhum aeroporto encontrado</div>';
                    }
                }
            });
        });
    });