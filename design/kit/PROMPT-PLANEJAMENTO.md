Você é um tech lead experiente em Django e Wagtail. Quero que você planeje, passo a passo, a construção do meu portfólio pessoal e me dê uma previsão realista de quando ele fica pronto.

## Quem sou eu
- Arthur Carvalho, cientista de dados, engenheiro eletricista de formação. Hoje trabalho como Engenheiro de Dados e BI.
- Sei Python bem. Meu nível em Django: [nenhum / básico / intermediário]. Em Wagtail: [nenhum / básico].
- Vou construir com ajuda de IA para escrever o código.
- Disponibilidade: [X] horas por semana, começando em [data de início].
- Site atual: arthurcarvalho.me, estático, com os posts em Markdown commitados no GitHub (repositório oarthurcarvalho-portfolio). O novo site vai substituir esse.

## Objetivo
Um portfólio em Django + Wagtail onde eu escreva e publique projetos e posts pelo painel administrativo, com um editor por blocos, sem precisar fazer commit.

## Design (anexo: kit-design-arthur-carvalho.zip)
O design está pronto e deve ser seguido fielmente. O kit tem:
- LEIA-ME.md: tokens, componentes, regras de listagem e como usar no Django
- componentes/componentes.html: cada componente com o HTML e as classes do Tailwind prontos
- tokens/: tailwind.config.js, tokens.css e tokens.json
- css/: input.css (inclui os estilos do artigo) e highlight-theme.css
- prototipo/: site estático completo (index, projetos, blog, artigo), que é a referência de comportamento
- referencia/: capturas de todas as telas no desktop e no celular
- assets/: favicon, ícones e capas provisórias

## Páginas e regras
1. Início: hero (foto, título, bio e os botões Fale comigo, Projetos e Baixar currículo), Sobre (3 etapas), Skills (grade com logos do Devicon), Projetos, Blog, Contato e rodapé.
   - Projetos: filtro Todos / Machine Learning / Análise de Dados / Engenharia de Dados. Mostra no máximo 6, do mais recente para o mais antigo. O card abre um modal com problema, abordagem, stack e os botões Ver no GitHub e Ler artigo completo. Embaixo da grade, o botão Ver todos os projetos.
   - Blog: os 3 posts mais recentes e o botão Ver todos os posts.
   - Contato: formulário com nome, e-mail, empresa, assunto e mensagem.
2. Todos os projetos: lista paginada, 5 por página, do mais recente para o mais antigo, sem filtro.
3. Todos os posts: mesma regra, 5 por página.
4. Página do projeto ou post (artigo): categoria, ano, status, tempo de leitura, título, resumo, stack, botões GitHub e Demo, capa e o corpo em blocos.
5. Seletor PT | EN no topo: site bilíngue com wagtail-localize. A interface é traduzida com o i18n do Django; o conteúdo tem uma versão em inglês ligada à original, com tradução automática opcional (DeepL) como rascunho.

## Requisitos técnicos
- Django + Wagtail, Tailwind compilado (sem CDN em produção) e PostgreSQL.
- StreamField com os blocos: texto rico, imagem (legenda e largura de 50%, 75% ou 100%), código (linguagem, realce de sintaxe e botão copiar), destaque, tabela e duas imagens lado a lado.
- Projeto: título, resumo, data, categorias (mais de uma), status, stack, capa, problema, abordagem, links (GitHub e demo) e corpo do artigo.
- Post: título, resumo, data, categoria, capa e corpo.
- Formulário de contato que me envia e-mail e guarda as mensagens no admin, com proteção contra spam.
- SEO básico: meta tags, Open Graph, sitemap e URLs amigáveis. Favicon e manifest do kit.
- Hospedagem: [Render / Railway / Fly.io — me ajude a escolher], imagens em [S3 / Cloudinary] e o domínio arthurcarvalho.me.
- Migrar meus posts atuais em Markdown para o Wagtail.
- Repositório no GitHub com deploy automático.

## O que eu quero de você
1. Antes de planejar, me faça as perguntas que faltarem, no máximo 5.
2. Um plano em fases (por exemplo: setup, modelos e admin, templates, i18n, conteúdo, deploy e acabamento). Para cada fase: objetivo, tarefas pequenas (cada uma cabendo em uma sessão de 1 a 3 horas), critério de pronto, dependências e estimativa em horas.
3. A estrutura de pastas do projeto e os modelos do Wagtail, com nomes de classes e campos.
4. Um cronograma com datas reais, começando em [data de início] e com [X] horas por semana, incluindo margem para imprevistos. Informe a data provável de dois marcos:
   - MVP: site no ar com início, projetos e artigos.
   - Versão completa: bilíngue, com blog e posts migrados.
5. Os principais riscos e onde costumam acontecer atrasos.
6. Um checklist detalhado só da primeira semana.

Responda em português, em formato de documento que eu possa salvar.
