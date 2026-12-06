import random


class KMeans:
    def __init__(self, k=5, max_iteracoes=30, semente=7):
        self.k = k
        self.max_iteracoes = max_iteracoes
        self.semente = semente

    @staticmethod
    def distancia2(cor_a, cor_b):
        return sum((a - b) ** 2 for a, b in zip(cor_a, cor_b))

    def aplicar(self, imagem):
        pixels = list(imagem.getdata())

        if self.k < 1 or self.k > len(pixels):
            raise ValueError("K deve estar entre 1 e o número de pixels.")

        gerador = random.Random(self.semente)
        centros = [
            tuple(float(c) for c in cor)
            for cor in gerador.sample(pixels, self.k)
        ]

        rotulos = [-1] * len(pixels)

        for iteracao in range(self.max_iteracoes):
            novos_rotulos = []

            #atribui cada pixel ao centro de cor mais proximo
            for pixel in pixels:
                grupo = min(
                    range(self.k),
                    key=lambda j: self.distancia2(pixel, centros[j])
                )
                novos_rotulos.append(grupo)

            if novos_rotulos == rotulos:
                break

            rotulos = novos_rotulos
            somas = [[0, 0, 0] for _ in range(self.k)]
            quantidades = [0] * self.k

            #recalcula cada centro como a média das cores do grupo
            for pixel, grupo in zip(pixels, rotulos):
                quantidades[grupo] += 1

                for canal in range(3):
                    somas[grupo][canal] += pixel[canal]

            for grupo in range(self.k):
                if quantidades[grupo] > 0:
                    centros[grupo] = tuple(
                        somas[grupo][canal] / quantidades[grupo]
                        for canal in range(3)
                    )

        from PIL import Image

        resultado = Image.new("RGB", imagem.size)
        cores_centros = [
            tuple(round(canal) for canal in centro)
            for centro in centros
        ]
        resultado.putdata([cores_centros[grupo] for grupo in rotulos])

        return resultado, iteracao + 1