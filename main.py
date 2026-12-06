import argparse
from pathlib import Path
from time import perf_counter

from PIL import Image, ImageDraw

from kmeans import KMeans
from mean_shift import MeanShift


PASTA_PROJETO = Path(__file__).resolve().parent


def criar_comparacao(imagens, titulos):
    largura, altura = imagens[0].size
    altura_titulo = 28

    painel = Image.new(
        "RGB",
        (largura * len(imagens), altura + altura_titulo),
        "white"
    )
    desenho = ImageDraw.Draw(painel)

    for indice, (imagem, titulo) in enumerate(zip(imagens, titulos)):
        deslocamento = indice * largura
        painel.paste(imagem, (deslocamento, altura_titulo))
        desenho.text((deslocamento + 5, 7), titulo, fill="black")

    return painel


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("imagem", help="Caminho da imagem que será analisada")
    parser.add_argument("--largura", type=int, default=160)
    parser.add_argument("--k", type=int, default=5)
    parser.add_argument("--hs", type=int, default=4)
    parser.add_argument("--hr", type=int, default=32)
    parser.add_argument("--limiar-regiao", type=int, default=18)
    argumentos = parser.parse_args()

    caminho = Path(argumentos.imagem)

    if not caminho.is_file():
        parser.error(f"Imagem não encontrada: {caminho}")

    if argumentos.largura < 1:
        parser.error("A largura deve ser positiva.")

    with Image.open(caminho) as arquivo:
        original = arquivo.convert("RGB")

    #mantem a proporcao e limita o trabalho do Mean Shift manual
    if original.width > argumentos.largura:
        nova_altura = round(
            original.height * argumentos.largura / original.width
        )
        original = original.resize(
            (argumentos.largura, max(1, nova_altura)),
            Image.Resampling.LANCZOS
        )

    pasta_resultados = PASTA_PROJETO / "resultados"
    pasta_resultados.mkdir(exist_ok=True)
    original.save(pasta_resultados / "01_original_analisada.png")

    inicio = perf_counter()
    kmeans = KMeans(k=argumentos.k)
    resultado_kmeans, iteracoes = kmeans.aplicar(original)
    tempo_kmeans = perf_counter() - inicio
    resultado_kmeans.save(pasta_resultados / "02_kmeans.png")

    inicio = perf_counter()
    mean_shift = MeanShift(
        raio_espacial=argumentos.hs,
        raio_cor=argumentos.hr
    )
    filtrada = mean_shift.aplicar(original)
    tempo_mean_shift = perf_counter() - inicio
    filtrada.save(pasta_resultados / "03_mean_shift_filtrada.png")

    regioes, quantidade_regioes = mean_shift.separar_regioes(
        filtrada,
        limiar=argumentos.limiar_regiao
    )
    regioes.save(pasta_resultados / "04_mean_shift_regioes.png")

    comparacao = criar_comparacao(
        [original, resultado_kmeans, filtrada, regioes],
        ["Original", "K-Means", "Mean Shift", "MS: regioes"]
    )
    comparacao.save(pasta_resultados / "05_comparacao.png")

    print(f"Imagem analisada: {original.width} x {original.height}")
    print(
        f"K-Means: K={argumentos.k}, {iteracoes} iterações, "
        f"{tempo_kmeans:.2f} s"
    )
    print(
        f"Mean Shift: hs={argumentos.hs}, hr={argumentos.hr}, "
        f"{tempo_mean_shift:.2f} s"
    )
    print(f"Regiões conectadas após o Mean Shift: {quantidade_regioes}")
    print(f"Resultados salvos em: {pasta_resultados}")


if __name__ == "__main__":
    main()