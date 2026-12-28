# AUTONOMIA (usuário, 21/12/2026): "pode ir fazendo, não precisa me perguntar mais, não precisa pedir permissão"
Siga o cronograma de `TOPICOS.md` sem pedir aprovação (inclusive cartoon). Mix: **3D + cartoon; ranking e 2D saíram.**

# FORMATO CARTOON (pedido do usuário em 20/12/2026: "historinha" com personagens fofos de rosto claro)

Personagens 2D chapados num mundo 3D com traço de tinta: `shorts/cartoon/` (Remotion + three.js, base MIT
claude-animated-shorts). Piloto: `src/videos/wobbly/` + `pipeline/episodes/toon_wobbly.py` (a ponte que balançava).

1. **Roteiro:** paradoxo na 1ª frase, ano/lugar/números, 3 a 6 batidas, "You see," + analogia, final irônico. 40 a 50 s.
2. **Tempos:** `python3 episodes/toon_<ep>.py --tempos` gera o `timing.json` que o `story.ts` lê (uma cena por Seg).
3. **Teste:** quadros com `node scripts/stills.mjs <Comp> <prefixo> <f1,f2,...> 0.5` (CHROME = headless shell).
4. **Render:** `CONC=1 node scripts/render.mjs <Comp> <saida.mp4>`, ~1,5 s por quadro (~30 min para 43 s).
   Depois extraia os JPEGs e rode `TOON_PASTA=<pasta> python3 episodes/toon_<ep>.py <saida>` (voz, legendas,
   música e Quark).
5. Os modelos Kenney (`public/bridge/kenney/*.glb`) não estão no checkout: objetos de cena (barracas etc.) devem ser
   procedurais em `world.ts` (ver `gelo/`). Renderize por partes (`render_partes`) e refaça só a parte com problema.
   Gente perto demais da lente: filtre por distância à câmera no `cast.ts` (ver `gelo/cast.ts`).
6. No máximo 1 por dia, no lugar de um dos vídeos do dia. Cada história nova pede cenário e animações próprios: reuse
   o mundo da ponte (rio, cidade, parque) sempre que a história couber nele.

# A PARTIR DE 19/12/2026: 3D STORYTELLING (decisão do usuário em 18/12; vale acima de tudo o que vem abaixo)

O 2D "como é feito" parou de distribuir (mediana 180; o tênis teve 1 view). O usuário pediu: animação 3D, história de
como as coisas funcionam, copiando do nosso jeito o que está bombando, meta de **mais de 1.000 views por vídeo**.

1. **Mix diário:** 2 vídeos 3D (`pipeline/tres.py` + cena em `pipeline/cenas3d/`) + 1 ranking ou quiz. Fila e ângulos
   em `TOPICOS.md` (agenda 19–25/12). Antes de escolher, meça a fila com `pesquisa.py` e prefira o que passa de 100 mil.
2. **Referência do formato:** `pipeline/episodes/tres_porta.py` + `cenas3d/porta.js` (porta do avião). Estrutura:
   - gancho em pergunta ("What happens if…" / "How do they…") com plano aberto cinematográfico que fecha no detalhe;
   - 4 atos curtos, um fato por ato, câmera se movendo sempre;
   - 1 número grande em contador 2D (toneladas, km/h);
   - 1 corte/diagrama 2D quando o mecanismo está escondido;
   - final com virada ("só no chão ela abre") + pergunta do Quark.
3. **Enquadramento:**
   - o objeto principal fica entre o cabeçalho e as legendas (y de 600 a 1.100);
   - degradê escuro no topo (`topo_escuro`) para o cabeçalho ler sobre céu claro;
   - cartões 2D acima do objeto (y de 420 a 700);
   - confira os quadros com `teste3d.py` e a zona segura antes de publicar.
3b. **Retenção (revisão de 27/12):** o maior vazamento dos 3D era aos 5–6 s, no corte do gancho para o 2º plano.
   Gancho de ≤ 4–5 s e **câmera contínua** (keyframes relativos ao objeto, sem corte seco nos primeiros 8 s); o plano
   mais forte entra entre 4 e 7 s. Referências: `episodes/tres_diferencial.py` (um plano só) e `tres_helivoo.py`.
