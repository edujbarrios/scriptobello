"""Small, escaped HTML renderer for the initial language subset."""
from collections.abc import Mapping, Sequence
import base64
import math
from pprint import pformat
from io import BytesIO
from dataclasses import dataclass
from html import escape

from .source import Document, Page
from .autodoc import autodoc, autodoc_package
from .markup import inline, markdown, scrollable_table
from .media import image, image_source, logo_source
from .includes import markdown_include
from .data import data_files
from .seo import metadata, page_title, publication_paths
from .navigation import TOC_JS, Navigation, heading_id_parts, page_url, plain, safe_url, search_entries
from .search import SEARCH_JS, search_data, search_html
from .controls import COPY_JS, FAQ_JS, TABS_JS, code_block, hero_command
from .highlight import highlight_code
from .snippets import code_file
from .theme import theme_css
from .execution import OUTPUT_LIMIT, OUTPUTS_KEY
from .charts import chart, series_chart
from .technical import file_tree, endpoint, shortcut
from .components import link_card, resource_link, profile, timeline_event, question, property_row
from .metrics import metric_change, metric_goal
from .tables import TABLE_JS, explore_table, table_parts
from .diff import code_diff
from .document_meta import breadcrumbs, date_note
from .references import Footnotes
from .checklist import checklist


