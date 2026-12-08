#!/usr/bin/env python3
"""
Gerador estático do site gustavors.me (compatível com Sveltia CMS e GitHub Actions).
Lê:
  - content/dados/site.yml
  - content/servicos/*.md
  - content/artigos/*.md
Gera HTML estático puro (com barra final /), JSON-LD, sitemap.xml e llms.txt.
"""

from __future__ import annotations
import html as html_lib
import json
import pathlib
import re
from urllib.parse import quote
import markdown
import yaml

ROOT = pathlib.Path(__file__).resolve().parent.parent

ICONS_SVG = {
    "seo": '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round"><path d="M3 17l6-6 4 4 8-8"/><path d="M17 7h4v4"/></svg>',
    "geo": '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round"><circle cx="12" cy="12" r="3"/><path d="M12 2v3m0 14v3M2 12h3m14 0h3m-3.5-6.5-2.1 2.1M8.6 15.4l-2.1 2.1m0-11 2.1 2.1m6.8 6.8 2.1 2.1"/></svg>',
    "conteudo": '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round"><path d="M4 6h16M4 12h10M4 18h14"/></svg>',
    "autoridade": '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round"><polygon points="12 2 15 9 22 9 16.5 14 18.5 21 12 17 5.5 21 7.5 14 2 9 9 9"/></svg>',
    "agentico": '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round"><rect x="4" y="4" width="16" height="16" rx="3"/><path d="M9 9h6v6H9z"/></svg>',
}

DIAGRAMAS_SERVICOS = {
    "seo-estrategico": '''      <aside class="diagrama-card" aria-label="Diagrama de arquitetura e indexação">
        <svg viewBox="0 0 340 230" fill="none" xmlns="http://www.w3.org/2000/svg" role="img" aria-labelledby="svg-seo-t">
          <title id="svg-seo-t">Árvore de arquitetura limpa conectando domínio a páginas de conversão</title>
          <path class="fluxo-traco" d="M170 46 L80 115 M170 46 L170 115 M170 46 L260 115" stroke="#F6B733" stroke-width="1.5"/>
          <path class="fluxo-traco" d="M80 143 L80 188 M170 143 L170 188 M260 143 L260 188" stroke="#F25C24" stroke-width="1.5"/>
          <rect x="116" y="18" width="108" height="30" rx="7" fill="#F25C24"/>
          <text x="170" y="37" text-anchor="middle" fill="#1E1610" font-family="Bricolage Grotesque, sans-serif" font-weight="800" font-size="11">DOMÍNIO RAIZ</text>
          <rect x="34" y="115" width="92" height="28" rx="6" fill="#1E1610" stroke="#F6B733" stroke-opacity="0.6"/>
          <text x="80" y="133" text-anchor="middle" fill="#FBF4E6" font-family="IBM Plex Mono, monospace" font-size="9.5">CATEGORIAS</text>
          <rect x="124" y="115" width="92" height="28" rx="6" fill="#1E1610" stroke="#F6B733" stroke-opacity="0.6"/>
          <text x="170" y="133" text-anchor="middle" fill="#FBF4E6" font-family="IBM Plex Mono, monospace" font-size="9.5">SERVIÇOS</text>
          <rect x="214" y="115" width="92" height="28" rx="6" fill="#1E1610" stroke="#F6B733" stroke-opacity="0.6"/>
          <text x="260" y="133" text-anchor="middle" fill="#FBF4E6" font-family="IBM Plex Mono, monospace" font-size="9.5">CONTEÚDO</text>
          <circle class="ponto" cx="80" cy="196" r="6"/>
          <circle class="ponto" cx="170" cy="196" r="6"/>
          <circle class="ponto" cx="260" cy="196" r="6"/>
          <text x="170" y="218" text-anchor="middle" fill="#F6B733" font-family="IBM Plex Mono, monospace" font-size="9">INDEXAÇÃO LIMPA · CONVERSÃO (CRO)</text>
        </svg>
        <p class="diagrama-card__legenda">Quando a hierarquia faz sentido para o usuário, o crawler entende sem esforço.</p>
      </aside>''',
    "geo": '''      <aside class="diagrama-card" aria-label="Diagrama de síntese de entidades em modelos de IA">
        <svg viewBox="0 0 340 230" fill="none" xmlns="http://www.w3.org/2000/svg" role="img" aria-labelledby="svg-geo-t">
          <title id="svg-geo-t">Sinais de marca, schema e imprensa convergindo para resposta generativa</title>
          <path class="fluxo-traco" d="M74 52 L175 115 M74 115 L175 115 M74 178 L175 115" stroke="#F6B733" stroke-width="1.5"/>
          <path class="fluxo-traco" d="M175 115 L278 115" stroke="#F25C24" stroke-width="2"/>
          <rect x="14" y="36" width="96" height="30" rx="6" fill="#1E1610" stroke="#FBF4E6" stroke-opacity="0.35"/>
          <text x="62" y="55" text-anchor="middle" fill="#FBF4E6" font-family="IBM Plex Mono, monospace" font-size="9">SCHEMA.ORG</text>
          <rect x="14" y="100" width="96" height="30" rx="6" fill="#1E1610" stroke="#FBF4E6" stroke-opacity="0.35"/>
          <text x="62" y="119" text-anchor="middle" fill="#FBF4E6" font-family="IBM Plex Mono, monospace" font-size="9">CONTEÚDO CLARO</text>
          <rect x="14" y="164" width="96" height="30" rx="6" fill="#1E1610" stroke="#FBF4E6" stroke-opacity="0.35"/>
          <text x="62" y="183" text-anchor="middle" fill="#FBF4E6" font-family="IBM Plex Mono, monospace" font-size="9">MENÇÕES EXTERNAS</text>
          <circle cx="175" cy="115" r="30" fill="#F6B733"/>
          <text x="175" y="118" text-anchor="middle" fill="#1E1610" font-family="Bricolage Grotesque, sans-serif" font-weight="800" font-size="10.5">LLMs</text>
          <rect x="236" y="92" width="90" height="46" rx="8" fill="#F25C24"/>
          <text x="281" y="113" text-anchor="middle" fill="#1E1610" font-family="Bricolage Grotesque, sans-serif" font-weight="800" font-size="10">CITAÇÃO</text>
          <text x="281" y="127" text-anchor="middle" fill="#1E1610" font-family="IBM Plex Mono, monospace" font-size="8.5">DA MARCA</text>
        </svg>
        <p class="diagrama-card__legenda">Modelos generativos cruzam consistência do site com reputação fora dele.</p>
      </aside>''',
    "estrategia-de-conteudo": '''      <aside class="diagrama-card" aria-label="Diagrama de clusters temáticos e conversão">
        <svg viewBox="0 0 340 230" fill="none" xmlns="http://www.w3.org/2000/svg" role="img" aria-labelledby="svg-cont-t">
          <title id="svg-cont-t">Cluster editorial conectando dúvidas da jornada à página comercial</title>
          <circle class="anel anel--2" cx="170" cy="115" r="82" stroke="#F6B733" stroke-width="1.2" style="transform-origin:170px 115px"/>
          <line class="fluxo-traco" x1="92" y1="68" x2="170" y2="115" stroke="#FBF4E6" stroke-opacity="0.55" stroke-width="1.4"/>
          <line class="fluxo-traco" x1="248" y1="68" x2="170" y2="115" stroke="#FBF4E6" stroke-opacity="0.55" stroke-width="1.4"/>
          <line class="fluxo-traco" x1="92" y1="162" x2="170" y2="115" stroke="#F6B733" stroke-width="1.4"/>
          <line class="fluxo-traco" x1="248" y1="162" x2="170" y2="115" stroke="#F25C24" stroke-width="1.6"/>
          <circle cx="92" cy="68" r="18" fill="#1E1610" stroke="#F6B733"/>
          <text x="92" y="71" text-anchor="middle" fill="#FBF4E6" font-family="IBM Plex Mono, monospace" font-size="8">TOPO</text>
          <circle cx="248" cy="68" r="18" fill="#1E1610" stroke="#F6B733"/>
          <text x="248" y="71" text-anchor="middle" fill="#FBF4E6" font-family="IBM Plex Mono, monospace" font-size="8">GUIA</text>
          <circle cx="92" cy="162" r="18" fill="#1E1610" stroke="#F25C24"/>
          <text x="92" y="165" text-anchor="middle" fill="#FBF4E6" font-family="IBM Plex Mono, monospace" font-size="8">COMP.</text>
          <circle cx="248" cy="162" r="18" fill="#1E1610" stroke="#F25C24"/>
          <text x="248" y="165" text-anchor="middle" fill="#FBF4E6" font-family="IBM Plex Mono, monospace" font-size="8">PROVA</text>
          <rect x="122" y="95" width="96" height="40" rx="8" fill="#F25C24"/>
          <text x="170" y="113" text-anchor="middle" fill="#1E1610" font-family="Bricolage Grotesque, sans-serif" font-weight="800" font-size="10">OFERTA PILAR</text>
          <text x="170" y="126" text-anchor="middle" fill="#1E1610" font-family="IBM Plex Mono, monospace" font-size="8">CONVERSÃO</text>
        </svg>
        <p class="diagrama-card__legenda">Cada pauta existe para sustentar autoridade tópica e conduzir à oferta certa.</p>
      </aside>''',
    "posicionamento-e-autoridade": '''      <aside class="diagrama-card" aria-label="Diagrama de autoridade externa e conversão interna">
        <svg viewBox="0 0 340 230" fill="none" xmlns="http://www.w3.org/2000/svg" role="img" aria-labelledby="svg-aut-t">
          <title id="svg-aut-t">Sinais de imprensa e parcerias fortalecendo domínio e taxa de conversão</title>
          <circle class="anel anel--1" cx="120" cy="115" r="72" stroke="#F6B733" stroke-width="1.2" style="transform-origin:120px 115px"/>
          <circle class="anel anel--2" cx="120" cy="115" r="46" stroke="#F25C24" stroke-width="1.2" style="transform-origin:120px 115px"/>
          <circle cx="120" cy="115" r="22" fill="#F6B733"/>
          <text x="120" y="118" text-anchor="middle" fill="#1E1610" font-family="Bricolage Grotesque, sans-serif" font-weight="800" font-size="9.5">MARCA</text>
          <circle class="ponto--laranja" cx="68" cy="64" r="5"/>
          <circle class="ponto" cx="172" cy="64" r="5"/>
          <circle class="ponto" cx="68" cy="166" r="5"/>
          <path class="fluxo-traco" d="M192 115 L242 115" stroke="#F6B733" stroke-width="1.8"/>
          <rect x="242" y="84" width="82" height="62" rx="8" fill="#F25C24"/>
          <text x="283" y="111" text-anchor="middle" fill="#1E1610" font-family="Bricolage Grotesque, sans-serif" font-weight="800" font-size="11">CRO</text>
          <text x="283" y="127" text-anchor="middle" fill="#1E1610" font-family="IBM Plex Mono, monospace" font-size="8.5">RECEITA</text>
        </svg>
        <p class="diagrama-card__legenda">Reputação traz o clique certo; experiência clara transforma a visita em negócio.</p>
      </aside>''',
    "seo-agentico": '''      <aside class="diagrama-card" aria-label="Diagrama de execução segura por agente autônomo">
        <svg viewBox="0 0 340 230" fill="none" xmlns="http://www.w3.org/2000/svg" role="img" aria-labelledby="svg-ag-t">
          <title id="svg-ag-t">Agente de IA lendo grafo JSON-LD e concluindo ação em interface semântica</title>
          <path class="fluxo-traco" d="M72 115 L142 68 M72 115 L142 162" stroke="#F6B733" stroke-width="1.5"/>
          <path class="fluxo-traco" d="M214 68 L272 115 M214 162 L272 115" stroke="#F25C24" stroke-width="1.6"/>
          <rect x="14" y="93" width="66" height="44" rx="8" fill="#F6B733"/>
          <text x="47" y="113" text-anchor="middle" fill="#1E1610" font-family="Bricolage Grotesque, sans-serif" font-weight="800" font-size="9.5">AGENTE</text>
          <text x="47" y="126" text-anchor="middle" fill="#1E1610" font-family="IBM Plex Mono, monospace" font-size="8">IA</text>
          <rect x="134" y="48" width="88" height="36" rx="6" fill="#1E1610" stroke="#F6B733" stroke-opacity="0.7"/>
          <text x="178" y="70" text-anchor="middle" fill="#FBF4E6" font-family="IBM Plex Mono, monospace" font-size="9">JSON-LD @graph</text>
          <rect x="134" y="146" width="88" height="36" rx="6" fill="#1E1610" stroke="#FBF4E6" stroke-opacity="0.4"/>
          <text x="178" y="168" text-anchor="middle" fill="#FBF4E6" font-family="IBM Plex Mono, monospace" font-size="9">HTML + WebMCP</text>
          <circle cx="288" cy="115" r="32" fill="#F25C24"/>
          <text x="288" y="113" text-anchor="middle" fill="#1E1610" font-family="Bricolage Grotesque, sans-serif" font-weight="800" font-size="10">AÇÃO</text>
          <text x="288" y="126" text-anchor="middle" fill="#1E1610" font-family="IBM Plex Mono, monospace" font-size="8">CONCLUÍDA</text>
        </svg>
        <p class="diagrama-card__legenda">Semântica explícita e controles previsíveis evitam que o agente abandone seu site.</p>
      </aside>''',
}

