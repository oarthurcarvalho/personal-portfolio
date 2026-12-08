"""Conteúdo inicial do site, transcrito do protótipo (design/kit/prototipo).

Usado pelo comando criar_estrutura. Depois da primeira carga, o conteúdo vive
no admin do Wagtail: editar este arquivo não muda páginas que já existem.

[PREENCHER] marca o que o protótipo não define e precisa ser confirmado:
- Spotify: o protótipo mostra o ano como [ANO]; a data 2025-06-01 vem do card.
- Posts: as datas são provisórias (só definem a ordem) e os slugs foram encurtados.
"""

import datetime as dt

# ---------------------------------------------------------------- Página inicial

HOME = {
    "title": "Início",
    "slug": "inicio",
    "hero_title": "Olá, eu sou Arthur e sou",
    "hero_highlight": "Cientista de Dados",
    "hero_bio": (
        "<p>Engenheiro eletricista de formação, hoje trabalho como Engenheiro de Dados e BI "
        "e construo projetos de Machine Learning de ponta a ponta, da coleta ao modelo "
        "publicado. <b>Foco em dados públicos.</b></p>"
    ),
    "about_intro": (
        "Me formei em Engenharia Elétrica com ênfase em Sistemas Eletrônicos e migrei para "
        "Ciência de Dados e Machine Learning. Analisando sinais e circuitos aprendi a modelar "
        "sistemas e a desconfiar de resultado bom demais. Hoje aplico isso a dados públicos e "
        "abertos, em projetos completos e com código público."
    ),
    "about_steps": [
        {
            "label": "01 · Formação",
            "title": "Engenharia Elétrica",
            "text": "Ênfase em Sistemas Eletrônicos. Base em matemática, sinais, "
                    "instrumentação e modelagem de sistemas.",
        },
        {
            "label": "02 · Transição",
            "title": "Ciência de Dados e ML",
            "text": "Estudo e projetos próprios em Python, estatística e Machine Learning, "
                    "com dados públicos como matéria-prima.",
        },
        {
            "label": "03 · Hoje",
            "title": "Engenheiro de Dados e BI",
            "text": "Na Incentivar: views em Athena/Trino sobre S3 e Parquet, dashboards em "
                    "Power BI e automações em Python.",
        },
    ],
    "skills_intro": (
        "As linguagens, bibliotecas e ferramentas que uso para levar um projeto da coleta de "
        "dados ao deploy."
    ),
    "skills": [
        {
            "title": "Languages",
            "skills": [
                {"name": "Python", "devicon": "devicon-python-plain", "svg_icon": ""},
                {"name": "R", "devicon": "devicon-r-plain", "svg_icon": ""},
                {"name": "SQL", "devicon": "", "svg_icon": "skill-db"},
                {"name": "Bash", "devicon": "devicon-bash-plain", "svg_icon": ""},
            ],
        },
        {
            "title": "Libraries & ML",
            "skills": [
                {"name": "Pandas", "devicon": "devicon-pandas-plain", "svg_icon": ""},
                {"name": "Scikit-Learn", "devicon": "devicon-scikitlearn-plain", "svg_icon": ""},
                {"name": "NumPy", "devicon": "devicon-numpy-plain", "svg_icon": ""},
                {"name": "Matplotlib / Seaborn",
                 "devicon": "devicon-matplotlib-plain devicon-seaborn-plain", "svg_icon": ""},
            ],
        },
        {
            "title": "Technologies & Cloud",
            "skills": [
                {"name": "Azure", "devicon": "devicon-azure-plain", "svg_icon": ""},
                {"name": "Airflow", "devicon": "devicon-apacheairflow-plain", "svg_icon": ""},
                {"name": "Git", "devicon": "devicon-git-plain", "svg_icon": ""},
                {"name": "Docker", "devicon": "devicon-docker-plain", "svg_icon": ""},
            ],
        },
    ],
    "projects_intro": (
        "Projetos de ponta a ponta com dados abertos e código público. Clique em um projeto "
        "para ver o problema de negócio, a abordagem e os links."
    ),
    "blog_intro": "Bastidores dos projetos: decisões, erros e o que aprendi no caminho.",
    "contact_intro": "Quer conversar sobre dados, um projeto ou uma vaga? Me escreva por aqui.",
}