CSS = """
*{box-sizing:border-box}[hidden]{display:none!important}
body{margin:0;color:var(--ink);background:var(--bg);font:17px/1.65 system-ui,sans-serif}
header{border-bottom:1px solid var(--line);background:var(--surface)}
nav{max-width:80rem;margin:auto;padding:1rem 2rem;display:flex;align-items:center;gap:1rem 1.4rem;flex-wrap:wrap}
.nav-links{display:flex;align-items:center;flex-wrap:wrap;flex:1 1 auto;gap:.45rem 1rem;font-size:.9rem}.nav-links a{color:var(--muted);padding:.25rem 0}.nav-links a:hover,.nav-links a[aria-current]{color:var(--accent)}.nav-links a[aria-current]{box-shadow:0 2px var(--accent)}
.nav-tools{display:flex;align-items:center;gap:.6rem;min-width:0;margin-left:auto}.nav-tools .site-search{flex:1 1 11rem;min-width:0}.nav-tools .theme-toggle{flex:0 0 auto;white-space:nowrap}
.brand{font-size:1.3rem;font-weight:750;color:var(--ink);overflow-wrap:anywhere;min-width:0;display:inline-flex;align-items:center;gap:.45rem}.brand-logo{width:2.1rem;height:2.1rem;object-fit:contain;flex:none}
a{color:var(--accent);text-decoration:none}a:hover{text-decoration:underline}a[aria-current]{font-weight:700}
main{min-width:0;max-width:52rem;margin:0 auto;width:100%;overflow-wrap:break-word}
.layout{max-width:78rem;margin:3rem auto;padding:0 2rem 4rem;min-height:60vh;display:grid;grid-template-columns: minmax(0,1fr);gap:3rem}
.layout.has-toc{grid-template-columns:minmax(0,1fr) minmax(0,13rem)}
.toc{align-self:start;position:sticky;top:1.5rem;border-left:1px solid var(--line);padding-left:1rem;font-size:.86rem;max-height:calc(100vh - 3rem);overflow:auto}
.toc h2{font-size:.92rem;margin:0 0 .65rem}.toc ul{list-style:none;padding:0;margin:0}.toc li{margin:.4rem 0;overflow-wrap:anywhere}.toc-level-1{padding-left:.6rem}.toc-level-2{padding-left:1.2rem}
.toc a{color:var(--muted)}.toc a:hover{color:var(--accent)}
h1,h2,h3,h4{scroll-margin-top:1.25rem}
hr{border:0;border-top:1px solid var(--line);margin:2rem 0}
blockquote{border-left:3px solid var(--accent);margin:1rem 0;padding:.6rem 1rem;color:var(--muted);background:var(--surface)}
.api-entry{border:1px solid var(--line);border-radius:.7rem;padding:1.25rem;margin:1.1rem 0;background:var(--surface)}
.api-entry h2,.api-entry h3,.api-entry h4{margin:0;overflow-wrap:anywhere}.api-kind{color:var(--muted);font-size:.83rem;margin:.5rem 0}
.api-fields{margin:.65rem 0}.api-fields dt{margin-top:.7rem;font-weight:650}.api-field-type{color:var(--muted);font-size:.85rem;font-weight:400;margin-left:.6rem}.api-fields dd{margin:.25rem 0 .7rem 1rem;color:var(--ink)}.api-fields dd p{margin:.2rem 0}
.api-signature{margin:.65rem 0;background:var(--code)}.api-section h5{font-size:.95rem;margin:1.1rem 0 .45rem}.docstring{white-space:pre-wrap;overflow-wrap:anywhere}.api-empty,.api-return{color:var(--muted)}
.callout{border:1px solid var(--line);border-left:4px solid var(--accent);background:var(--surface);padding:1rem;border-radius:.5rem;margin:1.3rem 0}.callout p{margin:.3rem 0 0}.callout strong{color:var(--accent)}
.plot{margin:1.5rem 0}.plot img{display:block;width:100%;height:auto;border-radius:.7rem}.plot figcaption{color:var(--muted);font-size:.9rem;margin:.6rem 0;text-align:center}
 .columns,.gallery{display:grid;grid-template-columns:repeat(var(--columns),minmax(0,1fr));gap:1rem;margin:1.5rem 0;align-items:stretch}
.card{min-width:0;background:var(--surface);border:1px solid var(--line);border-radius:.8rem;padding:1.3rem;display:flex;flex-direction:column}
.card h3{margin:0 0 .45rem;font-size:1.25rem}.card>p{margin:.5rem 0}.card>:last-child{margin-bottom:0}.card>p:last-child:has(>.button){margin-top:auto;padding-top:.85rem}
.image{margin:1.5rem 0;min-width:0}.image img{display:block;width:100%;height:auto;border-radius:.65rem}
.image figcaption{font-size:.9rem;color:var(--muted);text-align:center;margin-top:.5rem}.gallery .image{margin:0}
@media(max-width:850px){.columns,.gallery{grid-template-columns:repeat(2,minmax(0,1fr))}}
@media(max-width:560px){.columns,.gallery{grid-template-columns:minmax(0,1fr)}}
.sr-only{position:absolute;width:1px;height:1px;overflow:hidden;clip-path:inset(50%);white-space:nowrap}
.site-search{position:relative;min-width:10rem}.site-search input{width:100%;font:inherit;font-size:.9rem;padding:.5rem .75rem;border-radius:.5rem;border:1px solid var(--line);background:var(--bg);color:var(--ink)}
.site-search input:focus-visible{outline:2px solid var(--accent);outline-offset:2px}
.search-panel{position:absolute;top:calc(100% + .4rem);right:0;width:min(23rem,85vw);max-height:60vh;overflow:auto;background:var(--surface);border:1px solid var(--line);border-radius:.7rem;padding:.65rem;z-index:10;box-shadow:0 8px 24px #00000022}
.search-panel p{font-size:.82rem;color:var(--muted);margin:.2rem .25rem .5rem}.search-panel ul{list-style:none;margin:0;padding:0}
.search-panel a{display:block;padding:.6rem;border-radius:.4rem}.search-panel a:hover,.search-panel a:focus-visible{background:var(--hero);text-decoration:none}.search-panel small{display:block;color:var(--muted);font-size:.8rem}
h1,h2,h3{line-height:1.2;letter-spacing:-.03em}h1{font-size:2.6rem}h2{font-size:1.8rem;margin-top:2rem}
.hero{background:var(--hero);border:1px solid var(--line);border-radius:1rem;padding:2.5rem;margin:1.5rem 0}.hero h1{margin:0;text-wrap:balance}.hero{border-top:3px solid var(--accent)}
.button{display:inline-block;background:var(--accent);color:var(--on-accent);padding:.65rem 1rem;border-radius:.5rem;font-weight:650}
.theme-toggle{display:inline-flex;align-items:center;gap:.45rem;background:var(--surface);color:var(--ink);border:1px solid var(--line);border-radius:.5rem;padding:.45rem .7rem;cursor:pointer;font:inherit;font-size:.85rem}
.theme-toggle:hover{border-color:var(--accent)}a:focus-visible,button:focus-visible{outline:3px solid var(--accent);outline-offset:3px}
pre{overflow:auto;background:var(--code);padding:1rem;border-radius:.5rem}code{background:var(--code);padding:.1rem .25rem;border-radius:.2rem}
table{width:100%;border-collapse:collapse;display:block;overflow:auto}th,td{text-align:left;padding:.6rem 1rem;border-bottom:1px solid var(--line)}th{background:var(--code)}.align-center{text-align:center}.align-right{text-align:right}.align-left{text-align:left}.task-item{list-style:none}.task-check{color:var(--accent);font-weight:700}
.syntax-keyword,.syntax-builtin,.syntax-tag{color:var(--accent);font-weight:650}.syntax-string{color:var(--syntax-string)}.syntax-number{color:var(--syntax-number)}.syntax-property{color:var(--syntax-property)}.syntax-variable{color:var(--syntax-variable)}.syntax-comment{color:var(--muted);font-style:italic}
pre code{padding:0;background:transparent}
.skip-link{position:absolute;left:1rem;top:.5rem;z-index:20;background:var(--surface);padding:.6rem 1rem;border:1px solid var(--accent);border-radius:.5rem;transform:translateY(-200%)}
.skip-link:focus{transform:translateY(0)}
.details{border:1px solid var(--line);border-radius:.8rem;margin:1.2rem 0;background:var(--surface);overflow-wrap:anywhere}
.details summary{padding:1rem 1.2rem;font-weight:650;cursor:pointer;color:var(--ink)}
.details summary:hover{color:var(--accent)}
.details summary:focus-visible{outline:2px solid var(--accent);outline-offset:-3px}
.details-body{padding:0 1.2rem 1rem}.details-body>:first-child{margin-top:0}.details-body>:last-child{margin-bottom:0}
.metric{min-width:0;background:var(--surface);border:1px solid var(--line);border-radius:.8rem;padding:1.3rem;display:flex;flex-direction:column;justify-content:center;gap:.45rem;overflow-wrap:anywhere}
.metric-label{font-size:.92rem;color:var(--muted);font-weight:650}.metric-value{font-size:clamp(1.65rem,3vw,2.4rem);line-height:1.15;font-weight:750;color:var(--accent);font-variant-numeric:tabular-nums}.metric-detail{font-size:.88rem;color:var(--muted)}
.code-block{margin:1rem 0;min-width:0;border:1px solid var(--line);border-radius:.7rem;overflow:hidden}.code-block pre{margin:0;border-radius:0;font-size:.88rem;line-height:1.65;white-space:pre;overflow-wrap:normal}.code-toolbar{display:flex;justify-content:space-between;align-items:center;gap:.5rem;padding:.45rem .8rem;background:var(--surface);border-bottom:1px solid var(--line);min-height:2.65rem}.code-language{font-size:.77rem;letter-spacing:.025em;font-weight:650;color:var(--muted);overflow-wrap:anywhere;min-width:0}
.copy-code{flex:0 1 auto;max-width:70%;border:1px solid var(--line);border-radius:.4rem;background:var(--surface);color:var(--ink);font:inherit;font-size:.78rem;padding:.3rem .55rem;cursor:pointer}
.code-block pre:focus-visible{outline:2px solid var(--accent);outline-offset:-3px}
.code-toolbar{flex-wrap:wrap}.code-title{flex:1 1 7rem}.copy-code{min-height:2rem;max-width:100%;overflow-wrap:anywhere;white-space:normal}
@media(max-width:480px){.code-toolbar{padding:.45rem .65rem}.copy-code{min-height:2.5rem}.code-title{flex-basis:5rem}}
.code-title{display:flex;flex-wrap:wrap;gap:.25rem .65rem;min-width:0}.code-filename{font: .75rem ui-monospace,monospace;color:var(--muted);overflow-wrap:anywhere}.copy-code:hover{border-color:var(--accent)}.button:hover{text-decoration:none;box-shadow:0 0 0 2px var(--surface),0 0 0 3px var(--accent)}.markdown-table tbody tr:nth-child(even){background:var(--surface)}

.tabs{border:1px solid var(--line);border-radius:.7rem;margin:1.25rem 0;overflow:hidden;background:var(--surface)}.tab-list{display:flex;gap:.3rem;flex-wrap:wrap;padding:.45rem;background:var(--code);border-bottom:1px solid var(--line)}.tab-list button{font:inherit;font-size:.88rem;color:var(--muted);background:transparent;border:1px solid transparent;border-radius:.4rem;padding:.45rem .8rem;cursor:pointer}.tab-list button[aria-selected=true]{color:var(--ink);background:var(--surface);border-color:var(--accent);font-weight:650}.tab-panel{min-width:0;padding:1rem 1.2rem}.tab-panel>:first-child{margin-top:0}.tab-panel>:last-child{margin-bottom:0}.tab-panel+.tab-panel{border-top:1px solid var(--line)}.tabs-enhanced .tab-panel{border-top:0}.tab-title{margin:0 0 .75rem}.tab-panel:focus-visible{outline:2px solid var(--accent);outline-offset:-3px}
.steps{padding:0 0 0 2.4rem;margin:1.4rem 0;list-style:none;counter-reset:step}.step{position:relative;counter-increment:step;border-left:2px solid var(--line);padding:0 0 1.35rem 1rem;margin:0}.step:last-child{padding-bottom:0;border-left-color:transparent}.step::before{content:counter(step);position:absolute;left:-1.05rem;top:0;width:1.9rem;height:1.9rem;background:var(--accent);color:var(--on-accent);display:grid;place-items:center;border-radius:50%;font-weight:750;font-size:.85rem}.step h3{margin:0 0 .55rem;font-size:1.16rem}.step>:last-child{margin-bottom:0}
.progress-card{background:var(--surface);border:1px solid var(--line);border-radius:.7rem;padding:.9rem 1.1rem;margin:1rem 0;min-width:0}.progress-header{display:flex;gap:.75rem;align-items:baseline;justify-content:space-between;font-size:.9rem;font-weight:600;flex-wrap:wrap}.progress-value{color:var(--accent);font-variant-numeric:tabular-nums}.progress-card progress{display:block;width:100%;height:.65rem;appearance:none;border:0;border-radius:1rem;background:var(--code);overflow:hidden;accent-color:var(--accent);margin:.65rem 0 .15rem}.progress-card progress::-webkit-progress-bar{background:var(--code)}.progress-card progress::-webkit-progress-value{background:var(--accent);border-radius:1rem}.progress-card progress::-moz-progress-bar{background:var(--accent);border-radius:1rem}
.checklist{padding:1.15rem 1.3rem;border-radius:.85rem}.checklist .progress-header{font-size:1rem}.checklist .progress-value{font-size:.85rem}.checklist progress{margin:.65rem 0 1rem}
.check-list{list-style:none;padding:0;margin:0}.check-row{display:grid;grid-template-columns:1.7rem minmax(0,1fr) auto;align-items:start;gap:.7rem;padding:.85rem 0;border-top:1px solid var(--line);margin:0}.check-row:last-child{padding-bottom:.1rem}.check-symbol{display:grid;place-items:center;width:1.55rem;height:1.55rem;border:1px solid var(--line);border-radius:50%;font-weight:750;color:var(--muted);font-size:.9rem}.check-row[data-state=done] .check-symbol{background:var(--accent);border-color:var(--accent);color:var(--on-accent)}.check-row[data-state=blocked] .check-symbol{border:2px solid currentColor;color:var(--ink)}.check-content{min-width:0;overflow-wrap:anywhere;line-height:1.45}.check-label{font-weight:680}.check-detail{margin:.2rem 0 0;color:var(--muted);font-size:.88rem}.check-state{font-size:.78rem;color:var(--muted);font-weight:600;line-height:1.4;padding:.25rem .55rem;border:1px solid var(--line);border-radius:.45rem;white-space:nowrap}.check-row[data-state=done] .check-state{color:var(--accent);border-color:var(--accent)}.check-row[data-state=blocked] .check-state{color:var(--ink)}
@media(max-width:480px){.checklist{padding:1rem}.check-row{grid-template-columns:1.7rem minmax(0,1fr);gap:.25rem .65rem}.check-state{grid-column:2;justify-self:start;white-space:normal}}
@media print{.check-row{break-inside:avoid}.checklist progress{border:1px solid var(--line)}}

footer{border-top:1px solid var(--line);text-align:center;padding:1.5rem;color:var(--muted);font-size:.875rem}
body{min-height:100vh;display:flex;flex-direction:column}
.layout{flex:1;align-content:start;width:100%}
nav .nav-links a{padding:.32rem .55rem;border-radius:.42rem}
nav .nav-links a[aria-current]{background:var(--hero);box-shadow:none}
nav .nav-links a:hover{text-decoration:none;background:var(--hero)}
.hero{border:1px solid var(--line);border-left:4px solid var(--accent);padding:clamp(1.45rem,4vw,3rem);background:linear-gradient(125deg,var(--hero),var(--surface));border-radius:1rem}
.hero-subtitle,.lead{font-size:clamp(1.05rem,2vw,1.3rem);color:var(--muted);line-height:1.6}
.hero-subtitle{margin:.85rem 0 0;max-width:44ch}
h2{letter-spacing:-.025em}h3{letter-spacing:-.015em}
.card,.metric{box-shadow:0 2px 6px #0000000a}.card:focus-within{border-color:var(--accent)}
.button{border:1px solid transparent;min-height:2.6rem;text-align:center;overflow-wrap:anywhere}
.button-secondary{background:var(--surface);color:var(--accent);border-color:var(--accent)}
.toc{background:var(--surface);border:1px solid var(--line);border-radius:.7rem;padding:.85rem 1rem}
.toc li{margin:.45rem 0}
.callout[data-kind=tip],.callout[data-kind=info]{border-left-style:solid}
.callout[data-kind=warning],.callout[data-kind=caution]{border-left-style:double;border-left-width:6px}
.callout[data-kind=important]{border-left-width:6px}
.admonition-body>:first-child{margin-top:.55rem}.admonition-body>:last-child{margin-bottom:0}
.status-badge{display:inline-flex;align-items:center;gap:.45rem;border:1px solid var(--line);color:var(--ink);background:var(--surface);font-size:.83rem;font-weight:650;border-radius:99px;padding:.2rem .7rem;max-width:100%;overflow-wrap:anywhere}
.status-badge::before{content:"";width:.47rem;height:.47rem;border-radius:50%;background:var(--muted);flex:none}
.status-badge[data-kind=success]::before{background:#43a66b}.status-badge[data-kind=warning]::before{background:#d39a2d}.status-badge[data-kind=danger]::before{background:#df6474}.status-badge[data-kind=info]::before{background:var(--accent)}
.badge-row{margin:.7rem 0}.quote{margin:1.3rem 0}.quote blockquote{margin:0;border-radius:0 .6rem .6rem 0;padding:1rem 1.25rem;font-size:1.08rem}.quote figcaption{font-size:.85rem;color:var(--muted);padding:.4rem 1.25rem}
.definition{border-bottom:1px solid var(--line);padding:.7rem 0;margin:.5rem 0}.definition dt{font-weight:700}.definition dd{margin:.25rem 0 .25rem 1rem;color:var(--muted)}
.execution-cell{border:1px solid var(--line);border-radius:.85rem;overflow:hidden;margin:1.35rem 0;background:var(--surface);min-width:0}
.execution-cell .code-block{margin:0;border:0;border-radius:0}
.cell-title{padding:.65rem .9rem;font-weight:700;border-bottom:1px solid var(--line)}
.text-output{margin:1rem 0;border:1px solid var(--line);border-radius:.7rem;overflow:hidden;min-width:0;background:var(--surface)}
.execution-cell .text-output{margin:0;border:0;border-top:1px solid var(--line);border-radius:0}
.output-label{font-size:.8rem;font-weight:700;color:var(--muted);padding:.5rem .85rem;border-bottom:1px solid var(--line)}
.text-output pre{margin:0;border-radius:0;padding:.85rem 1rem;white-space:pre-wrap;overflow-wrap:anywhere;font-size:.88rem;background:var(--surface)}
.output-note{margin:.6rem .85rem;color:var(--muted);font-size:.85rem}
@media print{header,.toc,.copy-code,.theme-toggle,.site-search,footer .footer-links{display:none!important}.layout,.layout.has-toc{display:block;margin:0;padding:0;min-height:0}body{display:block}main{max-width:none}.hero,.card,.execution-cell{break-inside:avoid}a{text-decoration:underline}}

.footer-structured{max-width:72rem;margin:auto;display:flex;flex-direction:column;align-items:center;gap:.45rem;overflow-wrap:anywhere}
.footer-links{display:flex;justify-content:center;flex-wrap:wrap;gap:.5rem 1.25rem;list-style:none;padding:0;margin:.25rem 0 0}.footer-links li{min-width:0}.footer-copyright{font-weight:550}.legal-notice{margin:0;overflow-wrap:anywhere}
@media(max-width:850px){.layout.has-toc{grid-template-columns:minmax(0,1fr)}.toc{position:static;max-height:none;grid-row:1;border:1px solid var(--line);padding:.8rem 1rem;border-radius:.5rem}}
@media(max-width:600px){.layout{margin:1.5rem auto;padding:0 1rem 2rem;gap:1.5rem}nav{padding:.75rem 1rem;gap:.8rem}h1{font-size:2rem}.hero{padding:1.5rem}.nav-tools{order:1;flex:1 1 100%;margin-left:0}.nav-links{order:2;flex:1 1 100%;border-top:1px solid var(--line);padding-top:.6rem;gap:.4rem .8rem}.search-panel{right:0;left:0;width:min(23rem,85vw)}}
.actions{display:flex;align-items:center;gap:.65rem;flex-wrap:wrap;margin:1.2rem 0}.actions p{margin:0}.actions .button{display:flex;align-items:center;justify-content:center}
.layout.has-sidebar{max-width:88rem;grid-template-columns:minmax(0,12.5rem) minmax(0,1fr);gap:2rem}
.layout.has-sidebar.has-toc{grid-template-columns:minmax(0,12.5rem) minmax(0,1fr) minmax(0,12.5rem)}
.side-nav{align-self:start;position:sticky;top:1.5rem;margin:0;padding:.65rem;width:100%;display:flex;flex-direction:column;align-items:stretch;gap:.25rem;background:var(--surface);border:1px solid var(--line);border-radius:.7rem;max-height:calc(100vh - 3rem);overflow:auto;font-size:.9rem}
.side-nav a{color:var(--muted);padding:.55rem .65rem;border-radius:.4rem;overflow-wrap:anywhere}
.side-nav a[aria-current]{background:var(--hero);color:var(--accent);box-shadow:inset 3px 0 var(--accent)}
.side-nav a:hover{text-decoration:none;background:var(--hero);color:var(--ink)}
.side-nav-group{display:flex;flex-direction:column;gap:.2rem;border-top:1px solid var(--line);margin-top:.35rem;padding-top:.45rem}
.side-nav-heading{font-size:.72rem;font-weight:650;letter-spacing:.045em;text-transform:uppercase;color:var(--muted);padding:.4rem .65rem}
.page-pagination{display:grid;grid-template-columns:repeat(2,minmax(0,1fr));align-items:stretch;gap:1rem;margin:3rem 0 0;padding:1.5rem 0 0;border-top:1px solid var(--line)}
.page-pagination a{display:flex;flex-direction:column;gap:.3rem;min-width:0;padding:1rem;border:1px solid var(--line);border-radius:.7rem;background:var(--surface);text-decoration:none;overflow-wrap:anywhere}
.page-pagination a:hover{border-color:var(--accent);background:var(--hero)}
.page-pagination a span{font-size:.78rem;color:var(--muted)}
.page-pagination a[rel=next]{grid-column:2;text-align:right}
.data-download{margin:.25rem .4rem .25rem 0;max-width:100%;overflow-wrap:anywhere}
.download-format{font-size:.7rem;font-weight:700;color:var(--muted);margin-left:.5rem}
/* Flexible side-by-side panels, semantic properties and generated code diffs. */
.split-layout{display:grid;grid-template-columns:repeat(2,minmax(0,1fr));gap:1rem;margin:1.4rem 0;align-items:start}
.split-layout[data-ratio=left]{grid-template-columns:minmax(0,3fr) minmax(0,2fr)}.split-layout[data-ratio=right]{grid-template-columns:minmax(0,2fr) minmax(0,3fr)}
.split-pane{min-width:0;border:1px solid var(--line);border-radius:.8rem;background:var(--surface);padding:1.2rem;overflow-wrap:anywhere}
.split-pane>:first-child{margin-top:0}.split-pane>:last-child{margin-bottom:0}.split-pane h3{font-size:1.15rem}
.properties{margin:1.4rem 0}.property-list{border:1px solid var(--line);border-radius:.8rem;background:var(--surface);overflow:hidden;margin:0}
.property-row{display:grid;grid-template-columns:minmax(0,2fr) minmax(0,3fr);gap:1rem;padding:.8rem 1rem;align-items:baseline}
.property-row+.property-row{border-top:1px solid var(--line)}.property-row dt{font-weight:650;color:var(--muted);overflow-wrap:anywhere}.property-row dd{margin:0;min-width:0;overflow-wrap:anywhere}
.code-diff{min-width:0;margin:1.4rem 0;border:1px solid var(--line);border-radius:.8rem;overflow:hidden;background:var(--surface)}
.diff-caption{display:flex;align-items:center;justify-content:space-between;gap:.5rem 1rem;flex-wrap:wrap;padding:.8rem 1rem;border-bottom:1px solid var(--line);font-size:.9rem;font-weight:650}.diff-stats{display:flex;gap:.4rem;font-variant-numeric:tabular-nums}
.diff-stat{padding:.12rem .5rem;border-radius:.35rem;border:1px solid var(--line)}.diff-code{padding:.55rem 0;margin:0;border-radius:0;font: .85rem/1.65 ui-monospace,SFMono-Regular,Consolas,monospace;white-space:pre-wrap;overflow-wrap:anywhere}.diff-line{display:block;padding:0 1rem;min-height:1.65em;white-space:pre-wrap;overflow-wrap:anywhere;tab-size:4}.diff-line[data-kind=hunk],.diff-line[data-kind=note]{color:var(--muted)}.diff-line[data-kind=note]{font-style:italic}
.diff-line[data-kind=added],.diff-add{background:color-mix(in srgb,#22c55e 15%,var(--surface));color:var(--ink)}.diff-line[data-kind=removed],.diff-remove{background:color-mix(in srgb,#ef4444 15%,var(--surface));color:var(--ink)}.diff-line[data-kind=added]{border-left:3px solid #22c55e;padding-left:calc(1rem - 3px)}.diff-line[data-kind=removed]{border-left:3px solid #ef4444;padding-left:calc(1rem - 3px)}.diff-empty{padding:.7rem 1rem;margin:0;color:var(--muted)}
@media(max-width:850px){.split-layout,.split-layout[data-ratio=left],.split-layout[data-ratio=right]{grid-template-columns:minmax(0,1fr)}}
@media(max-width:480px){.property-row{grid-template-columns:minmax(0,1fr);gap:.2rem}.split-pane{padding:1rem}}
@media print{.code-diff,.property-row,.split-pane{break-inside:avoid}.split-layout{display:block}.split-pane+.split-pane{margin-top:1rem}}
.auto-grid{--grid-min:17rem;display:grid;grid-template-columns:repeat(auto-fit,minmax(min(100%,var(--grid-min)),1fr));gap:1rem;margin:1.35rem 0;align-items:stretch}
.auto-grid[data-size=compact]{--grid-min:13rem}.auto-grid[data-size=spacious]{--grid-min:23rem}.auto-grid>*{min-width:0;margin:0}
.link-card{display:flex;flex-direction:column;gap:.55rem;background:var(--surface);color:var(--ink);border:1px solid var(--line);border-radius:.8rem;padding:1.2rem;min-width:0;overflow-wrap:anywhere;box-shadow:0 2px 6px #0000000a}
.link-card-header{display:flex;align-items:baseline;justify-content:space-between;gap:.75rem;font-size:1.08rem}.link-card-arrow{color:var(--accent);font-size:1.3rem;flex:none}.link-card-description{color:var(--muted);font-size:.92rem;font-weight:400}.link-card:hover,.link-card:focus-visible{border-color:var(--accent);background:var(--hero);text-decoration:none}.link-card:hover strong,.link-card:focus-visible strong{color:var(--accent)}
.profile{background:var(--surface);border:1px solid var(--line);border-radius:.8rem;padding:1.25rem;min-width:0;margin:1.3rem 0;box-shadow:0 2px 6px #0000000a}.profile-header{display:flex;align-items:center;gap:1rem}.profile-identity{flex:1;min-width:0;overflow-wrap:anywhere}.profile-identity h3{margin:0;color:var(--ink);font-size:1.22rem}.profile-role{margin:.25rem 0 0;color:var(--muted);font-size:.9rem}.profile-avatar{width:5rem;height:5rem;flex:none;object-fit:cover;border:1px solid var(--line);border-radius:50%}.profile-initials{display:grid;place-items:center;background:var(--hero);border-color:var(--accent);color:var(--accent);font-size:1.65rem;font-weight:750}.profile-body{margin-top:1rem}.profile-body>:first-child{margin-top:0}.profile-body>:last-child{margin-bottom:0}.auto-grid>.profile{margin:0}
.timeline,.faq{margin:1.75rem 0;min-width:0}.timeline-list{list-style:none;padding:0 0 0 1.15rem;margin:1.25rem 0;border-left:2px solid var(--line)}.timeline-event{position:relative;padding-left:.6rem;margin:0 0 1.35rem;display:grid;grid-template-columns:minmax(0,8rem) minmax(0,1fr);gap:.9rem;align-items:start}.timeline-event:last-child{margin-bottom:0}.timeline-event::before{content:"";position:absolute;top:.55rem;left:-1.55rem;width:.65rem;height:.65rem;border:2px solid var(--accent);background:var(--bg);border-radius:50%}.timeline-date{color:var(--muted);font-size:.85rem;font-weight:650;overflow-wrap:anywhere;padding-top:.12rem}.timeline-content{min-width:0;overflow-wrap:anywhere}.timeline-content h3{margin:0 0 .4rem;font-size:1.1rem}.timeline-content>:last-child{margin-bottom:0}
.faq-list{display:grid;gap:.6rem}.faq-question{border:1px solid var(--line);background:var(--surface);border-radius:.65rem;overflow-wrap:anywhere}.faq-question summary{padding:1rem;cursor:pointer;font-weight:650;color:var(--ink);list-style:none;display:flex;align-items:center;justify-content:space-between;gap:1rem}.faq-question summary::-webkit-details-marker{display:none}.faq-question summary::after{content:"+";flex:none;color:var(--accent);font-size:1.35rem;line-height:1}.faq-question[open] summary::after{content:"−"}.faq-question[open] summary{color:var(--accent);border-bottom:1px solid var(--line)}.faq-question summary:focus-visible{outline:2px solid var(--accent);outline-offset:-3px;border-radius:.65rem}.faq-answer{padding:1rem}.faq-answer>:first-child{margin-top:0}.faq-answer>:last-child{margin-bottom:0}
@media(max-width:600px){.timeline-event{grid-template-columns:minmax(0,1fr);gap:.15rem}.profile-avatar{width:3.75rem;height:3.75rem}.profile-header{gap:.7rem}.auto-grid{gap:.8rem}}
.layout.is-wide{max-width:106rem}.layout.is-wide main{max-width:none}
.file-tree,.endpoint{margin:1.2rem 0;border:1px solid var(--line);border-radius:.7rem;background:var(--surface);padding:1rem;min-width:0}
.file-tree figcaption{font-weight:650;margin-bottom:.6rem;color:var(--ink)}.tree-branch{list-style:none;padding-left:1rem;margin:.25rem 0}.file-tree>.tree-branch{padding-left:0}
.tree-branch .tree-branch{margin-left:.5rem;border-left:1px solid var(--line)}.tree-label{display:flex;align-items:baseline;gap:.45rem;min-width:0;overflow-wrap:anywhere;font: .9rem/1.65 ui-monospace,monospace}.tree-marker{color:var(--muted);flex:none;width:.65rem}
.tree-branch li[data-kind=folder]>.tree-label{color:var(--accent);font-weight:650}
.endpoint h3{display:flex;flex-wrap:wrap;align-items:center;gap:.55rem;margin:0 0 .75rem;min-width:0}.endpoint h3 code{font-size:.92em;overflow-wrap:anywhere;white-space:normal}.endpoint-summary{color:var(--muted);margin:.4rem 0 1rem}
.http-method{display:inline-block;font:700 .78rem/1.45 ui-monospace,monospace;border:1px solid currentColor;border-radius:.35rem;padding:.2rem .45rem;color:var(--accent)}
.http-method[data-method=POST],.http-method[data-method=PUT]{color:var(--syntax-string)}.http-method[data-method=PATCH]{color:var(--syntax-number)}.http-method[data-method=DELETE]{color:var(--syntax-variable)}
.shortcut{display:flex;align-items:center;flex-wrap:wrap;gap:.65rem 1rem;padding:.65rem .8rem;margin:.45rem 0;border:1px solid var(--line);border-radius:.5rem;background:var(--surface)}.shortcut-keys{display:flex;align-items:center;flex-wrap:wrap;gap:.25rem}.shortcut kbd{font:650 .83rem ui-monospace,monospace;background:var(--code);color:var(--ink);border:1px solid var(--line);border-bottom-width:2px;border-radius:.35rem;padding:.25rem .4rem}.shortcut-plus{color:var(--muted);font-size:.8rem}
.chart{margin:1.5rem 0;min-width:0;background:var(--surface);border:1px solid var(--line);border-radius:.85rem;overflow:hidden}
.chart-title{font-size:1.1rem;font-weight:700;color:var(--ink);padding:.85rem 1rem 0}
.chart-viewport{overflow-x:auto;padding:.45rem .7rem}.chart svg{display:block;width:100%;height:auto;min-width:400px;max-width:48rem;margin:auto}
.chart svg text{font:13px system-ui,sans-serif;fill:var(--muted)}.chart svg .chart-value{fill:var(--ink);font-weight:650;font-size:12px}.chart svg .chart-total{fill:var(--ink);font-weight:750;font-size:25px}
.chart svg .chart-grid{stroke:var(--line);stroke-width:1}.chart svg .chart-axis{stroke:var(--muted);stroke-width:1}.chart svg .chart-bar,.chart svg .chart-point{fill:var(--accent)}.chart svg .chart-line{fill:none;stroke:var(--accent);stroke-width:3;stroke-linecap:round;stroke-linejoin:round}.chart svg .chart-point{stroke:var(--surface);stroke-width:2}
.chart svg .chart-stack-bar{stroke:var(--surface);stroke-width:.7}.chart svg .chart-area{fill:var(--accent);fill-opacity:.19}.chart svg .chart-series-line{fill:none;stroke-width:3;stroke-linecap:round;stroke-linejoin:round}.chart svg .chart-series-point{stroke:var(--surface);stroke-width:1.5}
table caption{text-align:left;color:var(--ink);font-weight:650;padding:.6rem 0}
.chart-data{border-top:1px solid var(--line);padding:.6rem 1rem;font-size:.9rem}.chart-data summary{cursor:pointer;color:var(--accent);font-weight:600}.chart-data table{margin:.5rem 0}
.chart-legend{display:flex;flex-wrap:wrap;gap:.4rem 1rem;padding:.4rem 1rem .9rem;list-style:none;margin:0;color:var(--muted);font-size:.85rem}.chart-legend li{display:flex;align-items:center;gap:.4rem}.chart-swatch{display:inline-block;width:.8rem;height:.8rem;border-radius:.25rem;flex:none}
@media(max-width:1200px){.has-sidebar .columns,.has-sidebar .gallery{grid-template-columns:repeat(2,minmax(0,1fr))}}
@media(max-width:1000px){.side-nav-group{display:contents}.side-nav-heading{display:none}.layout.has-sidebar,.layout.has-sidebar.has-toc{grid-template-columns:minmax(0,1fr);gap:1.5rem}.side-nav{position:static;max-height:none;flex-direction:row;flex-wrap:nowrap;overflow-x:auto;gap:.25rem;padding:.4rem}.side-nav a{white-space:nowrap;flex:none}.layout.has-sidebar .toc{grid-row:auto;position:static}.layout.has-sidebar main{grid-row:2}}
@media(max-width:560px){.has-sidebar .columns,.has-sidebar .gallery{grid-template-columns:minmax(0,1fr)}.actions .button{min-height:44px}}
@media print{.layout.has-sidebar,.layout.has-sidebar.has-toc{display:block}.side-nav,.page-pagination{display:none!important}.profile,.timeline-event,.link-card{break-inside:avoid}.chart{break-inside:avoid}.chart svg{min-width:0}}
/* Publishing UI: clearer hierarchy, tactile controls and compact responsive navigation. */
header{box-shadow:0 1px 0 color-mix(in srgb,var(--accent) 12%,transparent)}
header>nav{max-width:88rem;min-height:4.15rem;padding-block:.85rem}
.brand{font-weight:770;letter-spacing:-.035em}
.nav-tools{gap:.65rem}
.site-search input,.theme-toggle{border-radius:.7rem;min-height:2.55rem}
.theme-toggle [data-theme-icon]{font-size:1.15rem;line-height:1}
.layout{margin-top:2rem;gap:2.25rem}
main{line-height:1.7}
.hero{margin:0 0 1.65rem;padding:clamp(1.6rem,4vw,2.8rem);border-radius:1.1rem;border-left:1px solid var(--line);border-top:3px solid var(--accent);background:radial-gradient(ellipse at 100% 0%,color-mix(in srgb,var(--accent) 12%,transparent),transparent 65%),linear-gradient(145deg,var(--hero),var(--surface))}
.hero h1{font-size:clamp(2rem,4vw,3.15rem);font-weight:775;letter-spacing:-.045em;line-height:1.12}
.hero-subtitle{max-width:58ch;line-height:1.55}
main>h2{font-size:clamp(1.45rem,2.5vw,1.8rem);margin:2.15rem 0 .85rem;padding-bottom:.5rem;border-bottom:1px solid var(--line)}
main>h2:first-child{margin-top:0}
main h1:target,main h2:target,main h3:target,main h4:target{color:var(--accent)}
.card,.metric,.chart,.link-card,.api-entry{border-radius:.95rem;box-shadow:0 3px 12px #0000000c}
.card,.metric,.link-card{padding:1.25rem 1.4rem}
.metric{gap:.4rem;justify-content:flex-start;border-top:2px solid color-mix(in srgb,var(--accent) 65%,var(--line))}
.metric-label{font-size:.84rem;letter-spacing:.01em}
.metric-value{font-size:clamp(1.8rem,4vw,2.65rem);letter-spacing:-.035em}
.button{border-radius:.7rem;padding:.7rem 1.1rem}
.toc{padding:0;overflow:hidden}
.toc-disclosure{max-height:calc(100vh - 3rem);display:block}
.toc-disclosure summary{display:flex;align-items:center;justify-content:space-between;gap:.65rem;font-size:.86rem;font-weight:700;cursor:pointer;padding:.8rem 1rem;list-style:none}
.toc-disclosure summary::-webkit-details-marker{display:none}
.toc-disclosure summary::after{content:"";flex:none;width:.55rem;height:.55rem;margin-inline-end:.15rem;
  border:solid var(--accent);border-width:0 2px 2px 0;transform:rotate(45deg)}
.toc-disclosure[open] summary::after{transform:rotate(225deg)}
.toc-disclosure[open] summary{border-bottom:1px solid var(--line)}
.toc-disclosure ul{margin:0;padding:.5rem .85rem .75rem;max-height:calc(100vh - 6.5rem);overflow:auto;scrollbar-width:thin}
.toc-disclosure li{margin:.12rem 0}
.toc-disclosure li>a{display:block;padding:.3rem .4rem;border-radius:.35rem}
.toc-disclosure li>a:hover,.toc-disclosure li>a:focus-visible{background:var(--hero);text-decoration:none}
.toc-disclosure summary:focus-visible,.chart-data summary:focus-visible,.chart-viewport:focus-visible{outline:2px solid var(--accent);outline-offset:-3px;border-radius:.4rem}
.side-nav{padding:.55rem;border-radius:.95rem;scrollbar-width:thin}
.side-nav a{padding:.62rem .7rem;border-radius:.5rem}
.chart-title{padding:1rem 1.25rem .25rem;font-size:1.08rem;letter-spacing:-.015em}
.chart-viewport{container-type:inline-size;padding:.4rem .8rem .75rem;scrollbar-width:thin;scrollbar-color:var(--muted) var(--surface)}
.chart svg .chart-grid{stroke-dasharray:3 4}
.chart-data{padding:0}
.chart-data summary{padding:.75rem 1.25rem;display:flex;align-items:center;justify-content:space-between;gap:.6rem;list-style:none;background:color-mix(in srgb,var(--code) 55%,var(--surface));font-size:.86rem}
.chart-data summary::-webkit-details-marker{display:none}
.chart-data summary::after{content:"+";font-size:1.15rem;line-height:1}
.chart-data[open] summary::after{content:"−"}
.chart-data[open] summary{border-bottom:1px solid var(--line)}
.chart-data table{margin:.75rem 1rem;width:calc(100% - 2rem);font-variant-numeric:tabular-nums}
.chart-data tbody tr:nth-child(even){background:var(--code)}
@media(max-width:1000px){.layout.has-sidebar.has-toc{gap:1rem}.layout.has-sidebar.has-toc .toc{grid-row:2}.layout.has-sidebar.has-toc main{grid-row:3}.layout.has-sidebar.has-toc .toc-disclosure ul{max-height:10rem}}
@media(max-width:850px){.toc{padding:0}.toc-disclosure{max-height:none}.toc-disclosure ul{max-height:10rem}}
@media(max-width:600px){header>nav{padding:.7rem 1rem}.layout{margin-top:1rem;gap:1rem}.hero{padding:1.45rem}.card,.metric,.link-card{padding:1rem}.site-search input,.theme-toggle{min-height:2.75rem}.chart-title{padding:.8rem 1rem .2rem}.chart-data summary{padding:.75rem 1rem}.nav-links a{min-height:2.6rem;display:flex;align-items:center}header .nav-links:has(>a:only-child){order:0;flex:0 1 auto;border-top:0;padding:0;margin-left:auto}}
@container(max-width:420px){.chart[data-compact=true] svg{min-width:0}.chart[data-compact=true] svg text,.chart[data-compact=true] svg .chart-value{font-size:20px}}
@media print{.chart-viewport{overflow:visible}.chart svg{min-width:0}.hero{background:var(--surface)}}


/* Keep chart grids aligned, legends readable, and small donut plots fully visible. */
.auto-grid>.chart{display:flex;flex-direction:column}
.auto-grid>.chart>.chart-viewport{flex:1 1 auto;align-content:center}
.auto-grid>.chart>.chart-data{margin-top:auto}
.chart-title{overflow-wrap:anywhere}
.chart-legend li{min-width:0;max-width:100%;overflow-wrap:anywhere}
.chart-legend li>span:not(.chart-swatch){min-width:0}
.chart[data-kind=donut] .chart-viewport svg{width:min(100%,18rem);max-width:100%;min-width:0}
.chart .chart-legend .chart-line-swatch{width:1.75rem;height:.75rem;min-width:0;max-width:none;flex:none;margin:0}
@media print{.chart-legend li{break-inside:avoid}}

/* Opt-in justification adjusts prose, not the page layout. It applies on mobile too. */
main[data-text-align] > p:not(.lead,.date-note){text-align:start;text-wrap:pretty;max-inline-size:82ch}
main[data-text-align=justify] > p:not(.lead,.date-note),
main[data-text-align=justify] > :is(ul,ol):not([class]) li:not(.task-item),
main[data-text-align=justify] > blockquote > p,
main[data-text-align=justify] > .tabs > .tab-panel > p,
main[data-text-align=justify] > .admonition > .admonition-body > p,
main[data-text-align=justify] > .callout > p,
main[data-text-align=justify] > .details > .details-body > p,
main[data-text-align=justify] > .faq > .faq-list > .faq-question > .faq-answer > p{
  text-align:justify;text-align-last:start;text-justify:inter-word;-webkit-hyphens:auto;hyphens:auto;text-wrap:wrap
}
main[data-text-align=justify] > p:has(>.button),
main[data-text-align=justify] > :is(ul,ol):not([class]) .task-item{text-align:start}
main[data-text-align=justify] code{-webkit-hyphens:none;hyphens:none}
/* Keep the main landmark focusable for skip/back-to-top links without a
   browser-default outline around the entire document. Indicate keyboard
   focus locally at the beginning of the main content instead. */
main:focus{outline:none}
main:focus-visible>:first-child{outline:2px solid var(--accent);outline-offset:3px}
.back-to-top{display:flex;justify-content:flex-end;margin:2.2rem 0 0;padding-top:1rem;border-top:1px solid var(--line)}
.back-to-top a{display:inline-flex;align-items:center;gap:.45rem;min-height:2.75rem;padding:.4rem .8rem;border:1px solid var(--line);border-radius:.55rem;color:var(--muted);font-size:.86rem;font-weight:650;text-align:start}
.back-to-top a>span{color:var(--accent);font-size:1.05rem}
.back-to-top a:hover,.back-to-top a:focus-visible{color:var(--accent);background:var(--surface);text-decoration:none;border-color:var(--accent)}
@media(max-width:600px){.back-to-top a{min-height:2.75rem}}
@media print{.back-to-top{display:none!important}}

/* Document typography and responsive navigation: use the same semantic palette in both themes. */
header{background:color-mix(in srgb,var(--surface) 92%,var(--bg));box-shadow:none}
header>nav{min-height:4.4rem;gap:.75rem 1.15rem;max-width:90rem}
.brand{font-size:clamp(1.08rem,2vw,1.35rem);letter-spacing:-.04em;gap:.5rem}
.brand:hover{text-decoration:none;color:var(--accent)}
.nav-links a{border:1px solid transparent;line-height:1.4;padding:.5rem .72rem}
nav .nav-links a[aria-current]{background:var(--hero);border-color:color-mix(in srgb,var(--accent) 32%,var(--line));color:var(--accent)}
.nav-tools .site-search input{background:var(--bg);border-radius:.65rem;min-height:2.75rem}
.theme-toggle{min-height:2.75rem;transition:background .15s ease,border-color .15s ease}
.theme-toggle:hover{background:var(--hero)}
.layout{max-width:82rem;margin-top:2.35rem}
main{line-height:1.72}
main>p{margin:.85rem 0 1.15rem}
main h1,main h2,main h3,main h4{font-weight:730;line-height:1.22;letter-spacing:-.035em;text-wrap:pretty;overflow-wrap:anywhere;scroll-margin-top:1.5rem}
main>h1{font-size:clamp(2rem,4.5vw,3rem);margin:0 0 1.1rem}
.hero{position:relative;isolation:isolate;border:1px solid var(--line);border-radius:1.15rem;padding:clamp(1.75rem,4.5vw,3.35rem);margin:0 0 2rem;background:linear-gradient(145deg,var(--hero),var(--surface) 78%);box-shadow:0 4px 20px #0000000a}
.hero::before{content:"";position:absolute;inset:0 auto 0 0;width:4px;border-radius:1.15rem 0 0 1.15rem;background:var(--accent)}
.hero h1{max-width:24ch;font-size:clamp(2.05rem,4.15vw,3.35rem);line-height:1.15;letter-spacing:-.025em;font-weight:750;overflow-wrap:anywhere;hyphens:none}
.hero .hero-subtitle{max-width:48ch;margin:.85rem 0 0;font-size:clamp(1rem,1.7vw,1.22rem);line-height:1.55;
  color:var(--ink);color:color-mix(in srgb,var(--ink) 85%,var(--muted));text-wrap:balance;hyphens:none;overflow-wrap:anywhere}
.hero[data-style=minimal]{background:transparent;border:0;border-bottom:1px solid var(--line);box-shadow:none;padding:0 0 1.7rem;border-radius:0}
.hero[data-style=minimal]::before{display:none}
.hero[data-style=minimal] h1{font-size:clamp(2rem,4vw,2.95rem);max-width:30ch}
.hero[data-style=banner]{text-align:center;background:radial-gradient(ellipse at 50% 0%,color-mix(in srgb,var(--accent) 16%,var(--hero)),transparent 75%),var(--surface);padding:clamp(2.25rem,5vw,4.5rem) clamp(1.3rem,4vw,3.5rem)}
.hero[data-style=banner]::before{inset:0 20% auto;width:auto;height:3px;border-radius:0 0 4px 4px}
.hero[data-style=banner] h1,.hero[data-style=banner] .hero-subtitle{margin-inline:auto}
main>h2,main>.heading-line[data-level="2"],main>.document-heading[data-level="2"]{font-size:clamp(1.5rem,2.5vw,1.95rem);margin:2.55rem 0 .95rem;padding-bottom:.65rem;border-bottom:1px solid var(--line)}
main>h2:first-child,main>.heading-line:first-child,main>.document-heading:first-child{margin-top:0}
main>h3,main>.heading-line[data-level="3"],main>.document-heading[data-level="3"]{font-size:clamp(1.22rem,2vw,1.49rem);margin:1.85rem 0 .65rem}
main>h4,main>.heading-line[data-level="4"],main>.document-heading[data-level="4"]{font-size:1.09rem;margin:1.5rem 0 .55rem}
.heading-line{display:flex;align-items:baseline;gap:.5rem;min-width:0;margin:1rem 0 .5rem}
.heading-line>h2,.heading-line>h3,.heading-line>h4{margin:0;min-width:0;font-size:inherit}
.heading-line[data-level="2"]{font-size:1.6rem}
.heading-line[data-level="3"]{font-size:1.2rem}
.heading-line[data-level="4"]{font-size:1.05rem}
.heading-anchor{flex:none;display:inline-grid;place-items:center;min-width:1.8rem;min-height:1.8rem;padding:.1rem;border-radius:.35rem;font-size:1rem;line-height:1;color:var(--muted);text-decoration:none}
.heading-anchor::before{content:"#"}
.heading-anchor:hover,.heading-anchor:focus-visible{color:var(--accent);background:var(--hero);text-decoration:none}
.document-heading[data-level="2"]{font-size:1.6rem}
.document-heading[data-level="3"]{font-size:1.2rem}
.document-heading[data-level="4"]{font-size:1.05rem}
.document-heading>h2,.document-heading>h3,.document-heading>h4,.document-heading>.heading-line{font-size:inherit;margin:0}
.document-heading>.heading-description{font-size:1rem;letter-spacing:normal;color:var(--muted);font-weight:400;line-height:1.6;margin:.5rem 0 0;max-width:72ch}
.card>.heading-line:first-child,.api-entry>.heading-line:first-child,.step>.heading-line:first-child{margin-top:0}
.heading-line:has(>h2:target),.heading-line:has(>h3:target),.heading-line:has(>h4:target){color:var(--accent)}
.toc-disclosure li>a{line-height:1.4;padding:.4rem .5rem}
.toc-disclosure li>a:hover,.toc-disclosure li>a:focus-visible{color:var(--accent)}
.toc-disclosure li>a[aria-current=location]{color:var(--accent);background:var(--hero);box-shadow:inset 3px 0 var(--accent);font-weight:700}
.side-nav a{line-height:1.45}
.card,.link-card,.metric{box-shadow:0 2px 10px #00000008}
.card>p,.link-card-description{line-height:1.6}
.button,.link-card,.side-nav a,.nav-links a{transition:background .15s ease,border-color .15s ease,color .15s ease}
@media(max-width:600px){header>nav{min-height:0;gap:.65rem;padding:.8rem 1rem}.layout{margin-top:1rem}.hero{padding:1.5rem;margin-bottom:1.55rem}.hero[data-style=banner]{padding:2rem 1.15rem}.hero[data-style=minimal]{padding:0 0 1.2rem}.hero h1{font-size:clamp(1.9rem,8vw,2.55rem)}main>h2,main>.heading-line[data-level="2"],main>.document-heading[data-level="2"]{margin-top:2rem}main>.heading-line:first-child,main>.document-heading:first-child,main>h2:first-child{margin-top:0}.heading-anchor{min-width:2rem;min-height:2rem}}
@media(prefers-reduced-motion:reduce){.button,.link-card,.theme-toggle,.side-nav a,.nav-links a{transition:none}}
@media print{.heading-anchor,.hero::before{display:none!important}.hero{background:transparent;box-shadow:none}.hero[data-style=banner]{background:transparent}}


/* Explicit publication dates and breadcrumb navigation. */
main>.date-note,.date-note{display:flex;align-items:baseline;flex-wrap:wrap;gap:.12rem .45rem;margin:.5rem 0 1.15rem;font-size:.84rem;line-height:1.55;color:var(--muted);overflow-wrap:anywhere}
.date-note .date-label{font-weight:600}.date-note time{font-variant-numeric:tabular-nums;color:var(--ink)}
.hero .date-note{margin:1rem 0 0}.hero[data-style=banner] .date-note{justify-content:center}
.date-note + .date-note{margin-top:-.7rem}
nav.breadcrumbs{display:block;max-width:none;padding:.25rem 0;margin:0 0 .85rem;font-size:.84rem;line-height:1.4;color:var(--muted)}
.breadcrumbs ol{display:flex;flex-wrap:wrap;align-items:baseline;gap:.35rem .6rem;margin:0;padding:0;list-style:none}
.breadcrumbs li{display:flex;align-items:baseline;gap:.6rem;min-width:0;max-width:100%;overflow-wrap:anywhere}
.breadcrumbs .crumb-separator{flex:none;color:var(--muted)}.breadcrumbs a{color:var(--accent);padding:.2rem 0}.breadcrumbs [aria-current=page]{font-weight:650;color:var(--ink)}
@media(max-width:600px){nav.breadcrumbs{margin-bottom:.65rem}.breadcrumbs a{padding:.35rem 0}.date-note{font-size:.82rem}}
@media print{.breadcrumbs a{color:var(--ink)}}


/* Author-selected anchors and accessible native footnotes. */
.document-anchor{display:block;position:relative;height:0;scroll-margin-top:1.75rem}
.footnote-ref{font-size:.72em;line-height:0;vertical-align:super;margin-inline-start:.12em}
.footnote-ref a{font-weight:700;text-decoration:underline;text-underline-offset:.12em}
.footnote-ref a:focus-visible,.footnote-back:focus-visible{outline:2px solid var(--accent);outline-offset:3px;border-radius:.2rem}
.footnotes{border-top:1px solid var(--line);margin:2.5rem 0 0;padding:1.1rem 0 0;color:var(--ink)}
.footnotes h2{font-size:clamp(1.3rem,2.1vw,1.55rem);margin:.1rem 0 .7rem}
.footnotes ol{padding-inline-start:1.5rem;margin:.5rem 0 0}
.footnotes li{padding:.35rem 0 .5rem .3rem;line-height:1.65;font-size:.92rem;scroll-margin-top:1.5rem;overflow-wrap:anywhere}
.footnotes li:target{background:var(--hero);border-radius:.35rem}
.footnote-backlinks{display:inline-flex;flex-wrap:wrap;gap:.25rem;margin-inline-start:.5rem}
.footnote-back{display:inline-flex;align-items:center;justify-content:center;min-width:1.65rem;min-height:1.65rem;font-weight:650;font-size:.95rem;text-decoration:none}
@media print{.footnote-backlinks{display:none}.footnotes{break-inside:avoid}}

/* Native compact page navigation, including script-free mobile documents. */
.mobile-nav{display:none}
.table-scroll{min-width:0;max-width:100%;overflow:auto;border:1px solid var(--line);border-radius:.7rem;margin:1.15rem 0;scrollbar-width:thin;scrollbar-color:var(--muted) var(--surface)}
.table-scroll:focus-visible{outline:2px solid var(--accent);outline-offset:3px}
.table-scroll table{display:table;width:100%;min-width:100%;margin:0;border-collapse:collapse;overflow:visible}
.table-scroll th,.table-scroll td{padding:.75rem .95rem;overflow-wrap:normal;vertical-align:top}
.table-scroll th{color:var(--ink);font-size:.88rem;font-weight:700}
.table-scroll td{font-variant-numeric:tabular-nums}
.table-scroll tr:last-child td{border-bottom:0}
.table-scroll tbody tr:nth-child(even){background:color-mix(in srgb,var(--surface) 72%,var(--bg))}
.table-scroll tbody tr:hover{background:var(--hero)}
.table-scroll caption{padding:.8rem .95rem;background:var(--surface);border-bottom:1px solid var(--line)}
/* Data exploration preserves the underlying native table and print output. */
.data-table{min-width:0;margin:1.15rem 0}
.data-table>.table-scroll{margin:0}
.data-table-toolbar{display:flex;flex-wrap:wrap;align-items:end;gap:.6rem .8rem;padding:.75rem .85rem;background:var(--surface);border:1px solid var(--line);border-radius:.7rem;margin-bottom:.6rem}
.data-table-toolbar label{display:grid;gap:.25rem;flex:1 1 12rem;min-width:0;color:var(--ink);font-size:.85rem;font-weight:650}
.data-table-filter,.data-table-column,.data-table-reset{min-height:44px;border:1px solid var(--line);border-radius:.5rem;padding:.5rem .7rem;font:inherit;color:var(--ink);background:var(--bg)}
.data-table-filter,.data-table-column{width:100%;min-width:0;max-width:100%;font-size:1rem}
.data-table-column{cursor:pointer;text-overflow:ellipsis}
.data-table-toolbar label{grid-template-columns:minmax(0,1fr)}
.data-table-toolbar label:has(.data-table-filter){flex-grow:2}
.data-table-reset{cursor:pointer;font-size:.85rem;font-weight:650}
.data-table-count{flex:1 1 100%;color:var(--muted);font-size:.85rem;font-variant-numeric:tabular-nums}
.data-table-sort{display:flex;align-items:center;justify-content:space-between;gap:.5rem;width:100%;min-height:44px;border:0;border-radius:.3rem;background:transparent;color:inherit;font:inherit;text-align:start;padding:.25rem 0;cursor:pointer}
.data-table-sort span:first-child{overflow-wrap:anywhere}
.data-table-sort-indicator{color:var(--muted);flex:none;font-size:1rem}
.data-table th[aria-sort] .data-table-sort-indicator,.data-table-reset:hover{color:var(--accent)}
.data-table :is(input,select,button):focus-visible{outline:2px solid var(--accent);outline-offset:3px}
.data-table-empty{padding:1rem;text-align:center;color:var(--muted);background:var(--surface);border-radius:.7rem}
@media print{.data-table-empty,.data-table-toolbar,.data-table-sort-indicator{display:none!important}.data-table tbody tr[hidden]{display:table-row!important}.data-table-sort{min-height:0}}
.chart-data .table-scroll{margin:.75rem 1rem}
.chart-data .table-scroll table{margin:0;width:100%}
.search-panel{max-width:calc(100vw - 2rem);overscroll-behavior:contain}
.search-panel a{overflow-wrap:anywhere}
.search-more{display:block;width:100%;min-height:44px;margin-top:.5rem;padding:.6rem .8rem;border:1px solid var(--line);border-radius:.6rem;background:var(--bg);color:var(--accent);font:inherit;font-weight:650;font-size:.92rem;cursor:pointer}
.search-more:hover{background:var(--hero)}
.search-more:focus-visible{outline:2px solid currentColor;outline-offset:-3px}
.search-panel a strong{display:block;line-height:1.35}
.search-panel small{line-height:1.45;margin-top:.25rem;font-weight:650}
.search-excerpt{display:block;color:var(--muted);font-size:.82rem;line-height:1.5;margin-top:.25rem}
.search-panel li+li{border-top:1px solid var(--line);margin-top:.2rem;padding-top:.2rem}
.search-panel mark{background:var(--hero);color:var(--accent);font-weight:750;border-radius:.15em}
.search-panel a:focus-visible{outline-offset:-2px}
@media(max-width:1000px){
  .layout.has-sidebar>.side-nav{display:none}
  .mobile-nav{display:block;min-width:0;grid-row:1;border:1px solid var(--line);border-radius:.9rem;background:var(--surface)}
  .mobile-nav summary{display:flex;align-items:center;justify-content:space-between;gap:.8rem;padding:.8rem 1rem;cursor:pointer;list-style:none;min-height:44px}
  .mobile-nav summary::-webkit-details-marker{display:none}
  .mobile-nav summary::after{content:"";flex:none;width:.55rem;height:.55rem;margin-inline-end:.3rem;border:solid var(--accent);border-width:0 2px 2px 0;transform:rotate(45deg) translate(-2px,-2px)}
  .mobile-nav[open] summary::after{transform:rotate(225deg) translate(-2px,-2px)}
  .mobile-nav[open]{border-color:color-mix(in srgb,var(--accent) 45%,var(--line))}
  .mobile-nav[open] summary{background:var(--hero);border-radius:.85rem .85rem 0 0}
  .mobile-nav nav{overscroll-behavior:contain;scroll-padding:.5rem}
  .mobile-nav nav a:focus-visible{outline-offset:-2px;background:var(--hero);color:var(--accent)}
  .mobile-nav summary:focus-visible{outline:2px solid var(--accent);outline-offset:-3px;border-radius:.85rem}
  .mobile-nav-caption{display:flex;flex-direction:column;min-width:0;gap:.1rem}
  .mobile-nav-caption small{font-size:.76rem;color:var(--muted);font-weight:650}
  .mobile-nav-caption strong{overflow-wrap:anywhere;line-height:1.3}
  .mobile-nav nav{display:grid;grid-template-columns:repeat(2,minmax(0,1fr));gap:.3rem;max-height:55vh;overflow:auto;padding:.6rem;border-top:1px solid var(--line);font-size:.92rem}
  .mobile-nav .side-nav-group{display:contents}
  .mobile-nav .side-nav-heading{display:block;grid-column:1/-1;padding:.55rem .65rem .15rem;margin-top:.2rem;border-top:1px solid var(--line)}
  .mobile-nav nav a{display:flex;align-items:center;min-height:44px;padding:.55rem .65rem;color:var(--muted);border-radius:.5rem;overflow-wrap:anywhere;min-width:0}
  .mobile-nav nav a:hover,.mobile-nav nav a[aria-current=page]{background:var(--hero);color:var(--accent);text-decoration:none}
  .mobile-nav nav a[aria-current=page]{box-shadow:inset 3px 0 var(--accent)}
}
@media(max-width:360px){.mobile-nav nav{grid-template-columns:minmax(0,1fr)}.table-scroll th,.table-scroll td{padding:.65rem .75rem}}
@media print{.mobile-nav{display:none!important}.table-scroll{overflow:visible;border:0}.table-scroll table{table-layout:fixed}.table-scroll th,.table-scroll td{overflow-wrap:anywhere}}

/* Shared editorial polish: strong reading hierarchy, cleaner data surfaces,
   and visible keyboard targets in both palettes. */
.hero:not([data-style=minimal]){background:radial-gradient(ellipse at 92% 8%,color-mix(in srgb,var(--accent) 15%,transparent),transparent 58%),linear-gradient(145deg,var(--hero),var(--surface) 80%)}
.hero[data-style=banner]{background:radial-gradient(ellipse at 50% 0%,color-mix(in srgb,var(--accent) 7%,var(--hero)),transparent 65%),var(--surface)}
main>h2,main>.heading-line:has(>h2),main>.document-heading[data-level="2"]{font-size:clamp(1.48rem,2.4vw,1.9rem);letter-spacing:-.035em;margin-top:2.35rem}
main>h2,main>.heading-line:has(>h2){padding-bottom:.5rem;border-bottom:1px solid var(--line)}
.metric{padding:1.35rem 1.5rem;border-radius:.9rem;position:relative;background:linear-gradient(135deg,var(--surface),color-mix(in srgb,var(--surface) 90%,var(--accent)))}
.metric-value{font-size:clamp(1.9rem,4vw,2.8rem);line-height:1.05}
.metric-label{font-size:.87rem;font-weight:650}
.chart{border-radius:1rem}
.chart-viewport{padding:.75rem .85rem 1rem}
.toc-disclosure summary{letter-spacing:.015em}
.link-card{border-radius:.95rem;background:linear-gradient(150deg,var(--surface),color-mix(in srgb,var(--surface) 94%,var(--accent)));transition:border-color .15s,background .15s}
.link-card:focus-visible{outline:2px solid var(--accent);outline-offset:3px}
@media(max-width:600px){main>h2,main>.heading-line:has(>h2),main>.document-heading[data-level="2"]{margin-top:1.85rem}.metric{padding:1.1rem 1.15rem}.chart-viewport{padding:.55rem .5rem .75rem}}
@media(prefers-reduced-motion:reduce){.link-card{transition:none}}


/* Responsive reading layout */
main h2,main h3,main h4{ text-wrap:balance }
.heading-line{align-items:flex-start;gap:.45rem}
.heading-anchor{flex-shrink:0;align-self:flex-start;margin-top:.03em}
main>.heading-line:has(>h2),main>.document-heading[data-level="2"]{
  padding-bottom:.8rem;margin-bottom:1.05rem
}
@media screen and (max-width:600px){
  .layout{padding-inline:clamp(1.25rem,6.4vw,1.75rem)}
  header>nav{padding-inline:clamp(1.25rem,6.4vw,1.75rem)}
  main>.heading-line:has(>h2),main>h2,main>.document-heading[data-level="2"]{
    margin-top:2.1rem;line-height:1.26
  }
  main>.heading-line:first-child,main>h2:first-child,main>.document-heading:first-child{margin-top:0}
  .heading-anchor{min-width:44px;min-height:44px;background:var(--hero)}
  main h2,main h3,main h4{scroll-margin-top:1.5rem}
}

/* Page-specific H2 treatments preserve semantic headings and anchors. */
main[data-section-style="plain"]>:is(h2,.heading-line[data-level="2"],.document-heading[data-level="2"]){
  border:0;padding-bottom:0
}
main[data-section-style="accent"]>:is(h2,.heading-line[data-level="2"],.document-heading[data-level="2"]){
  border:0;border-inline-start:3px solid var(--accent);padding-block:.15rem;
  padding-inline-start:.85rem
}

/* Native, progressively enhanced exclusive disclosures. */
.accordion{margin:1.75rem 0;min-width:0}
.accordion-list{display:grid;gap:.45rem}
.accordion-panel{border:1px solid var(--line);border-radius:.7rem;background:var(--surface);min-width:0;overflow-wrap:anywhere}
.accordion-panel summary{display:flex;align-items:center;justify-content:space-between;gap:1rem;cursor:pointer;list-style:none;padding:.85rem 1rem;min-height:44px;font-weight:650}
.accordion-panel summary::-webkit-details-marker{display:none}
.accordion-panel summary::after{content:"＋";color:var(--accent);flex:none;font-size:1.1rem}
.accordion-panel[open] summary::after{content:"−"}
.accordion-panel[open] summary{border-bottom:1px solid var(--line);color:var(--accent)}
.accordion-panel summary:focus-visible{outline:2px solid var(--accent);outline-offset:-3px;border-radius:.65rem}
.accordion-body{padding:1rem;min-width:0}
.accordion-body>:first-child{margin-top:0}.accordion-body>:last-child{margin-bottom:0}
main[data-text-align=justify]>.accordion>.accordion-list>.accordion-panel>.accordion-body>p{text-align:justify;text-align-last:start;hyphens:auto}



/* Hero composition and action hierarchy. */
/* Keep the spotlight fluid even inside a narrow sidebar layout. */
.hero[data-style=spotlight]{
  container-type:inline-size;
  background:radial-gradient(ellipse at 50% -20%,color-mix(in srgb,var(--accent) 8%,transparent),transparent 62%),var(--surface);
  border-color:color-mix(in srgb,var(--accent) 24%,var(--line));
  padding:clamp(2rem,5vw,4.2rem) clamp(1.25rem,4vw,3rem);
  box-shadow:0 12px 36px #0000000a;
}
.hero[data-style=spotlight]::before{
  inset:0;width:auto;border-radius:inherit;pointer-events:none;z-index:-1;
  background:radial-gradient(circle,var(--accent) 1px,transparent 1.2px) 50% 50% / 16px 16px;
  opacity:.10;mask-image:linear-gradient(90deg,black,transparent 23% 77%,black);
}
.hero[data-style=spotlight] h1{font-size:clamp(2rem,6.3cqi,4.25rem)}
.hero[data-size=compact]{padding-block:1.25rem;margin-bottom:1.25rem;gap:1rem}
.hero[data-size=compact][data-style=minimal]{padding-block:0 .85rem}
.hero[data-size=compact] h1{font-size:clamp(1.65rem,4cqi,2.4rem)}
.hero[data-size=compact] .hero-subtitle{font-size:1rem;margin-top:.55rem}
.hero[data-size=compact] .hero-kicker{margin-bottom:.55rem}
.hero[data-size=compact] :is(.hero-actions,.hero-command){margin-top:1rem}
.hero[data-style=spotlight] .hero-kicker{letter-spacing:.1em;text-transform:uppercase;font-size:.75rem;margin-bottom:.85rem}
.hero-command{display:flex;flex-wrap:wrap;align-items:center;gap:.45rem;width:fit-content;max-width:100%;margin-top:1.3rem;padding:.3rem .35rem .3rem .85rem;border:1px solid var(--line);border-radius:.8rem;background:var(--code);text-align:start}
.hero-command code{flex:1 1 auto;min-width:0;padding:0 .45rem 0 0;background:transparent;color:var(--ink);font:500 .9rem/1.5 ui-monospace,monospace;white-space:pre-wrap;overflow-wrap:anywhere;user-select:all}
.hero-command .copy-code{min-height:44px;color:var(--accent);font-weight:650;border-radius:.55rem}
.hero[data-align=center] .hero-command,.hero[data-style=banner]:not([data-align=start]) .hero-command{margin-inline:auto}
@container (max-width:32rem){
  .hero .hero-actions{flex-direction:column;align-items:stretch}
  .hero .hero-actions p,.hero .hero-actions .button{width:100%;min-width:0}
  .hero-command{width:100%;padding:.65rem;justify-content:center}
  .hero-command code{padding:0;text-align:center}
  .hero-command .copy-code{width:100%}
}
.link-card-header{align-items:flex-start;line-height:1.35}
.link-card-arrow{line-height:1.1}
.link-card:is(:hover,:focus-visible) .link-card-arrow{color:var(--ink)}
@media(prefers-reduced-motion:no-preference){
  .link-card-arrow{transition:transform .16s ease}
  .link-card:is(:hover,:focus-visible) .link-card-arrow{transform:translateX(.18rem)}
}
@media(max-width:600px){.code-toolbar .copy-code{min-height:44px}.hero[data-style=spotlight] .hero-subtitle{font-size:1.02rem}}
.hero-kicker{font-size:.84rem;font-weight:750;color:var(--accent);letter-spacing:.045em;line-height:1.4;margin:0 0 .85rem;overflow-wrap:anywhere}
.hero .hero-actions{margin:1.5rem 0 0;gap:.65rem}
.hero .hero-actions .button{min-height:44px}
.button-ghost{background:transparent;color:var(--accent);border-color:transparent;text-decoration:underline;text-underline-offset:.2em}
.button-ghost:hover{background:var(--hero);box-shadow:none;text-decoration:underline}
.hero[data-style=banner] .hero-actions,.hero[data-align=center] .hero-actions{justify-content:center}
.hero[data-align=center]{text-align:center}
.hero[data-align=center] h1,.hero[data-align=center] .hero-subtitle{margin-inline:auto}
.hero[data-align=center] .date-note{justify-content:center}
.hero[data-align=start]{text-align:start}
.hero[data-align=start] h1,.hero[data-align=start] .hero-subtitle{margin-inline:0}
.hero[data-align=start] .hero-actions,.hero[data-align=start] .date-note{justify-content:flex-start}
.hero-with-image{display:grid;grid-template-columns:minmax(0,1.15fr) minmax(0,1fr);align-items:center;gap:clamp(1.4rem,3vw,2.4rem)}
.hero-copy{min-width:0}
.hero-with-image[data-style=spotlight] h1{font-size:clamp(2rem,5cqi,3.55rem)}
@supports(container-type:inline-size){
  .hero-with-image{container-type:inline-size}
  @container(max-width:40rem){.hero-with-image>.hero-copy,.hero-with-image>.hero-image{grid-column:1/-1}}
}
.hero-image{display:block;width:100%;height:auto;max-height:24rem;object-fit:contain;border-radius:.8rem;min-width:0}
@media(max-width:700px){.hero-with-image{grid-template-columns:minmax(0,1fr)}.hero-image{max-height:18rem}}
@media(max-width:420px){.hero .hero-actions{align-items:stretch;flex-direction:column}.hero .hero-actions p{width:100%}.hero .hero-actions .button{width:100%}}
@media(max-width:600px){
  .hero:is([data-style=banner],[data-style=spotlight]){padding-inline:clamp(1rem,5.5vw,1.5rem)}
  .hero:is([data-style=banner],[data-style=spotlight]):not([data-size=compact]) h1{font-size:clamp(1.85rem,8vw,2.25rem)}
  .hero[data-style=spotlight]::before{display:none}
}
@media print{.hero[data-style=banner],.hero[data-style=spotlight]{background:transparent}.hero-actions{display:none!important}}

/* Keep code readable in narrow panes without changing the source text. */
.code-block{border-radius:.85rem}
.code-toolbar{padding:.45rem .65rem .45rem .9rem;background:color-mix(in srgb,var(--surface) 80%,var(--code))}
.code-title{align-items:baseline;row-gap:.15rem}
.code-language{color:var(--ink);font-weight:680;overflow-wrap:anywhere}
.code-actions{display:flex;flex-wrap:wrap;gap:.35rem;align-items:center;min-width:0;max-width:100%;margin-inline-start:auto}
.code-actions:empty{display:none}
.code-actions button{min-height:2.25rem;padding:.38rem .65rem;border:1px solid var(--line);border-radius:.55rem;background:var(--surface);color:var(--ink);font:600 .8rem/1.35 system-ui,sans-serif;cursor:pointer;overflow-wrap:anywhere;min-width:0}
.code-actions button:is(:hover,:focus-visible),.code-actions .wrap-code[aria-pressed=true],.copy-code[data-success=true]{background:var(--hero);color:var(--accent);border-color:var(--accent)}
.code-actions button:focus-visible{outline-offset:1px}
.code-actions .wrap-code[aria-pressed=true]{box-shadow:inset 0 -2px var(--accent)}
.code-block pre.wrapped{white-space:pre-wrap;overflow-wrap:anywhere;word-break:normal}
.code-block pre{tab-size:4;scrollbar-color:var(--muted) var(--code)}
@media(max-width:600px),(pointer:coarse){
  .code-actions button{min-height:44px}
  .code-toolbar{padding:.5rem .65rem}
  .code-block pre{padding:.9rem}
}
@media print{
  .code-actions{display:none}
  .code-block pre{white-space:pre-wrap;overflow-wrap:anywhere;overflow:visible}
}
/* Page-local section shortcuts and long-form reading. */
@media screen{.layout.is-reading main{max-width:42rem}}
nav.section-index{display:block;max-width:none;padding:0;margin:1.35rem 0}
.section-index ul{display:flex;flex-wrap:wrap;gap:.5rem;list-style:none;padding:0;margin:0}
.section-index li{margin:0;min-width:0;max-width:100%}
.section-index a{display:flex;align-items:center;min-height:44px;padding:.55rem .85rem;border:1px solid var(--line);border-radius:.65rem;background:var(--surface);font-size:.92rem;font-weight:600;line-height:1.4;overflow-wrap:anywhere;white-space:normal}
.section-index a:hover,.section-index a:focus-visible{background:var(--hero);border-color:var(--accent);text-decoration:underline;text-underline-offset:.2em}
.section-index[data-style=list] ul{display:grid;grid-template-columns:repeat(auto-fit,minmax(min(100%,18rem),1fr))}
.section-index[data-style=list] a{height:100%;justify-content:space-between;gap:.75rem}
.section-index[data-style=list] a::after{content:"";flex:none;width:.45rem;height:.45rem;border:solid currentColor;border-width:0 2px 2px 0;transform:rotate(45deg)}
main :is(h2,h3,h4):target{scroll-margin-block-start:1.5rem;text-decoration:underline;text-decoration-color:var(--accent);text-underline-offset:.22em;text-decoration-thickness:2px}
@media(max-width:480px){.section-index ul{display:grid;grid-template-columns:minmax(0,1fr)}}
@media print{nav.section-index{display:none}main :is(h2,h3,h4):target{text-decoration:none}}

/* Comparison tables and semantic glossary lists. */
.comparison,.glossary{min-width:0;margin:1.75rem 0}
.comparison-table th,.comparison-table td{min-width:9rem;text-align:start;white-space:normal;overflow-wrap:anywhere}
.comparison-table thead th{background:var(--hero);font-weight:750}
.comparison-table tbody th{background:var(--surface);font-size:.92rem}
.comparison-table tbody tr:last-child th{border-bottom:0}
.comparison-table tbody tr:hover th{background:var(--hero)}
.glossary dl{margin:1rem 0;padding:0;border:1px solid var(--line);border-radius:.85rem;background:var(--surface)}
.glossary-row{display:flex;flex-wrap:wrap;column-gap:1.25rem;row-gap:.3rem;align-items:baseline;padding:1rem 1.15rem;break-inside:avoid}
.glossary-row+.glossary-row{border-top:1px solid var(--line)}
.glossary-row dt{flex:1 1 9rem;min-width:0;font-weight:700;color:var(--ink);overflow-wrap:anywhere}
.glossary-row dd{flex:3 1 15rem;min-width:0;margin:0;color:var(--ink);overflow-wrap:anywhere;line-height:1.55}
@media screen and (max-width:600px){.glossary-row{padding:.85rem 1rem}}
@media print{.comparison-table th,.comparison-table td{min-width:0;overflow-wrap:anywhere}.glossary dl{background:transparent}}

/* Compact resource navigation and reusable content banners. */
.content-banner{min-width:0;margin:1.75rem 0;padding:clamp(1.15rem,3vw,2rem);border:1px solid var(--line);border-radius:1rem;background:var(--surface)}
.content-banner[data-tone=accent]{border-color:color-mix(in srgb,var(--accent) 45%,var(--line));background:linear-gradient(135deg,color-mix(in srgb,var(--accent) 10%,var(--surface)),var(--surface))}
.content-banner>h2,.content-banner>.heading-line>h2,.resource-list>h2,.resource-list>.heading-line>h2{font-size:clamp(1.3rem,2.1vw,1.65rem);margin:0;line-height:1.25}
.content-banner>.heading-line,.resource-list>.heading-line{margin:0}
.banner-body{margin-top:.7rem;min-width:0}
.banner-body>:first-child{margin-top:0}.banner-body>:last-child{margin-bottom:0}
.banner-body .actions{margin-top:1rem}
.highlights>ul{display:grid;grid-template-columns:repeat(auto-fit,minmax(min(100%,15rem),1fr));
  list-style:none;padding:0;gap:1.25rem;margin:1rem 0 1.75rem;text-align:start}
.highlights>ul>li{min-width:0;margin:0;padding:.15rem 0;padding-inline-start:1rem;
  border-inline-start:3px solid var(--accent);line-height:1.55;overflow-wrap:anywhere;break-inside:avoid}
.highlights>ul>li>strong{display:block;font-size:1.08rem;margin-bottom:.3rem}
.highlights>ul>li>div{color:var(--ink);color:color-mix(in srgb,var(--ink) 80%,var(--muted))}
.banner-body .button{min-height:44px}
.resource-list{min-width:0;margin:1.6rem 0}
.resource-nav{display:block;max-width:none;padding:0;margin:.8rem 0 0}
.resource-nav ul{margin:0;padding:0;list-style:none;border:1px solid var(--line);border-radius:.8rem;background:var(--surface)}
.resource-nav li{margin:0;padding:0}
.resource-nav li+li{border-top:1px solid var(--line)}
.resource-link{display:flex;align-items:center;justify-content:space-between;gap:1rem;color:var(--ink);min-height:48px;min-width:0;padding:.85rem 1rem;border-radius:.65rem;overflow-wrap:anywhere;line-height:1.45}
.resource-link-copy{display:grid;min-width:0;gap:.22rem}
.resource-link-title{font-weight:680;color:var(--accent)}
.resource-link-description{font-size:.9rem;font-weight:400;color:var(--muted)}
.resource-link-arrow{flex:none;color:var(--accent);font-size:1.2rem}
.resource-link:hover,.resource-link:focus-visible{background:var(--hero);text-decoration:none}
.resource-link:focus-visible{outline:2px solid var(--accent);outline-offset:-3px}
main[data-density=compact]>:is(h2,.heading-line[data-level="2"],.document-heading[data-level="2"]){margin-top:1.65rem;padding-bottom:.45rem;margin-bottom:.65rem}
main[data-density=compact]>:is(p,ul,ol):not(.hero-subtitle){margin-block:.65rem}
main[data-density=compact] :is(.auto-grid,.columns,.gallery){gap:.75rem}
main[data-density=compact] :is(.card,.metric,.profile,.link-card,.content-banner){padding:1rem}
main[data-density=compact]>:is(.auto-grid,.content-banner,.resource-list,.accordion,.table-scroll,.code-block){margin-block:1rem}
@media(max-width:600px){.resource-link{padding:.75rem .85rem}.content-banner{padding:1.15rem}}
@media(max-width:420px){.banner-body .actions{align-items:stretch;flex-direction:column}.banner-body .actions>p,.banner-body .actions .button{width:100%}}
@media print{.content-banner{background:transparent}.resource-link-arrow{display:none}}
/* Consistent navigation, touch targets and reading surfaces. */
@media screen {
  .side-nav a,.mobile-nav nav a{border:1px solid transparent}
  .side-nav a[aria-current=page],.mobile-nav nav a[aria-current=page]{
    border-color:color-mix(in srgb,var(--accent) 35%,var(--line))
  }
  .side-nav a:focus-visible,.toc-disclosure a:focus-visible,.page-pagination a:focus-visible{
    outline:2px solid var(--accent);outline-offset:-3px
  }
  .toc-disclosure li>a{line-height:1.45;overflow-wrap:anywhere}
  .toc-disclosure li:has(>a[aria-current=location]){color:var(--accent)}
  .toc-disclosure li>a[aria-current=location]{border-radius:.5rem}
  .toc-disclosure .toc-level-1{padding-inline-start:.6rem;padding-inline-end:0}
  .toc-disclosure .toc-level-2{padding-inline-start:1.15rem;padding-inline-end:0}
  .toc-disclosure ul{scroll-padding:.5rem}
  .page-pagination{padding:1.25rem 0 0;gap:.8rem;margin-block-start:2.5rem;max-width:none}
  .page-pagination a{justify-content:center;min-height:84px;gap:.45rem;padding:1rem 1.15rem;line-height:1.4;border-radius:.85rem}
  .page-pagination a:only-child{grid-column:1/-1}
  .page-pagination a span{display:flex;align-items:center;gap:.45rem;font-weight:650;font-size:.82rem}
  .page-pagination a[rel=prev] span::before{content:"";width:.44rem;height:.44rem;border:solid currentColor;border-width:0 0 2px 2px;transform:rotate(45deg)}
  .page-pagination a[rel=next] span{justify-content:flex-end}
  .page-pagination a[rel=next] span::after{content:"";width:.44rem;height:.44rem;border:solid currentColor;border-width:2px 2px 0 0;transform:rotate(45deg)}
  .page-pagination a strong{color:var(--ink);font-size:1.05rem}
  .page-pagination a:hover strong{color:var(--accent)}
  .link-card{background:var(--surface);border-radius:.85rem;box-shadow:none;padding:1.15rem 1.25rem}
  .link-card-header{align-items:flex-start;font-size:1.1rem;line-height:1.35}
  .link-card-description{line-height:1.55;color:var(--ink);color:color-mix(in srgb,var(--ink) 78%,var(--muted))}
  .link-card:hover,.link-card:focus-visible{background:var(--hero);border-color:var(--accent)}
  .footer-links a{display:inline-flex;align-items:center;min-height:44px;padding-inline:.35rem}
  .footer-links{gap:.15rem .65rem}
}
@media screen and (max-width:1000px){
  .toc-disclosure summary{min-height:44px}
  .layout.has-sidebar.has-toc .toc-disclosure ul,.toc-disclosure ul{max-height:min(34vh,20rem);padding:.5rem .65rem}
  .toc-disclosure li>a{display:flex;align-items:center;min-height:44px;padding:.5rem .7rem}
}
@media screen and (max-width:600px){
  header>nav .nav-tools{position:relative;width:100%;margin-inline:0}
  header>nav .site-search{position:static}
  header>nav .search-panel{inset-inline:0;width:100%;max-width:none;max-height:55vh}
  header>nav .search-panel a{min-height:44px;line-height:1.45}
  .link-card{padding:1rem 1.15rem}
}
@media screen and (max-width:480px){
  .page-pagination{grid-template-columns:minmax(0,1fr)}
  .page-pagination a[rel=next]{grid-column:1}
}

/* Consistent disclosures and readable API declarations. */
:is(.details,.faq-question,.accordion-panel){border-radius:.85rem}
:is(.details,.faq-question,.accordion-panel)>summary{
  display:block;position:relative;
  padding:.85rem 2.5rem .85rem 1.15rem;min-height:44px;line-height:1.45;list-style:none;
  font-weight:680;cursor:pointer;border-radius:.8rem;color:var(--ink)
}
:is(.details,.faq-question,.accordion-panel)>summary::-webkit-details-marker{display:none}
:is(.details,.faq-question,.accordion-panel)>summary::after{
  content:"";position:absolute;inset-inline-end:1.15rem;top:50%;width:.55rem;height:.55rem;
  border:solid currentColor;border-width:0 2px 2px 0;transform:translateY(-65%) rotate(45deg);
  color:var(--accent)
}
:is(.details,.faq-question,.accordion-panel)[open]>summary{
  background:var(--hero);border-bottom:1px solid var(--line);border-radius:.8rem .8rem 0 0;color:var(--ink)
}
:is(.details,.faq-question,.accordion-panel)[open]>summary::after{content:"";transform:translateY(-35%) rotate(225deg)}
:is(.details,.faq-question,.accordion-panel)>summary:hover{background:var(--hero)}
:is(.details,.faq-question,.accordion-panel)>summary:focus-visible{
  outline:2px solid var(--accent);outline-offset:-3px
}
:is(.details-body,.faq-answer,.accordion-body){padding:1rem 1.15rem;min-width:0}
.api-entry{min-width:0;padding:clamp(1rem,2.4vw,1.5rem)}
.api-entry :is(h2,h3,h4) code{font-size:1em;line-height:1.35;overflow-wrap:anywhere;background:transparent;padding:0}
.api-kind{font-size:.84rem;font-weight:650;margin:.4rem 0 .75rem}
.api-signature{padding:.9rem 1rem;border:1px solid var(--line);border-radius:.65rem;white-space:pre-wrap;overflow-wrap:anywhere;word-break:normal}
.api-signature code{white-space:inherit;overflow-wrap:inherit}
@media(max-width:600px){
  :is(.details,.faq-question,.accordion-panel)>summary{padding:.85rem 2.5rem .85rem 1rem}
  :is(.details-body,.faq-answer,.accordion-body){padding:.85rem 1rem}
  .api-signature{padding:.75rem .85rem}
}


/* Dashboard readability, responsive tabs and accessible data disclosures. */
@media screen{
  .metric{container-type:inline-size;gap:.55rem;min-width:0}
  .metric-value{font-size:clamp(1.65rem,12cqi,2.8rem);line-height:1.12;overflow-wrap:anywhere}
  .metric-label{line-height:1.4;overflow-wrap:anywhere}
  .metric-detail{line-height:1.5;margin-top:auto;padding-top:.55rem;border-top:1px solid var(--line)}
  .tabs{border-radius:.95rem}
  .tab-list{gap:.4rem;padding:.55rem;align-items:stretch}
  .tab-list button{min-height:44px;min-width:0;max-width:100%;overflow-wrap:anywhere;line-height:1.4;border-radius:.6rem;text-align:start}
  .tab-list button[aria-selected=true]{box-shadow:inset 0 -2px var(--accent)}
  .tab-list button:hover{background:var(--hero);color:var(--ink)}
  .tab-list button:focus-visible{outline:2px solid var(--accent);outline-offset:1px}
  .tab-panel{padding:clamp(.9rem,2.5vw,1.4rem)}
  .chart-data summary{position:relative;min-height:44px;padding-inline-end:2.6rem;line-height:1.45}
  .chart-data summary::after{content:"";position:absolute;inset-inline-end:1.15rem;top:50%;width:.5rem;height:.5rem;border:solid currentColor;border-width:0 2px 2px 0;transform:translateY(-65%) rotate(45deg)}
  .chart-data[open] summary::after{content:"";transform:translateY(-35%) rotate(225deg)}
  .chart-data summary:hover{background:var(--hero)}
  .table-scroll:focus-within{border-color:var(--accent)}
  .table-scroll td a{text-decoration:underline;text-underline-offset:.18em}
}
@media screen and (max-width:560px){
  .tab-list button{flex:1 1 8rem}
  .chart-data .table-scroll{margin:.65rem}
}
@media (forced-colors:active){
  .tab-list button[aria-selected=true]{border:2px solid Highlight}
  .metric{border-top:2px solid CanvasText}
}
@media print{
  .metric{break-inside:avoid;background:transparent}
  .metric-value{overflow-wrap:anywhere}
}

/* KPI comparisons: direction remains legible without color or scripts. */
.metric-comparison{display:grid;gap:.45rem;margin-top:auto;padding-top:.7rem;border-top:1px solid var(--line);min-width:0}
.metric-delta{display:flex;align-items:baseline;gap:.4rem;flex-wrap:wrap;width:fit-content;max-width:100%;padding:.28rem .6rem;border:1px solid var(--line);border-radius:.5rem;background:var(--hero);color:var(--ink);font-weight:680;line-height:1.45;font-variant-numeric:tabular-nums;overflow-wrap:anywhere}
.metric-delta>span:last-child{min-width:0}
.goal-summary{display:flex;flex-wrap:wrap;justify-content:space-between;gap:.3rem .8rem;font-variant-numeric:tabular-nums;overflow-wrap:anywhere;margin-top:.5rem;font-size:.92rem}
.goal-summary span{color:var(--muted)}
.metric-goal .progress-header{flex-wrap:wrap;gap:.4rem}
.metric-goal .progress-value{font-variant-numeric:tabular-nums;color:var(--accent)}
.metric-change-percent,.metric-baseline{color:var(--muted);font-size:.85rem;font-weight:500;line-height:1.5;overflow-wrap:anywhere}
.metric-change[data-direction=up] .metric-delta>span:first-child,.metric-change[data-direction=down] .metric-delta>span:first-child{color:var(--accent)}
@media(forced-colors:active){.metric-delta{border-color:CanvasText}.metric-change .metric-delta>span:first-child{color:CanvasText}}
@media print{.metric-delta{background:transparent}}

 /* Project reports: readable milestones, progress and references. */
@media screen{
  .timeline-list{padding-inline-start:1.35rem;padding-inline-end:0;border-left:0;border-inline-start:2px solid var(--line)}
  .timeline-event{padding-inline-start:.7rem;padding-inline-end:0;margin-block-end:1.5rem}
  .timeline-event::before{left:auto;inset-inline-start:-1.75rem;top:.45rem;width:.7rem;height:.7rem;box-shadow:0 0 0 3px var(--bg)}
  .timeline-date{line-height:1.5;font-variant-numeric:tabular-nums}
  .timeline-content{padding:.85rem 1rem;border:1px solid var(--line);border-radius:.8rem;background:var(--surface)}
  .timeline-content h3{line-height:1.35}
  .timeline-content>:first-child{margin-top:0}
  .progress-card{padding:1rem 1.15rem;border-radius:.85rem}
  .progress-header{line-height:1.45;overflow-wrap:anywhere}
  .progress-value{font-weight:750}
  .progress-card progress{height:.8rem;margin-block-start:.8rem}
  .callout{border-radius:.75rem;padding:1rem 1.2rem;overflow-wrap:anywhere}
  .callout>:first-child{margin-top:0}
  .callout>:last-child{margin-bottom:0}
  .footnote-back{min-width:44px;min-height:44px;border:1px solid var(--line);border-radius:.5rem}
  .footnote-back:hover{background:var(--hero);border-color:var(--accent)}
  .footnotes li:target{outline:2px solid var(--accent);outline-offset:3px}
}
@media screen and (max-width:600px){
  .timeline-event{gap:.4rem}
  .timeline-content{padding:.75rem .9rem}
  .progress-card,.callout{padding:.85rem 1rem}
}
@media print{
  .progress-card,.callout{break-inside:avoid;background:transparent}
  .footnotes{break-inside:auto}
  .footnotes li{break-inside:avoid}
}

/* Search and navigation polish for documentation-heavy sites. */
@media screen{
  .search-panel{width:min(30rem,calc(100vw - 2rem));padding:.55rem;border-radius:.9rem;scroll-padding:.55rem}
  .search-panel a{min-height:44px;padding:.75rem .85rem;border-radius:.6rem;line-height:1.45}
  .search-panel a strong{color:var(--ink);font-weight:680}
  .search-panel small{font-weight:400}
  .search-panel p{padding:.35rem .5rem;line-height:1.45}
  .search-panel mark{text-decoration:underline;text-underline-offset:.14em}
  .search-panel a:focus-visible{outline:2px solid var(--accent);outline-offset:-2px}
  .nav-tools .site-search input{padding-inline:.85rem;line-height:1.45}
  .breadcrumbs a{text-decoration:underline;text-underline-offset:.18em}
  .breadcrumbs a:focus-visible{outline:2px solid var(--accent);outline-offset:3px;border-radius:.2rem}
  .breadcrumbs li{overflow-wrap:anywhere}
  .file-tree,.endpoint{border-radius:.9rem;padding:clamp(.85rem,2.5vw,1.3rem)}
  .file-tree{overflow-wrap:anywhere}
  .file-tree .tree-branch{padding-inline-start:1rem;padding-inline-end:0}
  .file-tree>.tree-branch{padding-inline-start:0}
}
@media screen and (max-width:600px){
  header>nav .search-panel{width:100%;max-height:min(55vh,28rem)}
  .search-panel a{padding:.7rem .75rem}
  .breadcrumbs ol{gap:.25rem .45rem}
}
@media (forced-colors:active){
  .search-panel mark{color:HighlightText;background:Highlight}
  .search-panel a:focus-visible,.breadcrumbs a:focus-visible{outline-color:Highlight}
}

/* Notebook-style executable reports and readable source examples. */
@media screen{
  .execution-cell{border-radius:1rem;margin-block:1.6rem}
  .execution-cell:focus-within{border-color:var(--accent)}
  .code-toolbar{padding:.55rem .9rem;gap:.65rem}
  .code-title{align-items:center}
  .code-filename{font-size:.8rem;color:var(--ink)}
  .code-language{letter-spacing:.045em}
  .code-actions button{min-height:44px;min-width:44px}
  .code-actions button:focus-visible{outline:2px solid var(--accent);outline-offset:2px}
  .code-block pre{line-height:1.75;overscroll-behavior-inline:contain;scroll-padding-inline:1rem}
  .output-label{padding:.65rem 1rem;letter-spacing:.035em;background:var(--hero);overflow-wrap:anywhere}
  .text-output pre{line-height:1.65;padding:1rem 1.15rem;font-variant-numeric:tabular-nums}
  .execution-cell .text-output{border-block-start:2px solid var(--line)}
}
@media screen and (max-width:480px){
  .code-toolbar{padding:.5rem .65rem}
  .code-actions{gap:.3rem}
  .code-actions button{padding-inline:.5rem}
  .text-output pre{padding:.8rem .85rem}
}
@media (forced-colors:active){
  .execution-cell:focus-within,.code-actions button:focus-visible{border-color:Highlight;outline-color:Highlight}
  .code-actions .wrap-code[aria-pressed=true],.copy-code[data-success=true]{outline:2px solid Highlight;outline-offset:-2px}
}
@media print{
  .execution-cell{break-inside:auto}
  .execution-cell .code-block,.execution-cell .text-output{break-inside:auto}
  .code-toolbar,.output-label{break-after:avoid;background:transparent}
  .text-output pre{white-space:pre-wrap;overflow-wrap:anywhere;overflow:visible}
}

/* Editorial landing pages, contributor profiles and resource directories. */
@media screen{
  .profile{container-type:inline-size;border-radius:1rem;padding:clamp(1rem,2.5vw,1.5rem)}
  .profile-header{align-items:center;gap:1rem}
  .profile-identity h3{line-height:1.3}
  .profile-role{line-height:1.45}
  .profile-body{border-block-start:1px solid var(--line);padding-block-start:.9rem}
  .profile-body:empty{display:none}
  .resource-link{min-height:56px;padding:.95rem 1.1rem;gap:.8rem}
  .resource-link-copy{gap:.35rem}
  .resource-link-title{text-decoration:underline;text-underline-offset:.18em;text-decoration-thickness:1px}
  .resource-link-description{line-height:1.55}
  .resource-link-arrow{align-self:center}
  .content-banner{overflow-wrap:anywhere}
  .banner-body{line-height:1.65}
  .banner-body .button:focus-visible{outline:2px solid var(--accent);outline-offset:3px}
  .link-card-header strong{min-width:0;overflow-wrap:anywhere}
}
@container (max-width:230px){
  .profile-header{flex-direction:column;align-items:flex-start;gap:.65rem}
  .profile-avatar{width:3.5rem;height:3.5rem}
}
@media screen and (max-width:480px){
  .resource-link{padding:.8rem .85rem}
  .profile{padding:1rem}
}
@media (forced-colors:active){
  .resource-link:focus-visible,.banner-body .button:focus-visible{outline-color:Highlight}
  .profile-initials{border-color:CanvasText;color:CanvasText}
}
@media print{
  .profile-body{border-block-start:1px solid var(--line);padding-block-start:.6rem}
  .resource-link{break-inside:avoid}
  .resource-link-title{text-decoration:underline}
}

/* Editorial figures and native disclosure panels. */
@media print{.faq-toggle{display:none}}
@media screen{
  .gallery{gap:clamp(.85rem,2vw,1.4rem);align-items:start}
  .gallery .image{display:flex;flex-direction:column;min-width:0}
  .image img{border-radius:.85rem;max-inline-size:100%}
  .image figcaption{line-height:1.55;margin-block-start:.7rem;overflow-wrap:anywhere;text-wrap:pretty}
  .image a:focus-visible{outline:2px solid var(--accent);outline-offset:4px;border-radius:.85rem}
  .faq-list,.accordion-list{gap:.7rem}
  .faq-toggle{display:block;margin:0 0 .65rem auto;max-width:100%;min-height:44px;background:var(--surface);color:var(--accent);border:1px solid var(--line);border-radius:.6rem;font:inherit;font-size:.9rem;font-weight:650;padding:.55rem .85rem;cursor:pointer;overflow-wrap:anywhere}
  .faq-toggle:hover{background:var(--hero);border-color:var(--accent)}
  .faq-toggle:focus-visible{outline:2px solid currentColor;outline-offset:3px}
  :is(.faq-question,.accordion-panel)>summary{min-height:48px;line-height:1.5;padding:.95rem 1.15rem;border-radius:.8rem}
  :is(.faq-question,.accordion-panel)[open]>summary{border-end-start-radius:0;border-end-end-radius:0;background:var(--hero)}
  :is(.faq-question,.accordion-panel)>summary:focus-visible{outline:2px solid var(--accent);outline-offset:-3px}
  .faq-answer,.accordion-body{padding:1.05rem 1.15rem;line-height:1.7}
}
@media screen and (max-width:480px){
  :is(.faq-question,.accordion-panel)>summary{padding:.8rem .9rem}
  .faq-answer,.accordion-body{padding:.85rem .9rem}
  .image figcaption{font-size:.85rem}
}
@media (forced-colors:active){
  :is(.faq-question,.accordion-panel)>summary:focus-visible,.image a:focus-visible{outline-color:Highlight}
  :is(.faq-question,.accordion-panel)[open]>summary{border-block-end:1px solid CanvasText}
}
@media print{
  .image{break-inside:avoid}
  .gallery{display:block}
  .gallery .image{margin-block:0 1rem}
  .image figcaption{color:var(--ink)}
  :is(.faq-question,.accordion-panel)>summary{break-after:avoid}
}
"""

