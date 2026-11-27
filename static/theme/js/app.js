
document.addEventListener("DOMContentLoaded", () => {
    const sidebar = document.querySelector(".sidebar");
    const sidebarToggle = document.querySelector(".sidebar-toggle");

    if (sidebar && sidebarToggle) {
        sidebarToggle.addEventListener("click", () => {
            sidebar.classList.toggle("collapsed");
            sidebar.addEventListener("transitionend", () => {

                if ($("#sidebar").hasClass("collapsed")) {
                    localStorage.setItem('sidebar', 'collapsed');
                    console.log("cerrado");
                } else {
                    localStorage.setItem('sidebar', '');
                    console.log("abierto");
                }
                window.dispatchEvent(new Event("resize"));
            });
        });
    }

    // const currentPath = window.location.pathname;

    // // Buscar el enlace activo
    // const activeLink = document.querySelector(`.sidebar-link[href="${currentPath}"]`);
    // if (!activeLink) return;

    // // const activeLink = Array.from(document.querySelectorAll('.sidebar-link')).find(link =>
    // //     currentPath.startsWith(new URL(link.href).pathname)
    // // );

    // // Marcar el enlace como activo
    // activeLink.classList.add("active");

    // // Encontrar el <li> contenedor del enlace
    // const sidebarItem = activeLink.closest(".sidebar-item");
    // if (sidebarItem) {
    //     sidebarItem.classList.add("active");

    //     // Si está dentro de un submenú colapsable
    //     const collapseParent = sidebarItem.closest(".collapse");
    //     if (collapseParent) {
    //         const parentCollapseId = collapseParent.id;
    //         const parentToggle = document.querySelector(`[data-bs-target="#${parentCollapseId}"]`);
    //         if (parentToggle) {
    //             parentToggle.classList.add("active");
    //             // Forzar la apertura del collapse
    //             const bsCollapse = new bootstrap.Collapse(collapseParent, {
    //                 toggle: true
    //             });
    //         }
    //     }
    // }
});

document.addEventListener("DOMContentLoaded", function () {
  const currentPath = window.location.pathname;

  // Buscar todos los enlaces del sidebar
  const sidebarLinks = document.querySelectorAll('.sidebar-link');

  let activeItem = null;
  let bestMatchScore = 0;

  // Encontrar el enlace que mejor coincida con la ruta actual
  sidebarLinks.forEach(link => {
    const href = link.getAttribute('href');
    if (!href || !href.startsWith('/')) return;

    // Si la ruta actual comienza con este href, es candidato
    if (currentPath.startsWith(href)) {
      const score = href.length; // más largo = más específico
      if (score > bestMatchScore) {
        bestMatchScore = score;
        activeItem = link;
      }
    }
  });

  if (!activeItem) return;

  // Marcar el enlace como activo
  activeItem.classList.add('active');

  // Encontrar el <li class="sidebar-item"> contenedor
  const sidebarItem = activeItem.closest('.sidebar-item');
  if (sidebarItem) {
    sidebarItem.classList.add('active');

    // Buscar el collapse padre (si existe)
    const collapseParent = sidebarItem.closest('.collapse');
    if (collapseParent) {
      const collapseId = collapseParent.id;
      const toggle = document.querySelector(`[data-bs-target="#${collapseId}"]`);
      if (toggle) {
        toggle.classList.add('active');

        // Asegurar que el collapse esté abierto
        const bsCollapse = bootstrap.Collapse.getOrCreateInstance(collapseParent, {
          toggle: false // no alternar, solo asegurar instancia
        });
        bsCollapse.show(); // forzar apertura
      }
    }
  }
});
