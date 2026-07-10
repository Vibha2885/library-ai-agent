/* ═══════════════════════════════════════════════════════════════
   Library AI Agent — Book Search JavaScript
   Handles: Real-time search, filters, results rendering
═══════════════════════════════════════════════════════════════ */

let searchDebounce = null;

document.addEventListener('DOMContentLoaded', () => {
  // Wire up filter changes for live search
  ['filterSubject', 'filterCourse', 'filterSemester', 'filterDifficulty', 'filterAvailable'].forEach(id => {
    const el = document.getElementById(id);
    if (el) {
      el.addEventListener('change', () => doSearch());
      if (el.tagName === 'INPUT') {
        el.addEventListener('input', () => {
          clearTimeout(searchDebounce);
          searchDebounce = setTimeout(doSearch, 300);
        });
      }
    }
  });

  // Query param pre-fill
  const params = new URLSearchParams(window.location.search);
  const q = params.get('q');
  if (q) {
    document.getElementById('searchQuery').value = q;
    doSearch();
  }
});

function doSearch() {
  const q         = document.getElementById('searchQuery')?.value.trim() || '';
  const subject   = document.getElementById('filterSubject')?.value.trim() || '';
  const course    = document.getElementById('filterCourse')?.value || '';
  const semester  = document.getElementById('filterSemester')?.value || '0';
  const diff      = document.getElementById('filterDifficulty')?.value || '';
  const avail     = document.getElementById('filterAvailable')?.checked ? 'true' : 'false';

  const params = new URLSearchParams({ q, subject, course, semester, difficulty: diff, available_only: avail });

  const resultsDiv = document.getElementById('searchResults');
  resultsDiv.innerHTML = `
    <div class="text-center py-5">
      <div class="spinner-border text-accent" style="width:2.5rem;height:2.5rem"></div>
      <p class="mt-3 text-muted">Searching library catalogue...</p>
    </div>`;

  fetch(`/api/books/search?${params}`)
    .then(r => r.json())
    .then(data => renderResults(data.results, data.count))
    .catch(() => {
      resultsDiv.innerHTML = '<div class="alert alert-danger">Search failed. Please try again.</div>';
    });
}

function clearFilters() {
  document.getElementById('searchQuery').value = '';
  document.getElementById('filterSubject').value = '';
  document.getElementById('filterCourse').value = '';
  document.getElementById('filterSemester').value = '0';
  document.getElementById('filterDifficulty').value = '';
  document.getElementById('filterAvailable').checked = false;
  document.getElementById('searchResults').innerHTML = `
    <div class="text-center py-5 text-muted" id="searchPlaceholder">
      <i class="bi bi-search display-4 d-block mb-3 opacity-25"></i>
      <p>Enter a search term or apply filters to find books</p>
      <button class="btn btn-accent" onclick="doSearch()">Show All Books</button>
    </div>`;
}

function renderResults(books, count) {
  const container = document.getElementById('searchResults');

  if (!books || books.length === 0) {
    container.innerHTML = `
      <div class="text-center py-5">
        <i class="bi bi-search display-4 d-block mb-3 text-muted opacity-25"></i>
        <h5>No books found</h5>
        <p class="text-muted">Try different keywords or remove some filters.</p>
        <button class="btn btn-outline-primary" onclick="clearFilters()">Clear Filters</button>
      </div>`;
    return;
  }

  let html = `
    <div class="d-flex justify-content-between align-items-center mb-4">
      <p class="mb-0 text-muted"><strong class="text-primary">${count}</strong> book${count !== 1 ? 's' : ''} found</p>
      <span class="badge bg-accent-subtle text-accent">${count} result${count !== 1 ? 's' : ''}</span>
    </div>
    <div class="row g-4">`;

  books.forEach(book => {
    const avail = book.available_copies > 0;
    const authorsStr = book.authors.slice(0, 2).join(', ') + (book.authors.length > 2 ? ' et al.' : '');
    const tagsHtml = (book.tags || []).slice(0, 3).map(t => `<span class="book-tag">${t}</span>`).join('');
    const descShort = (book.description || '').substring(0, 90) + (book.description?.length > 90 ? '...' : '');

    html += `
      <div class="col-md-6 col-lg-4 col-xl-3">
        <div class="book-card h-100">
          <div class="book-card-header">
            <span class="book-category-badge">${book.category}</span>
            <span class="availability-badge ${avail ? 'available' : 'unavailable'}">
              <i class="bi bi-${avail ? 'check' : 'x'}-circle"></i>
              ${avail ? book.available_copies + ' Avail.' : 'Unavailable'}
            </span>
          </div>
          <div class="book-card-body">
            <h6 class="book-title">${book.title}</h6>
            <p class="book-authors text-muted small">${authorsStr}</p>
            <p class="book-desc text-muted small">${descShort}</p>
            <div class="book-tags">${tagsHtml}</div>
          </div>
          <div class="book-card-footer">
            <div class="book-meta small text-muted">
              <span><i class="bi bi-star-fill text-warning"></i> ${book.rating}</span> &bull;
              <span>${book.difficulty}</span> &bull;
              <span>${book.year}</span>
            </div>
            <div class="d-flex gap-2 mt-2">
              <a href="/books/${book.id}" class="btn btn-sm btn-outline-primary flex-grow-1">Details</a>
              <button class="btn btn-sm ${avail ? 'btn-accent' : 'btn-outline-secondary'}"
                onclick="reserveFromSearch('${book.id}', this)">
                ${avail ? 'Reserve' : 'Waitlist'}
              </button>
            </div>
          </div>
        </div>
      </div>`;
  });

  html += '</div>';
  container.innerHTML = html;
}

function reserveFromSearch(bookId, btn) {
  btn.disabled = true;
  btn.innerHTML = '<span class="spinner-border spinner-border-sm"></span>';
  fetch(`/api/books/${bookId}/reserve`, { method: 'POST' })
    .then(r => r.json())
    .then(data => {
      btn.innerHTML = data.success ? '<i class="bi bi-check"></i>' : '<i class="bi bi-clock"></i>';
      btn.className = data.success ? 'btn btn-sm btn-success' : 'btn btn-sm btn-warning';
      showToast(data.message, data.success ? 'success' : 'warning');
    });
}