THEME_INIT = """
(() => {
    const root = document.documentElement;
    try {
        const saved = localStorage.getItem("scriptobello:theme:" + root.dataset.themeKey);
        if (saved === "light" || saved === "dark") root.dataset.theme = saved;
    } catch (error) { /* Default to dark when storage is unavailable. */ }
})();
"""

THEME_TOGGLE = """
(() => {
    const root = document.documentElement;
    const toggle = document.getElementById("theme-toggle");
    const icon = toggle.querySelector("[data-theme-icon]");
    const label = toggle.querySelector("[data-theme-label]");
    const labels = toggle.dataset || {};
    function update() {
        const isDark = root.dataset.theme !== "light";
        icon.textContent = isDark ? "☀" : "☾";
        label.textContent = isDark ? labels.light || "Light mode" : labels.dark || "Dark mode";
        toggle.setAttribute("aria-label", isDark ? labels.switchLight || "Switch to light mode" : labels.switchDark || "Switch to dark mode");
    }
    toggle.addEventListener("click", () => {
        root.dataset.theme = root.dataset.theme === "light" ? "dark" : "light";
        try {
            localStorage.setItem("scriptobello:theme:" + root.dataset.themeKey, root.dataset.theme);
        } catch (error) { /* Still allow toggling without storage. */ }
        update();
    });
    update();
    toggle.hidden = false;
})();
"""


