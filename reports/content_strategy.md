# Estratégia de Conteúdo e Melhorias de Exibição

## 1. Diagnóstico Geral
O site possui uma excelente estrutura técnica ("esqueleto"), mas o "músculo" (conteúdo) ainda é genérico ou superficial em áreas chave. Para um grupo de pesquisa de excelência, o conteúdo precisa transmitir autoridade, atividade constante e impacto.

## 2. Conteúdos a Incluir ou Melhorar

### 📚 A. Ensino (Teaching) - *Prioridade Alta*
**Situação Atual**: Lista genérica de programas (Graduação, Pós).
**Melhoria**: Transformar em um **"Catálogo de Disciplinas"**.
- **O que incluir**:
    - Nome e Código da disciplina (ex: "INF01048 - Inteligência Artificial").
    - Professor responsável (com link para o perfil).
    - Ementa resumida de 1 linha.
    - Link para página da disciplina (Moodle/Github).
**Sugestão de Exibição**: Grid de cards simples, separados por nível (Graduação vs Pós).

### 🔬 B. Páginas de Pesquisa (Research Areas)
**Situação Atual**: Apenas título, descrição breve e lista de professores.
**Melhoria**: Transformar em **"Hub da Área"**.
- **O que incluir**:
    - **Projetos em Destaque**: Listar os 2-3 principais projetos ativos daquela área específica.
    - **Publicações Recentes**: Filtrar automaticamente as 5 publicações mais recentes desta área (requer adicionar tag de área no JSON de publicações).
    - **Ferramentas/Datasets**: Links para recursos criados pelo grupo (GitHub).

### 📰 C. Notícias
**Situação Atual**: Lista textual simples.
**Melhoria**: Adicionar **Categorização Visual**.
- **O que incluir**: Tags coloridas como `[Evento]`, `[Publicação]`, `[Defesa]`, `[Award]`.
- **Exibição**: Adicionar ícones correspondentes ao tipo de notícia.

### 👥 D. Equipe (Alumni)
**Situação Atual**: Apenas equipe atual.
**Melhoria**: Criar seção **"Ex-Alunos / Alumni"**.
- Mostrar onde estão agora (ex: "Pesquisador no Google DeepMind", "Professor na USP"). Isso valida a qualidade da formação do grupo.

### 📊 E. Estatísticas de Impacto (Home)
**Sugestão**: Adicionar uma faixa de "Stats" na Home.
- "10+ Anos de História"
- "200+ Artigos Publicados"
- "40+ Projetos Concluídos"

## 3. Plano de Implementação Sugerido

1.  **Enriquecer JSONs**:
    - Atualizar `professors.json` com disciplinas que lecionam.
    - Adicionar campo `area` em `publications.json` para permitir filtros por página.
2.  **Criar Componentes**:
    - `CourseCard` para a página de ensino.
    - `StatsBar` para a Home.
3.  **Página Alumni**: Criar nova seção ou página dedicada.

Essa estratégia transforma o site de um "cartão de visitas estático" em um "portal de recursos" vivo.
