# Rotina diária: post do mercado automotivo no Instagram da Prosperità Collection

Esta é a instrução que a tarefa agendada segue todo dia. Ela roda sem ninguém
revisando antes de publicar, então **a regra número 1 é não publicar nada que
não esteja confirmado**. Na dúvida, troque a notícia por uma dica útil (passo 3).

O público é quem compra, vende ou troca carro no **ABC Paulista** (Santo André,
São Bernardo, São Caetano, Diadema, Mauá, Ribeirão Pires, Rio Grande da Serra)
e em São Paulo. A loja é a **Prosperità Collection** (até 09/12/2026 se chamava Prosperità Collection),
que vende seminovos. Use sempre o nome novo; nunca escreva "Auto Prosperità".

## 0. Preparar

- Trabalhe na raiz do repositório. Se a pasta `automacao/` não existir, rode
  `git fetch origin claude/free-flow-carousel-abc-b5cgqo && git checkout FETCH_HEAD -- automacao`.
- Data de hoje no horário de Brasília: `TZ=America/Sao_Paulo date +%F` (pasta)
  e `TZ=America/Sao_Paulo date +%d/%m` (vai no slide).
- Rode `python3 automacao/publish.py --check`. Se der erro de chave ou de
  permissão, **pare**: não monte o post e termine contando o erro exato (a
  notificação avisa o dono da loja).
- Rode `python3 automacao/publish.py --recentes` e anote os assuntos dos
  últimos 30 dias. **Não repita assunto** já postado nesse período, a não ser
  que haja um fato novo importante (e diga no post que é atualização).

## 1. Pesquisar (WebSearch, em português)

Procure notícias das **últimas 48 horas** sobre o mercado automotivo no Brasil.
Faça várias buscas no mesmo turno, em modo `standard`; use `extended` se vier
pouco ou desatualizado. Temas, em ordem de preferência:

1. Algo que afete o bolso de quem compra/vende carro: juros e financiamento,
   preço de seminovos e usados, tabela FIPE, IPVA, licenciamento, seguro,
   combustível, impostos (IPI etc.).
2. Números do setor: emplacamentos e vendas (Fenabrave), produção (Anfavea),
   vendas de seminovos/usados.
3. Regras de trânsito e documentação: CNH, multas, Detran-SP, pedágios
   (rodovias do ABC: Anchieta, Imigrantes, Rodoanel), transferência de veículo.
4. Lançamentos e recalls de modelos populares no Brasil.
5. Notícias do ABC ligadas a carro e trânsito.

### Regras de confiança (obrigatórias)

- Cada número, data, valor ou regra do post precisa aparecer em **pelo menos
  duas fontes independentes**, ou numa fonte oficial (governo, Detran, Senatran,
  Banco Central, Fenabrave, Anfavea, Fipe, concessionária da rodovia, fabricante
  em caso de recall). Se duas fontes discordam, use a oficial ou deixe o número
  de fora.
- Só fatos já acontecidos ou anunciados oficialmente. Nada de boato,
  "pode acontecer", vazamento ou previsão de preço.
- Proibido: política partidária, falar mal de marca, loja ou pessoa,
  citar concorrentes, prometer preço/condição da Prosperità Collection, conselho
  financeiro taxativo ("compre agora!"), dados pessoais de qualquer pessoa.
- Não copie texto das matérias: reescreva com suas palavras, curto e direto.
- Não use fotos nem logos de marcas ou de terceiros: o post é só tipografia,
  no modelo da loja.

## 2. Escrever o post

Crie `automacao/posts/AAAA-MM-DD/` com três arquivos:

### `post.json` (5 a 7 slides; o último é sempre `{"tipo":"cta"}`)

```json
{"data":"04/12","chip":"Mercado automotivo","slides":[
  {"tipo":"capa","kicker":"Tema curto","titulo":"Manchete com *destaque*","sub":"Gancho: por que *você* precisa saber"},
  {"tipo":"numero","kicker":"...","prefixo":"R$","valor":"20,30","unidade":"%","rotulo":"legenda do número","texto":"Explicação com **negrito**.","fonte":"Fenabrave"},
  {"tipo":"texto","kicker":"...","titulo":"Frase forte com *destaque*","texto":"Parágrafo curto."},
  {"tipo":"cards","kicker":"...","titulo":"...","itens":[{"titulo":"...","texto":"..."}]},
  {"tipo":"lista","kicker":"E pra você?","titulo":"O que *muda*","itens":["...","..."]},
  {"tipo":"cta"}
]}
```

- Tipos: `capa` (sempre o 1º), `numero`, `texto`, `cards` (2 a 4 itens),
  `lista` (3 a 5 itens), `cta`. No slide de dica, use `"kicker":"Dica Prosperità Collection"`. `alerta: true` deixa o slide vermelho (use só
  para multa, golpe, recall). `prefixo`, `unidade`, `rotulo`, `fonte` e `chip`
  são opcionais.
- `*texto*` = destaque amarelo; `**texto**` = negrito.
- Capa: manchete de até ~8 palavras, que dê vontade de arrastar. Sempre um
  slide "E pra você?" dizendo o que muda na vida de quem tem ou quer carro.
- Ponha `"fonte"` nos slides com número (nome do veículo/órgão, sem link).
- Português do Brasil, tom de conversa, frases curtas.

### `legenda.txt`

Gancho na 1ª linha (com 1 emoji) → 3 a 5 linhas com os fatos principais (um
emoji por linha) → frase "o que muda pra você" → chamada: salvar, enviar pra
um amigo e seguir a **@prosperita.collection** (com ponto) → uma pergunta para
comentários → linha `Fontes: ...` (nomes, sem links) → 10 a 15 hashtags
(sempre #ABCPaulista #ProsperitàCollection + do tema). Máximo 2.200 caracteres.
Não marque nenhum outro perfil.

### `fontes.md`

Lista das URLs usadas, cada uma com o fato que ela confirma.

## 3. Sem notícia confiável? Faça uma DICA DO DIA

Se nada passar nas regras de confiança, faça um post de dica útil e atemporal
(ex.: como avaliar um seminovo, documentos para transferir um carro, como
calcular o custo total de um financiamento, cuidados ao vender o carro pela
internet). Use `"selo":"DICA DO DIA"` na capa e `"chip":"Dica do dia"`.
Também sem números que você não possa confirmar.

## 4. Gerar e conferir as imagens

- `node automacao/render.js automacao/posts/AAAA-MM-DD/post.json`
- Saída com código 2 = texto não coube: encurte os slides apontados e rode de novo.
- Monte uma grade com os slides (PIL) e **olhe a imagem**: texto cortado,
  sobreposto, palavra errada, acento faltando → corrija e gere de novo.
- Releia legenda e slides contra `fontes.md`: todo número confere?

## 5. Publicar

- `python3 automacao/publish.py automacao/posts/AAAA-MM-DD`
- Ele recusa publicar duas vezes a mesma pasta. Não rode de novo depois de
  um "PUBLICADO".
- Se der erro da API, **não tente de outro jeito**: termine contando o erro.

## 6. Terminar

Responda com: link do post publicado (ou o erro), o assunto, as fontes e os
arquivos gerados. Não faça commit nem push. Não mude nada fora de
`automacao/posts/`.