def button(value: str, nav: Navigation | None = None, *, plain_label: bool = False) -> str:
    pieces = [part.strip() for part in value.split("|")]
    if len(pieces) not in (2, 3) or not all(pieces):
        raise ValueError("Button syntax: @button Label | URL | primary, secondary or ghost (optional)")
    label, url = pieces[:2]
    variant = pieces[2] if len(pieces) == 3 else "primary"
    if variant not in {"primary", "secondary", "ghost"}:
        raise ValueError("Button variant must be primary, secondary or ghost")
    url = nav.url(url) if nav else safe_url(url)
    download = nav.download_attribute(url) if nav else ""
    classes = "button" if variant == "primary" else f"button button-{variant}"
    text = escape(label) if plain_label else inline(label, nav)
    return f'<p><a class="{classes}" href="{escape(url, quote=True)}"{download}>{text}</a></p>'


_CALLOUT_KINDS = {"note", "tip", "info", "warning", "important", "caution"}


def callout(value: str, nav: Navigation) -> str:
    kind, sep, content = value.partition("|")
    kind = kind.strip().lower()
    if not sep or kind not in _CALLOUT_KINDS or not content.strip():
        raise ValueError("Callout syntax: @callout note|tip|info|warning|important|caution | Text")
    return f'<aside class="callout" data-kind="{kind}"><strong>{escape(nav.tr(kind.title()))}</strong><p>{inline(content.strip(), nav)}</p></aside>'