# ---------------------------------------------------------------- Páginas de lista

PROJECT_INDEX = {
    "title": "Todos os projetos",
    "slug": "projetos",
    "intro": "Todos os projetos, do mais recente para o mais antigo.",
}

BLOG_INDEX = {
    "title": "Todos os posts",
    "slug": "blog",
    "intro": "Bastidores dos projetos, do post mais recente para o mais antigo.",
}

# ---------------------------------------------------------------- Projetos
# summary e date vêm do card do index.html; o resto, do objeto PROJECTS.
# categories na ordem do data-category: a primeira é a principal.
# A capa é design/kit/assets/capas/<slug>.svg (decorativa: cover_alt vazio).

PROJECTS = [
    {
        "slug": "brawl",
        "title": "Brawl Stars — retenção de jogadores",
        "summary": "Pipeline próprio com painel de ~15 mil jogadores e battlelogs diários para "
                   "entender e prever o abandono do jogo.",
        "date": dt.date(2026, 11, 20),
        "categories": ["eng", "ml"],
        "status": "em_andamento",
        "stack": "Python, Airflow, PySpark, Databricks, MLflow",
        "problem": "Jogos mobile vivem de retenção. O projeto monta uma base própria para "
                   "entender quem abandona o jogo e quando, segmentando jogadores por nível.",
        "approach": [
            "Coletores próprios da API oficial, orquestrados no Airflow 2 com DAG semanal do "
            "painel de jogadores.",
            "Painel de cerca de 15 mil jogadores de rankings e clubes de Brasil, Argentina, "
            "Portugal e Europa, classificados em iniciante, intermediário e top.",
            "Coleta diária de battlelogs por cerca de 6 meses para rotular o churn.",
            "Próxima fase no Databricks: PySpark, Delta Lake, KMeans e MLflow.",
        ],
        "github_url": "https://github.com/oarthurcarvalho/brawl-stars",
        "demo_url": "",
    },
    {
        "slug": "baywheels",
        "title": "Bay Wheels — demanda de bikeshare",
        "summary": "Demanda horária e risco de estação vazia ou cheia no bikeshare de São "
                   "Francisco, para orientar o rebalanceamento.",
        "date": dt.date(2026, 10, 10),
        "categories": ["analise", "ml"],
        "status": "em_andamento",
        "stack": "Python, Pandas, Airflow",
        "problem": "Estações vazias ou lotadas geram viagens perdidas e custo de "
                   "rebalanceamento. São dois modelos: risco de estação vazia ou cheia e "
                   "previsão de demanda horária por estação.",
        "approach": [
            "Coleta de viagens, status das estações e clima do sistema de São Francisco.",
            "Inspirado no artigo de Seul (IET ITS, 2020), com atenção a variáveis que vazam "
            "informação do alvo.",
        ],
        "github_url": "https://github.com/oarthurcarvalho/bay-wheels-bikeshare",
        "demo_url": "",
    },
    {
        "slug": "olist",
        "title": "Olist — churn de vendedores",
        "summary": "Antecipa quais vendedores do marketplace vão parar de vender, para o time "
                   "de relacionamento agir antes do churn.",
        "date": dt.date(2026, 10, 1),
        "categories": ["ml"],
        "status": "em_andamento",
        "stack": "Python, SQL, Scikit-Learn",
        "problem": "Vendedores que deixam de vender reduzem a oferta do marketplace. O objetivo "
                   "é identificar com antecedência quais vendedores têm maior risco de churn, "
                   "para que o time de relacionamento aja antes.",
        "approach": [
            "Modelo de classificação de churn já treinado.",
            "Próximos passos: EDA documentada, README e deploy.",
        ],
        "github_url": "https://github.com/oarthurcarvalho/olist-ml-models",
        "demo_url": "",
    },
    {
        "slug": "allinsurance",
        "title": "All Insurance — cross-sell de seguro auto",
        "summary": "Ranqueia clientes do plano de saúde pela chance de comprar seguro auto, "
                   "para o time de vendas ligar primeiro para quem tem mais propensão.",
        "date": dt.date(2026, 9, 15),
        "categories": ["ml"],
        "status": "concluido",
        "stack": "Python, Pandas, Scikit-Learn",
        "problem": "A seguradora quer oferecer seguro auto para os clientes do plano de saúde, "
                   "mas o time de vendas tem capacidade limitada de ligações. O modelo ordena a "
                   "base pela chance de aceitar a oferta, para que as ligações comecem por quem "
                   "tem mais propensão.",
        "approach": [
            "Classificação binária do interesse no seguro auto.",
            "Lista de clientes ordenada por propensão para priorizar o time comercial.",
            "Código e notebooks públicos no GitHub.",
        ],
        "github_url": "https://github.com/oarthurcarvalho/all-insurance",
        "demo_url": "",
    },
    {
        "slug": "poda1746",
        "title": "1746 — SLA da poda de árvores no Rio",
        "summary": "Os pedidos de poda feitos ao 1746 são atendidos no prazo? Análise do SLA "
                   "por bairro com dados abertos do data.rio.",
        "date": dt.date(2026, 8, 1),
        "categories": ["analise"],
        "status": "em_breve",
        "stack": "Python, Pandas, data.rio",
        "problem": "Os pedidos de poda de árvore feitos ao 1746, a central de atendimento da "
                   "Prefeitura do Rio, são atendidos dentro do prazo? Onde e em que época do "
                   "ano o SLA estoura?",
        "approach": [
            "Dados abertos do data.rio.",
            "Análise do tempo de atendimento por bairro e período.",
        ],
        "github_url": "",
        "demo_url": "",
    },
    {
        "slug": "spotify",
        "title": "Spotify — pipeline de histórico de escuta",
        "summary": "Coletor do meu histórico de escuta rodando a cada 2 horas na AWS, e o que "
                   "aprendi sobre custo de banco em nuvem.",
        "date": dt.date(2025, 6, 1),  # [PREENCHER] o protótipo mostra o ano como [ANO]
        "categories": ["eng"],
        "status": "em_producao",
        "stack": "Python, AWS",
        "problem": "Guardar meu próprio histórico de escuta de forma contínua e usá-lo como "
                   "laboratório de engenharia de dados em nuvem.",
        "approach": [
            "Coleta automática a cada 2 horas na AWS.",
            "Lição de arquitetura: o custo chegou a cerca de R$ 100 por mês, a maior parte "
            "vinda do banco de dados.",
        ],
        "github_url": "",
        "demo_url": "",
    },
]

