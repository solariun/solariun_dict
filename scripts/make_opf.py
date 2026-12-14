import json
import sys

import os
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DATA = os.environ.get("SOLARIUN_DATA", os.path.join(ROOT, "data"))
WORK = os.environ.get("SOLARIUN_WORK", os.path.join(ROOT, "work"))
BUILD = os.environ.get("SOLARIUN_BUILD", os.path.join(ROOT, "build"))
VERSION = "2.0"
TITLE = f"Solariun Dictionary v{VERSION} (English → Português BR)"
UID = "solariun-dictionary-en-ptbr-2026"
DATE = "2026-12-14"

stats = json.load(open(f"{WORK}/build_stats.json"))
files = json.load(open(f"{WORK}/content_files.json"))

FRONT = f"""<?xml version="1.0" encoding="utf-8"?>
<html xmlns:idx="https://kindlegen.s3.amazonaws.com/AmazonKindlePublishingGuidelines.pdf"
xmlns:mbp="https://kindlegen.s3.amazonaws.com/AmazonKindlePublishingGuidelines.pdf">
<head><meta http-equiv="Content-Type" content="text/html; charset=utf-8"/>
<title>Solariun Dictionary</title></head>
<body>
<h1>Solariun Dictionary</h1>
<p><i>English → Português (Brasil)</i> · versão {VERSION}</p>
<p>{stats['entries']:,} verbetes · {stats['inflections']:,} formas flexionadas indexadas.</p>
<p>Cada verbete traz: pronúncia americana e britânica (IPA), como um falante de português deve
pronunciar (<b>Fale:</b>), traduções rápidas (<b>PT:</b>), todos os sentidos do WordNet com a
tradução de cada sentido, exemplos, sinônimos e as demais traduções conhecidas.</p>
<p><b>Legenda:</b> → traduções do sentido · ≈ sinônimos em inglês · <i>“…”</i> exemplo de uso ·
<b>†</b> definição em português traduzida automaticamente (OPUS-MT) · <i>Fale:</i> pronúncia para
falantes de português, sílaba tônica em MAIÚSCULAS.</p>
<mbp:pagebreak/>
<h2>Como ler o “Fale:”</h2>
<p>A sílaba tônica vem em MAIÚSCULAS: <b>WÓ-târ</b> (water), <b>kâm-PYUU-târ</b> (computer).
Palavras de uma sílaba ficam em minúsculas: <b>think</b>, <b>chiip</b> (sheep).</p>
<table>
<tr><th>Escrita</th><th>Som</th><th>Exemplo</th></tr>
<tr><td><b>ii</b></td><td>“i” longo, sorriso tenso</td><td>sheep = chiip</td></tr>
<tr><td><b>i</b></td><td>“i” curto e relaxado, quase “ê”</td><td>ship = chip</td></tr>
<tr><td><b>é</b></td><td>“é” de “pé”</td><td>bed = béd</td></tr>
<tr><td><b>æ</b></td><td>entre “é” e “á”, boca bem aberta</td><td>bad = bæd</td></tr>
<tr><td><b>â</b></td><td>“a” fechado e curto, como em “cama”</td><td>cup = kâp, about = â-BAUT</td></tr>
<tr><td><b>á</b></td><td>“a” aberto, do fundo da boca</td><td>father = FÁ-dhâr</td></tr>
<tr><td><b>ó</b></td><td>“ó” de “avó”</td><td>saw = só</td></tr>
<tr><td><b>u</b> / <b>uu</b></td><td>“u” curto / “u” longo</td><td>book = buk, food = fuud</td></tr>
<tr><td><b>âr</b></td><td>vogal neutra + r retroflexo</td><td>bird = bârd, water = WÓ-târ</td></tr>
<tr><td><b>êi, ai, ói, au, ôu</b></td><td>ditongos, sempre os dois sons</td><td>day = dêi, go = gôu</td></tr>
<tr><td><b>th</b></td><td>língua entre os dentes, sopro sem voz</td><td>think = think</td></tr>
<tr><td><b>dh</b></td><td>língua entre os dentes, com voz</td><td>the = dhâ</td></tr>
<tr><td><b>r</b></td><td>“r” caipira (porta, carta); nunca o “r” de “rato”</td><td>red = réd</td></tr>
<tr><td><b>rr</b></td><td>o “r” de “rato” (som de h aspirado)</td><td>house = rraus</td></tr>
<tr><td><b>ch / j</b></td><td>“ch” de “chá” / “j” de “já”</td><td>she = chii, measure = MÉ-jâr</td></tr>
<tr><td><b>tch / dj</b></td><td>“tch” de “tchau” / “dj” de “Djavan”</td><td>church = tchârtch, judge = djâdj</td></tr>
<tr><td><b>w / y</b></td><td>“u” e “i” rápidos, semivogais</td><td>water = WÓ-târ, yes = yés</td></tr>
<tr><td><b>ng</b></td><td>som nasal no fundo, sem soltar o “g”</td><td>sing = sing</td></tr>
<tr><td><b>ss</b></td><td>sempre “s” surdo (nunca “z”)</td><td>basic = BÊI-ssik</td></tr>
<tr><td><b>z</b></td><td>“z” vibrante</td><td>zoo = zuu</td></tr>
</table>
<h3>Armadilhas clássicas</h3>
<p>• Não acrescente “i” no fim: <b>book</b> é “buk”, não “búqui”.<br/>
• Não ponha “i” antes de s inicial: <b>school</b> é “skuul”, não “isskul”.<br/>
• <b>t</b> e <b>d</b> nunca viram “tchi/dji”: <b>tea</b> é “tii”, não “tchii”.<br/>
• <b>l</b> final é sempre “l” (língua no céu da boca), nunca “u”: <b>feel</b> é “fiil”.<br/>
• <b>m</b> e <b>n</b> finais se pronunciam fechando a boca/língua, sem nasalizar a vogal.<br/>
• Vogal átona vira “â” curtinho: <b>banana</b> = bâ-NÆ-nâ.</p>
<mbp:pagebreak/>
<h2>Como usar no Kindle</h2>
<p>1. Conecte o Kindle por USB e copie o arquivo <b>.mobi</b> para a pasta
<b>documents/dictionaries</b> (o Send to Kindle não aceita .mobi e perderia o índice de consulta).<br/>
2. Em <b>Configurações → Idioma e dicionários → Dicionários → English</b>, escolha
<b>Solariun Dictionary</b>.<br/>
3. Toque e segure qualquer palavra em um livro em inglês.</p>
<mbp:pagebreak/>
<h2>Fontes e licenças</h2>
<p>• Open English WordNet, edição 2026 — CC BY 4.0 (en-word.net)<br/>
• Wiktionary (inglês e português), extração kaikki.org de outubro de 2026 — CC BY-SA 4.0<br/>
• OpenWordnet-PT — CC BY-SA 4.0; Open Multilingual Wordnet (OMW-PT 2.0)<br/>
• WikDict en-pt — CC BY-SA<br/>
• CMU Pronouncing Dictionary — BSD<br/>
• wordfreq (Robyn Speer) — dados de frequência<br/>
• Verbetes escritos para este dicionário (palavras ausentes de todas as fontes abertas) — CC BY-SA 4.0<br/>
Este dicionário é obra derivada e é distribuído sob CC BY-SA 4.0. Versão {VERSION}, montada em {DATE}.</p>
<mbp:pagebreak/>
</body></html>
"""