3c. **Virada no título e no gancho (28/12):** os campeões contam algo que contraria o senso comum ("para virar à direita
   você esterça à esquerda", 931). "How Does X Work?" puro fica em 36–265. Escreva a virada antes do roteiro.
3d. **Código:** use `pipeline/plano.py` (`Plano`, `camera`, `ease`) e, nas cenas, `A.reflexos` e `A.brilho`.
   Referências: `episodes/tres_reator.py`, `tres_tremcone.py`, `tres_bola.py`.
4. **Título:** "What Happens If …? (3D)" ou "How Do They Build …? (3D)", com emoji. Duração de 20 a 28 s.
5. **Tempo:** cada 3D renderiza em cerca de 2,5 min (SwiftShader). Para refazer só a parte 2D:
   `TRES_PASTA=/tmp/tres_xxxx python3 episodes/<ep>.py <saída>`.

# PADRÃO "CAPRICHADO" (pedido do usuário em 23/11/2026: qualidade das animações e gatilhos de atenção)

Vale para todo vídeo a partir de 24/11. Referência completa: `pipeline/episodes/story_aco.py` (aço).
Dados que motivaram: os storytellings com abertura lenta foram assistidos só 15–21 % (saída em 6–7 s); o LEGO,
com movimento desde o 1º quadro, voltou à faixa de ~900 views.

**Ferramentas:**
- `core.render` já aplica sozinho: transição em "soco" (zoom + flash + swish) em cada cena, câmera viva (aproximação
  lenta), cabeçalho com mola, e toca os sons que o desenho dispara (`core.evento_som`).
- `pipeline/anim.py`: `fundo_vivo` (gradiente + bokeh + vinheta), `esfera`, `cilindro`, `bloco_3d`, `sombra_chao`,
  `brilho`, `faiscas`, `estouro`, `confete`, `fumaca`, `bolhas`, `anel_destaque`, `seta`, `contador`, `texto_pop`,
  `tremor`. Cada um recebe `t` desde que começa e já toca o som certo (pop, tique, thud, swish).
- `pipeline/previa.py <episodio> seg:t …` gera a folha de prévia com os mesmos efeitos do vídeo final.

**Checklist de cada vídeo (conferir na prévia antes do render):**
1. **Quadro 0 em movimento** e com um número ou objeto marcante (ex.: contador "1,600 °C" correndo). Nada de cena
   parada esperando a voz.
2. **Gancho = fato-choque + promessa** em 2 frases curtas na mesma cena ("This river is hotter than lava. And soon
   it'll be part of a car."). A 2ª frase revela algo novo na tela (pop + anel).
3. **Uma batida visual a cada 2–3 s:** objeto entrando com mola, anel/seta no detalhe que a voz cita, contador,
   tremor num impacto, troca de cena. Divida a narração em frases (`Seg([...])`) e sincronize com `s.mark(i)`.
4. **Números viram momento:** `contador` grande (com tique e pop), nunca só texto parado numa caixa.
5. **Acabamento:** objetos com volume (`esfera`, `cilindro`, `bloco_3d`), `sombra_chao` sob tudo que pousa,
   `brilho` em fontes de luz, fundo com `fundo_vivo`. Proibido retângulo chapado como objeto principal.
6. **Pouco texto na tela:** a legenda já carrega a fala; use palavras gigantes (`texto_pop`) só para a ideia-chave.
7. **Final com recompensa** (número grande, revelação, confete) e depois a pergunta do Quark (≤ 9 palavras).
8. 25–40 s; trilha pelo tom (`core.MUSICA`); fatos conferidos na docstring.
9. Prefira temas de objeto conhecido/divertido com procura alta ("how X is made"), que foi o que funcionou.
10. **Retenção (medida em 29/11):** todos perdiam 20–35 pts entre 4 e 7 s. Agora: vídeos de ~20–28 s, cena 1 com
    no máximo ~3,5 s, payoff do gancho antes de 4 s, e a cena 2 abre com nova revelação visual, não com contexto.
11. Evite: história/desastre, "what if" com o Quark e química/perigo (fósforo, sabão) — renderam pouco em nov/2026.

# A PARTIR DE 20/11/2026: STORYTELLING ANIMADO (decisão do usuário em 20/11; GTA 6 pausado)

Os cortes de GTA 6 estão **pausados** (`GTA6.md` fica só como referência). O canal volta às animações, agora com
foco em **storytelling**: histórias curtas, com gancho forte, que expliquem bem as coisas.

1. **Temas variados:** história do mundo (ex.: Titanic), atualidades, como as coisas funcionam, como as coisas são
   construídas (ex.: Burj Khalifa, arranha-céus, pontes), além dos formatos que já funcionam (what if 3D, Quark,
   ilusões, tamanho, espaço). Escolha pelo que está bombando: `pesquisa.py` com variações de "how was … built",
   "how it's made", "what happened to", "why did … ", "history explained" e o assunto do momento.
2. **Arco de história** em todo vídeo: gancho (fato surpreendente ou promessa, 2 frases na mesma cena) → contexto →
   problema/conflito → a virada (o "como" ou o "porquê") → desfecho → pergunta. Frases curtas, números concretos.
3. **Animação caprichada**, 2D (cairo, `episodes/story_*.py`) ou 3D (`tres.py`): toda cena se mexe, caixas de
   informação longe do título e das legendas; confira frames com a prévia e a zona segura antes de publicar.
4. **Voz e música:** a voz é `am_puck` (1.05), escolhida pelo usuário. A música varia **de acordo com o tom do vídeo**:
   todo episódio define `core.MUSICA` com o tom ou o estilo (`core.TONS`): curioso/explicativo → `lofi`;
   história/drama → `cinema`; ranking/lista → `pop`; perigo/desastre → `suspense`; estranho/espaço → `misterio`;
   construção/conquista → `epico`; Quark/engraçado → `alegre`. Varie entre os vídeos do mesmo dia.
5. Fatos sempre conferidos e listados na docstring do episódio. Nada de vídeo de terceiros.
6. **3 vídeos por dia** (confirmado pelo usuário em 20/11), nos horários livres de `upload.py --free-slots`.

---

# Rotina diária de produção (instruções para a sessão agendada)

Leia `shorts/PLANO.md` (documento-mestre: nicho, marca, catálogo de formatos, regras de qualidade, métricas e decisões), `shorts/TOPICOS.md` e `shorts/ESTRATEGIA.md` antes de começar. As regras de monetização dele valem acima de tudo: na dúvida, produza menos vídeos, nunca um vídeo que as viole.

## 0. Preparação

- Container novo (sem `~/.cache/kokoro`)? Reinstale: `pip install --break-system-packages pycairo numpy soundfile kokoro-onnx Pillow` e `uv tool install graphifyy`; o modelo de voz baixa sozinho do GitHub na 1ª prévia.

- Trabalhe na branch `claude/focused-einstein-6l079f` (`git fetch origin claude/focused-einstein-6l079f && git checkout claude/focused-einstein-6l079f`) e faça push só nela.
- Credenciais (variáveis de ambiente): `YT_CLIENT_ID`, `YT_CLIENT_SECRET`, `YT_REFRESH_TOKEN` (escopos `youtube.upload` + `youtube.readonly`), Opcional: `PIXABAY_API_KEY` para cenas reais (a Pexels suspendeu novas chaves). A rede do ambiente bloqueia Pexels, Pixabay, ElevenLabs, OpenAI e Hugging Face, a menos que o usuário libere o domínio. GitHub, PyPI, npm e googleapis funcionam.
- Todo o visual é gerado por código. Cenas reais do Pixabay só entram se `PIXABAY_API_KEY` existir e pixabay.com responder, e no máximo 1 vídeo por dia.

## 1. Pendências

Para cada `shorts/lote-*/` cujo `videos.json` tenha arquivo que ainda não está no `uploaded.json`, rode `python3 shorts/upload.py <lote>`. Compare `videos.json` com `uploaded.json`, não a pasta: os `.mp4` ficam fora do git e somem quando o container é trocado (25/11). O script coloca no próximo horário de pico livre os vídeos sem data ou com data já passada.

## 2. Pipeline

O código de produção fica em `shorts/pipeline/`. Se ainda não existir (primeira execução), construa-o e faça commit:

- **Roteiro → cenas → voz → legendas → render** em 1080×1920, 30 fps, 20–60 s, H.264 + AAC, volume em −14 LUFS, arquivo < 40 MB.
- **Estilo:** cabeçalho no topo, legenda palavra por palavra, voz animada em inglês, layout dentro da área segura dos Shorts (`core.AREA` e `core.LEGENDA_Y`; não use coordenadas fixas fora de `AREA`). Os formatos e as receitas estão no `PLANO.md`, seção 3, com um episódio de referência para cada um.
- **Visual 100% original por código** (numpy/Pillow/matplotlib/cairo + ffmpeg, ou Remotion local; Chromium está instalado). Monte módulos reaproveitáveis para os tópicos de `TOPICOS.md`: mapas e linhas do tempo (história, países; use dados geográficos abertos de pacotes do PyPI, como `geopandas`/Natural Earth, ou do GitHub), ilusões de ótica, simulações de física e de espaço (integração numérica de verdade), comparação de tamanho, Terra e natureza (vulcões, placas, ondas, clima), satisfying (`satisfying.py`; nos quizzes de enchimento use `satisfying.capacidade`) e gráficos de dados. Sempre dentro do nicho do `PLANO.md`.
- Os **formatos** do dia: ranking (#5 → #1, com o conflito no #2), "what if / why" contado pelo mascote Quark, interativo (quiz com uma rodada pegadinha) e 3D "como funciona".
- **Todo vídeo termina com `personagem.seg_pergunta(fala, título, fundo=…)`**: o Quark entra, acena e faz a pergunta final. É a assinatura do canal.
- **Mascote Quark** (`pipeline/personagem.py`, desde 02/11/2026). Feijão amarelo com óculos de laboratório; `quark(ctx, x, y_pés, altura, Pose(...), t)` com expressões neutro, feliz, rindo, surpreso, medo, pensando, bravo, tonto e determinado. Também tem braços, caminhada/corrida, pulo, squash, capacete e suor. A boca segue a voz: `Pose(boca=boca_da_voz(seg, t))`. Referência: `pipeline/episodes/quark_jupiter.py`.
  - O Quark narra em 1ª pessoa ("What if I jumped into Jupiter?"), e o título usa "you".
  - Arco de conflito: gancho → subida → conflito → prova/fato real → virada → recompensa → pergunta final.
  - 25–35 s, com cenas cheias de movimento desde o 1º quadro.
  - Quark grande (≥ 440 px de altura), com os pés até ~1260 px (acima da legenda) e a cabeça abaixo de ~440 px (abaixo do cabeçalho).
  - Ele nunca morre nem se machuca de verdade: o perigo vira humor e ele escapa.
  - Fatos com números conferidos (docstring do episódio).
- **Formato 3D "how it works"** (incluído a pedido do usuário em 30/10/2026; em alta no Brasil e nos EUA, mediana de ~113 mil em "how it works 3d animation"): um objeto em 3D de verdade (three.js renderizado no Chromium headless, `pipeline/tres.py` + uma cena em `pipeline/cenas3d/`), com física/cinemática real calculada no Python, câmera girando devagar e cada etapa narrada sincronizada com o movimento. Referência: `pipeline/episodes/tres_motor.py` (motor de 4 tempos). Tem dia fixo na agenda (quinta). Pode entrar em mais 1 dia da semana cujo tópico tenha um mecanismo para mostrar (relógio, eclusa, catapulta, olho humano, foguete, vulcão…). Ideia de abertura aprendida (referência "Claude Motion", 30/10): o objeto nasce como blueprint (linhas brancas sobre fundo azul-petróleo, cotas), ganha material e acende/liga. Escreva a cena como especificação: estilo com cores em hex + linha do tempo em segundos. Enquadramento: o objeto inteiro entre o cabeçalho (~20 % do topo) e as legendas (~75 %); confira com quadros de teste (`Filme.renderizar(..., tempos=[...])`) antes do render completo (~4 min).
- **3D cinematográfico** (vídeo B do dia, desde 31/10/2026). Referências: `episodes/tres_turbina.py` + `cenas3d/turbina.js` e `episodes/tres_batida.py` + `cenas3d/batida.js`.
  - **Tema:** o próximo da fila em `TOPICOS.md` que ainda não foi feito. Se der, meça antes com `python3 shorts/pesquisa.py "<busca>"`.
  - **Roteiro em planos:**
    1. abertura no cenário real, com movimento (0–4 s);
    2. a câmera voa até o objeto;
    3. o mecanismo por dentro, em 3 a 4 etapas, cada uma com cabeçalho e destaque (corte com clipping, câmera lenta com cronômetro do tempo real, ou raio-x com material translúcido);
    4. a câmera recua (fato-síntese);
    5. `seg_pergunta` com `fundo=lambda ctx, t, s: FILME.quadro(ctx, s.t0 + t)`.
  - **Cenário:** use `cenas3d/ambiente.js` (céu com sol, nuvens, grama, estrada, árvores, morros) e só modele o objeto principal. A física e as câmeras são calculadas no Python (a função `estado(t, segs)`), e a cena JS só posa.
  - **Conferência:** enquadre com `python3 shorts/pipeline/teste3d.py <episodio> <s> <s> ...` (cerca de 1 min, folha de contato com a zona segura) antes do render completo (15–20 min; rode em segundo plano). Para refazer só legenda e títulos sem renderizar o 3D de novo: `TRES_PASTA=/tmp/tres_xxxx python3 episodes/<ep>.py <saída>`.
  - **Câmera:** nunca atravessa objetos e não aponta para o sol. O objeto principal ocupa a faixa entre 440 e 1270 px.
  - Se o 3D não ficar bom a tempo, publique outro formato no lugar e registre no relatório. Nunca publique um 3D mal enquadrado.
- **Voz:** Kokoro, TTS gratuito e de boa qualidade que roda offline. `pip install kokoro-onnx soundfile` e baixe do GitHub `https://github.com/thewh1teagle/kokoro-onnx/releases/download/model-files-v1.0/kokoro-v1.0.onnx` e `voices-v1.0.bin` (o Hugging Face está bloqueado). Voz animada em inglês americano, como `am_michael` ou `af_heart`; use sempre a mesma no canal. Cache dos modelos em `~/.cache/kokoro` (fora do Git).
- **Música:** sintetizada pelo próprio pipeline ou nenhuma. Nunca use música baixada.

## 3. Tendências

Use um access token (`upload.py` tem `access_token`) e `search.list` com `type=video`, `videoDuration=short`, `publishedAfter` = 7 dias atrás, `order=viewCount`, `relevanceLanguage=en`, `regionCode=US`, `maxResults=25`, seguido de `videos.list?part=statistics,snippet` nos resultados. Compare tópicos pela **mediana** de views e descarte resultados fora do tema, infantis ou em outra língua.

- **Todo dia:** 1 a 3 buscas dentro do tópico de amanhã (veja a agenda em `TOPICOS.md`), para achar subtemas e formatos que estão subindo agora.
- **Todo domingo:** meça de novo os tópicos do nicho em `TOPICOS.md` e mais até 5 candidatos novos **dentro do nicho** que tenham aparecido nas buscas da semana. Reordene o top 10, refaça a agenda da semana seguinte e atualize a data no topo do arquivo.
- **Troca no meio da semana:** se o tópico de amanhã caiu para menos da metade da mediana anterior e uma reserva está bem acima, use a reserva e atualize a agenda.
- **Desempenho do próprio canal:** rode `python3 shorts/metricas.py` e cole a saída em `tendencias/AAAA-MM-DD.md`. Ela traz views, engajamento, duração média, % assistida (YouTube Analytics, atrasa 2–3 dias) e o resumo por formato e por tópico, e marca os vídeos "presos na amostra". Use o resumo para decidir (regras no `PLANO.md`, seção 6). Depois de 2 semanas de dados, a média do canal vale metade da nota de cada tópico. Se o Analytics der 403, siga com as estatísticas públicas e avise no relatório.
- **Todo domingo:** `python3 shorts/metricas.py --retencao` também. Anote em `tendencias/` o vazamento mais comum da semana (início, meio ou fim) e a correção que vai entrar nos próximos roteiros.
- **Domingo 08/11:** `python3 shorts/metricas.py --desde 2026-11-02 --ate 2026-11-08` vs `--desde 2026-10-27 --ate 2026-11-01`. Escreva a comparação do teste de 2 por dia e recomende ao usuário (manter 2, voltar para 3 ou testar 1). Ele decide.
- vidIQ (se as ferramentas existirem): no máximo 1 chamada por dia, e só se `vidiq_balance` ≥ 5.
- Salve um resumo em `shorts/tendencias/AAAA-MM-DD.md`.

## 4. Escolha dos vídeos de amanhã

- **Quantos:** rode `python3 shorts/upload.py --free-slots <data de amanhã>` e produza exatamente esse número de vídeos (no máximo 3). Assim nada se acumula para os dias seguintes.
- **Tópico:** o de amanhã na agenda de `TOPICOS.md`, com os formatos que ela indica para o dia (no teste de 02 a 08/11: Quark + ranking/interativo/3D), cada um com um subtema diferente. Sempre dentro do nicho "ciência visual e simulações satisfatórias".
- Consulte `shorts/historico.md` (crie se não existir): nenhum subtema repetido em 30 dias, nem padrão de título em dias seguidos. Respeite os "Cuidados por tópico" de `TOPICOS.md`.
- Inspire-se no que está subindo, mas faça a sua versão original. Nunca copie o vídeo de outro canal.
- Aplique `shorts/ESTRATEGIA.md` (aprendido em 31/10/2026):
  - nas buscas, calcule `comentários/views` e use o tema dos outliers;
  - roteiro com arco de conflito (gancho → subida → conflito → virada → recompensa), não linear;
  - movimento já no 1º quadro;
  - what if/why e ranking com 25–35 s;
  - as 3–4 primeiras palavras do título dizem o tema;
  - descrição com 1 frase-resumo + 5–6 palavras-chave separadas por vírgula;
  - `#shorts` + 2–3 hashtags;
  - pergunta final que convida a discordar, sem nunca distorcer os fatos.

## 5. Produção e conferência (obrigatório para cada vídeo)

- `ffprobe`: 1080×1920, duração dentro do alvo do formato (`PLANO.md`, seção 3; nunca acima de 60 s), faixa de áudio presente.
- Área segura: em 2 quadros com texto, rode `python3 anuncios/zonas.py --conferir <vídeo> --em <s> --zona shorts` e confira que título, legenda e números ficam dentro do retângulo verde.
- O 1º quadro já tem movimento, e o último segmento é o `seg_pergunta` do Quark.
- Extraia ~6 quadros (`ffmpeg -vf fps=…`) e **olhe as imagens**: texto cortado ou ilegível, tela preta, cena que não bate com o item narrado, marca d'água de terceiros.
- Fatos do roteiro (números, temperaturas) precisam estar corretos.
- Reprovou e não deu para consertar? Não publique o vídeo. Registre o motivo no relatório.

## 6. Publicação

- Crie `shorts/lote-AAAA-MM-DD/videos.json` no mesmo formato do lote 01: title ≤ 100 caracteres, **descrição curta** (1 frase-resumo, a lista do ranking se houver, 1 pergunta para comentários, 1 linha com 5–6 palavras-chave separadas por vírgula, "Animation: Fun Stuff · Voiceover: AI voice." e `#shorts` + 2–3 hashtags; sem lista de links; se usar cenas de banco de imagens, só 1 linha "Footage: Pixabay (free license)"), tags, `publishAt` = os horários que o `--free-slots` devolveu, um por vídeo, `containsSyntheticMedia` correto.
- Rode `python3 shorts/upload.py shorts/lote-AAAA-MM-DD`.
- Adicione em `shorts/historico.md` a data, o tópico, o subtema e o formato de cada vídeo.
- **Commit:** só o que é leve (`videos.json`, `uploaded.json`, roteiros, tendências, histórico, pipeline). Os `.mp4` estão no `.gitignore`. Se o upload não aconteceu, adicione-os com `git add -f` para a próxima execução enviar. Faça push para `claude/focused-einstein-6l079f`.

## 7. Relatório final (curto, em português)

**Notificação no celular (obrigatório, o usuário pediu):** carregue a ferramenta `PushNotification` com `ToolSearch` (`select:PushNotification`) e envie um resumo de 1 a 2 linhas, por exemplo: "Fun Stuff: 3 Shorts agendados para amanhã (tópico: Espaço) · 13h, 16h, 20h. Tudo certo." Em caso de falha, a notificação diz o que falhou. Se a ferramenta não existir, registre isso no relatório.

Liste os vídeos agendados (título, horário em Brasília, link), o tópico do dia e por quê, mudanças no top 10 (se houve), como foram os vídeos anteriores e qualquer falha.
