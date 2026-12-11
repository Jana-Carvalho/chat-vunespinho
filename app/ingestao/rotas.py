"""Rotas da ingestão: recebem o pedido, chamam o serviço e devolvem o código HTTP.

A rota não fala com o banco nem com os extratores: só com o serviço.
"""

from pathlib import Path

from fastapi import APIRouter, HTTPException, Request, Response, UploadFile

from app.ingestao.modelo import Documento, TransicaoInvalidaError
from app.ingestao.repositorio import RepositorioDocumentosSQLite
from app.ingestao.servico import DocumentoNaoEncontradoError, ServicoIngestao, TipoNaoSuportadoError

rotas = APIRouter(prefix="/documentos", tags=["documentos"])


# PRONTO: monta o serviço com o banco e a pasta de dados da aplicação.
def servico(request: Request) -> ServicoIngestao:
    estado = request.app.state
    return ServicoIngestao(RepositorioDocumentosSQLite(estado.caminho_banco), Path(estado.pasta_dados))


# PRONTO: o JSON de um documento, como o contrato define.
def como_json(documento: Documento) -> dict:
    return {
        "id": documento.id,
        "titulo": documento.titulo,
        "tipo": documento.tipo,
        "situacao": documento.situacao.value,
        "tentativas": len(documento.tentativas),
        "motivo_falha": documento.motivo_falha,
        "trechos": len(documento.trechos),
    }

# POST /documentos — Enviar documento
@rotas.post("", status_code=201)
async def enviar_documento(arquivo: UploadFile, request: Request):
    try:
        conteudo = await arquivo.read()
        documento = servico(request).enviar(arquivo.filename, conteudo)
        return como_json(documento)

    except TipoNaoSuportadoError as erro:
        raise HTTPException(status_code=415, detail=str(erro))


# GET /documentos — Listar documentos e suas situações
@rotas.get("")
def listar_documentos(request: Request):
    documentos = servico(request).listar()
    return [como_json(documento) for documento in documentos]


# AULA 7 — não mexa hoje. As rotas de reprocessar e remover:
# POST /documentos/{id}/reprocessar: 200 + documento; 404 se não existe; 409 se não pode.
# DELETE /documentos/{id}: 204; 404 se não existe; 409 se não pode.

@rotas.post("/{id}/reprocessar")
def reprocessar_documento(id: int, request: Request):
    try:
        documento = servico(request).reprocessar(id)
        return como_json(documento)
    except DocumentoNaoEncontradoError as erro:
        raise HTTPException(status_code=404, detail=str(erro))
    except TransicaoInvalidaError as erro:
        raise HTTPException(status_code=409, detail=str(erro))


@rotas.delete("/{id}")
def remover_documento(id: int, request: Request):
    try:
        servico(request).remover(id)
        return Response(status_code=204)
    except DocumentoNaoEncontradoError as erro:
        raise HTTPException(status_code=404, detail=str(erro))
    except TransicaoInvalidaError as erro:
        raise HTTPException(status_code=409, detail=str(erro))
