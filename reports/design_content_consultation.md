# Consultoria de Design e Conteúdo - Grupo de Inteligência Artificial

Com base na análise do código atual e datafiles, aqui estão sugestões concretas para elevar o nível do site, tornando-o mais moderno, impactante e alinhado com grupos de pesquisa de ponta globalmente.

## 1. Sugestões Visuais (UI/UX)

O design atual é funcional e limpo ("Clean Academic"), mas pode ser percebido como "simples demais" para um grupo que trabalha com IA de ponta.

### A. Estética "High-Tech Premium"
Para impressionar (o fator "WOW"), sugiro adotar uma estética mais moderna:
-   **Paleta de Cores**: Mantenha o Azul UFRGS (`#004080`) como base, mas introduza:
    -   **Gradientes Sutis**: Use gradientes suaves de azul-profundo para ciano ou roxo em fundos de seções ou botões.
    -   **Dark Mode Opcional**: Sites de tecnologia frequentemente oferecem modo escuro.
    -   **Glassmorphism**: Use fundos translúcidos com desfoque (`backdrop-filter: blur(10px)`) nos cards de pesquisa e no header, para dar profundidade.
-   **Tipografia**:
    -   A fonte *Inter* é excelente. Considere usar pesos mais ousados (**ExtraBold**) para títulos grandes e talvez uma fonte monospaced (tipo código, como *JetBrains Mono* ou *Fira Code*) para pequenos detalhes (tags, datas), reforçando a identidade "computacional".

### B. Micro-interações e Dinamismo
Um site estático não precisa parecer parado.
-   **Animações de Entrada**: Ao rolar a página, os elementos (textos, cards) devem aparecer suavemente (`fade-in-up`).
-   **Cards Interativos**: Ao passar o mouse nos cards de pesquisa, eles podem não apenas subir, mas também brilhar levemente (efeito "glow" na borda).
-   **Galeria Dinâmica**: A galeria atual é estática. Um layout tipo "Masonry" (tijolos) ou um carrossel moderno ficaria mais atraente.

### C. Melhoria na Apresentação de Dados
-   **Ícones nas Áreas de Pesquisa**: O `research_areas.json` tem IDs (`ml-kr`, `nlp`). Adicione ícones SVG ou ilustrações 3D abstratas para cada área. Texto puro cansa a vista.
-   **Badges de Publicação**: No `publications.json`, diferencie visualmente "Conference - Full Paper" (mais prestígio) de "Preprint". Use cores diferentes para as tags de venue (ex: tag dourada para "NeurIPS/AAAI").

---

## 2. Sugestões de Conteúdo

O conteúdo atual é informativo, mas falta "Storytelling" e "Call to Action".

### A. Página Inicial (Header/Hero)
-   **Tagline de Impacto**: "Pioneirismo e Excelência" é bom, mas genérico.
    -   *Sugestão*: "Moldando o Futuro da Inteligência Artificial no Sul do Brasil."
-   **Prova Social Imediata**: Logo abaixo do Hero, adicione uma faixa com logos dos parceiros ou conferências onde publicam (Google Scholar, CNPq, Capes, Logos de conferências como AAAI, NeurIPS).

### B. Seção "Sobre" (Storytelling)
-   **História e Legado**: O grupo é novo ou antigo? Adicione uma linha do tempo (timeline) visual destacando marcos importantes do grupo (fundação, prêmios, grandes projetos).
-   **Impacto Real**: Adicione uma seção "Impacto na Sociedade". Como as pesquisas em saúde (mencionadas na equipe) estão ajudando pacientes reais?

### C. Projetos (`projects.html`)
-   **Status Visual**: Adicione claramente o status [Em Andamento] ou [Concluído] com cores (Verde/Cinza).
-   **Financiadores**: Adicione logos das agências de fomento (CNPq, FAPERGS) em cada card de projeto. Isso traz credibilidade.

### D. Chamada para Ação (Join Us / Oportunidades)
-   **Falta Crítica**: Não vi uma seção clara sobre como um aluno pode entrar no grupo.
-   **Sugestão**: Crie uma seção "Junte-se ao Grupo" (ou página separada) explicando:
    -   Processo seletivo para Iniciação Científica.
    -   Requisitos para Mestrado/Doutorado.
    -   Link direto para contato ou formulário de interesse.

### E. Publicações (`publications.html`)
-   **Destaques (Selected Papers)**: Em vez de apenas uma lista cronológica, crie uma seção "Publicações em Destaque" no topo, com os 3-5 papers mais impactantes ou premiados do grupo.
-   **Links Úteis**: Adicione links para **PDF**, **Code** (GitHub) e **Slides** em cada publicação. A comunidade de IA valoriza muito o acesso ao código (`url_code`, `url_pdf` no JSON).

## 3. Resumo da Estratégia Recomendada

1.  **Imediato**: Adicionar seção "Junte-se a nós" e links para código/PDF nas publicações.
2.  **Curto Prazo**: Refinar o CSS para adotar "Glassmorphism" e animações suaves.
3.  **Médio Prazo**: Enriquecer o JSON com ícones para áreas e logos de financiadores.

## 4. Estratégia de Uso de Imagens (Nova)

Para mitigar a aridez do texto e aumentar a conexão emocional, sugiro a inclusão estratégica de imagens:

### A. Background Hero Imersivo
Em vez de um fundo sólido, usar uma imagem abstrata "High-Tech" (redes neurais, conexões) com sobreposição de cor (overlay) no Hero da página inicial. Isso define o tom imediatamente.

### B. Cabeçalhos de Página (Research Areas)
Cada página de área de pesquisa (`research-*.html`) deve ter um banner visual temático (ex: Robôs para Robótica, Grafo para ML) logo abaixo do menu, antes do título.

### C. Avatares da Equipe
Adicionar fotos de rosto (ou placeholders profissionais) nos cards da equipe. Rostos humanos geram confiança e aproximação.

### D. Imagens Geradas (Placeholders)
Como passo inicial, utilizaremos IA para gerar esses assets com uma estética coesa (Azul/Ciano/Branco) para validar o layout antes de capturar fotos reais.
