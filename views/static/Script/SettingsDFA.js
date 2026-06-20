(() => {
    const STORAGE_KEY = "agencia_funcionarios_cadastrados";
    const form = document.getElementById("employeeForm");
    const employeeIdInput = document.getElementById("employeeId");
    const employeeNameInput = document.getElementById("employeeName");
    const employeeEmailInput = document.getElementById("employeeEmail");
    const employeeRoleInput = document.getElementById("employeeRole");
    const employeeStatusInput = document.getElementById("employeeStatus");
    const tableBody = document.getElementById("employeeTableBody");
    const searchInput = document.getElementById("searchEmployee");
    const formTitle = document.getElementById("formTitle");
    const btnSave = document.getElementById("btnSave");
    const btnCancelEdit = document.getElementById("btnCancelEdit");

    const metricTotal = document.getElementById("metricTotal");
    const metricAtivos = document.getElementById("metricAtivos");
    const metricInativos = document.getElementById("metricInativos");
    const metricCargos = document.getElementById("metricCargos");

    let employees = [];
    let filterTerm = "";

    function loadEmployees() {
        try {
            const raw = localStorage.getItem(STORAGE_KEY);
            employees = raw ? JSON.parse(raw) : [];
        } catch (error) {
            employees = [];
        }
    }

    function saveEmployees() {
        localStorage.setItem(STORAGE_KEY, JSON.stringify(employees));
    }

    function resetForm() {
        employeeIdInput.value = "";
        form.reset();
        employeeStatusInput.value = "Ativo";
        formTitle.textContent = "Cadastrar Funcionário";
        btnSave.textContent = "Salvar Funcionário";
        btnCancelEdit.hidden = true;
    }

    function updateMetrics() {
        const total = employees.length;
        const ativos = employees.filter(emp => emp.status === "Ativo").length;
        const inativos = employees.filter(emp => emp.status === "Inativo").length;
        const cargos = new Set(employees.map(emp => emp.role.trim().toLowerCase())).size;

        metricTotal.textContent = total;
        metricAtivos.textContent = ativos;
        metricInativos.textContent = inativos;
        metricCargos.textContent = cargos;
    }

    function getFilteredEmployees() {
        if (!filterTerm.trim()) return employees;
        const term = filterTerm.toLowerCase();
        return employees.filter(emp =>
            emp.name.toLowerCase().includes(term) ||
            emp.email.toLowerCase().includes(term) ||
            emp.role.toLowerCase().includes(term) ||
            emp.status.toLowerCase().includes(term)
        );
    }

    function renderTable() {
        const filtered = getFilteredEmployees();

        if (!filtered.length) {
            tableBody.innerHTML = '<tr><td colspan="5" class="empty-state">Nenhum funcionário encontrado.</td></tr>';
            updateMetrics();
            return;
        }

        tableBody.innerHTML = filtered.map(emp => `
            <tr>
                <td>${emp.name}</td>
                <td>${emp.email}</td>
                <td>${emp.role}</td>
                <td>
                    <span class="status-badge ${emp.status === "Ativo" ? "status-active" : "status-inactive"}">
                        ${emp.status}
                    </span>
                </td>
                <td class="actions-col">
                    <button type="button" class="btn-action btn-edit" data-action="edit" data-id="${emp.id}">Editar</button>
                    <button type="button" class="btn-action btn-delete" data-action="delete" data-id="${emp.id}">Remover</button>
                </td>
            </tr>
        `).join("");

        updateMetrics();
    }

    function validateEmployee(name, email, role) {
        if (!name.trim() || !email.trim() || !role.trim()) {
            alert("Preencha todos os campos obrigatórios.");
            return false;
        }

        const emailRegex = /^[^\s@]+@[^\s@]+\.[^\s@]+$/;
        if (!emailRegex.test(email)) {
            alert("Informe um e-mail válido.");
            return false;
        }

        return true;
    }

    function upsertEmployee(event) {
        event.preventDefault();

        const id = employeeIdInput.value;
        const name = employeeNameInput.value.trim();
        const email = employeeEmailInput.value.trim();
        const role = employeeRoleInput.value.trim();
        const status = employeeStatusInput.value;

        if (!validateEmployee(name, email, role)) return;

        const duplicateEmail = employees.find(emp => emp.email.toLowerCase() === email.toLowerCase() && emp.id !== id);
        if (duplicateEmail) {
            alert("Já existe um funcionário cadastrado com este e-mail.");
            return;
        }

        if (id) {
            employees = employees.map(emp => emp.id === id ? { ...emp, name, email, role, status } : emp);
        } else {
            employees.push({
                id: crypto.randomUUID ? crypto.randomUUID() : Date.now().toString(),
                name,
                email,
                role,
                status,
                createdAt: new Date().toISOString()
            });
        }

        saveEmployees();
        renderTable();
        resetForm();
    }

    function startEditEmployee(id) {
        const employee = employees.find(emp => emp.id === id);
        if (!employee) return;

        employeeIdInput.value = employee.id;
        employeeNameInput.value = employee.name;
        employeeEmailInput.value = employee.email;
        employeeRoleInput.value = employee.role;
        employeeStatusInput.value = employee.status;

        formTitle.textContent = "Editar Funcionário";
        btnSave.textContent = "Atualizar Funcionário";
        btnCancelEdit.hidden = false;
    }

    function removeEmployee(id) {
        const employee = employees.find(emp => emp.id === id);
        if (!employee) return;

        const confirmDelete = confirm(`Deseja remover o funcionário "${employee.name}"?`);
        if (!confirmDelete) return;

        employees = employees.filter(emp => emp.id !== id);
        saveEmployees();
        renderTable();

        if (employeeIdInput.value === id) resetForm();
    }

    form.addEventListener("submit", upsertEmployee);
    btnCancelEdit.addEventListener("click", resetForm);

    searchInput.addEventListener("input", (event) => {
        filterTerm = event.target.value;
        renderTable();
    });

    tableBody.addEventListener("click", (event) => {
        const button = event.target.closest("button[data-action]");
        if (!button) return;

        const id = button.getAttribute("data-id");
        const action = button.getAttribute("data-action");

        if (action === "edit") startEditEmployee(id);
        if (action === "delete") removeEmployee(id);
    });

    loadEmployees();
    renderTable();
    resetForm();
})();
