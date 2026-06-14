# Dead Island 1 DE — Personal ID Checker

Script Python para rastrear quais Personal IDs (coletáveis) já foram coletados no save de Dead Island 1 Definitive Edition.

## Arquivo principal

`check_personalids.py` — lê o save, filtra os Personal IDs e exibe coletados/faltando por área do mapa.

## Como usar

```
python check_personalids.py
```

Rodar **após fechar o jogo** (o save só é gravado ao fechar).

## Caminho do save

```
D:\Steam\userdata\339409991\383150\remote\out\save\save_0.sav
```

O save é um arquivo **gzip**. Ao descomprimir, o conteúdo é binário.

## Como o script funciona

- Procura o marcador `09 00 00 00` no binário descomprimido (região ~0x1000–0x2000)
- Os 4 bytes seguintes ao marcador são o início da tabela de coletáveis
- Cada entrada é um `uint32` little-endian = CollectableId de um item coletado
- A tabela termina quando aparecem dois bytes ASCII lowercase seguidos
- **Personal IDs** têm CollectableId entre 22 e 121 (100 cartões no total)
- Conversão: `numero_ingame = CollectableId - 21` (jogo exibe #1 a #100)

## Mapeamento de áreas

| Área | Cartões in-game |
|---|---|
| Ilha Resort (Act 1) | #1–#25 |
| Estacionamento | #26–#30 |
| Cidade (Act 2) | #31–#45 |
| Esgotos | #46–#48 |
| Prefeitura | #49–#52 |
| Mercado | #53–#54 |
| Delegacia | #55–#57 |
| Prédio Comercial | #58–#60 |
| Montanhas (Act 3a) | #61–#73 |
| Lab/Rio (Act 3b) | #74–#85 |
| Prisão (Act 4) | #86–#100 |

## Contexto

Descoberto via engenharia reversa do save durante sessão com Claude Code. O formato foi validado comparando o resultado do script com o contador in-game (batem exatamente).
