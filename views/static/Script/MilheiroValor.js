(function () {
    const PRICE_STORAGE_KEY = 'milheiroValoresPorPrograma';
    const MILES_STORAGE_KEY = 'milheiroMilhasPorPrograma';

    const PROGRAM_LABELS = {
        smiles: 'Gol Smiles',
        latam: 'Latam Pass / Multiplus',
        tudoazul: 'Azul TudoAzul',
        american: 'American Airlines AAdvantage',
        azul_interlines: 'Azul Interlines',
        iberia: 'Ibéria'
    };

    function readJsonStorage(key) {
        try {
            const raw = localStorage.getItem(key);
            return raw ? JSON.parse(raw) : {};
        } catch (error) {
            return {};
        }
    }

    function writeJsonStorage(key, data) {
        localStorage.setItem(key, JSON.stringify(data));
    }

    function normalizeMoney(value) {
        if (value === null || value === undefined) return null;
        const text = String(value).trim().replace(',', '.');
        const number = Number(text);
        if (!Number.isFinite(number) || number <= 0) return null;
        return number;
    }

    function normalizeMiles(value) {
        if (value === null || value === undefined) return null;
        const text = String(value).replace(/[^\d]/g, '');
        const number = Number(text);
        if (!Number.isFinite(number) || number <= 0) return null;
        return Math.floor(number);
    }

    function formatBRL(value) {
        return new Intl.NumberFormat('pt-BR', {
            style: 'currency',
            currency: 'BRL'
        }).format(value);
    }

    function formatMiles(value) {
        return new Intl.NumberFormat('pt-BR').format(value);
    }

    function initSettingsPage() {
        const settingsRoot = document.querySelector('.produtos-grid');
        if (!settingsRoot) return;

        const savedPrices = readJsonStorage(PRICE_STORAGE_KEY);
        const savedMiles = readJsonStorage(MILES_STORAGE_KEY);

        const allPriceAreas = document.querySelectorAll('.entrada_de_valor');
        const allMilesAreas = document.querySelectorAll('.entrada_Milhas');

        document.querySelectorAll('.produto-card[data-programa]').forEach((card) => {
            const program = card.dataset.programa;

            const priceInput = card.querySelector('.entrada_de_valor input[type="number"]');
            const milesInput = card.querySelector('.entrada_Milhas input[type="number"]');

            if (priceInput) {
                priceInput.min = '0';
                priceInput.step = '0.01';
                if (savedPrices[program] !== undefined) {
                    priceInput.value = savedPrices[program];
                }
            }

            if (milesInput) {
                milesInput.min = '1';
                milesInput.step = '1';
                if (savedMiles[program] !== undefined) {
                    milesInput.value = savedMiles[program];
                }
            }
        });

        document.querySelectorAll('.produto-card .btn-outline-white').forEach((button) => {
            button.addEventListener('click', function () {
                const card = button.closest('.produto-card');
                if (!card) return;

                const targetPriceArea = card.querySelector('.entrada_de_valor');
                if (!targetPriceArea) return;

                const willOpen = targetPriceArea.hasAttribute('hidden');

                allPriceAreas.forEach((el) => el.setAttribute('hidden', ''));
                allMilesAreas.forEach((el) => el.setAttribute('hidden', ''));

                if (willOpen) {
                    targetPriceArea.removeAttribute('hidden');
                    const input = targetPriceArea.querySelector('input[type="number"]');
                    if (input) input.focus();
                }
            });
        });

        document.querySelectorAll('.produto-card .btn-primary-purple').forEach((button) => {
            button.addEventListener('click', function () {
                const card = button.closest('.produto-card');
                if (!card) return;

                const targetMilesArea = card.querySelector('.entrada_Milhas');
                if (!targetMilesArea) return;

                const willOpen = targetMilesArea.hasAttribute('hidden');

                allPriceAreas.forEach((el) => el.setAttribute('hidden', ''));
                allMilesAreas.forEach((el) => el.setAttribute('hidden', ''));

                if (willOpen) {
                    targetMilesArea.removeAttribute('hidden');
                    const input = targetMilesArea.querySelector('input[type="number"]');
                    if (input) input.focus();
                }
            });
        });

        document.querySelectorAll('.produto-card[data-programa] .btn-save').forEach((saveButton) => {
            saveButton.addEventListener('click', function () {
                const card = saveButton.closest('.produto-card[data-programa]');
                if (!card) return;

                const program = card.dataset.programa;
                const input = card.querySelector('.entrada_de_valor input[type="number"]');
                if (!input) return;

                const parsed = normalizeMoney(input.value);
                if (!parsed) {
                    alert('Digite um valor válido em reais para o milheiro.');
                    input.focus();
                    return;
                }

                const prices = readJsonStorage(PRICE_STORAGE_KEY);
                if (Object.prototype.hasOwnProperty.call(prices, program)) {
                    delete prices[program];
                    writeJsonStorage(PRICE_STORAGE_KEY, prices);
                }

                prices[program] = parsed;
                writeJsonStorage(PRICE_STORAGE_KEY, prices);

                saveButton.textContent = 'Salvo!';
                setTimeout(() => {
                    saveButton.textContent = 'Salvar';
                }, 1200);
            });
        });

        document.querySelectorAll('.produto-card[data-programa] .btn-salve-milhas').forEach((saveButton) => {
            saveButton.addEventListener('click', function () {
                const card = saveButton.closest('.produto-card[data-programa]');
                if (!card) return;

                const program = card.dataset.programa;
                const input = card.querySelector('.entrada_Milhas input[type="number"]');
                if (!input) return;

                const parsed = normalizeMiles(input.value);
                if (!parsed) {
                    alert('Digite uma quantidade de milhas válida.');
                    input.focus();
                    return;
                }

                const miles = readJsonStorage(MILES_STORAGE_KEY);
                if (Object.prototype.hasOwnProperty.call(miles, program)) {
                    delete miles[program];
                    writeJsonStorage(MILES_STORAGE_KEY, miles);
                }

                miles[program] = parsed;
                writeJsonStorage(MILES_STORAGE_KEY, miles);

                saveButton.textContent = 'Salvo!';
                setTimeout(() => {
                    saveButton.textContent = 'Salvar';
                }, 1200);
            });
        });
    }

    function initDashboardPage() {
        const cards = document.querySelectorAll('.milheiro-card[data-programa]');
        if (!cards.length) return;

        const prices = readJsonStorage(PRICE_STORAGE_KEY);
        const miles = readJsonStorage(MILES_STORAGE_KEY);

        cards.forEach((card) => {
            const program = card.dataset.programa;
            const priceEl = card.querySelector('.milheiro-preco');
            const refEl = card.querySelector('.milheiro-ref strong');

            if (priceEl && prices[program] !== undefined) {
                priceEl.textContent = formatBRL(prices[program]);
            }

            if (refEl) {
                const milesValue = miles[program];
                const label = PROGRAM_LABELS[program] || 'programa';
                if (milesValue !== undefined) {
                    refEl.textContent = `${formatMiles(milesValue)} milhas`;
                }
            }
        });
    }

    document.addEventListener('DOMContentLoaded', function () {
        initSettingsPage();
        initDashboardPage();
    });
})();

//Exibir milheiros
    document.addEventListener('DOMContentLoaded', function() {
    const checkbox = document.getElementById('meuCheckbox');
    const eMilheiro = document.getElementById('gridMilheiro');

    // TESTE DE CONSOLE: Verifique se os elementos foram encontrados
    console.log("Checkbox encontrado:", checkbox);
    console.log("Grid encontrado:", eMilheiro);

    if (checkbox && eMilheiro) {
        checkbox.addEventListener('change', function() {
            console.log("Checkbox clicado! Marcado:", this.checked);
            if (this.checked) {
                eMilheiro.classList.remove('invisivel'); 
            } else {
                eMilheiro.classList.add('invisivel');    
            }
        });
    } else {
        console.error("Erro: Checkbox ou Grid não foram encontrados no DOM.");
    }
});