HERO_SINAL = '''    <div class="hero__sinal" aria-hidden="true">
      <svg viewBox="0 0 600 600" xmlns="http://www.w3.org/2000/svg">
        <line class="eixo-sinal" x1="300" y1="20" x2="300" y2="580"/>
        <line class="eixo-sinal" x1="20" y1="300" x2="580" y2="300"/>
        <circle class="anel anel--1" cx="300" cy="300" r="115"/>
        <circle class="anel anel--2" cx="300" cy="300" r="195"/>
        <circle class="anel anel--3" cx="300" cy="300" r="275"/>
        <g class="orbita-grupo orbita-grupo--1">
          <circle class="ponto" cx="300" cy="105" r="6"/>
          <circle class="ponto--laranja" cx="495" cy="300" r="5"/>
        </g>
        <circle class="ponto" cx="300" cy="300" r="11"/>
      </svg>
    </div>'''

SPECULATION_RULES = '''<script type="speculationrules">
{
  "prefetch": [
    {
      "tag": "site-prefetch",
      "where": {
        "and": [
          { "href_matches": "/*" },
          { "not": { "selector_matches": ".do-not-prerender" } },
          { "not": { "selector_matches": "[rel~=nofollow]" } }
        ]
      },
      "eagerness": "eager"
    }
  ],
  "prerender": [
    {
      "tag": "site-prerender",
      "where": {
        "and": [
          { "href_matches": "/*" },
          { "not": { "selector_matches": ".do-not-prerender" } },
          { "not": { "selector_matches": "[rel~=nofollow]" } }
        ]
      },
      "eagerness": "moderate"
    }
  ]
}
</script>'''


def esc(text: str) -> str:
    return html_lib.escape(str(text or ""), quote=True)


def parse_frontmatter_md(path: pathlib.Path) -> tuple[dict, str]:
    raw = path.read_text(encoding="utf-8")
    m = re.match(r"^---\s*\n(.*?)\n---\s*\n?(.*)$", raw, re.DOTALL)
    if not m:
        raise ValueError(f"Arquivo sem frontmatter YAML válido: {path}")
    meta = yaml.safe_load(m.group(1)) or {}
    body = m.group(2).strip()
    return meta, body


def render_md(md_text: str) -> str:
    return markdown.markdown(md_text, extensions=["extra", "sane_lists"])


def format_date_pt(date_val: str) -> str:
    s = str(date_val)[:10]
    parts = s.split("-")
    if len(parts) == 3:
        return f"{parts[2]}/{parts[1]}/{parts[0]}"
    return s


def render_head(title: str, meta_desc: str, og_desc: str, canonical_url: str, og_type: str, asset_prefix: str, json_ld: dict) -> str:
    return f'''<!DOCTYPE html>
<html lang="pt-BR">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1.0">
<meta name="text-scale" content="scale">

<title>{esc(title)}</title>
<meta name="description" content="{esc(meta_desc)}">
<meta name="robots" content="index, follow">
<link rel="canonical" href="{esc(canonical_url)}">
<meta name="author" content="Gustavo Rodrigues da Silva">

<!-- Open Graph / redes sociais -->
<meta property="og:type" content="{og_type}">
<meta property="og:title" content="{esc(title)}">
<meta property="og:description" content="{esc(og_desc)}">
<meta property="og:url" content="{esc(canonical_url)}">
<meta property="og:image" content="https://gustavors.me/images/gustavo-foto.jpg">
<meta property="og:locale" content="pt_BR">
<meta name="twitter:card" content="summary_large_image">

<link rel="icon" type="image/svg+xml" href="{asset_prefix}images/favicon.svg">

<!-- Tipografia auto-hospedada: preload apenas do que aparece na primeira dobra -->
<link rel="preload" href="{asset_prefix}fonts/instrument-sans-normal-400-700.woff2" as="font" type="font/woff2" crossorigin>
<link rel="preload" href="{asset_prefix}fonts/bricolage-grotesque-normal-400-800.woff2" as="font" type="font/woff2" crossorigin>
<link rel="preload" href="{asset_prefix}fonts/instrument-serif-italic-400.woff2" as="font" type="font/woff2" crossorigin>

<link rel="stylesheet" href="{asset_prefix}css/style.css">

{SPECULATION_RULES}

<!-- Dados estruturados (JSON-LD) -->
<script type="application/ld+json">
{json.dumps(json_ld, ensure_ascii=False, indent=2)}
</script>
</head>'''


