from collections import deque


class MeanShift:
    def __init__(self, raio_espacial=4, raio_cor=32,
                 max_iteracoes=8, tolerancia=0.5):
        self.raio_espacial = raio_espacial
        self.raio_cor = raio_cor
        self.max_iteracoes = max_iteracoes
        self.tolerancia = tolerancia

    def aplicar(self, imagem):
        """Desloca cada pixel para a média local de posição e cor."""
        from PIL import Image

        largura, altura = imagem.size
        pixels = imagem.load()
        resultado = []

        raio_espacial2 = self.raio_espacial ** 2
        raio_cor2 = self.raio_cor ** 2

        for y in range(altura):
            for x in range(largura):
                pos_x = float(x)
                pos_y = float(y)
                cor = tuple(float(c) for c in pixels[x, y])

                for _ in range(self.max_iteracoes):
                    soma_x = soma_y = 0.0
                    soma_cor = [0.0, 0.0, 0.0]
                    quantidade = 0

                    inicio_y = max(0, int(pos_y - self.raio_espacial))
                    fim_y = min(altura, int(pos_y + self.raio_espacial) + 2)
                    inicio_x = max(0, int(pos_x - self.raio_espacial))
                    fim_x = min(largura, int(pos_x + self.raio_espacial) + 2)

                    for viz_y in range(inicio_y, fim_y):
                        for viz_x in range(inicio_x, fim_x):
                            distancia_espacial2 = (
                                (viz_x - pos_x) ** 2
                                + (viz_y - pos_y) ** 2
                            )

                            if distancia_espacial2 > raio_espacial2:
                                continue

                            cor_vizinha = pixels[viz_x, viz_y]
                            distancia_cor2 = sum(
                                (cor_vizinha[c] - cor[c]) ** 2
                                for c in range(3)
                            )

                            if distancia_cor2 > raio_cor2:
                                continue

                            soma_x += viz_x
                            soma_y += viz_y

                            for c in range(3):
                                soma_cor[c] += cor_vizinha[c]

                            quantidade += 1

                    if quantidade == 0:
                        break

                    nova_x = soma_x / quantidade
                    nova_y = soma_y / quantidade
                    nova_cor = tuple(
                        soma_cor[c] / quantidade for c in range(3)
                    )

                    deslocamento2 = (
                        (nova_x - pos_x) ** 2
                        + (nova_y - pos_y) ** 2
                    )
                    mudanca_cor2 = sum(
                        (nova_cor[c] - cor[c]) ** 2
                        for c in range(3)
                    )

                    pos_x, pos_y, cor = nova_x, nova_y, nova_cor

                    if (deslocamento2 <= self.tolerancia ** 2
                            and mudanca_cor2 <= 1):
                        break

                resultado.append(tuple(round(c) for c in cor))

        filtrada = Image.new("RGB", imagem.size)
        filtrada.putdata(resultado)
        return filtrada

    def separar_regioes(self, imagem_filtrada, limiar=18):
        """Separa componentes 4-conectados após a filtragem Mean Shift."""
        from PIL import Image

        largura, altura = imagem_filtrada.size
        cores = list(imagem_filtrada.getdata())
        rotulos = [-1] * len(cores)
        medias = []
        limiar2 = limiar ** 2

        for inicio in range(len(cores)):
            if rotulos[inicio] != -1:
                continue

            numero_regiao = len(medias)
            cor_semente = cores[inicio]
            fila = deque([inicio])
            rotulos[inicio] = numero_regiao
            soma = [0, 0, 0]
            quantidade = 0

            while fila:
                atual = fila.popleft()
                x = atual % largura
                y = atual // largura
                quantidade += 1

                for canal in range(3):
                    soma[canal] += cores[atual][canal]

                vizinhos = (
                    (x - 1, y), (x + 1, y),
                    (x, y - 1), (x, y + 1)
                )

                for viz_x, viz_y in vizinhos:
                    if not (0 <= viz_x < largura and 0 <= viz_y < altura):
                        continue

                    indice = viz_y * largura + viz_x

                    if rotulos[indice] != -1:
                        continue

                    distancia2 = sum(
                        (cores[indice][c] - cor_semente[c]) ** 2
                        for c in range(3)
                    )

                    if distancia2 <= limiar2:
                        rotulos[indice] = numero_regiao
                        fila.append(indice)

            medias.append(tuple(
                round(soma[c] / quantidade) for c in range(3)
            ))

        segmentada = Image.new("RGB", imagem_filtrada.size)
        segmentada.putdata([medias[rotulo] for rotulo in rotulos])

        return segmentada, len(medias)