# Detecção e análise de pluma em vídeo

Projeto da disciplina **Modelagem Computacional** (Profa. Raquel Lobosco, UNIFESP).
Autores: Lucas Ribeiro Navarro e Gianlucca Portelo Magnusse Vidotto

Fluxo reprodutível para detectar, segmentar e caracterizar uma pluma de fumaça de chaminé em um vídeo de câmera fixa, e compará-la com dados de vento do ERA5. O foco é deixar explícitas as **incertezas** (resolução, geolocalização, escala meteorológica), como pede o roteiro.

## Vídeo usado
- YouTube: https://youtu.be/aYOEZA0dhCg (canal *desert wind*, publicado em 11/01/2021). **O vídeo não está neste repositório**, porque não é meu; baixe-o com `yt-dlp` (veja abaixo).
- Câmera: Nikon 5200 (provavelmente D5200) + Tamron 70-300 mm. Local: "Rússia". **Data, hora, coordenadas e azimute da câmera são desconhecidos** e estão registrados como tal em `metadata/videos.csv` (com o SHA-256 do arquivo usado).
- 1920×1080, 35,65 s, cerca de 27,3 fps. Câmera fixa: deriva do fundo de no máximo 2 px em 36 s (`scripts/00_check_camera.py`).

## Estrutura
```
scripts/      00 checar câmera · 01 extrair quadros · 02 dividir treino/val/teste
              03 converter COCO->YOLO · 04 montar o zip para o Colab
notebooks/    02 treino YOLO · 03 SAM + atributos · 04 análise temporal
              05 ERA5 · 06 super-resolução   (rodam no Google Colab)
metadata/     videos.csv (fonte, câmera, o que é desconhecido, hash)
data/         rótulos YOLO, anotações COCO exportadas do Roboflow, splits.csv
results/      saídas dos notebooks (veja results/LEIA-ME.md)
```

## Como reproduzir
1. Baixe o vídeo e coloque em `data/raw/`:
   ```bash
   yt-dlp -f "bv*[height<=1080]+ba/b" -o "data/raw/fumaca_original.%(ext)s" "https://youtu.be/aYOEZA0dhCg"
   ```
   Confira o hash com o de `metadata/videos.csv`; se o arquivo for outro (o YouTube pode servir outra codificação), os quadros podem sair diferentes.
