```mermaid
stateDiagram
        [*] --> Enviado : enviar
        Enviado --> Extraindo_texto : iniciar extração
        Extraindo_texto --> Fragmentando : fragmentar
        Fragmentando --> Gerando_embeddings : gerar embeddings
        Gerando_embeddings --> Disponivel : indexar
        
        Enviado --> Falha : falhar
        Extraindo_texto --> Falha : falhar
        Fragmentando --> Falha : falhar
        Gerando_embeddings --> Falha : falhar

        Falha --> Enviado : reprocessar [tentativas < 3]

        Disponivel --> [*] : remover
        Falha --> [*] : remover
```