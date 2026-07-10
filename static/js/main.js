// 3D tilt effect on book cards
document.addEventListener('DOMContentLoaded', function () {
  document.querySelectorAll('.book-card').forEach(function (card) {
    card.addEventListener('mousemove', function (e) {
      const rect = card.getBoundingClientRect();
      const x = (e.clientX - rect.left) / rect.width - 0.5;
      const y = (e.clientY - rect.top) / rect.height - 0.5;
      card.style.transform = 'perspective(800px) rotateY(' + (x * 14) + 'deg) rotateX(' + (-y * 10) + 'deg) translateY(-8px) scale(1.02)';
    });
    card.addEventListener('mouseleave', function () {
      card.style.transform = '';
    });
  });
});

// Sidebar toggle for mobile
document.addEventListener('DOMContentLoaded', function () {
  // Theme toggle
  const themeToggle = document.getElementById('themeToggle');
  const themeIcon = document.getElementById('themeIcon');
  const savedTheme = localStorage.getItem('theme') || 'light';
  document.documentElement.setAttribute('data-theme', savedTheme);
  if (themeIcon) themeIcon.className = savedTheme === 'dark' ? 'bi bi-sun-fill' : 'bi bi-moon-fill';
  if (themeToggle) {
    themeToggle.addEventListener('click', function () {
      const current = document.documentElement.getAttribute('data-theme');
      const next = current === 'dark' ? 'light' : 'dark';
      document.documentElement.setAttribute('data-theme', next);
      localStorage.setItem('theme', next);
      themeIcon.className = next === 'dark' ? 'bi bi-sun-fill' : 'bi bi-moon-fill';
    });
  }

  const toggle = document.getElementById('sidebarToggle');
  const sidebar = document.getElementById('appSidebar');
  if (toggle && sidebar) {
    toggle.addEventListener('click', function () {
      sidebar.classList.toggle('show');
    });
    document.addEventListener('click', function (e) {
      if (window.innerWidth <= 991 && sidebar.classList.contains('show')) {
        if (!sidebar.contains(e.target) && e.target !== toggle && !toggle.contains(e.target)) {
          sidebar.classList.remove('show');
        }
      }
    });
  }

  // Global navbar search -> jumps to Books page with query
  const globalSearch = document.getElementById('globalSearch');
  if (globalSearch) {
    globalSearch.addEventListener('keydown', function (e) {
      if (e.key === 'Enter' && globalSearch.value.trim()) {
        const base = globalSearch.dataset.booksUrl || '/books/';
        window.location.href = base + '?q=' + encodeURIComponent(globalSearch.value.trim());
      }
    });
  }
});

// ---------------------------------------------------------------------------
// Book catalog: instant client-side search, filter, and sort (no page reload)
// ---------------------------------------------------------------------------
function initBookFilters() {
  const searchInput = document.getElementById('bookSearch');
  const genreFilter = document.getElementById('genreFilter');
  const availabilityFilter = document.getElementById('availabilityFilter');
  const sortFilter = document.getElementById('sortFilter');
  const grid = document.getElementById('bookGrid');
  const noResults = document.getElementById('noResults');
  if (!grid) return;

  const params = new URLSearchParams(window.location.search);
  const initialQuery = params.get('q');
  if (initialQuery && searchInput) searchInput.value = initialQuery;

  function applyFilters() {
    const query = (searchInput.value || '').toLowerCase().trim();
    const genre = genreFilter.value;
    const availability = availabilityFilter.value;
    const cards = Array.from(grid.querySelectorAll('.book-card-col'));
    let visibleCount = 0;

    cards.forEach(function (card) {
      const title = card.dataset.title || '';
      const author = card.dataset.author || '';
      const isbn = card.dataset.isbn || '';
      const cardGenre = card.dataset.genre || '';
      const available = parseInt(card.dataset.available || '0', 10);

      let matches = true;
      if (query && !(title.includes(query) || author.includes(query) || isbn.includes(query))) {
        matches = false;
      }
      if (genre && cardGenre !== genre) matches = false;
      if (availability === 'available' && available <= 0) matches = false;
      if (availability === 'unavailable' && available > 0) matches = false;

      card.classList.toggle('d-none', !matches);
      if (matches) visibleCount++;
    });

    noResults.classList.toggle('d-none', visibleCount !== 0);

    // Sorting
    const sortValue = sortFilter.value;
    const sortedCards = cards.slice().sort(function (a, b) {
      if (sortValue === 'az') return a.dataset.title.localeCompare(b.dataset.title);
      if (sortValue === 'za') return b.dataset.title.localeCompare(a.dataset.title);
      return parseInt(b.dataset.added || '0', 10) - parseInt(a.dataset.added || '0', 10);
    });
    sortedCards.forEach(function (card) { grid.appendChild(card); });
  }

  [searchInput, genreFilter, availabilityFilter, sortFilter].forEach(function (el) {
    if (el) el.addEventListener('input', applyFilters);
    if (el) el.addEventListener('change', applyFilters);
  });

  applyFilters();
}

// ---------------------------------------------------------------------------
// Simple client-side table pagination (used on Circulation History)
// ---------------------------------------------------------------------------
function initTablePagination(tableId, navId, pageSize) {
  const table = document.getElementById(tableId);
  const nav = document.getElementById(navId);
  if (!table) return;
  const rows = Array.from(table.querySelectorAll('tbody tr.history-row'));
  if (rows.length <= pageSize) return;

  let currentPage = 1;
  const totalPages = Math.ceil(rows.length / pageSize);

  function renderPage(page) {
    currentPage = page;
    rows.forEach(function (row, index) {
      const rowPage = Math.floor(index / pageSize) + 1;
      row.classList.toggle('d-none', rowPage !== page);
    });
    renderPagination();
  }

  function renderPagination() {
    let html = '<ul class="pagination justify-content-center">';
    for (let i = 1; i <= totalPages; i++) {
      html += '<li class="page-item ' + (i === currentPage ? 'active' : '') + '">' +
        '<button type="button" class="page-link" data-page="' + i + '">' + i + '</button></li>';
    }
    html += '</ul>';
    nav.innerHTML = html;
    nav.querySelectorAll('.page-link').forEach(function (btn) {
      btn.addEventListener('click', function () { renderPage(parseInt(btn.dataset.page, 10)); });
    });
  }

  renderPage(1);
}