def text_output(text: str, label: str, *, truncated=False, empty="") -> str:
    """Render literal output; never interpret generated stdout as HTML."""
    note = f'<p class="output-note">{escape(truncated)}</p>' if truncated else ""
    body = f'<pre>{escape(text)}</pre>' if text else f'<p class="output-note">{escape(empty)}</p>'
    return f'<div class="text-output"><div class="output-label">{escape(label)}</div>{body}{note}</div>'


def plot(value, caption: str) -> str:
    """Embed a matplotlib-compatible figure without a runtime dependency."""
    savefig = getattr(value, "savefig", None)
    if not callable(savefig):
        raise ValueError("@plot expects a matplotlib Figure (or compatible savefig object)")
    output = BytesIO()
    savefig(output, format="png", bbox_inches="tight")
    data = output.getvalue()
    if not data.startswith(b"\x89PNG\r\n\x1a\n"):
        raise ValueError("@plot did not return a PNG")
    image = base64.b64encode(data).decode("ascii")
    label = escape(caption, quote=True)
    return f'<figure class="plot"><img src="data:image/png;base64,{image}" alt="{label}" loading="lazy"><figcaption>{escape(caption)}</figcaption></figure>'


def table(value, nav: Navigation | None = None, *, caption="", selected=None, explore=False) -> str:
    if callable(getattr(value, "to_dicts", None)):
        value = value.to_dicts()  # Polars
    elif callable(getattr(value, "to_dict", None)) and not isinstance(value, Mapping):
        value = value.to_dict(orient="records")  # Pandas
    if not isinstance(value, Sequence) or isinstance(value, (str, bytes)):
        raise ValueError("@table expects a sequence of records or a dataframe")
    if not value:
        return f"<p>{escape(nav.tr('No data.') if nav else 'No data.')}</p>"
    if not all(isinstance(row, Mapping) for row in value):
        raise ValueError("@table records must be mappings")
    columns = list(dict.fromkeys(key for row in value for key in row))
    if selected is not None:
        if any(key not in columns for key in selected):
            raise ValueError("Selected table columns must exist in the records")
        columns = selected
    if explore and not columns:
        return f"<p>{escape(nav.tr('No data.') if nav else 'No data.')}</p>"
    headings = "".join(f'<th scope="col">{escape(str(key))}</th>' for key in columns)
    def display(cell):
        return "" if explore and cell is None else str(cell)

    cells = ([display(row.get(key, "")) for key in columns] for row in value)
    enhanced = explore and nav and nav.interactive
    if enhanced:
        cells = list(cells)
    rows = "".join("<tr>" + "".join(f"<td>{escape(cell)}</td>" for cell in row) + "</tr>" for row in cells)
    label = f"<caption>{escape(caption)}</caption>" if caption else ""
    html = scrollable_table(f"<table>{label}<thead><tr>{headings}</tr></thead><tbody>{rows}</tbody></table>",
                            nav, label=caption)
    return explore_table(html, nav, caption, cells, columns) if enhanced else html