def render_header(depth: int, active_key: str, services: list[dict], site: dict) -> str:
    root_prefix = "./" if depth == 0 else ("../" * depth)
    serv_hub = f"{root_prefix}servicos/" if depth != 1 or active_key != "servicos-hub" else "./"
    art_hub = f"{root_prefix}artigos/" if not (depth == 1 and active_key == "artigos-hub") else "./"

    def cur(key: str) -> str:
        return ' aria-current="page"' if active_key == key else ""

    items_html = []
    for s in services:
        slug = s["slug"]
        if depth == 0:
            shref = f"servicos/{slug}/"
        elif depth == 1 and active_key == "servicos-hub":
            shref = f"{slug}/"
        elif depth == 2 and active_key.startswith("servico:"):
            shref = "./" if active_key == f"servico:{slug}" else f"../{slug}/"
        else:
            shref = f"{root_prefix}servicos/{slug}/"

        icon_svg = ICONS_SVG.get(s.get("icone", "seo"), ICONS_SVG["seo"])
        badge = f' <span class="nav-mega__badge">{esc(s["menu_badge"])}</span>' if s.get("menu_badge") else ""
        items_html.append(f'''                  <li>
                    <a class="nav-mega__item" href="{shref}"{cur(f"servico:{slug}")}>
                      <span class="nav-mega__icone" aria-hidden="true">
                        {icon_svg}
                      </span>
                      <span class="nav-mega__corpo">
                        <span class="nav-mega__titulo">{esc(s.get("menu_titulo", s["breadcrumb_name"]))}{badge}</span>
                        <span class="nav-mega__desc">{esc(s.get("menu_desc", ""))}</span>
                      </span>
                    </a>
                  </li>''')

    agentico_href = (
        "servicos/seo-agentico/"
        if depth == 0
        else ("seo-agentico/" if (depth == 1 and active_key == "servicos-hub") else ("./" if active_key == "servico:seo-agentico" else f"{root_prefix}servicos/seo-agentico/"))
    )

    return f'''<a class="pular-conteudo" href="#conteudo-principal">Pular para o conteúdo</a>

<!-- ============================== HEADER ============================== -->
<header class="cabecalho">
  <div class="container cabecalho__linha">
    <a href="{root_prefix}" class="marca">
      Gustavo<span class="marca__ponto">.</span>
      <span class="marca__cargo">{esc(site["brand_cargo"])}</span>
    </a>

    <nav class="nav-principal" aria-label="Navegação principal">
      <button
        class="nav-toggle"
        type="button"
        popovertarget="nav-lista"
        popovertargetaction="toggle"
        aria-controls="nav-lista"
      >
        <svg class="nav-toggle__icone" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" aria-hidden="true">
          <line x1="4" y1="7" x2="20" y2="7"/>
          <line x1="4" y1="12" x2="20" y2="12"/>
          <line x1="4" y1="17" x2="20" y2="17"/>
        </svg>
        <span>Menu</span>
      </button>

      <ul id="nav-lista" class="nav-lista" popover="auto">
        <li><a href="{root_prefix}"{cur("home")}>Início</a></li>
        <li>
          <details class="nav-mega">
            <summary>Serviços</summary>
            <div class="nav-mega__painel">
              <div>
                <div class="nav-mega__cabecalho">
                  <p class="nav-mega__grupo-titulo">Consultoria e Gestão</p>
                  <a class="nav-mega__ver-todos" href="{serv_hub}"{cur("servicos-hub")}>Todos os serviços →</a>
                </div>
                <ul class="nav-mega__lista">
{chr(10).join(items_html)}
                </ul>
              </div>

              <aside class="nav-mega__cta-card" aria-label="Diagnóstico estratégico">
                <div>
                  <p class="nav-mega__cta-kicker">Diagnóstico Inicial</p>
                  <p class="nav-mega__cta-titulo">Qual frente priorizar agora?</p>
                  <p class="nav-mega__cta-texto">Envie a URL do site. Faço uma análise preliminar de gargalos técnicos, visibilidade e oportunidades.</p>
                </div>
                <a class="nav-mega__cta-botao" href="#contato">Solicitar análise →</a>
              </aside>
            </div>
          </details>
        </li>
        <li><a href="{agentico_href}"{cur("servico:seo-agentico")}>SEO Agêntico</a></li>
        <li><a href="{art_hub}"{cur("artigos-hub")}>Artigos</a></li>
        <li><a href="#contato" class="nav-cta">Contato</a></li>
      </ul>
    </nav>
  </div>
</header>'''


def render_contact_and_footer(site: dict, h2: str, sub: str, texto: str, wa_msg: str, asset_prefix: str) -> str:
    texto_block = f'\n      <p class="contato__texto">\n        {esc(texto)}\n      </p>' if texto else ""
    return f'''  <!-- ============================== CONTATO ============================== -->
  <section id="contato" class="secao secao--contato secao--diferida" aria-labelledby="contato-titulo">
    <div class="hero__sinal hero__sinal--contato" aria-hidden="true">
      <svg viewBox="0 0 600 600" xmlns="http://www.w3.org/2000/svg">
        <circle class="anel anel--1" cx="300" cy="300" r="120"/>
        <circle class="anel anel--2" cx="300" cy="300" r="200"/>
        <circle class="ponto" cx="300" cy="300" r="14"/>
      </svg>
    </div>
    <div class="container contato__conteudo">
      <p class="etiqueta etiqueta--contato">CONTATO DIRETO</p>
      <h2 id="contato-titulo" class="secao__titulo secao__titulo--contato">
        {esc(h2)}
      </h2>
      <p class="secao__subtitulo secao__subtitulo--contato">
        {esc(sub)}
      </p>{texto_block}

      <div class="contato__acoes">
        <a href="https://wa.me/{site["whatsapp_number"]}?text={wa_msg}"
           class="botao botao--principal" target="_blank" rel="noopener">
          Falar no WhatsApp
        </a>
        <a href="mailto:{esc(site["email"])}" class="botao botao--fantasma botao--fantasma-claro">
          {esc(site["email"])}
        </a>
      </div>

      <a class="contato__linkedin" href="{esc(site["linkedin_url"])}" target="_blank" rel="noopener">
        {esc(site["linkedin_label"])}
      </a>
    </div>
  </section>

</main>

<!-- ============================== FOOTER ============================== -->
<footer class="rodape">
  <div class="container rodape__linha">
    <p>© <span id="ano"></span> {esc(site["footer_copy"])}</p>
    <a href="#topo">Voltar ao topo ↑</a>
  </div>
</footer>

<script src="{asset_prefix}js/script.js" defer></script>
</body>
</html>
'''