CSS = """h1 { font-size: 1.6em; text-align: center; }
h2 { font-size: 1.3em; }
table { border-collapse: collapse; }
td, th { padding: 2px 6px; vertical-align: top; text-align: left; }
"""

with open(f"{BUILD}/front.html", "w", encoding="utf-8") as f:
    f.write(FRONT)
with open(f"{BUILD}/style.css", "w", encoding="utf-8") as f:
    f.write(CSS)

items = ['<item href="cover.jpg" id="cover-image" media-type="image/jpeg"/>',
         '<item href="style.css" id="style" media-type="text/css"/>',
         '<item href="front.html" id="front" media-type="application/xhtml+xml"/>']
spine = ['<itemref idref="front"/>']
for i, name in enumerate(files):
    items.append(f'<item href="{name}" id="c{i:03d}" media-type="application/xhtml+xml"/>')
    spine.append(f'<itemref idref="c{i:03d}"/>')

opf = f"""<?xml version="1.0" encoding="utf-8"?>
<package unique-identifier="uid">
<metadata>
<dc-metadata xmlns:dc="http://purl.org/metadata/dublin_core">
<dc:Title>{TITLE}</dc:Title>
<dc:Language>en</dc:Language>
<dc:Identifier id="uid">{UID}</dc:Identifier>
<dc:Creator>Solariun</dc:Creator>
<dc:Publisher>Solariun</dc:Publisher>
<dc:Date>{DATE}</dc:Date>
<dc:Subject>Dictionaries</dc:Subject>
<dc:Description>English to Brazilian Portuguese dictionary with IPA and Portuguese-speaker pronunciation, version {VERSION}.</dc:Description>
</dc-metadata>
<x-metadata>
<DictionaryInLanguage>en</DictionaryInLanguage>
<DictionaryOutLanguage>pt</DictionaryOutLanguage>
<DefaultLookupIndex>default</DefaultLookupIndex>
<EmbeddedCover>cover.jpg</EmbeddedCover>
</x-metadata>
<meta name="cover" content="cover-image"/>
</metadata>
<manifest>
{chr(10).join(items)}
</manifest>
<spine>
{chr(10).join(spine)}
</spine>
<tours></tours>
<guide>
<reference type="text" title="Front" href="front.html"/>
</guide>
</package>
"""
with open(f"{BUILD}/solariun.opf", "w", encoding="utf-8") as f:
    f.write(opf)
print("opf ok", len(files), "content files")
