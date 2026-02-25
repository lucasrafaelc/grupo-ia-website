const COURSES_DATA = [
    {
        code: "INF01048",
        name_pt: "Inteligência Artificial",
        name_en: "Artificial Intelligence",
        level: "undergrad", // grad, undergrad, extension
        prof: "Prof. Joel Carbonera",
        desc_pt: "Fundamentos de IA: busca, representação de conhecimento, lógica e planejamento.",
        desc_en: "AI fundamentals: search, knowledge representation, logic, and planning.",
        url: "https://www.inf.ufrgs.br/site/"
    },
    {
        code: "INF01009",
        name_pt: "Computação Gráfica",
        name_en: "Computer Graphics",
        level: "undergrad",
        prof: "Prof. Anderson Tavares",
        desc_pt: "Algoritmos de renderização, modelagem geométrica e processamento de imagens.",
        desc_en: "Rendering algorithms, geometric modeling, and image processing.",
        url: "#"
    },
    {
        code: "CMP567",
        name_pt: "Aprendizado de Máquina",
        name_en: "Machine Learning",
        level: "grad",
        prof: "Prof. Barros",
        desc_pt: "Algoritmos supervisionados e não-supervisionados, redes neurais e teoria do aprendizado.",
        desc_en: "Supervised and unsupervised algorithms, neural networks, and learning theory.",
        url: "#"
    },
    {
        code: "CMP568",
        name_pt: "Processamento de Linguagem Natural",
        name_en: "Natural Language Processing",
        level: "grad",
        prof: "Prof. Viviane Moreira",
        desc_pt: "Modelos de linguagem, sintaxe, semântica e aplicações modernas (LLMs).",
        desc_en: "Language models, syntax, semantics, and modern applications (LLMs).",
        url: "#"
    },
    {
        code: "CMP599",
        name_pt: "Tópicos Especiais: Robótica Móvel",
        name_en: "Special Topics: Mobile Robotics",
        level: "grad",
        prof: "Prof. André Pereira",
        desc_pt: "Navegação, localização (SLAM) e planejamento de movimento.",
        desc_en: "Navigation, localization (SLAM), and motion planning.",
        url: "#"
    },
    {
        code: "INF01234",
        name_pt: "Ciência de Dados",
        name_en: "Data Science",
        level: "undergrad",
        prof: "Prof. Mariana Mendoza",
        desc_pt: "Coleta, análise e visualização de dados. Estatística computacional.",
        desc_en: "Data collection, analysis, and visualization. Computational statistics.",
        url: "#"
    }
];

(function () {
    function getLang() {
        const langSwitch = document.getElementById('lang-switch');
        if (langSwitch) return langSwitch.checked ? 'en' : 'pt';
        return localStorage.getItem('gia_lang') === 'en' ? 'en' : 'pt';
    }

    function renderCourses() {
        const grid = document.getElementById('courses-grid');
        if (!grid) return; // Not on teaching page or element missing

        grid.innerHTML = '';
        const lang = getLang();

        // Group by level maybe? For now just flat grid
        for (const c of COURSES_DATA) {
            const card = document.createElement('div');
            card.className = 'course-card reveal';

            const title = lang === 'en' ? c.name_en : c.name_pt;
            const desc = lang === 'en' ? c.desc_en : c.desc_pt;
            const labelUrl = lang === 'en' ? 'Course Page' : 'Página da Disciplina';

            let badgeColor = 'var(--primary-color)';
            let levelLabel = 'Graduação';
            if (c.level === 'grad') {
                badgeColor = 'var(--accent-color)';
                levelLabel = lang === 'en' ? 'Graduate' : 'Pós-Graduação';
            } else {
                levelLabel = lang === 'en' ? 'Undergrad' : 'Graduação';
            }

            card.innerHTML = `
        <div class="course-header">
           <span class="course-code">${c.code}</span>
           <span class="course-level" style="background:${badgeColor}">${levelLabel}</span>
        </div>
        <h3>${title}</h3>
        <p class="course-prof">${c.prof}</p>
        <p class="course-desc">${desc}</p>
        <a href="${c.url}" class="course-link" target="_blank">${labelUrl} ↗</a>
      `;
            grid.appendChild(card);
        }

        // Trigger animations if available
        if (window.initScrollReveal) setTimeout(window.initScrollReveal, 100);
    }

    document.addEventListener('DOMContentLoaded', renderCourses);
    window.addEventListener('gia:lang', renderCourses);
})();
