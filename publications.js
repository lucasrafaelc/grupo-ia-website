
function uniq(arr) {
  return Array.from(new Set(arr)).sort((a, b) => String(a).localeCompare(String(b)));
}

function option(text, value) {
  const o = document.createElement('option');
  o.value = value;
  o.textContent = text;
  return o;
}

function setupFilters() {
  const yearEl = document.getElementById('filter-year');
  const typeEl = document.getElementById('filter-type');
  const kwEl = document.getElementById('filter-keyword');

  // Pagination State
  const ITEMS_PER_PAGE = 20;
  let currentPage = 1;
  let filteredItems = []; // Store currently filtered items

  // Only select items in the main list for pagination
  const pubItems = document.querySelectorAll('#publications-list .pub-item');
  const items = Array.from(pubItems).map(item => ({
    el: item,
    year: item.dataset.year,
    type: item.dataset.type,
    keywords: (item.dataset.keywords || '').split(',').filter(Boolean)
  }));

  // Extract unique values for filters (from all items)
  const years = uniq(items.map(i => i.year)).sort((a, b) => Number(b) - Number(a));
  const types = uniq(items.map(i => i.type));
  const kws = uniq(items.flatMap(i => i.keywords));

  // Populate Selects
  if (yearEl) {
    yearEl.innerHTML = '';
    yearEl.appendChild(option('All years', ''));
    years.forEach(y => yearEl.appendChild(option(String(y), String(y))));
  }

  if (typeEl) {
    typeEl.innerHTML = '';
    typeEl.appendChild(option('All types', ''));
    types.forEach(t => typeEl.appendChild(option(t, t)));
  }

  if (kwEl) {
    kwEl.innerHTML = '';
    kwEl.appendChild(option('All keywords', ''));
    kws.forEach(k => kwEl.appendChild(option(k, k)));
  }

  function renderPagination() {
    const container = document.getElementById('pagination-controls');
    if (!container) return;

    container.innerHTML = '';
    const totalPages = Math.ceil(filteredItems.length / ITEMS_PER_PAGE);

    if (totalPages <= 1) return;

    // Prev Button
    const prevBtn = document.createElement('button');
    prevBtn.className = 'page-btn';
    prevBtn.textContent = '«';
    prevBtn.disabled = currentPage === 1;
    prevBtn.onclick = () => { if (currentPage > 1) { currentPage--; updateDisplay(); } };
    container.appendChild(prevBtn);

    // Page Numbers (Smart range: max 5 buttons)
    let startPage = Math.max(1, currentPage - 2);
    let endPage = Math.min(totalPages, startPage + 4);

    if (endPage - startPage < 4) {
      startPage = Math.max(1, endPage - 4);
    }

    for (let i = startPage; i <= endPage; i++) {
      const btn = document.createElement('button');
      btn.className = `page-btn ${i === currentPage ? 'active' : ''}`;
      btn.textContent = i;
      btn.onclick = () => { currentPage = i; updateDisplay(); };
      container.appendChild(btn);
    }

    // Next Button
    const nextBtn = document.createElement('button');
    nextBtn.className = 'page-btn';
    nextBtn.textContent = '»';
    nextBtn.disabled = currentPage === totalPages;
    nextBtn.onclick = () => { if (currentPage < totalPages) { currentPage++; updateDisplay(); } };
    container.appendChild(nextBtn);
  }

  function updateDisplay() {
    // Hide all items first
    items.forEach(i => i.el.style.display = 'none');

    // Calculate slice for current page
    const start = (currentPage - 1) * ITEMS_PER_PAGE;
    const end = start + ITEMS_PER_PAGE;
    const visibleItems = filteredItems.slice(start, end);

    // Show visible items
    visibleItems.forEach(i => {
      i.el.style.display = 'block';
      // Force reveal if using scroll reveal library
      if (i.el.classList.contains('reveal')) {
        i.el.classList.add('active');
        i.el.style.opacity = '1';
        i.el.style.transform = 'translateY(0)';
      }
    });

    renderPagination();

    const empty = document.getElementById('empty-state');
    if (empty) {
      empty.style.display = filteredItems.length > 0 ? 'none' : 'block';
    }
  }

  function apply() {
    const year = yearEl ? yearEl.value : '';
    const type = typeEl ? typeEl.value : '';
    const kw = kwEl ? kwEl.value : '';

    // Filter list
    filteredItems = items.filter(item => {
      let match = true;
      if (year && item.year !== year) match = false;
      if (type && item.type !== type) match = false;
      if (kw && !item.keywords.includes(kw)) match = false;
      return match;
    });

    currentPage = 1;
    updateDisplay();
  }

  if (yearEl) yearEl.addEventListener('change', apply);
  if (typeEl) typeEl.addEventListener('change', apply);
  if (kwEl) kwEl.addEventListener('change', apply);

  // Initial apply
  apply();
}

document.addEventListener('DOMContentLoaded', setupFilters);
