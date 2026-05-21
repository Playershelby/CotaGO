    // ==== MENU DO USUÁRIO ====
    document.addEventListener('DOMContentLoaded', function () {
        const icon = document.getElementById('icon_down');
        const linksNav = document.querySelector('.links-nav');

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