"""Extratores de texto: um para cada tipo de arquivo, com a mesma interface.

É o Strategy da aula 3: o serviço escolhe o extrator pelo tipo do documento e
chama extrair() sem saber qual é.
"""

from pathlib import Path
from typing import Protocol

from bs4 import BeautifulSoup
from pypdf import PdfReader


class ExtracaoError(Exception):
    """O arquivo não tem texto aproveitável. A mensagem vira o motivo da falha."""


class Extrator(Protocol):
    def extrair(self, caminho: Path) -> str: ...


class ExtratorPDF:
    def extrair(self, caminho: Path) -> str:
        try:
            leitor = PdfReader(caminho)

            textos = []
            for pagina in leitor.pages:
                texto = pagina.extract_text()
                if texto:
                    textos.append(texto)

            texto_completo = "\n".join(textos).strip()

            if not texto_completo:
                raise ExtracaoError("PDF sem texto aproveitável.")

            return texto_completo

        except ExtracaoError:
            raise
        except Exception as erro:
            raise ExtracaoError(f"Não foi possível abrir o PDF: {erro}") from erro


class ExtratorHTML:
    # Partes da página que não são conteúdo.
    FORA_DO_CONTEUDO = ["script", "style", "nav", "footer"]

    def extrair(self, caminho: Path) -> str:
        try:
            conteudo = caminho.read_text(encoding="utf-8")
            soup = BeautifulSoup(conteudo, "html.parser")

            # Remove elementos que não fazem parte do conteúdo principal
            for marca in self.FORA_DO_CONTEUDO:
                for elemento in soup.find_all(marca):
                    elemento.decompose()

            # Extrai o texto restante da página
            texto = soup.get_text(separator=" ", strip=True)

            if not texto:
                raise ExtracaoError("HTML sem texto aproveitável.")

            return texto

        except ExtracaoError:
            raise
        except Exception as erro:
            raise ExtracaoError(f"Não foi possível ler o HTML: {erro}") from erro