2. `pip install -r requirements.txt` (precisa também do `ffmpeg`).
3. `python scripts/00_check_camera.py`
4. `python scripts/01_extract_frames.py` → deve gerar **178 quadros** a 5 fps.
5. `python scripts/02_make_split.py` → treino 100, validação 30, teste 38, descartados 10.
6. Os rótulos já estão em `data/dataset/labels/`. Para regerá-los a partir do COCO: `python scripts/03_coco_to_yolo.py`.
7. `python scripts/04_make_colab_zip.py` → cria `pluma_yolo.zip`. Envie para `MyDrive/projeto_pluma/` no Google Drive.
8. Rode os notebooks no Colab, na ordem 02 → 03 → 04 → 05 → 06. Os notebooks 02, 03 e 06 pedem **GPU (T4)**; o 04 e o 05, não. O 05 precisa de uma conta gratuita no [CDS do Copernicus](https://cds.climate.copernicus.eu) e de um token (cole quando o notebook pedir; **não versione a chave**).

## Decisões de método
- **Divisão por blocos de tempo**, com 1 s de guarda: treino 0–20 s, validação 21–27 s, teste 28–35,6 s. Há uma só sequência, e quadros vizinhos são quase idênticos; sortear quadros inflaria as métricas.
- **Anotação:** classe `pluma`, uma caixa por imagem cobrindo toda a fumaça visível a partir da boca da chaminé (se sai do quadro, a caixa vai até a borda). Caixas geradas pela rotulagem automática do Roboflow nas 168 imagens (100 treino, 30 validação, 38 teste) e conferidas visualmente.
- **YOLOv8n**, entrada 640 px, até 60 épocas (parada antecipada, paciência 20), semente 0. Sem espelhamento horizontal (a pluma sempre vai para a direita) e sem rotação.
- **SAM (sam_b)** com a caixa do YOLO de maior confiança. A máscara é uma proposta a revisar, não verdade absoluta.
- Tudo na imagem é **medida aparente em pixels**: não há calibração da câmera.

## Resultados principais
Detalhes e arquivos brutos em `results/`.

**Detector (YOLOv8n)**

| Conjunto | Precisão | Revocação | mAP50 | mAP50-95 |
|---|---|---|---|---|
| Validação | 0,998 | 1,000 | 1,000 | 0,941 |
| Teste | 0,999 | 1,000 | 1,000 | 0,950 |

**Segmentação e atributos:** 168 máscaras válidas, 0 reprovadas. A pluma é cortada pela borda direita em **168/168 quadros**, então área, largura e centroide descrevem só a parte visível.

**Análise temporal** (quadros a cada 0,2 s, 3 segmentos contínuos):
- Δc do centroide: direção espalhada de −180° a 180° (desvio ≈ 102°), módulo médio 94 px/s com picos de 440–550 px/s → **não mede o movimento da pluma** (máscara cortada e deformável).
- Fluxo óptico (Farnebäck): direção **8,7° ± 13,6°** (para a direita, levemente para cima); módulo 36 ± 51 px/s, que varia entre segmentos (46, 33, 10 px/s) → limite inferior, pouco confiável.
- Colunas fixas (x = 1000–1850 px): linha central **11,7° ± 5,5°**, abertura **11,3° ± 7,6°**, espessura média de ≈ 374 px a ≈ 550 px.

**ERA5** (ponto e data **hipotéticos**: São Petersburgo, 11/01/2021, a data de publicação; grade 0,25°, horária, 10 m):
- Vento de 3,2 a 4,4 m/s vindo do sudeste (115° a 142°, indo para 295° a 322°); T2m entre ≈ −16 °C e −12 °C.
- Como o azimute da câmera é desconhecido, só dá para dizer que a pluma ir para a direita da imagem é **compatível** com o vento se a câmera apontar entre ≈ 137° e ≈ 317° (exemplo às 12h UTC). Isso não prova relação causal.

**Super-resolução** (38 quadros de teste; Real-ESRGAN x4 contra ampliação bicúbica):

| Variante | mAP50-95 | IoU da máscara* | PSNR | SSIM |
|---|---|---|---|---|
| original | 0,926 | 0,996 | – | – |
| bicúbica ×4 | 0,928 | 0,961 | 24,6 | 0,844 |
| super-res ×4 | 0,936 | 0,937 | 20,4 | 0,740 |
| bicúbica ×8 | 0,924 | 0,935 | 19,7 | 0,598 |
| super-res ×8 | 0,942 | 0,912 | 17,7 | 0,548 |

\*contra a máscara do quadro original (proposta do SAM). Precisão 0,999, revocação 1,0 e mAP50 1,0 em todas as variantes, com 38/38 detectados. As diferenças de mAP50-95 são do tamanho do ruído (o original deu 0,926 aqui e 0,950 na avaliação do treino, porque as imagens foram regravadas em JPEG). **A super-resolução não melhorou a detecção nem a segmentação neste vídeo** e reduziu a fidelidade à imagem original.

## Limitações
- Uma única cena, câmera e dia: o teste é independente **no tempo**, não em local ou condição. As métricas quase perfeitas **não provam generalização**.
- Não há exemplos de "não pluma" (nuvem, vapor de outra fonte), então as confusões do modelo não foram avaliadas.
- As máscaras de referência são do SAM; o IoU mede consistência, não exatidão. Não há máscaras desenhadas à mão.
- A baixa resolução do experimento foi simulada a partir do mesmo vídeo. Plumas pequenas ou distantes, onde a super-resolução poderia ajudar, não foram testadas.
- Sem calibração, nada está em metros. O fluxo óptico em px/s não pode ser comparado com o vento em m/s.
- Local, data e azimute desconhecidos impedem verificar a compatibilidade com o ERA5; o ERA5 aqui demonstra o método.

## Ferramentas
Roboflow (anotação), Google Colab, Ultralytics (YOLOv8 e SAM), Real-ESRGAN via `spandrel`, API do Copernicus CDS (ERA5), OpenCV. Usei um assistente de IA (Claude) como apoio na organização do projeto e na escrita do código.

## Créditos
Vídeo de *desert wind* (YouTube), usado apenas para fins acadêmicos. Dados meteorológicos: ERA5, Copernicus Climate Change Service (licença CC-BY).