# ---------------------------------------------------------------- Posts

POST_CATEGORIES = ["Machine Learning", "Engenharia de Dados", "Cloud"]

POSTS = [
    {
        "slug": "vazamento-de-dados-bay-wheels",  # [PREENCHER] slug encurtado
        "title": "Vazamento de dados em artigos de previsão: revisitando o estudo de Seul com "
                 "a Bay Wheels",
        "summary": "Como variáveis que carregam informação do alvo inflam os resultados de um "
                   "artigo, e o que muda ao refazer a análise com dados da Bay Wheels.",
        "category": "Machine Learning",
        "date": dt.date(2026, 12, 1),  # [PREENCHER] data provisória
    },
    {
        "slug": "painel-brawl-stars-airflow",  # [PREENCHER] slug encurtado
        "title": "Montando um painel de 15 mil jogadores de Brawl Stars com Airflow",
        "summary": "Coletores próprios da API, DAG semanal no Airflow 2 e os critérios para "
                   "montar um painel equilibrado de jogadores.",
        "category": "Engenharia de Dados",
        "date": dt.date(2026, 11, 15),  # [PREENCHER] data provisória
    },
    {
        "slug": "custo-banco-spotify-aws",  # [PREENCHER] slug encurtado
        "title": "Quando o banco custa mais que o pipeline: lições do meu coletor do Spotify "
                 "na AWS",
        "summary": "Um coletor que roda a cada 2 horas, por que o custo chegou a cerca de "
                   "R$ 100 por mês e o que eu mudaria na arquitetura.",
        "category": "Cloud",
        "date": dt.date(2026, 11, 1),  # [PREENCHER] data provisória
    },
]