@dataclass
class RenderedPage:
    page: Page
    nav: Navigation
    content: str
    index_offset: int | None = None

    def with_index(self) -> str:
        # Keep generated navigation out of search excerpts and indexed terms.
        if self.index_offset is None:
            return self.content
        style = next(block.value for block in self.page.blocks if block.kind == "section-index")
        return (self.content[:self.index_offset] + self.nav.section_index(style)
                + self.content[self.index_offset:])


def render_content(doc: Document, page: Page, namespace: Mapping) -> RenderedPage:
    nav = Navigation(page.path, {item.path for item in doc.pages}, language=doc.language, assets=publication_paths(doc), interactive=doc.runtime == "interactive", heading_links=page.heading_links, explicit_ids=page.explicit_ids, notes=Footnotes(page.footnotes))

    # Attach a page date once, to the first top-level hero if present.
    page_date = date_note("page-updated", page.updated, nav) if page.updated else ""
    first_hero = next((block for block in page.blocks if block.kind == "hero"), None)

    def lookup(name, *, dotted=False):
        names = name.split(".") if dotted else [name]
        if not all(item.isidentifier() for item in names) or names[0] not in namespace:
            raise ValueError(f"Unknown Python name: {name!r}")
        value = namespace[names[0]]
        for part in names[1:]:
            if part.startswith("_"):
                raise ValueError(f"Non-public Python member: {name!r}")
            try:
                value = vars(value)[part]
            except (TypeError, KeyError) as exc:
                raise ValueError(f"Unknown Python member: {name!r}") from exc
        return value

    def render_block(block):
        try:
            if block.kind == "markdown":
                return markdown(block.value, nav)
            if block.kind == "include":
                return markdown(markdown_include(block.value, doc.source), nav)
            if block.kind == "code-file":
                source, language, filename = code_file(block.value, doc.source)
                return code_block(highlight_code(source, language), language, doc.language, filename, interactive=nav.interactive)
            if block.kind == "code":
                language, _, filename = block.value.partition("|")
                language = language.strip()
                return code_block(highlight_code(block.code, language), language, doc.language, filename.strip(),
                                  interactive=nav.interactive)
            if block.kind == "exec":
                key, _, title = block.value.partition("|")
                title = title.strip()
                outputs = namespace.get(OUTPUTS_KEY, {})
                result = outputs.get(key.strip()) if isinstance(outputs, Mapping) else None
                if result is None:
                    text, cut = "", False
                    empty = nav.tr("Not executed")
                else:
                    text, cut = result
                    empty = nav.tr("No output")
                caption = f'<div class="cell-title">{inline(title, nav)}</div>' if title else ""
                code = code_block(highlight_code(block.code, "python"), "python", doc.language,
                                  interactive=nav.interactive)
                output = text_output(text, nav.tr("Output"),
                                     truncated=nav.tr("Output truncated") if cut else "", empty=empty)
                return f'<div class="execution-cell">{caption}{code}{output}</div>'
            if block.kind == "result":
                name, _, label = block.value.partition("|")
                value = lookup(name.strip())
                text = value if isinstance(value, str) else pformat(value, width=88, sort_dicts=False)
                return text_output(text[:OUTPUT_LIMIT], label.strip() or nav.tr("Result"),
                                   truncated=nav.tr("Output truncated") if len(text) > OUTPUT_LIMIT else "",
                                   empty=nav.tr("No output"))
            if block.kind == "generated-markdown":
                value = lookup(block.value)
                if not isinstance(value, str) or len(value) > 1024 * 1024:
                    raise ValueError("Generated Markdown must be text of at most 1 Mi characters")
                return markdown(value, nav)
            if block.kind == "footnote":
                # All page definitions are collected before the first reference.
                return ""
            if block.kind == "anchor":
                return f'<span class="document-anchor" id="{nav.claim_anchor(block.value)}" tabindex="-1"></span>'
            if block.kind in {"updated", "published", "reviewed"}:
                return date_note(block.kind, block.value, nav)
            if block.kind == "breadcrumbs":
                return breadcrumbs(block.children, nav)
            if block.kind == "lead":
                return f'<p class="lead">{inline(block.value, nav)}</p>'
            if block.kind == "badge":
                kind, sep, label = block.value.partition("|")
                kind = kind.strip()
                if not sep or kind not in {"neutral", "info", "success", "warning", "danger"} or not label.strip():
                    raise ValueError("Badge syntax: @badge neutral|info|success|warning|danger | Label")
                return f'<p class="badge-row"><span class="status-badge" data-kind="{kind}">{inline(label.strip(), nav)}</span></p>'
            if block.kind == "quote":
                quote, _, attribution = block.value.partition("|")
                if not quote.strip():
                    raise ValueError("Quote syntax: @quote Text | Attribution (optional)")
                cite = f'<figcaption>— {inline(attribution.strip(), nav)}</figcaption>' if attribution.strip() else ""
                return f'<figure class="quote"><blockquote>{inline(quote.strip(), nav)}</blockquote>{cite}</figure>'
            if block.kind == "definition":
                term, sep, definition = block.value.partition("|")
                if not sep or not term.strip() or not definition.strip():
                    raise ValueError("Definition syntax: @definition Term | Definition")
                return f'<dl class="definition"><dt>{inline(term.strip(), nav)}</dt><dd>{inline(definition.strip(), nav)}</dd></dl>'
            if block.kind == "admonition":
                kind, _, title = block.value.partition("|")
                kind = kind.strip().lower()
                if kind not in _CALLOUT_KINDS:
                    raise ValueError("Admonition syntax: @admonition note|tip|info|warning|important|caution | Title (optional)")
                heading = inline(title.strip(), nav) if title.strip() else escape(nav.tr(kind.title()))
                body = "".join(render_block(child) for child in block.children)
                return f'<aside class="callout admonition" data-kind="{kind}"><strong>{heading}</strong><div class="admonition-body">{body}</div></aside>'
            if block.kind == "diff":
                parts = [part.strip() for part in block.value.split("|", 2)]
                if len(parts) < 2 or not all(parts[:2]):
                    raise ValueError("Diff syntax: @diff before | after | Title (optional)")
                return code_diff(lookup(parts[0]), lookup(parts[1]), parts[2] if len(parts) == 3 else "", nav)
            if block.kind == "split":
                ratio = block.value or "equal"
                return f'<div class="split-layout" data-ratio="{ratio}">' + "".join(render_block(child) for child in block.children) + "</div>"
            if block.kind == "pane":
                title = inline(block.value, nav)
                heading = nav.heading(3, plain(title), title) if block.value else ""
                body = "".join(render_block(child) for child in block.children)
                return f'<div class="split-pane">{heading}{body}</div>'
            if block.kind == "properties":
                title = inline(block.value, nav)
                heading = nav.heading(2, plain(title), title) if block.value else ""
                rows = "".join(property_row(child.value, nav) for child in block.children)
                return f'<section class="properties">{heading}<dl class="property-list">{rows}</dl></section>'
            if block.kind == "grid":
                size = block.value or "balanced"
                return f'<div class="auto-grid" data-size="{size}">' + "".join(render_block(child) for child in block.children) + "</div>"
            if block.kind == "banner":
                title, _, variant = block.value.partition("|")
                heading = nav.heading(2, title.strip())
                body = "".join(render_block(child) for child in block.children)
                return (f'<section class="content-banner" data-tone="{variant.strip() or "neutral"}">'
                        f'{heading}<div class="banner-body">{body}</div></section>')
            if block.kind == "comparison":
                title, *columns = [part.strip() for part in block.value.split("|")]
                rendered = inline(title, nav)
                label = plain(rendered)
                heading = nav.heading(2, label, rendered)
                headers = "".join(f'<th scope="col">{inline(col, nav)}</th>' for col in columns)
                rows = []
                for child in block.children:
                    feature, *values = [part.strip() for part in child.value.split("|")]
                    cells = "".join(f'<td>{inline(value, nav)}</td>' for value in values)
                    rows.append(f'<tr><th scope="row">{inline(feature, nav)}</th>{cells}</tr>')
                table_html = (f'<table class="comparison-table"><caption class="sr-only">{escape(label)}</caption>'
                              f'<thead><tr>{headers}</tr></thead><tbody>{"".join(rows)}</tbody></table>')
                return f'<section class="comparison">{heading}{scrollable_table(table_html, nav, label=label)}</section>'
            if block.kind == "glossary":
                rendered = inline(block.value, nav)
                heading = nav.heading(2, plain(rendered), rendered)
                rows = []
                for child in block.children:
                    term, _, detail = child.value.partition("|")
                    rows.append(f'<div class="glossary-row"><dt>{inline(term.strip(), nav)}</dt>'
                                f'<dd>{inline(detail.strip(), nav)}</dd></div>')
                return f'<section class="glossary">{heading}<dl>{"".join(rows)}</dl></section>'
            if block.kind == "highlights":
                heading = nav.heading(2, block.value)
                items = []
                for child in block.children:
                    label, _, detail = child.value.partition("|")
                    items.append(f'<li><strong>{inline(label.strip(), nav)}</strong>'
                                 f'<div>{inline(detail.strip(), nav)}</div></li>')
                return f'<section class="highlights">{heading}<ul>{"".join(items)}</ul></section>'
            if block.kind == "link-list":
                heading = nav.heading(2, block.value)
                items = "".join(resource_link(child.value, nav) for child in block.children)
                return (f'<section class="resource-list">{heading}<nav class="resource-nav" '
                        f'aria-label="{escape(block.value, quote=True)}"><ul>{items}</ul></nav></section>')
            if block.kind == "link-card":
                return link_card(block.value, nav)
            if block.kind == "profile":
                return profile(block.value, lambda: "".join(render_block(child) for child in block.children), doc.source, nav)
            if block.kind in {"timeline", "faq"}:
                kind = block.kind
                heading = inline(block.value, nav)
                label = nav.heading(2, plain(heading), heading) if block.value else ""
                body = "".join(render_block(child) for child in block.children)
                if kind == "timeline":
                    body = f'<ol class="timeline-list">{body}</ol>'
                elif nav.interactive and len(block.children) > 1:
                    ident = nav.unique_id("faq-answers")
                    expand = escape(nav.tr("Expand all answers"))
                    collapse = escape(nav.tr("Collapse all answers"))
                    body = (f'<button class="faq-toggle" type="button" aria-controls="{ident}" '
                            f'data-expand="{expand}" data-collapse="{collapse}" hidden></button>'
                            f'<div class="faq-list" id="{ident}">{body}</div>')
                else:
                    body = f'<div class="faq-list">{body}</div>'
                return f'<section class="{kind}">{label}{body}</section>'
            if block.kind == "accordion":
                title = inline(block.value, nav)
                label = nav.heading(2, plain(title), title)
                group = nav.unique_id("accordion-group")
                panels = []
                for child in block.children:
                    name, _, option = child.value.partition("|")
                    opened = " open" if option.strip() == "open" else ""
                    content = "".join(render_block(item) for item in child.children)
                    panels.append(f'<details class="accordion-panel" name="{group}"{opened}>'
                                  f'<summary>{escape(name.strip())}</summary>'
                                  f'<div class="accordion-body">{content}</div></details>')
                return f'<section class="accordion">{label}<div class="accordion-list">{"".join(panels)}</div></section>'
            if block.kind == "event":
                return timeline_event(block.value, lambda: "".join(render_block(child) for child in block.children), nav)
            if block.kind == "question":
                return question(block.value, lambda: "".join(render_block(child) for child in block.children))
            if block.kind == "file-tree":
                name, _, caption = block.value.partition("|")
                return file_tree(lookup(name.strip()), caption.strip(), nav)
            if block.kind == "endpoint":
                return endpoint(block.value, lambda: "".join(render_block(child) for child in block.children), nav)
            if block.kind == "shortcut":
                return shortcut(block.value, nav)
            if block.kind == "download-data":
                filename, _, label = [part.strip() for part in block.value.split("|", 2)]
                href = escape(nav.url("/" + filename), quote=True)
                return f'<a class="button button-secondary data-download" href="{href}" download>{escape(label)} <span class="download-format">{escape(filename.rsplit(".", 1)[1].upper())}</span></a>'
            if block.kind in {"chart", "chart-series"}:
                parts = [part.strip() for part in block.value.split("|", 4)]
                if len(parts) != 5 or not all(parts):
                    raise ValueError("Chart syntax: @chart kind | records | x column | y column | Title (or @chart-series bar|line|stacked|stacked-percent with comma-separated y columns)")
                kind, name, x, y, title = parts
                if block.kind == "chart-series":
                    return series_chart(kind, lookup(name), x, [column.strip() for column in y.split(",")], title, nav)
                return chart(kind, lookup(name), x, y, title, nav)
            if block.kind == "actions":
                return '<div class="actions">' + "".join(render_block(child) for child in block.children) + "</div>"
            if block.kind == "checklist":
                return checklist(block.value, block.children, nav)
            if block.kind == "progress":
                parts = [part.strip() for part in block.value.split("|", 2)]
                if len(parts) != 3 or not all(parts):
                    raise ValueError("Progress syntax: @progress value | maximum | Label")

                def number(raw):
                    value = lookup(raw) if raw.isidentifier() else raw
                    if isinstance(value, bool):
                        raise ValueError("Progress requires numeric values, not booleans")
                    try:
                        numeric = float(value)
                    except (TypeError, ValueError, OverflowError) as exc:
                        raise ValueError("Progress requires finite numeric values") from exc
                    if not math.isfinite(numeric):
                        raise ValueError("Progress requires finite numeric values")
                    return numeric

                value, maximum = map(number, parts[:2])
                if maximum <= 0 or value < 0 or value > maximum:
                    raise ValueError("Progress requires 0 <= value <= maximum and maximum > 0")
                label = inline(parts[2], nav)
                label_id = nav.unique_id("progress-" + plain(label))
                percent = value / maximum * 100
                return (f'<div class="progress-card"><div class="progress-header">'
                        f'<span id="{label_id}">{label}</span><span class="progress-value">{percent:.1f}%</span></div>'
                        f'<progress aria-labelledby="{label_id}" value="{value:.15g}" max="{maximum:.15g}">{percent:.1f}%</progress></div>')
            if block.kind == "tabs":
                group_id = nav.unique_id("tabs-" + block.value)
                controls, panels = [], []
                for i, child in enumerate(block.children, 1):
                    title = inline(child.value, nav)
                    # Plain text inside native buttons: links must not become nested controls.
                    label = escape(plain(title))
                    button_id = nav.unique_id(f"{group_id}-tab-{i}")
                    panel_id = nav.unique_id(f"{group_id}-panel-{i}")
                    content = "".join(render_block(item) for item in child.children)
                    controls.append(f'<button type="button" id="{button_id}" aria-controls="{panel_id}">{label}</button>')
                    panels.append(f'<section class="tab-panel" id="{panel_id}"><h3 class="tab-title">{label}</h3>{content}</section>')
                name = escape(block.value, quote=True)
                tab_list = (f'<div class="tab-list" aria-label="{name}" hidden>'
                            + "".join(controls) + "</div>") if nav.interactive else ""
                return '<div class="tabs">' + tab_list + "".join(panels) + "</div>"
            if block.kind == "steps":
                items = []
                for child in block.children:
                    title = inline(child.value, nav)
                    heading = nav.heading(3, plain(title), title)
                    content = "".join(render_block(item) for item in child.children)
                    items.append(f'<li class="step">{heading}{content}</li>')
                name = escape(block.value, quote=True)
                return f'<ol class="steps" aria-label="{name}">{"".join(items)}</ol>'
            if block.kind == "button":
                return button(block.value, nav)
            if block.kind in {"hero", "section"}:
                title, _, subtitle = block.value.partition("|") if block.kind == "hero" else (block.value, "", "")
                if not title.strip():
                    raise ValueError("Hero title cannot be empty")
                rendered = inline(title.strip(), nav)
                heading = nav.heading(1 if block.kind == "hero" else 2, plain(rendered), rendered)
                sub = f'<p class="hero-subtitle">{inline(subtitle.strip(), nav)}</p>' if subtitle.strip() else ""
                hero_style = f' data-style="{page.hero_style}"' if page.hero_style != "panel" else ""
                if block.kind != "hero":
                    return heading
                if block is not first_hero:
                    return f'<section class="hero"{hero_style}>{heading}{sub}</section>'
                if page.hero_size:
                    hero_style += f' data-size="{page.hero_size}"'
                align = f' data-align="{page.hero_align}"' if page.hero_align else ""
                kicker = f'<p class="hero-kicker">{escape(page.hero_kicker)}</p>' if page.hero_kicker else ""
                actions = ('<div class="actions hero-actions">' +
                           "".join(button(value, nav, plain_label=True) for value in page.hero_actions) +
                           '</div>') if page.hero_actions else ""
                command = (hero_command(page.hero_command, doc.language, interactive=nav.interactive)
                           if page.hero_command else "")
                if page.hero_image:
                    path, alt = page.hero_image
                    src = escape(image_source(path, doc.source), quote=True)
                    media = f'<img class="hero-image" src="{src}" alt="{escape(alt, quote=True)}" decoding="async" fetchpriority="high">'
                    return (f'<section class="hero hero-with-image"{hero_style}{align}>'
                            f'<div class="hero-copy">{kicker}{heading}{sub}{page_date}{actions}{command}</div>{media}</section>')
                return f'<section class="hero"{hero_style}{align}>{kicker}{heading}{sub}{page_date}{actions}{command}</section>'
            if block.kind in {"heading", "subsection", "heading-id"}:
                anchor = None
                if block.kind == "heading-id":
                    level, anchor, title, description = heading_id_parts(block.value)
                else:
                    level, _, details = block.value.partition("|") if block.kind == "heading" else ("3", "", block.value)
                    title, _, description = details.partition("|")
                    level = int(level.strip())
                styled = inline(title.strip(), nav)
                heading = nav.heading(level, plain(styled), styled, anchor=anchor)
                if not description.strip():
                    return heading
                return (f'<div class="document-heading" data-level="{level}">{heading}'
                        f'<p class="heading-description">{inline(description.strip(), nav)}</p></div>')
            if block.kind in {"table", "data-table"}:
                name, caption, selected = table_parts(block.value, block.kind)
                return table(lookup(name), nav, caption=caption, selected=selected, explore=block.kind == "data-table")
            if block.kind == "autodoc":
                return autodoc(lookup(block.value, dotted=True), nav)
            if block.kind == "autodoc-package":
                return autodoc_package(lookup(block.value, dotted=True), nav)
            if block.kind == "callout":
                return callout(block.value, nav)
            if block.kind == "plot":
                name, sep, caption = block.value.partition("|")
                if not sep or not caption.strip():
                    raise ValueError("Plot syntax: @plot figure | Description")
                return plot(lookup(name.strip()), caption.strip())
            if block.kind == "image":
                return image(block.value, doc.source, nav)
            if block.kind in {"columns", "gallery"}:
                content = "".join(render_block(child) for child in block.children)
                return f'<div class="{block.kind}" style="--columns:{int(block.value)}">{content}</div>'
            if block.kind in {"details", "details-open"}:
                summary = inline(block.value, nav)
                content = "".join(render_block(child) for child in block.children)
                opened = " open" if block.kind == "details-open" else ""
                return f'<details class="details"{opened}><summary>{summary}</summary><div class="details-body">{content}</div></details>'
            if block.kind == "metric-goal":
                return metric_goal(block.value, lookup, nav)
            if block.kind == "metric-change":
                return metric_change(block.value, lookup, nav)
            if block.kind == "metric":
                parts = [part.strip() for part in block.value.split("|", 2)]
                if len(parts) < 2 or not parts[0] or not parts[1]:
                    raise ValueError("Metric syntax: @metric variable | Label | Optional description")
                value = escape(str(lookup(parts[0])))
                label = inline(parts[1], nav)
                detail = f'<div class="metric-detail">{inline(parts[2], nav)}</div>' if len(parts) == 3 and parts[2] else ""
                return f'<div class="metric"><div class="metric-label">{label}</div><div class="metric-value">{value}</div>{detail}</div>'
            if block.kind == "card":
                title = inline(block.value, nav)
                heading = nav.heading(3, plain(title), title) if block.value else ""
                content = "".join(render_block(child) for child in block.children)
                return f'<section class="card">{heading}{content}</section>'
            raise ValueError(f"Unsupported block {block.kind!r}")
        except ValueError as exc:
            raise ValueError(f"Line {block.line}: {exc}") from exc

    content = [None if block.kind == "section-index" else render_block(block) for block in page.blocks]
    if page_date and first_hero is None:
        # Keep a top-of-page breadcrumb trail first even without a hero.
        index = 1 if page.blocks and page.blocks[0].kind == "breadcrumbs" else 0
        content.insert(index, page_date)
    content.append(nav.notes.render(nav, inline))
    offset = None
    if None in content:
        position = content.index(None)
        offset = sum(len(part) for part in content[:position])
        content.pop(position)
    return RenderedPage(page, nav, "".join(content), offset)