def build_home(site: dict, services: list[dict], articles: list[dict]) -> None:
    h = site["home"]
    site_url = site["site_url"].rstrip("/")
    json_ld = {
        "@context": "https://schema.org",
        "@graph": [
            {
                "@type": "Person",
                "@id": f"{site_url}/#person",
                "name": site["author_name"],
                "alternateName": "Gustavo Rodrigues",
                "jobTitle": "Estrategista e Gestor de SEO, GEO e Growth",
                "description": "Estrategista e gestor de SEO, GEO e Growth com base em design, comportamento do usuário, gestão de projetos e conversão.",
                "url": f"{site_url}/",
                "image": {
                    "@type": "ImageObject",
                    "url": f"{site_url}/images/gustavo-foto.jpg",
                    "caption": site["author_name"],
                },
                "alumniOf": {
                    "@type": "CollegeOrUniversity",
                    "name": "Universidade Federal do Rio Grande do Sul (UFRGS)",
                },
                "sameAs": [site["linkedin_url"]],
                "knowsAbout": [
                    "SEO (Search Engine Optimization)",
                    "GEO (Generative Engine Optimization)",
                    "SEO Agêntico",
                    "CRO (Conversion Rate Optimization)",
                    "Gestão de Projetos Digitais",
                    "Estratégia de Conteúdo",
                    "Posicionamento de Marca",
                    "Growth",
                    "Automação com IA e Agentes",
                ],
                "knowsLanguage": ["pt-BR", "en-US"],
                "address": {
                    "@type": "PostalAddress",
                    "addressLocality": "São Leopoldo",
                    "addressRegion": "RS",
                    "addressCountry": "BR",
                },
            },
            {
                "@type": "ProfessionalService",
                "@id": f"{site_url}/#service",
                "name": "Consultoria em SEO, GEO e Growth · Gustavo Rodrigues",
                "description": "Consultoria estratégica remota em SEO, GEO, SEO Agêntico, conteúdo e CRO orientada a receita orgânica e gestão de execução.",
                "url": f"{site_url}/",
                "image": f"{site_url}/images/gustavo-foto.jpg",
                "priceRange": "$$",
                "founder": {"@id": f"{site_url}/#person"},
                "areaServed": [
                    {"@type": "Country", "name": "Brasil"},
                    {"@type": "Country", "name": "Portugal"},
                    {"@type": "Country", "name": "United States"},
                ],
                "availableChannel": {
                    "@type": "ServiceChannel",
                    "serviceLocation": {"@type": "Place", "name": "Atendimento Online / Remoto"},
                },
                "hasOfferCatalog": {
                    "@type": "OfferCatalog",
                    "name": "Frentes de Consultoria",
                    "itemListElement": [
                        {
                            "@type": "Offer",
                            "itemOffered": {
                                "@type": "Service",
                                "name": s["breadcrumb_name"],
                                "url": f"{site_url}/servicos/{s['slug']}/",
                            },
                        }
                        for s in services
                    ],
                },
            },
        ],
    }

    sinais_html = "\n".join(
        f'''        <li class="faixa-sinais__item">
          <span class="faixa-sinais__valor">{esc(sn["valor"])}</span>
          <span class="faixa-sinais__rotulo">{esc(sn["rotulo"])}</span>
        </li>'''
        for sn in h["sinais"]
    )

    cards_serv = []
    for s in services:
        dest_cls = " cartao-servico--destaque" if s.get("destaque") else ""
        entregas_li = "\n".join(f"              <li>{esc(it)}</li>" for it in s.get("entregas_home", []))
        cards_serv.append(f'''        <article class="cartao-servico{dest_cls}" data-reveal>
          <span class="cartao-servico__tag">{esc(s.get("tag", "SEO"))}</span>
          <h3><a class="card-link" href="servicos/{s["slug"]}/">{esc(s["breadcrumb_name"])}</a></h3>
          <p>{esc(s.get("resumo_home", s["hero_texto"]))}</p>
          <span class="cartao-servico__cta" aria-hidden="true">Ver página do serviço →</span>
          <details class="acordeon">
            <summary>Entregas principais</summary>
            <ul>
{entregas_li}
            </ul>
          </details>
        </article>''')

    metodo_html = "\n".join(
        f'''        <li data-reveal>
          <span class="lista-metodo__numero">{esc(m["num"])}</span>
          <div>
            <h3>{esc(m["titulo"])}</h3>
            <p>{esc(m["p1"])}</p>
            <p>{esc(m["p2"])}</p>
          </div>
        </li>'''
        for m in h["metodo_etapas"]
    )

    clientes_html = "\n".join(
        f'        <li class="logo-cliente" data-reveal><span class="logo-cliente__nome">{esc(c)}</span></li>'
        for c in h["clientes"]
    )

    sobre_p = "\n".join(f"        <p>\n          {esc(p)}\n        </p>" for p in h["sobre_paragrafos"])

    artigos_home_section = ""
    if articles:
        art_cards = "\n".join(
            f'''        <article class="cartao-claro cartao-artigo" data-reveal>
          <div>
            <p class="artigo-meta"><span>{format_date_pt(a["date"])}</span> · <span>{esc(a.get("reading_time", "5 min"))}</span></p>
            <h3><a class="card-link" href="artigos/{a["slug"]}/">{esc(a["title"])}</a></h3>
            <p>{esc(a["meta_desc"])}</p>
          </div>
          <span class="cartao-claro__cta" aria-hidden="true">Ler análise completa →</span>
        </article>'''
            for a in articles[:3]
        )
        artigos_home_section = f'''
  <!-- ============================== ARTIGOS RECENTES ============================== -->
  <section id="artigos" class="secao secao--papel secao--diferida" aria-labelledby="artigos-titulo">
    <div class="container">
      <p class="etiqueta">ANÁLISES &amp; BASTIDORES</p>
      <h2 id="artigos-titulo" class="secao__titulo">Notas práticas sobre SEO, GEO e gestão.</h2>
      <p class="secao__subtitulo">Sem hype de mercado: o que funciona na operação real.</p>
      <div class="grade-artigos">
{art_cards}
      </div>
    </div>
  </section>
'''

    page_html = f'''{render_head(h["title"], h["meta_desc"], h["og_desc"], f"{site_url}/", "profile", "", json_ld)}
<body>

{render_header(0, "home", services, site)}

<main id="conteudo-principal">

  <!-- ============================== HERO ============================== -->
  <section id="topo" class="hero">
    <div class="hero__sinal" aria-hidden="true">
      <svg viewBox="0 0 600 600" xmlns="http://www.w3.org/2000/svg">
        <line class="eixo-sinal" x1="300" y1="20" x2="300" y2="580"/>
        <line class="eixo-sinal" x1="20" y1="300" x2="580" y2="300"/>
        <circle class="anel anel--1" cx="300" cy="300" r="115"/>
        <circle class="anel anel--2" cx="300" cy="300" r="195"/>
        <circle class="anel anel--3" cx="300" cy="300" r="275"/>
        <g class="orbita-grupo orbita-grupo--1">
          <circle class="ponto" cx="300" cy="105" r="6"/>
          <circle class="ponto--laranja" cx="495" cy="300" r="5"/>
        </g>
        <g class="orbita-grupo orbita-grupo--2">
          <circle class="ponto" cx="300" cy="25" r="5"/>
          <circle class="ponto--laranja" cx="105" cy="300" r="4.5"/>
        </g>
        <circle class="ponto" cx="300" cy="300" r="11"/>
      </svg>
    </div>

    <div class="container hero__grade">
      <div class="hero__conteudo">
        <p class="etiqueta etiqueta--clara">{esc(h["hero_kicker"])}</p>

        <h1 class="hero__titulo">
          {h["hero_h1"]}
        </h1>

        <p class="hero__chamada">{esc(h["hero_chamada"])}</p>

        <p class="hero__texto">
          {esc(h["hero_texto"])}
        </p>

        <div class="hero__acoes">
          <a href="https://wa.me/{site["whatsapp_number"]}?text=Oi%20Gustavo%2C%20vim%20pelo%20seu%20site%20e%20quero%20falar%20sobre%20SEO%20e%20GEO"
             class="botao botao--principal" target="_blank" rel="noopener">
            Conversar no WhatsApp
          </a>
          <a href="#servicos" class="botao botao--fantasma">Conhecer frentes</a>
        </div>
      </div>

      <aside class="diagrama-card" aria-label="Diagrama de conexão entre intenção humana, canais de busca e receita">
        <svg viewBox="0 0 360 280" fill="none" xmlns="http://www.w3.org/2000/svg" role="img" aria-labelledby="diag-home-titulo">
          <title id="diag-home-titulo">Fluxo entre intenção humana, base técnica e canais orgânicos</title>
          <path class="fluxo-traco" d="M64 62 C140 62, 140 140, 180 140" stroke="#F6B733" stroke-width="1.5" stroke-opacity="0.75"/>
          <path class="fluxo-traco" d="M64 218 C140 218, 140 140, 180 140" stroke="#F25C24" stroke-width="1.5" stroke-opacity="0.75"/>
          <path class="fluxo-traco" d="M180 140 L296 62" stroke="#F6B733" stroke-width="1.5" stroke-opacity="0.75"/>
          <path class="fluxo-traco" d="M180 140 L296 140" stroke="#FBF4E6" stroke-width="1.5" stroke-opacity="0.55"/>
          <path class="fluxo-traco" d="M180 140 L296 218" stroke="#F25C24" stroke-width="1.5" stroke-opacity="0.75"/>
          <rect x="16" y="42" width="96" height="40" rx="8" fill="#1E1610" stroke="#F6B733" stroke-opacity="0.55"/>
          <text x="64" y="66" text-anchor="middle" fill="#FBF4E6" font-family="IBM Plex Mono, monospace" font-size="10">INTENÇÃO</text>
          <rect x="16" y="198" width="96" height="40" rx="8" fill="#1E1610" stroke="#F25C24" stroke-opacity="0.65"/>
          <text x="64" y="222" text-anchor="middle" fill="#FBF4E6" font-family="IBM Plex Mono, monospace" font-size="10">PRODUTO &amp; UX</text>
          <circle cx="180" cy="140" r="36" fill="#F25C24"/>
          <circle class="anel anel--1" cx="180" cy="140" r="46" stroke="#F6B733" stroke-width="1" style="transform-origin:180px 140px"/>
          <text x="180" y="137" text-anchor="middle" fill="#1E1610" font-family="Bricolage Grotesque, sans-serif" font-weight="800" font-size="11">GESTÃO</text>
          <text x="180" y="151" text-anchor="middle" fill="#1E1610" font-family="IBM Plex Mono, monospace" font-weight="500" font-size="8.5">SEO · CRO</text>
          <rect x="252" y="42" width="92" height="40" rx="8" fill="#1E1610" stroke="#FBF4E6" stroke-opacity="0.3"/>
          <text x="298" y="66" text-anchor="middle" fill="#F6B733" font-family="IBM Plex Mono, monospace" font-size="10">BUSCADORES</text>
          <rect x="252" y="120" width="92" height="40" rx="8" fill="#1E1610" stroke="#FBF4E6" stroke-opacity="0.3"/>
          <text x="298" y="144" text-anchor="middle" fill="#FBF4E6" font-family="IBM Plex Mono, monospace" font-size="10">LLMs &amp; GEO</text>
          <rect x="252" y="198" width="92" height="40" rx="8" fill="#1E1610" stroke="#FBF4E6" stroke-opacity="0.3"/>
          <text x="298" y="222" text-anchor="middle" fill="#F25C24" font-family="IBM Plex Mono, monospace" font-size="10">AGENTES IA</text>
        </svg>
        <p class="diagrama-card__legenda">Arquitetura única servindo pessoas na SERP, sínteses de IA e execução por agentes.</p>
      </aside>
    </div>
  </section>

  <!-- ============================== FAIXA DE SINAIS ============================== -->
  <section class="faixa-sinais" aria-label="Resumo de trajetória e atuação">
    <div class="container">
      <ul class="faixa-sinais__lista">
{sinais_html}
      </ul>
    </div>
  </section>

  <!-- ============================== SERVIÇOS ============================== -->
  <section id="servicos" class="secao secao--escura" aria-labelledby="servicos-titulo">
    <div class="container">
      <p class="etiqueta etiqueta--clara">FRENTES DE ATUAÇÃO</p>
      <h2 id="servicos-titulo" class="secao__titulo secao__titulo--claro">
        {esc(h["servicos_h2"])}
      </h2>
      <p class="secao__subtitulo secao__subtitulo--claro">
        {esc(h["servicos_sub"])}
      </p>

      <div class="grade-servicos">
{chr(10).join(cards_serv)}
      </div>
    </div>
  </section>

  <!-- ============================== MÉTODO ============================== -->
  <section id="metodo" class="secao secao--clara secao--diferida" aria-labelledby="metodo-titulo">
    <div class="container">
      <p class="etiqueta">GESTÃO &amp; MÉTODO</p>
      <h2 id="metodo-titulo" class="secao__titulo">{esc(h["metodo_h2"])}</h2>
      <p class="secao__subtitulo">{esc(h["metodo_sub"])}</p>
      <p class="secao__intro">
        {esc(h["metodo_intro"])}
      </p>

      <ol class="lista-metodo">
{metodo_html}
      </ol>
    </div>
  </section>

  <!-- ============================== PROJETOS ============================== -->
  <section id="projetos" class="secao secao--papel secao--diferida" aria-labelledby="projetos-titulo">
    <div class="container">
      <p class="etiqueta">REPERTÓRIO DE CAMPO</p>
      <h2 id="projetos-titulo" class="secao__titulo">Marcas que passaram pela minha operação.</h2>
      <p class="secao__subtitulo">Educação, alimentos, energia, mobilidade e indústria pesada.</p>
      <p class="secao__intro">
        Atuar em mercados regulados e grandes portais ensina rápido o valor da governança técnica. Abaixo estão algumas operações atendidas ao longo da minha trajetória em agências e consultorias.
      </p>

      <ul class="grade-clientes">
{clientes_html}
      </ul>
    </div>
  </section>

  <!-- ============================== SOBRE ============================== -->
  <section id="sobre" class="secao secao--clara secao--diferida" aria-labelledby="sobre-titulo">
    <div class="container secao__grade secao__grade--sobre">
      <div class="sobre__foto-wrap" data-reveal>
        <div class="sobre__anel" aria-hidden="true"></div>
        <picture>
          <source srcset="images/gustavo-foto.webp" type="image/webp">
          <img class="sobre__foto" src="images/gustavo-foto.jpg"
               alt="Foto de Gustavo Rodrigues da Silva, estrategista e gestor de SEO e GEO"
               width="878" height="894" loading="lazy" decoding="async">
        </picture>
      </div>

      <div class="sobre__texto" data-reveal>
        <p class="etiqueta">SOBRE</p>
        <h2 id="sobre-titulo" class="secao__titulo">
          {esc(h["sobre_h2"])}
        </h2>
        <p class="secao__subtitulo">{esc(h["sobre_sub"])}</p>

{sobre_p}
      </div>
    </div>
  </section>
{artigos_home_section}
{render_contact_and_footer(site, h["contato_h2"], h["contato_sub"], h["contato_texto"], "Oi%20Gustavo%2C%20vim%20pelo%20seu%20site%20e%20quero%20falar%20sobre%20SEO%20e%20GEO", "")}'''

    (ROOT / "index.html").write_text(page_html, encoding="utf-8")


