// ==========================================
// Funções de Relatórios e Gráficos
// ==========================================

/**
 * Inicializa gráficos do relatório do cotador
 */
document.addEventListener('DOMContentLoaded', function () {
    const relatorioContainer = document.querySelector('.relatorio-container');
    if (!relatorioContainer) return;

    // Dados do servidor armazenados como atributos de dataset
    const labelsComissoes = JSON.parse(relatorioContainer.dataset.labels1 || '[]');
    const dataRendimentos = JSON.parse(relatorioContainer.dataset.rendimentos || '[]');
    const dataLucro = JSON.parse(relatorioContainer.dataset.lucro || '[]');
    const labelsStatus = JSON.parse(relatorioContainer.dataset.labels2 || '[]');
    const dataStatus = JSON.parse(relatorioContainer.dataset.status || '[]');

    // Gráfico de Rendimentos e Lucro (Barra Agrupada)
    const comissoesChartElement = document.getElementById('comissoesChart');
    if (comissoesChartElement && typeof Chart !== 'undefined') {
        const ctxComissoes = comissoesChartElement.getContext('2d');
        new Chart(ctxComissoes, {
            type: 'bar',
            data: {
                labels: labelsComissoes.length ? labelsComissoes : ['Nenhum dado'],
                datasets: [
                    {
                        label: 'Rendimentos (R$)',
                        data: dataRendimentos.length ? dataRendimentos : [0],
                        backgroundColor: 'rgba(75, 192, 192, 0.5)',
                        borderColor: 'rgba(75, 192, 192, 1)',
                        borderWidth: 1,
                        borderRadius: 4
                    },
                    {
                        label: 'Lucro/Comissão (R$)',
                        data: dataLucro.length ? dataLucro : [0],
                        backgroundColor: 'rgba(54, 162, 235, 0.5)',
                        borderColor: 'rgba(54, 162, 235, 1)',
                        borderWidth: 1,
                        borderRadius: 4
                    }
                ]
            },
            options: {
                responsive: true,
                plugins: {
                    legend: {
                        labels: { color: '#e2e8f0' }
                    }
                },
                scales: {
                    y: {
                        beginAtZero: true,
                        ticks: { color: '#cbd5e1' },
                        grid: { color: 'rgba(255, 255, 255, 0.1)' }
                    },
                    x: {
                        ticks: { color: '#cbd5e1' },
                        grid: { color: 'rgba(255, 255, 255, 0.1)' }
                    }
                }
            }
        });
    }

    // Gráfico de Status (Rosca)
    const statusChartElement = document.getElementById('statusChart');
    if (statusChartElement && typeof Chart !== 'undefined') {
        const ctxStatus = statusChartElement.getContext('2d');
        new Chart(ctxStatus, {
            type: 'doughnut',
            data: {
                labels: labelsStatus,
                datasets: [{
                    label: 'Quantidade',
                    data: dataStatus,
                    backgroundColor: [
                        'rgba(75, 192, 192, 0.7)',  // Atendidas
                        'rgba(255, 206, 86, 0.7)'   // Pendentes
                    ],
                    borderColor: [
                        'rgba(75, 192, 192, 1)',
                        'rgba(255, 206, 86, 1)'
                    ],
                    borderWidth: 1
                }]
            },
            options: {
                responsive: true,
                plugins: {
                    legend: {
                        position: 'bottom',
                        labels: { color: '#e2e8f0' }
                    }
                }
            }
        });
    }

    const btnExportCsv = document.getElementById('btn-export-csv');
    if (btnExportCsv) {
        btnExportCsv.addEventListener('click', function () {
            exportarCSV();
        });
    }
});

/**
 * Exporta relatório em CSV
 */
function exportarCSV() {
    window.location.href = '/user/gerar_relatorio_csv';
}
