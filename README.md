# Site estático (exemplo)

Arquivos principais:
- index.html (home)
- projects.html (lista de projetos + filtros)
- research-*.html (páginas individuais das linhas de pesquisa)
- projects.json (dados dos projetos)
- research_areas.json (dados das linhas)
- professors.json (dados de professores para linkar nas páginas de linha)
- styles.css, base.js, projects.js, research-line.js

## Idiomas (PT/EN)
O switch PT/EN é persistido via `localStorage` (`gia_lang`).

Para os **projetos**, use campos bilíngues no JSON:
- `description_pt`
- `description_en`

(Compatível também com o formato alternativo `description: { "pt": "...", "en": "..." }`.)

## Como rodar
- Ao abrir direto no navegador (via `file://`), `fetch()` pode falhar em alguns navegadores por CORS em arquivos locais.
- Recomendado: servir via um servidor local, ex:
  - `python -m http.server 8000` (na pasta do site)
  - abrir http://localhost:8000

Em hospedagem estática (HTTP/HTTPS), o `fetch()` funciona normalmente.