def build_servicos_hub(site: dict, services: list[dict]) -> None:
    site_url = site["site_url"].rstrip("/")
    url = f"{site_url}/servicos/"
    json_ld = {
        "@context": "https://schema.org",
        "@graph": [
            {
                "@type": "CollectionPage",
                "@id": f"{url}#webpage",
                "name": "Serviços de SEO, GEO, SEO Agêntico e Growth",
                "url": url,
                "description": "Catálogo de consultorias em SEO estratégico, GEO, estratégia de conteúdo, posicionamento de marca e SEO Agêntico conduzidas por Gustavo Rodrigues da Silva.",
                "about": {"@id": f"{site_url}/#person"},
            },
            {
                "@type": "ItemList",
                "itemListElement": [
                    {"@type": "ListItem", "position": idx + 1, "name": s["breadcrumb_name"], "url": f"{url}{s['slug']}/"}
                    for idx, s in enumerate(services)
                ],
            },
            {
                "@type": "BreadcrumbList",
                "itemListElement": [
                    {"@type": "ListItem", "position": 1, "name": "Início", "item": f"{site_url}/"},
                    {"@type": "ListItem", "position": 2, "name": "Serviços", "item": url},
                ],
            },
        ],
    }

    cards = "\n".join(
        f'''        <article class="cartao-servico{" cartao-servico--destaque" if s.get("destaque") else ""}" data-reveal>
          <span class="cartao-servico__tag">{esc(s.get("tag", "Consultoria"))}</span>
          <h3><a class="card-link" href="{s["slug"]}/">{esc(s["breadcrumb_name"])}</a></h3>
          <p>{esc(s.get("resumo_hub", s["hero_texto"]))}</p>
          <span class="cartao-servico__cta" aria-hidden="true">Explorar {esc(s["breadcrumb_name"])} →</span>
        </article>'''
        for s in services
    )

    page_html = f'''{render_head(
        "Serviços de SEO, GEO, SEO Agêntico e Growth | Gustavo Rodrigues",
        "Consultoria em SEO estratégico, GEO, SEO Agêntico, conteúdo e autoridade de marca. Gestão técnica e visão de negócio orientadas a receita orgânica.",
        "Cinco frentes conectadas para transformar busca orgânica, respostas de IA e navegação por agentes em aquisição previsível.",
        url,
        "website",
        "../",
        json_ld
    )}
<body>

{render_header(1, "servicos-hub", services, site)}

<main id="conteudo-principal">

  <!-- ============================== HERO ============================== -->
  <section id="topo" class="hero hero--interna">
{HERO_SINAL}

    <div class="container hero__grade">
      <div class="hero__conteudo">
        <nav class="breadcrumb" aria-label="Breadcrumbs">
          <ol>
            <li><a href="../">Início</a></li>
            <li><a href="./" aria-current="page">Serviços</a></li>
          </ol>
        </nav>

        <p class="etiqueta etiqueta--clara">CONSULTORIA · GESTÃO · ANÁLISE &amp; PRIORIZAÇÃO</p>
        <h1 class="hero__titulo">Consultoria e gestão de SEO, GEO e <span class="acento-serif">conversão orgânica</span>.</h1>
        <p class="hero__chamada">Diagnóstico técnico, priorização de backlog e acompanhamento direto de execução.</p>
        <p class="hero__texto">
          Atuo na análise técnica, no planejamento estratégico e na gestão operacional do canal orgânico. Organizo cronogramas, defino prioridades por impacto financeiro e coordeno entregas junto às equipes de desenvolvimento, conteúdo e produto.
        </p>

        <div class="hero__acoes">
          <a href="https://wa.me/{site["whatsapp_number"]}?text=Oi%20Gustavo%2C%20vim%20pelo%20seu%20site%20e%20quero%20entender%20qual%20frente%20faz%20mais%20sentido%20para%20o%20meu%20site"
             class="botao botao--principal" target="_blank" rel="noopener">
            Conversar no WhatsApp
          </a>
          <a href="#lista-servicos" class="botao botao--fantasma">Ver frentes de consultoria</a>
        </div>
      </div>

      <aside class="diagrama-card" aria-label="Camadas de maturidade orgânica">
        <svg viewBox="0 0 340 240" fill="none" xmlns="http://www.w3.org/2000/svg" role="img" aria-labelledby="diag-serv-titulo">
          <title id="diag-serv-titulo">Camadas conectadas: Base técnica, Conteúdo e Autoridade, GEO e Agentes</title>
          <rect x="24" y="172" width="292" height="42" rx="8" fill="#1E1610" stroke="#F6B733" stroke-opacity="0.6"/>
          <text x="170" y="197" text-anchor="middle" fill="#F6B733" font-family="IBM Plex Mono, monospace" font-size="10.5">01 · BASE TÉCNICA &amp; ARQUITETURA (SEO)</text>
          <rect x="44" y="116" width="252" height="42" rx="8" fill="#1E1610" stroke="#FBF4E6" stroke-opacity="0.35"/>
          <text x="170" y="141" text-anchor="middle" fill="#FBF4E6" font-family="IBM Plex Mono, monospace" font-size="10.5">02 · CONTEÚDO, MARCA &amp; CRO</text>
          <rect x="68" y="60" width="204" height="42" rx="8" fill="#F25C24"/>
          <text x="170" y="85" text-anchor="middle" fill="#1E1610" font-family="Bricolage Grotesque, sans-serif" font-weight="800" font-size="11.5">03 · GEO &amp; SEO AGÊNTICO</text>
          <line class="fluxo-traco" x1="170" y1="60" x2="170" y2="18" stroke="#F6B733" stroke-width="1.5"/>
          <circle class="ponto" cx="170" cy="18" r="5"/>
        </svg>
        <p class="diagrama-card__legenda">Sem fundação técnica e autoridade real, nenhuma otimização para IA para em pé.</p>
      </aside>
    </div>
  </section>

  <!-- ============================== ABORDAGEM ============================== -->
  <section class="secao secao--clara" aria-labelledby="visao-titulo">
    <div class="container experiencia-grade">
      <div class="conteudo-prosa">
        <p class="etiqueta">CRITÉRIO DE GESTÃO</p>
        <h2 id="visao-titulo" class="secao__titulo">Por que separo a consultoria em frentes modulares.</h2>
        <p>
          Já vi e-commerce gastar seis meses produzindo artigos de blog enquanto metade do catálogo estava bloqueada para rastreamento. O esforço era honesto, mas a ordem estava invertida.
        </p>
        <p>
          Com vinte anos em comunicação e interface e quase oito liderando SEO e growth, trato cada projeto pelo gargalo que trava a RECEITA hoje. Em operações para marcas como Estácio, Piracanjuba, Axia Energia, Veloe e Stara Máquinas Agrícolas, aprendi que estratégia boa é aquela que cabe na sprint do time.
        </p>
        <p>
          Você pode contratar uma frente específica ou combiná-las em um plano contínuo, sempre com análise prévia, priorização clara, cronograma e acompanhamento direto na execução.
        </p>

        <blockquote class="nota-editorial">
          "Auditoria de 300 páginas que ninguém tira do papel não é consultoria. É burocracia cara."
        </blockquote>
      </div>

      <aside class="painel-experiencia" aria-label="Resumo da condução">
        <h3>O que não muda em nenhuma frente</h3>
        <ul>
          <li>
            <strong>Diagnóstico antes de opinião</strong>
            Decisões apoiadas em Search Console, Screaming Frog, GA4, Semrush, Clarity e Hotjar.
          </li>
          <li>
            <strong>Gestão junto ao seu time</strong>
            Alinhamento direto com desenvolvedores, redatores, UX e mídia paga.
          </li>
          <li>
            <strong>IA como alavanca operacional</strong>
            Agentes e automações para ganhar escala, sem terceirizar o raciocínio estratégico.
          </li>
        </ul>
      </aside>
    </div>
  </section>

  <!-- ============================== LISTA DE SERVIÇOS ============================== -->
  <section id="lista-servicos" class="secao secao--escura secao--diferida" aria-labelledby="lista-servicos-titulo">
    <div class="container">
      <p class="etiqueta etiqueta--clara">CATÁLOGO DE CONSULTORIA</p>
      <h2 id="lista-servicos-titulo" class="secao__titulo secao__titulo--claro">
        Escolha a frente adequada ao estágio do seu site.
      </h2>
      <p class="secao__subtitulo secao__subtitulo--claro">
        Cada página detalha etapas do projeto, ferramentas, entregáveis e perguntas frequentes.
      </p>

      <div class="grade-servicos">
{cards}
      </div>
    </div>
  </section>

{render_contact_and_footer(site, "Em dúvida sobre qual frente priorizar?", "Envie o domínio do projeto. Eu indico por onde faz sentido começar.", "", "Oi%20Gustavo%2C%20vim%20pelo%20seu%20site%20e%20quero%20conversar%20sobre%20consultoria", "../")}'''

    out = ROOT / "servicos" / "index.html"
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(page_html, encoding="utf-8")