def legal_footer(doc: Document, nav: Navigation) -> str:
    """Combine localized legal links and author-defined footer links."""
    values = doc.legal
    spanish = doc.language.lower().split("-")[0] == "es"
    labels = {
        "terms": ("Terms and conditions", "Términos y condiciones"),
        "privacy": ("Privacy policy", "Privacidad"),
        "cookies": ("Cookie policy", "Política de cookies"),
        "legal": ("Legal notice", "Aviso legal"),
        "contact": ("Contact", "Contacto"),
    }
    notices = []
    if "copyright" in values:
        year, _, owner = values["copyright"].partition("|")
        notices.append(f'<div class="footer-copyright">{escape(f"© {year.strip()} {owner.strip()}")}</div>')
    details = []
    if "rights" in values:
        details.append(values["rights"])
    if "license" in values:
        details.append(("Licencia: " if spanish else "License: ") + values["license"])
    if details:
        notices.append(f'<p class="legal-notice">{escape(" · ".join(details))}</p>')
    pairs = [(names[int(spanish)], values[key]) for key, names in labels.items() if key in values]
    pairs.extend(doc.footer_links)
    links = []
    for label, url in pairs:
        href = nav.url(url)
        current = ' aria-current="page"' if href == page_url(nav.current, nav.current) else ""
        links.append(f'<li><a href="{escape(href, quote=True)}"{current}>{escape(label)}</a></li>')
    if links:
        nav_label = escape(nav.tr("Footer navigation"), quote=True)
        notices.append(f'<div role="navigation" aria-label="{nav_label}"><ul class="footer-links">{"".join(links)}</ul></div>')
    return "".join(notices)


