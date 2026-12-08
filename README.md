# Detecção e análise de pluma em vídeo

Trabalho de Modelagem Computacional (UNIFESP, Profa. Raquel Lobosco).

Lucas Ribeiro Navarro e Gianlucca Portelo Magnusse Vidotto

A ideia é detectar a pluma de fumaça de uma chaminé em um vídeo de câmera fixa, segmentar, ver como ela muda ao longo do tempo e comparar a direção com o vento do ERA5.

**Apresentação em vídeo (YouTube):** [Assistir à apresentação do projeto (3 min)](https://youtu.be/1C50OBrT-gg)

## Vídeo

Usamos um vídeo do YouTube: https://youtu.be/aYOEZA0dhCg (canal *desert wind*, publicado em 11/01/2021). Ele não está no repositório porque não é nosso. Para baixar:

```bash
yt-dlp -f "bv*[height<=1080]+ba/b" -o "data/raw/fumaca_original.%(ext)s" "https://youtu.be/aYOEZA0dhCg"
```

Pela descrição, a câmera é uma Nikon 5200 com lente Tamron 70-300 mm e o vídeo foi feito na Rússia. Não sabemos a data da filmagem, a cidade nem para onde a câmera apontava. Isso está anotado em `metadata/videos.csv`. O vídeo tem 1920x1080, 35,65 s e a câmera é fixa (o fundo se mexe no máximo 2 px).

## O que tem aqui

- `scripts/`: checar a câmera, tirar os quadros, dividir treino/val/teste, converter as anotações e montar o zip pro Colab
- `notebooks/`: treino do YOLO (02), SAM e atributos (03), análise temporal (04), ERA5 (05) e super-resolução (06). Rodam no Google Colab
- `data/`: rótulos no formato YOLO, anotações exportadas do Roboflow e o `splits.csv`
- `results/`: saídas dos notebooks
- `metadata/`: informações do vídeo

## Como rodar

1. Baixar o vídeo e colocar em `data/raw/`
2. `pip install -r requirements.txt` (precisa do `ffmpeg` também)
3. Rodar os scripts em ordem: `00`, `01` (deve dar 178 quadros), `02` (100 treino, 30 val, 38 teste) e `04` (cria o `pluma_yolo.zip`). Os rótulos já estão em `data/dataset/labels`; o `03` só é preciso se quiser gerar de novo a partir do COCO
4. Mandar o `pluma_yolo.zip` pra pasta `projeto_pluma` do Google Drive
5. Rodar os notebooks no Colab na ordem 02, 03, 04, 05, 06. O 02, 03 e 06 precisam de GPU. O 05 precisa de uma conta no [CDS do Copernicus](https://cds.climate.copernicus.eu) (a chave é pedida na hora)

## Divisão dos dados

Como só temos um vídeo, dividimos por blocos de tempo em vez de sortear quadros, porque quadros vizinhos são quase iguais e o teste ficaria fácil demais. Treino de 0 a 20 s, validação de 21 a 27 s e teste de 28 a 35,6 s, deixando 1 s de folga entre os blocos.

As caixas (uma classe, `pluma`, uma caixa por imagem) foram geradas pela rotulagem automática do Roboflow nas 168 imagens e conferidas visualmente.

## Resultados

**YOLOv8n** (entrada 640, semente 0, sem espelhar a imagem):

| | precisão | revocação | mAP50 | mAP50-95 |
|---|---|---|---|---|
| validação | 0,998 | 1,000 | 1,000 | 0,941 |
| teste | 0,999 | 1,000 | 1,000 | 0,950 |

**SAM:** 168 máscaras, nenhuma reprovada. A pluma é cortada pela borda direita da imagem em todos os quadros, então área, largura e centroide são só da parte visível.

**Análise temporal** (quadros a cada 0,2 s):
- o deslocamento do centroide (Δc) não serve: a direção fica espalhada de -180° a 180° e o módulo tem picos de 440 e 550 px/s
- o fluxo óptico dá uma direção estável, 8,7° ± 13,6° (pra direita e um pouco pra cima). A velocidade (36 ± 51 px/s) varia muito entre os trechos, então só confiamos na direção
- nas colunas fixas (x de 1000 a 1850 px), a linha central sobe 11,7° ± 5,5° e a abertura é 11,3° ± 7,6°. A espessura vai de uns 374 px para uns 550 px

**ERA5** (ponto e data de referência, não são os reais: São Petersburgo, 11/01/2021): vento de 3,2 a 4,4 m/s vindo do sudeste (de 115° a 142°) e temperatura entre -16 °C e -12 °C. Sem saber o azimute da câmera, só dá pra dizer que a pluma ir pra direita é compatível com esse vento se a câmera apontar entre uns 137° e 317° (exemplo às 12h UTC). Não prova nada.

**Super-resolução** (38 quadros de teste, Real-ESRGAN contra ampliação bicúbica):

| | mAP50-95 | IoU da máscara | PSNR | SSIM |
|---|---|---|---|---|
| original | 0,926 | 0,996 | | |
| bicúbica x4 | 0,928 | 0,961 | 24,6 | 0,844 |
| super-res x4 | 0,936 | 0,937 | 20,4 | 0,740 |
| bicúbica x8 | 0,924 | 0,935 | 19,7 | 0,598 |
| super-res x8 | 0,942 | 0,912 | 17,7 | 0,548 |

O YOLO detectou os 38 quadros em todas as versões. A diferença de mAP50-95 é do tamanho do ruído (o original deu 0,926 aqui e 0,950 na avaliação do treino, porque as imagens foram salvas de novo em JPEG). A super-resolução ficou pior que a ampliação simples na máscara e na fidelidade, então neste vídeo ela não ajudou.

## Limitações

- É uma cena só, da mesma câmera e do mesmo dia. O teste é independente no tempo mas não em condição, então as métricas quase perfeitas não mostram que o modelo generaliza
- Não tem nenhum exemplo de "não pluma" (nuvem, vapor), então não deu pra ver confusões do modelo
- As máscaras de referência são do SAM, não foram desenhadas à mão
- A baixa resolução do teste de super-resolução foi simulada a partir do próprio vídeo
- Sem calibração da câmera, tudo está em pixels, e o fluxo óptico em px/s não pode ser comparado com o vento em m/s
- Local, data e azimute desconhecidos: o ERA5 aqui só mostra como o método funcionaria

## Ferramentas

Roboflow, Google Colab, Ultralytics (YOLOv8 e SAM), Real-ESRGAN (via spandrel), API do Copernicus CDS e OpenCV.

O vídeo é de *desert wind* (YouTube), usado só pra fins acadêmicos. Dados do ERA5: Copernicus Climate Change Service.
