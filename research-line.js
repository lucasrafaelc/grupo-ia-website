async function loadData() {
  const [areasRes, profRes] = await Promise.all([
    fetch('research_areas.json'),
    fetch('professors.json')
  ]);
  if (!areasRes.ok) throw new Error('Falha ao carregar research_areas.json');
  if (!profRes.ok) throw new Error('Falha ao carregar professors.json');
  const areas = await areasRes.json();
  const profs = await profRes.json();
  return { areas, profs };
}

function byNameMap(profs) {
  const m = new Map();
  for (const p of profs) m.set(p.name, p);
  return m;
}

function render(area, profMap) {
  const titlePT = document.getElementById('title-pt');
  const titleEN = document.getElementById('title-en');
  const descPT = document.getElementById('desc-pt');
  const descEN = document.getElementById('desc-en');
  const kwWrap = document.getElementById('keywords');
  const profList = document.getElementById('professors-list');

  titlePT.textContent = area.name_pt;
  titleEN.textContent = area.name_en;
  descPT.textContent = area.description_pt;
  descEN.textContent = area.description_en;

  kwWrap.innerHTML = '';
  for (const k of (area.keywords || [])) {
    const b = document.createElement('span');
    b.className = 'badge keyword';
    b.textContent = k;
    kwWrap.appendChild(b);
  }

  profList.innerHTML = '';
  const names = (area.professors || []);
  if (!names.length) {
    profList.innerHTML = '<div class="empty-state">Nenhum professor associado a esta linha (edite research_areas.json).</div>';
    return;
  }

  const ul = document.createElement('ul');
  ul.style.display = 'grid';
  ul.style.gridTemplateColumns = 'repeat(auto-fit, minmax(280px, 1fr))';
  ul.style.gap = '1rem';

  for (const n of names) {
    const p = profMap.get(n);
    const li = document.createElement('li');
    li.className = 'card';

    const h3 = document.createElement('h3');
    h3.textContent = n;

    const small = document.createElement('p');
    small.className = 'small';
    small.textContent = p?.interests || '';

    const link = document.createElement('a');
    link.className = 'team-link';
    link.href = p?.website || '#';
    link.target = p?.website ? '_blank' : '_self';
    link.textContent = p?.website ? 'Website ↗' : 'Sem link';

    li.appendChild(h3);
    li.appendChild(small);
    li.appendChild(link);
    ul.appendChild(li);
  }

  profList.appendChild(ul);

  // --- Render Featured Projects ---
  const projContainer = document.getElementById('featured-projects');
  if (projContainer && window.PROJECTS_DATA) {
    const relevantProjects = window.PROJECTS_DATA.filter(p => overlap(p.keywords, area.keywords));

    if (relevantProjects.length) {
      projContainer.innerHTML = '';
      // reuse render logic or simple manual render to avoid dependency on projects.js render function if it's not exposed
      // projects.js renderProjects takes container as arg? No, it hardcodes #projects-grid.
      // So we implement a mini-render here.
      relevantProjects.slice(0, 3).forEach(p => {
        const card = document.createElement('div');
        card.className = 'project-card reveal';
        // minimal render
        const title = (document.documentElement.lang === 'en' ? p.name_en : p.name_pt) || p.name;
        card.innerHTML = `<h3>${title}</h3><p class="small">${document.documentElement.lang === 'en' ? p.description_en : p.description_pt}</p>`;
        projContainer.appendChild(card);
      });
    } else {
      projContainer.innerHTML = '<p class="text-muted">Nenhum projeto vinculado ainda.</p>';
    }
  }

  // --- Render Recent Pubs ---
  const pubContainer = document.getElementById('area-pubs');
  if (pubContainer && window.PUBLICATIONS_DATA) {
    // simple keyword overlap
    const relevantPubs = window.PUBLICATIONS_DATA.filter(p => overlap(p.keywords, area.keywords));

    if (relevantPubs.length) {
      pubContainer.innerHTML = '';
      relevantPubs.slice(0, 5).forEach(p => {
        const item = document.createElement('div');
        item.className = 'pub-item reveal';
        item.innerHTML = `
            <strong>${p.title}</strong>
            <div class="pub-authors">${p.authors}</div>
            <div class="pub-venue">${p.venue} &bull; ${p.year}</div>
        `;
        pubContainer.appendChild(item);
      });
    } else {
      pubContainer.innerHTML = '<p class="text-muted">Nenhuma publicação recente encontrada.</p>';
    }
  }

  if (window.initScrollReveal) setTimeout(window.initScrollReveal, 200);
}

function overlap(arr1, arr2) {
  if (!arr1 || !arr2) return false;
  const lower2 = arr2.map(s => s.toLowerCase());
  return arr1.some(item => lower2.includes(item.toLowerCase()));
}

(async function init() {
  const areaId = document.body.getAttribute('data-area-id');
  try {
    const { areas, profs } = await loadData();
    const area = areas.find(a => a.id === areaId);
    if (!area) throw new Error('Linha de pesquisa não encontrada (id=' + areaId + ')');

    const profMap = byNameMap(profs);

    // Listen for lang change to re-render
    render(area, profMap);
    window.addEventListener('gia:lang', () => render(area, profMap));

  } catch (e) {
    console.error(e);
    // Silent fail or minimal error
  }
})();
