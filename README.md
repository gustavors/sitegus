# Site Pessoal — Gustavo Rodrigues da Silva (`gustavors.me`)

Site estático em HTML, CSS e JavaScript puros, construído seguindo os princípios do **Modern Web Guidance** e pronto para hospedagem em **Cloudflare Pages**, **Vercel**, **Netlify** ou **GitHub Pages** sem etapa de build.

## Estrutura de arquivos

```text
.
├── index.html                                    # Página inicial
├── servicos/
│   ├── index.html                                # Visão geral dos serviços
│   ├── seo-estrategico/index.html                # Página: SEO estratégico
│   ├── geo/index.html                            # Página: GEO — visibilidade em IA
│   ├── estrategia-de-conteudo/index.html         # Página: Estratégia de conteúdo
│   ├── posicionamento-e-autoridade/index.html    # Página: Posicionamento & autoridade
│   └── seo-agentico/index.html                   # Página: SEO Agêntico
├── css/style.css                                 # Estilos globais (Modern CSS)
├── js/script.js                                  # Navbar adaptativa (Popover + ResizeObserver) e reveal
├── images/
│   ├── favicon.svg
│   └── gustavo-foto.jpg
├── _templates/
│   └── pagina-servico.html                       # Modelo base para novas páginas de serviço
├── robots.txt                                    # Regras de rastreamento (bloqueia /_templates/)
├── sitemap.xml                                   # Mapa de URLs para buscadores
├── llms.txt                                      # Resumo estruturado para IAs e agentes (GEO)
└── LEIA-ME.txt                                   # Guia original de edição rápida
```

## Como criar uma nova página de serviço

Para gerar URLs limpas (ex.: `https://gustavors.me/servicos/auditoria-seo/`), use uma pasta por página com `index.html` dentro:

1. Copie `_templates/pagina-servico.html` para `servicos/<slug>/index.html`.
2. Na nova página:
   - Altere `<meta name="robots" content="noindex, nofollow">` para `<meta name="robots" content="index, follow">`.
   - Atualize `<title>`, `meta description`, `link rel="canonical"`, tags Open Graph (`og:*`), breadcrumbs (`aria-current="page"`) e o JSON-LD.
   - Mantenha `<meta name="text-scale" content="scale">`, `speculationrules` e os caminhos a partir da raiz (`/css/style.css`, `/js/script.js`, `/images/...`).
3. Conecte a nova página em `index.html` e `servicos/index.html`.
4. Adicione a nova URL em `sitemap.xml` e `llms.txt`.

## Pré-visualização local

Como os links usam caminhos a partir da raiz (`/`), abra o site via servidor local:

```bash
python3 -m http.server 8000
```

Depois acesse `http://localhost:8000` (ou `http://localhost:8000/servicos/`).
