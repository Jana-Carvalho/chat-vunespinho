"""Serviço de ingestão: segue o diagrama de estados, etapa por etapa."""

from pathlib import Path

from app.ingestao.extratores import ExtracaoError, Extrator, ExtratorHTML, ExtratorPDF
from app.ingestao.fragmentador import Fragmentador
from app.ingestao.modelo import Documento, Situacao, TransicaoInvalidaError, Trecho
from app.ingestao.repositorio import RepositorioDocumentos

TIPOS = {".pdf": "pdf", ".html": "html", ".htm": "html"}


class TipoNaoSuportadoError(Exception):
    """O arquivo não é PDF nem HTML."""


class DocumentoNaoEncontradoError(Exception):
    """Não existe documento com esse id."""


class ServicoIngestao:
    def __init__(self, repositorio: RepositorioDocumentos, pasta_dados: Path):
        self.repositorio = repositorio
        self.pasta_dados = Path(pasta_dados)
        self.extratores: dict[str, Extrator] = {"pdf": ExtratorPDF(), "html": ExtratorHTML()}
        self.fragmentador = Fragmentador()

    # PRONTO: guarda o arquivo e cria o documento; depois processa.
    def enviar(self, nome_arquivo: str, conteudo: bytes) -> Documento:
        extensao = Path(nome_arquivo).suffix.lower()
        if extensao not in TIPOS:
            raise TipoNaoSuportadoError(f"tipo não suportado: {extensao or 'sem extensão'}")
        documento = self.repositorio.adicionar(Documento(titulo=nome_arquivo, tipo=TIPOS[extensao]))
        self.pasta_dados.mkdir(parents=True, exist_ok=True)
        caminho = self.pasta_dados / f"{documento.id}{extensao}"
        caminho.write_bytes(conteudo)
        documento.caminho = str(caminho)
        self.repositorio.atualizar(documento)
        self.processar(documento)
        return documento

    # PRONTO
    def listar(self) -> list[Documento]:
        return self.repositorio.listar()

    def _buscar(self, id: int) -> Documento:
        documento = self.repositorio.buscar(id)
        if documento is None:
            raise DocumentoNaoEncontradoError(f"documento {id} não existe")
        return documento

    def processar(self, documento: Documento) -> None:
        try:
            # 1. Inicia o processamento do documento
            documento.iniciar()

            # 2. Extrai o texto usando o extrator correspondente ao tipo
            extrator = self.extratores[documento.tipo]
            texto = extrator.extrair(Path(documento.caminho))

            # 3. Avança para FRAGMENTANDO e divide o texto em trechos
            documento.avancar(Situacao.FRAGMENTANDO)
            documento.trechos = [
                Trecho(ordem=ordem, texto=texto_trecho)
                for ordem, texto_trecho in enumerate(self.fragmentador.fragmentar(texto))
            ]

            # 4. Avança para GERANDO_EMBEDDINGS
            documento.avancar(Situacao.GERANDO_EMBEDDINGS)

            # Por enquanto, não gera embeddings. Avança direto para DISPONIVEL
            documento.avancar(Situacao.DISPONIVEL)

        except ExtracaoError as erro:
            # Se ocorrer erro na extração, marca o documento como falho
            documento.falhar(str(erro))

        finally:
            # Sempre atualiza o documento no repositório
            self.repositorio.atualizar(documento)

    # AULA 7 — não mexa hoje. Reprocessar (RF16) e remover (RF17).
    def reprocessar(self, id: int) -> Documento:
        documento = self._buscar(id)
        documento.reenviar()
        self.processar(documento)
        return documento

    def remover(self, id: int) -> None:
        documento = self._buscar(id)
        if documento.situacao not in (Situacao.DISPONIVEL, Situacao.FALHA):
            raise TransicaoInvalidaError(
                f"Não é possível remover um documento na situação {documento.situacao.value}"
            )
        self.repositorio.remover(id)