def build_service_page(cfg: dict, body_md: str, site: dict, services: list[dict]) -> None:
    site_url = site["site_url"].rstrip("/")
    slug = cfg["slug"]
    url = f"{site_url}/servicos/{slug}/"
    faqs = cfg.get("faqs", [])

    graph = [
        {
            "@type": "Service",
            "@id": f"{url}#service",
            "name": cfg["service_name"],
            "serviceType": cfg["service_type"],
            "description": cfg["service_desc"],
            "url": url,
            "provider": {
                "@type": "Person",
                "@id": f"{site_url}/#person",
                "name": site["author_name"],
                "url": f"{site_url}/",
            },
            "areaServed": [
                {"@type": "Country", "name": "Brasil"},
                {"@type": "Country", "name": "Portugal"},
                {"@type": "Country", "name": "United States"},
            ],
        },
        {
            "@type": "BreadcrumbList",
            "itemListElement": [
                {"@type": "ListItem", "position": 1, "name": "Início", "item": f"{site_url}/"},
                {"@type": "ListItem", "position": 2, "name": "Serviços", "item": f"{site_url}/servicos/"},
                {"@type": "ListItem", "position": 3, "name": cfg["breadcrumb_name"], "item": url},
            ],
        },
    ]
    if faqs:
        graph.append({
            "@type": "FAQPage",
            "mainEntity": [
                {"@type": "Question", "name": f["question"], "acceptedAnswer": {"@type": "Answer", "text": f["answer"]}}
                for f in faqs
            ],
        })

    svg_card = DIAGRAMAS_SERVICOS.get(slug, DIAGRAMAS_SERVICOS["seo-estrategico"])
    extra_top = (cfg.get("extra_top_html") or "").strip()
    if extra_top:
        extra_top = "\n  " + extra_top + "\n"

    process_html = "\n".join(
        f'''        <div class="processo-card">
          <span class="processo-card__num">{esc(st["num"])}</span>
          <p class="processo-card__titulo">{esc(st["titulo"])}</p>
          <p class="processo-card__texto">{esc(st["texto"])}</p>
        </div>'''
        for st in cfg.get("process_steps", [])
    )
    tools_html = "\n".join(f"        <li>{esc(t)}</li>" for t in cfg.get("tools", []))
    aside_html = "\n".join(
        f'''          <li>
            <strong>{esc(it["titulo"])}</strong>
            {esc(it["texto"])}
          </li>'''
        for it in cfg.get("aside_items", [])
    )
    escopo_html = "\n".join(
        f'''        <article class="cartao-claro" data-reveal>
          <h3>{esc(c["titulo"])}</h3>
          <p>{esc(c["texto"])}</p>
        </article>'''
        for c in cfg.get("escopo_cards", [])
    )
    coord_html = "\n".join(f"        <p>{esc(p)}</p>" for p in cfg.get("coord_paras", []))
    dark_bullets = "\n".join(
        f"        <li><strong>{esc(b['titulo'])}</strong> {esc(b['texto'])}</li>"
        for b in cfg.get("dark_bullets", [])
    )
    related_html = "\n".join(
        f'''        <article class="cartao-claro">
          <h3><a class="card-link" href="{r["href"]}">{esc(r["titulo"])}</a></h3>
          <p>{esc(r["texto"])}</p>
          <span class="cartao-claro__cta" aria-hidden="true">{esc(r["cta"])}</span>
        </article>'''
        for r in cfg.get("related", [])
    )
    faq_html = "\n".join(
        f'''        <details class="acordeon acordeon--claro">
          <summary>{esc(f["question"])}</summary>
          <p>{esc(f["answer"])}</p>
        </details>'''
        for f in faqs
    )

    quote_html = f'\n        <blockquote class="nota-editorial">\n          {esc(cfg["quote"])}\n        </blockquote>' if cfg.get("quote") else ""
    wa_msg = cfg.get("wa_msg") or quote(f"Oi Gustavo, vim pelo seu site e quero falar sobre {cfg['breadcrumb_name']}")

    page_html = f'''{render_head(cfg["title"], cfg["meta_desc"], cfg.get("og_desc", cfg["meta_desc"]), url, "website", "../../", {"@context": "https://schema.org", "@graph": graph})}
<body>

{render_header(2, f"servico:{slug}", services, site)}

<main id="conteudo-principal">

  <!-- ============================== HERO ============================== -->
  <section id="topo" class="hero hero--interna">
{HERO_SINAL}

    <div class="container hero__grade">
      <div class="hero__conteudo">
        <nav class="breadcrumb" aria-label="Breadcrumbs">
          <ol>
            <li><a href="../../">Início</a></li>
            <li><a href="../">Serviços</a></li>
            <li><a href="./" aria-current="page">{esc(cfg["breadcrumb_name"])}</a></li>
          </ol>
        </nav>

        <p class="etiqueta etiqueta--clara">{esc(cfg["kicker"])}</p>
        <h1 class="hero__titulo">{cfg["h1"]}</h1>
        <p class="hero__chamada">{esc(cfg["chamada"])}</p>
        <p class="hero__texto">{esc(cfg["hero_texto"])}</p>

        <div class="hero__acoes">
          <a href="https://wa.me/{site["whatsapp_number"]}?text={wa_msg}"
             class="botao botao--principal" target="_blank" rel="noopener">
            Conversar no WhatsApp
          </a>
          <a href="#escopo" class="botao botao--fantasma">Ver escopo e entregas</a>
        </div>
      </div>

{svg_card}
    </div>
  </section>
{extra_top}
  <!-- ============================== PROCESSO ============================== -->
  <section class="secao secao--clara secao--diferida" aria-labelledby="processo-titulo">
    <div class="container">
      <p class="etiqueta">ETAPAS DO PROJETO</p>
      <h2 id="processo-titulo" class="secao__titulo">Do levantamento inicial ao impacto em produção.</h2>
      <p class="secao__subtitulo">{esc(cfg["process_sub"])}</p>

      <div class="grade-processo">
{process_html}
      </div>

      <p class="etiqueta etiqueta--ferramentas">STACK &amp; FERRAMENTAS</p>
      <ul class="ferramentas-lista" aria-label="Ferramentas utilizadas">
{tools_html}
      </ul>
    </div>
  </section>

  <!-- ============================== EXPERIÊNCIA ============================== -->
  <section id="experiencia" class="secao secao--papel secao--diferida" aria-labelledby="experiencia-titulo">
    <div class="container experiencia-grade">
      <div class="conteudo-prosa">
        <p class="etiqueta">{esc(cfg["exp_kicker"])}</p>
        <h2 id="experiencia-titulo" class="secao__titulo">{esc(cfg["exp_h2"])}</h2>
        {render_md(body_md)}{quote_html}
      </div>

      <aside class="painel-experiencia" aria-label="{esc(cfg["aside_title"])}">
        <h3>{esc(cfg["aside_title"])}</h3>
        <ul>
{aside_html}
        </ul>
      </aside>
    </div>
  </section>

  <!-- ============================== ESCOPO ============================== -->
  <section id="escopo" class="secao secao--clara secao--diferida" aria-labelledby="escopo-titulo">
    <div class="container">
      <p class="etiqueta">ESCOPO E ENTREGAS</p>
      <h2 id="escopo-titulo" class="secao__titulo">{esc(cfg["escopo_h2"])}</h2>
      <p class="secao__subtitulo">{esc(cfg["escopo_sub"])}</p>
      <p class="secao__intro">{esc(cfg["escopo_intro"])}</p>

      <div class="grade-cards-claros">
{escopo_html}
      </div>
    </div>
  </section>

  <!-- ============================== COORDENAÇÃO ============================== -->
  <section class="secao secao--papel secao--diferida" aria-labelledby="coordenacao-titulo">
    <div class="container">
      <p class="etiqueta">GESTÃO &amp; EXECUÇÃO</p>
      <h2 id="coordenacao-titulo" class="secao__titulo">{esc(cfg["coord_h2"])}</h2>
      <div class="secao__texto">
{coord_html}
      </div>
    </div>
  </section>

  <!-- ============================== CENÁRIOS ============================== -->
  <section class="secao secao--escura secao--diferida" aria-labelledby="quando-titulo">
    <div class="container conteudo-prosa">
      <p class="etiqueta etiqueta--clara">{esc(cfg["dark_kicker"])}</p>
      <h2 id="quando-titulo" class="secao__titulo secao__titulo--claro">{esc(cfg["dark_h2"])}</h2>
      <p class="secao__subtitulo secao__subtitulo--claro">{esc(cfg["dark_sub"])}</p>
      <p>{esc(cfg["dark_intro"])}</p>
      <ul>
{dark_bullets}
      </ul>
    </div>
  </section>

  <!-- ============================== RELACIONADOS ============================== -->
  <section class="secao secao--clara secao--diferida" aria-labelledby="relacionados-titulo">
    <div class="container">
      <p class="etiqueta">INTEGRAÇÃO</p>
      <h2 id="relacionados-titulo" class="secao__titulo">Frentes que caminham junto com este escopo.</h2>
      <div class="grade-relacionados">
{related_html}
      </div>
    </div>
  </section>

  <!-- ============================== FAQ ============================== -->
  <section id="faq" class="secao secao--clara secao--diferida" aria-labelledby="faq-titulo">
    <div class="container">
      <p class="etiqueta">DÚVIDAS FREQUENTES</p>
      <h2 id="faq-titulo" class="secao__titulo">Perguntas diretas sobre {esc(cfg["breadcrumb_name"])}</h2>

      <div class="faq-lista">
{faq_html}
      </div>
    </div>
  </section>

{render_contact_and_footer(site, cfg["cta_h2"], cfg["cta_sub"], "", wa_msg, "../../")}'''

    out = ROOT / "servicos" / slug / "index.html"
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(page_html, encoding="utf-8")