def render_page(doc: Document, item: RenderedPage, entries: list[dict]) -> str:
    page, nav = item.page, item.nav
    links = []
    groups = []
    visible = [target for target in doc.pages if target.navigation]
    for target in visible:
        current = ' aria-current="page"' if target.path == page.path else ""
        link = f'<a href="{escape(page_url(page.path, target.path), quote=True)}"{current}>{escape(target.nav_label or target.title)}</a>'
        links.append(link)
        if not groups or groups[-1][0] != target.nav_group:
            groups.append((target.nav_group, []))
        groups[-1][1].append(link)
    grouped_links = []
    for label, group_links in groups:
        body = "".join(group_links)
        if label:
            heading = escape(label, quote=True)
            body = f'<div class="side-nav-group" role="group" aria-label="{heading}"><div class="side-nav-heading" aria-hidden="true">{heading}</div>{body}</div>'
        grouped_links.append(body)
    toc = nav.toc(page.toc_depth, initially_open=page.toc_open is not False) if page.toc else ""
    layout = "layout has-toc" if toc else "layout"
    sidebar = doc.navigation_style == "sidebar"
    if sidebar:
        layout += " has-sidebar"
    if page.width == "wide":
        layout += " is-wide"
    elif page.width == "reading":
        layout += " is-reading"
    head_metadata = metadata(doc, page)
    brand_icon, favicon = "", ""
    if doc.logo:
        src = escape(logo_source(doc.logo, doc.source), quote=True)
        brand_icon = f'<img class="brand-logo" src="{src}" alt="" width="34" height="34">'
        favicon = f'<link rel="icon" href="{src}">'
    footer = inline(doc.footer if doc.footer is not None else nav.tr("Built with ScriptoBello"), nav)
    tr = lambda message: escape(nav.tr(message), quote=True)
    if doc.legal or doc.footer_links:
        footer = f'<div class="footer-structured">{legal_footer(doc, nav)}<div>{footer}</div></div>'
    interactive = nav.interactive
    search_control = search_html(doc.language) if entries else ""
    search_scripts = (f'<script id="site-search-data" type="application/json">{search_data(entries, page.path)}</script>'
                      f'<script id="site-search-runtime">{SEARCH_JS}</script>') if entries else ""
    nav_tools = f"""<div class="nav-tools">{search_control}<button class="theme-toggle" id="theme-toggle" type="button" aria-label="{tr("Switch to light mode")}" data-light="{tr("Light mode")}" data-dark="{tr("Dark mode")}" data-switch-light="{tr("Switch to light mode")}" data-switch-dark="{tr("Switch to dark mode")}" hidden><span data-theme-icon aria-hidden="true">☀</span><span data-theme-label>{tr("Light mode")}</span></button></div>""" if interactive else ""
    runtime_scripts = f"""<script>{THEME_TOGGLE}</script>{search_scripts}<script id="code-copy-runtime">{COPY_JS}</script><script id="tabs-runtime">{TABS_JS}</script>""" if interactive else ""
    if interactive and 'class="faq-toggle"' in item.content:
        runtime_scripts += f'<script id="{nav.unique_id("faq-runtime")}">{FAQ_JS}</script>'
    if interactive and 'class="data-table"' in item.content:
        runtime_scripts += f'<script id="{nav.unique_id("data-table-runtime")}">{TABLE_JS}</script>'
    if interactive and toc:
        runtime_scripts += f'<script id="toc-runtime">{TOC_JS}</script>'
    head_script = f"<script>{THEME_INIT}</script>" if interactive else "" 
    if not interactive:
        head_script = '''<meta http-equiv="Content-Security-Policy" content="script-src 'none'; object-src 'none'; base-uri 'none'">'''
    runtime_attr = ' data-runtime="static"' if not interactive else ""
    top_links = "" if sidebar else f'<div class="nav-links">{"".join(links)}</div>'
    side_links = (f'<nav class="side-nav" aria-label="{tr("Main navigation")}">'
                  f'{"".join(grouped_links)}</nav>') if sidebar else ""
    if sidebar:
        side_links += (f'<details class="mobile-nav"><summary><span class="mobile-nav-caption">'
                       f'<small>{tr("Browse pages")}</small><strong>{escape(page.nav_label or page.title)}</strong></span></summary>'
                       f'<nav aria-label="{tr("Main navigation")}">{"".join(grouped_links)}</nav></details>')
    pagination = ""
    if doc.pagination and page.navigation:
        index = visible.index(page)
        neighbors = []
        for offset, label, relation in ((-1, "Previous", "prev"), (1, "Next", "next")):
            if 0 <= index + offset < len(visible):
                target = visible[index + offset]
                href = escape(page_url(page.path, target.path), quote=True)
                neighbors.append(f'<a href="{href}" rel="{relation}"><span>{tr(label)}</span><strong>{escape(target.title)}</strong></a>')
        if neighbors:
            pagination = f'<nav class="page-pagination" aria-label="{tr("Page navigation")}">{"".join(neighbors)}</nav>'
    header_label = tr("Site header" if sidebar else "Main navigation")
    text_align = page.text_align or doc.text_align
    back_to_top = (f'<div class="back-to-top"><a href="#main-content"><span aria-hidden="true">↑</span>{tr("Back to top")}</a></div>'
                   if doc.back_to_top else "")
    return f"""<!doctype html>
<html lang="{escape(doc.language, quote=True)}" data-theme="{doc.theme}" data-theme-key="{escape(doc.title, quote=True)}"{runtime_attr}><head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1">
<title>{escape(page_title(doc, page))}</title>{head_metadata}{favicon}{head_script}<style>{theme_css(doc.color)}{CSS}</style></head>
<body><a class="skip-link" href="#main-content">{tr("Skip to content")}</a><header><nav aria-label="{header_label}"><a class="brand" href="{escape(page_url(page.path, "/"), quote=True)}">{brand_icon}{escape(doc.title)}</a>{top_links}{nav_tools}</nav></header>
<div class="{layout}">{side_links}<main id="main-content" tabindex="-1" data-text-align="{text_align}" data-section-style="{page.section_style}" data-density="{page.density}">{item.with_index()}{pagination}{back_to_top}</main>{toc}</div><footer>{footer}</footer>
{runtime_scripts}</body></html>"""


def render_site(doc: Document, namespace: Mapping, *, validate_data: bool = True) -> list[tuple[str, str]]:
    """Render each page once, then add a shared cross-page search index."""
    if validate_data:
        data_files(doc, namespace)
    rendered = [render_content(doc, page, namespace) for page in doc.pages]
    entries = [entry for item in rendered if item.page.searchable
               for entry in search_entries(item.page.path, item.page.title, item.content)] if doc.runtime == "interactive" else []
    return [(item.page.path.strip("/"), render_page(doc, item, entries)) for item in rendered]


def render(doc: Document, page: Page, namespace: Mapping) -> str:
    """Render a page with the full document search index."""
    return dict(render_site(doc, namespace))[page.path.strip("/")]
