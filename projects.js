const PROJECTS_DATA = [
  {
    "name": "RAG com documentos sigilosos",
    "name_pt": "RAG com documentos sigilosos",
    "name_en": "RAG with Classified Documents",
    "coordinator": "Viviane Pereira Moreira",
    "team": ["Luciana Regina Bencke", "Dennis Giovani Balreira", "Aluno(a) X"],
    "description_pt": "Pesquisa e desenvolvimento de pipelines RAG para documentos sigilosos",
    "description_en": "Research and development of RAG pipelines for classified documents.",
    "start_date": "2025-03-01",
    "keywords": ["RAG", "NLP", "LLMs"]
  },
  {
    "name": "Planejamento Multiagente para Robótica",
    "name_pt": "Planejamento Multiagente para Robótica",
    "name_en": "Multi-agent Planning for Robotics",
    "coordinator": "André Grahl Pereira",
    "team": ["Lucas Nunes Alegre", "Aluno(a) Y"],
    "description_pt": "Algoritmos de busca heurística e coordenação multiagente para navegação e tomada de decisão em robôs autônomos.",
    "description_en": "Heuristic search algorithms and multi-agent coordination for navigation and decision-making in autonomous robots.",
    "start_date": "2024-09-15",
    "keywords": ["Planning", "Multi-agent", "Robotics", "Heuristic Search"]
  },
  {
    "name": "Neuro-symbolic Learning para Conhecimento Estruturado",
    "name_pt": "Neuro-symbolic Learning para Conhecimento Estruturado",
    "name_en": "Neuro-symbolic Learning for Structured Knowledge",
    "coordinator": "Joel Luis Carbonera",
    "team": ["Anderson Rocha Tavares", "Bruno Iochins Grisci"],
    "description_pt": "Integração de redes neurais com representação simbólica para melhorar raciocínio e explicabilidade em domínios complexos.",
    "description_en": "Integration of neural networks with symbolic representations to improve reasoning and explainability in complex domains.",
    "start_date": "2025-01-10",
    "keywords": ["Neuro-symbolic AI", "Knowledge Representation", "Deep Learning"]
  }
];

async function loadProjects() {
  return PROJECTS_DATA;
}

function getLang() {
  const langSwitch = document.getElementById('lang-switch');
  if (langSwitch) return langSwitch.checked ? 'en' : 'pt';
  return (localStorage.getItem('gia_lang') === 'en') ? 'en' : 'pt';
}

function uniq(arr) {
  return Array.from(new Set(arr)).sort((a, b) => a.localeCompare(b, 'pt-BR'));
}

function option(label, value) {
  const o = document.createElement('option');
  o.value = value;
  o.textContent = label;
  return o;
}

function matches(project, keyword) {
  if (keyword && !(project.keywords || []).includes(keyword)) return false;
  return true;
}

function formatDate(iso, lang) {
  if (!iso) return '';
  const [y, m, d] = iso.split('-').map(Number);
  if (!y || !m || !d) return iso;
  const dt = new Date(Date.UTC(y, m - 1, d));
  const locale = lang === 'en' ? 'en-US' : 'pt-BR';
  return dt.toLocaleDateString(locale, { timeZone: 'UTC' });
}

function projectDescription(p, lang) {
  // Supports BOTH formats:
  // 1) description_pt / description_en
  // 2) description: { pt: '...', en: '...' }
  // 3) legacy: description (single string)
  if (lang === 'en') {
    return p.description_en || (p.description && p.description.en) || p.description || '';
  }
  return p.description_pt || (p.description && p.description.pt) || p.description || '';
}

function renderProjects(projects, lang) {
  const grid = document.getElementById('projects-grid');
  const empty = document.getElementById('empty-state');
  grid.innerHTML = '';

  if (!projects.length) {
    empty.style.display = 'block';
    return;
  }
  empty.style.display = 'none';

  const labelCoordinator = lang === 'en' ? 'Coordinator' : 'Coordenador';
  const labelStart = lang === 'en' ? 'Start' : 'Início';
  const labelTeam = lang === 'en' ? 'Team' : 'Equipe';
  const localizedName = lang === 'en' ? (p => p.name_en || p.name) : (p => p.name_pt || p.name);

  for (const p of projects) {
    const card = document.createElement('div');
    card.className = 'project-card reveal'; // Added reveal animation too

    const h3 = document.createElement('h3');
    h3.textContent = localizedName(p) || (lang === 'en' ? 'Untitled project' : 'Projeto sem nome');

    const meta = document.createElement('div');
    meta.className = 'meta';
    meta.innerHTML = `
      <span><strong>${labelCoordinator}:</strong> ${p.coordinator || '-'}</span>
      <span><strong>${labelStart}:</strong> ${formatDate(p.start_date, lang) || '-'}</span>
    `;

    const desc = document.createElement('p');
    desc.className = 'small';
    desc.textContent = projectDescription(p, lang);

    const team = document.createElement('p');
    team.className = 'small';
    team.innerHTML = `<strong>${labelTeam}:</strong> ${(p.team || []).join(', ') || '-'}`;

    const badges = document.createElement('div');
    badges.className = 'badges';
    for (const k of (p.keywords || [])) {
      const b = document.createElement('span');
      b.className = 'badge keyword';
      b.textContent = k;
      badges.appendChild(b);
    }

    card.appendChild(h3);
    card.appendChild(meta);
    card.appendChild(desc);
    card.appendChild(team);
    card.appendChild(badges);
    grid.appendChild(card);
  }
}

function populateFilters(projects) {
  const keywordSel = document.getElementById('filter-keyword');
  const keywords = uniq(projects.flatMap(p => p.keywords || []));

  keywordSel.innerHTML = ''; // Reset options
  // Default label inside the select is fine in PT; UI title is bilingual in HTML.
  const allLabel = getLang() === 'en' ? 'All' : 'Todas';
  keywordSel.appendChild(option(allLabel, ''));
  for (const k of keywords) keywordSel.appendChild(option(k, k));
}

function updateFilterLabels() {
  const keywordSel = document.getElementById('filter-keyword');
  if (!keywordSel) return;
  const currentVal = keywordSel.value;
  // Re-populate to update "All/Todas" label while keeping selection if possible
  const projectsData = window._projectsData || [];
  if (projectsData.length) {
    populateFilters(projectsData);
    keywordSel.value = currentVal;
  }
}

function wireFiltering(allProjects) {
  const keywordSel = document.getElementById('filter-keyword');

  function apply() {
    const keyword = keywordSel.value;
    const filtered = allProjects.filter(p => matches(p, keyword));
    renderProjects(filtered, getLang());
  }

  keywordSel.addEventListener('change', apply);
  window.addEventListener('gia:lang', apply);
  apply();
}

(async function init() {
  try {
    const projects = await loadProjects();
    window._projectsData = projects; // Store for re-rendering filters
    populateFilters(projects);
    wireFiltering(projects);
    window.addEventListener('gia:lang', () => {
      updateFilterLabels();
    });
  } catch (e) {
    const empty = document.getElementById('empty-state');
    empty.style.display = 'block';
    empty.textContent = 'Erro ao carregar projetos: ' + e.message;
  }
})();