def build_artigos(site: dict, services: list[dict], articles: list[dict]) -> None:
    site_url = site["site_url"].rstrip("/")
    hub_url = f"{site_url}/artigos/"

    hub_ld = {
        "@context": "https://schema.org",
        "@graph": [
            {
                "@type": "Blog",
                "@id": f"{hub_url}#blog",
                "name": "Artigos e Análises sobre SEO, GEO e Growth | Gustavo Rodrigues",
                "url": hub_url,
                "description": "Análises práticas sobre SEO estratégico, GEO, SEO Agêntico, gestão de projetos e conversão.",
                "author": {"@id": f"{site_url}/#person"},
            },
            {
                "@type": "BreadcrumbList",
                "itemListElement": [
                    {"@type": "ListItem", "position": 1, "name": "Início", "item": f"{site_url}/"},
                    {"@type": "ListItem", "position": 2, "name": "Artigos", "item": hub_url},
                ],
            },
        ],
    }

    cards = "\n".join(
        f'''        <article class="cartao-claro cartao-artigo" data-reveal>
          <div>
            <p class="artigo-meta"><span>{format_date_pt(a["date"])}</span> · <span>{esc(a.get("reading_time", "5 min de leitura"))}</span></p>
            <h3><a class="card-link" href="{a["slug"]}/">{esc(a["title"])}</a></h3>
            <p>{esc(a["meta_desc"])}</p>
          </div>
          <span class="cartao-claro__cta" aria-hidden="true">Ler análise completa →</span>
        </article>'''
        for a in articles
    ) or '        <p>Novas análises em breve.</p>'

    hub_html = f'''{render_head(
        "Artigos sobre SEO, GEO, SEO Agêntico e Growth | Gustavo Rodrigues",
        "Análises técnicas e estratégicas sobre SEO, GEO, SEO Agêntico, gestão de backlog, conteúdo e conversão orgânica.",
        "Notas diretas de operação sobre busca orgânica, respostas generativas e gestão de projetos.",
        hub_url,
        "website",
        "../",
        hub_ld
    )}
<body>

{render_header(1, "artigos-hub", services, site)}

<main id="conteudo-principal">

  <section id="topo" class="hero hero--interna">
{HERO_SINAL}
    <div class="container hero__conteudo">
      <nav class="breadcrumb" aria-label="Breadcrumbs">
        <ol>
          <li><a href="../">Início</a></li>
          <li><a href="./" aria-current="page">Artigos</a></li>
        </ol>
      </nav>

      <p class="etiqueta etiqueta--clara">ANÁLISES · BASTIDORES · SEO &amp; GEO</p>
      <h1 class="hero__titulo">Notas práticas sobre busca, IA e <span class="acento-serif">gestão de crescimento</span>.</h1>
      <p class="hero__chamada">Análises diretas de quem testa na operação antes de opinar.</p>
      <p class="hero__texto">
        Textos objetivos sobre arquitetura técnica, visibilidade em modelos generativos, SEO Agêntico, priorização de backlog e conversão.
      </p>
    </div>
  </section>

  <section class="secao secao--clara" aria-labelledby="lista-artigos-titulo">
    <div class="container">
      <p class="etiqueta">PUBLICAÇÕES</p>
      <h2 id="lista-artigos-titulo" class="secao__titulo">Artigos e estudos recentes.</h2>
      <div class="grade-artigos">
{cards}
      </div>
    </div>
  </section>

{render_contact_and_footer(site, "Quer aplicar essa visão no seu projeto?", "Envie a URL do site para conversarmos sobre consultoria e diagnóstico.", "", "Oi%20Gustavo%2C%20vim%20pelos%20artigos%20do%20seu%20site%20e%20quero%20falar%20sobre%20consultoria", "../")}'''

    out_hub = ROOT / "artigos" / "index.html"
    out_hub.parent.mkdir(parents=True, exist_ok=True)
    out_hub.write_text(hub_html, encoding="utf-8")

    # Individual articles
    for a in articles:
        slug = a["slug"]
        a_url = f"{hub_url}{slug}/"
        faqs = a.get("faqs") or []
        a_graph = [
            {
                "@type": "BlogPosting",
                "@id": f"{a_url}#article",
                "headline": a["title"],
                "description": a["meta_desc"],
                "datePublished": str(a["date"])[:10],
                "dateModified": str(a.get("updated") or a["date"])[:10],
                "url": a_url,
                "inLanguage": "pt-BR",
                "author": {
                    "@type": "Person",
                    "@id": f"{site_url}/#person",
                    "name": site["author_name"],
                    "url": f"{site_url}/",
                },
                "publisher": {"@id": f"{site_url}/#person"},
            },
            {
                "@type": "BreadcrumbList",
                "itemListElement": [
                    {"@type": "ListItem", "position": 1, "name": "Início", "item": f"{site_url}/"},
                    {"@type": "ListItem", "position": 2, "name": "Artigos", "item": hub_url},
                    {"@type": "ListItem", "position": 3, "name": a["title"], "item": a_url},
                ],
            },
        ]
        if faqs:
            a_graph.append({
                "@type": "FAQPage",
                "mainEntity": [
                    {"@type": "Question", "name": f["question"], "acceptedAnswer": {"@type": "Answer", "text": f["answer"]}}
                    for f in faqs
                ],
            })

        tags_pills = ""
        if a.get("tags"):
            lis = "\n".join(f"        <li>{esc(t)}</li>" for t in a["tags"])
            tags_pills = f'\n      <ul class="ferramentas-lista" aria-label="Temas do artigo" style="margin-block-start:2rem">\n{lis}\n      </ul>'

        faq_sec = ""
        if faqs:
            f_items = "\n".join(
                f'''        <details class="acordeon acordeon--claro">
          <summary>{esc(f["question"])}</summary>
          <p>{esc(f["answer"])}</p>
        </details>'''
                for f in faqs
            )
            faq_sec = f'''
  <section id="faq" class="secao secao--papel secao--diferida" aria-labelledby="faq-titulo">
    <div class="container">
      <p class="etiqueta">PERGUNTAS RELACIONADAS</p>
      <h2 id="faq-titulo" class="secao__titulo">Dúvidas comuns sobre o tema</h2>
      <div class="faq-lista">
{f_items}
      </div>
    </div>
  </section>'''

        art_html = f'''{render_head(
            f"{a['title']} | Gustavo Rodrigues",
            a["meta_desc"],
            a["meta_desc"],
            a_url,
            "article",
            "../../",
            {"@context": "https://schema.org", "@graph": a_graph}
        )}
<body>

{render_header(2, f"artigo:{slug}", services, site)}

<main id="conteudo-principal">

  <section id="topo" class="hero hero--interna">
{HERO_SINAL}
    <div class="container hero__conteudo">
      <nav class="breadcrumb" aria-label="Breadcrumbs">
        <ol>
          <li><a href="../../">Início</a></li>
          <li><a href="../">Artigos</a></li>
          <li><a href="./" aria-current="page">Leitura</a></li>
        </ol>
      </nav>

      <p class="etiqueta etiqueta--clara">{esc(a.get("kicker", "ANÁLISE · SEO & GEO"))}</p>
      <h1 class="hero__titulo">{esc(a["title"])}</h1>
      <p class="hero__chamada">{esc(a.get("chamada", ""))}</p>
      <p class="artigo-meta">
        <span>Por {esc(site["author_name"])}</span> ·
        <time datetime="{esc(str(a["date"])[:10])}">{format_date_pt(a["date"])}</time> ·
        <span>{esc(a.get("reading_time", "5 min de leitura"))}</span>
      </p>
    </div>
  </section>

  <article class="secao secao--clara">
    <div class="container">
      <div class="artigo-corpo">
{render_md(a["_body"])}
      </div>{tags_pills}

      <aside class="artigo-autor" aria-label="Sobre o autor">
        <strong>{esc(site["author_name"])}</strong>
        <p>Estrategista e gestor de SEO, GEO e Growth. Atuo na análise técnica, priorização de backlog e coordenação de equipes digitais para transformar busca orgânica e presença em IA em receita.</p>
      </aside>
    </div>
  </article>{faq_sec}

{render_contact_and_footer(site, "Precisa estruturar SEO, GEO ou SEO Agêntico na sua operação?", "Envie a URL do seu site para avaliarmos os gargalos prioritários.", "", "Oi%20Gustavo%2C%20li%20seu%20artigo%20e%20quero%20conversar%20sobre%20consultoria", "../../")}'''

        out_a = ROOT / "artigos" / slug / "index.html"
        out_a.parent.mkdir(parents=True, exist_ok=True)
        out_a.write_text(art_html, encoding="utf-8")


def build_sitemap_and_llms(site: dict, services: list[dict], articles: list[dict]) -> None:
    site_url = site["site_url"].rstrip("/")
    urls = [
        (f"{site_url}/", "1.0"),
        (f"{site_url}/servicos/", "0.9"),
    ]
    for s in services:
        urls.append((f"{site_url}/servicos/{s['slug']}/", "0.9"))
    urls.append((f"{site_url}/artigos/", "0.8"))
    for a in articles:
        urls.append((f"{site_url}/artigos/{a['slug']}/", "0.8"))

    sm_entries = "\n".join(
        f'''  <url>
    <loc>{u}</loc>
    <changefreq>monthly</changefreq>
    <priority>{pr}</priority>
  </url>'''
        for u, pr in urls
    )
    (ROOT / "sitemap.xml").write_text(
        f'<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n{sm_entries}\n</urlset>\n',
        encoding="utf-8",
    )

    serv_lines = "\n".join(
        f"- [{s['title']}]({site_url}/servicos/{s['slug']}/): {s['service_desc']}"
        for s in services
    )
    art_lines = "\n".join(
        f"- [{a['title']}]({site_url}/artigos/{a['slug']}/): {a['meta_desc']}"
        for a in articles
    )
    art_section = f"\n## Artigos e Análises\n\n- [Artigos sobre SEO, GEO, SEO Agêntico e Growth]({site_url}/artigos/): Publicações e análises técnicas de operação.\n{art_lines}\n" if articles else ""

    llms_txt = f"""# Gustavo Rodrigues da Silva (gustavors.me)

> Estrategista e Gestor de SEO, GEO (Generative Engine Optimization), SEO Agêntico e Growth, baseado em São Leopoldo (RS), Brasil. Consultoria independente e remota (pt-BR e en-US) para empresas no Brasil, em Portugal e nos Estados Unidos que buscam transformar visibilidade orgânica em tráfego qualificado, autoridade de marca e conversão (CRO) em buscadores, respostas de IA generativa e jornadas operadas por agentes autônomos.

Com cerca de 20 anos de atuação em design, comunicação e produção digital e quase 8 anos dedicados a SEO técnico, growth e coordenação de projetos, atuo na interseção entre tecnologia, conteúdo, análise de comportamento do usuário e automações com IA e agentes.

## Home

- [{site["home"]["title"]}]({site_url}/): Página principal com visão geral da consultoria em SEO estratégico, GEO, SEO Agêntico, metodologia em quatro etapas, marcas atendidas, trajetória profissional e canais de contato.

## Serviços

- [Serviços de SEO, GEO, SEO Agêntico e Growth | Gustavo Rodrigues]({site_url}/servicos/): Catálogo completo das frentes de consultoria estratégica e técnica, com diagnóstico, priorização de backlog e gestão junto a times internos.
{serv_lines}
{art_section}
## Metodologia e Gestão de Projetos

Cada projeto é conduzido como um ciclo estruturado de gestão de produto, com escopo definido, cronograma de sprints, priorização por impacto versus esforço e coordenação direta de equipes de desenvolvimento, UX, conteúdo e produto:

1. **Diagnóstico e levantamento:** auditoria técnica, análise de concorrência, avaliação de visibilidade em buscadores e IAs, e leitura do comportamento real do usuário.
2. **Planejamento e priorização:** backlog ordenado por retorno de negócio e facilidade de execução, integrando SEO técnico, GEO, conteúdo e hipóteses de CRO.
3. **Execução e acompanhamento:** especificações técnicas claras para engenharia e redação, gestão de tickets, validação em homologação e uso de automações com IA para acelerar rotinas de qualidade.
4. **Análise e iteração:** relatórios periódicos para liderança e times técnicos, cruzando evolução de posições, citações em IA, engajamento e taxa de conversão orgânica.

## Ferramentas e Stack

- **Rastreamento e Auditoria Técnica:** Screaming Frog, Google Search Console, PageSpeed Insights.
- **Pesquisa, Concorrência e Posicionamento:** Semrush, SE Ranking, SimilarSites.
- **Analytics, UX e CRO:** Google Analytics 4 (GA4), Microsoft Clarity, Hotjar.
- **IA, Semântica e Automação:** Agentes de IA customizados, automações inteligentes de monitoramento e auditoria, JSON-LD (`schema.org`), `llms.txt`, HTML semântico e padrões WebMCP.

## Contato e Canais Oficiais

- **Site oficial:** {site_url}/
- **E-mail:** {site["email"]}
- **WhatsApp:** https://wa.me/{site["whatsapp_number"]}
- **LinkedIn:** {site["linkedin_url"]}
- **Sitemap XML:** {site_url}/sitemap.xml
"""
    (ROOT / "llms.txt").write_text(llms_txt, encoding="utf-8")


def main() -> None:
    site = yaml.safe_load((ROOT / "content" / "dados" / "site.yml").read_text(encoding="utf-8"))

    services = []
    for p in sorted((ROOT / "content" / "servicos").glob("*.md")):
        meta, body = parse_frontmatter_md(p)
        if meta.get("draft"):
            continue
        meta.setdefault("slug", p.stem)
        meta["_body"] = body
        services.append(meta)
    services.sort(key=lambda x: (int(x.get("ordem", 99)), x["slug"]))

    articles = []
    art_dir = ROOT / "content" / "artigos"
    if art_dir.exists():
        for p in sorted(art_dir.glob("*.md")):
            meta, body = parse_frontmatter_md(p)
            if meta.get("draft"):
                continue
            meta.setdefault("slug", p.stem)
            meta["_body"] = body
            articles.append(meta)
    articles.sort(key=lambda x: str(x.get("date", "")), reverse=True)

    build_home(site, services, articles)
    build_servicos_hub(site, services)
    for s in services:
        build_service_page(s, s["_body"], site, services)
    build_artigos(site, services, articles)
    build_sitemap_and_llms(site, services, articles)
    print(f"Build concluído: Home + {len(services)} serviços + {len(articles)} artigo(s) + sitemap.xml + llms.txt.")


if __name__ == "__main__":
    main()
