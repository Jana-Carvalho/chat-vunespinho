# Diagrama de sequência: fazer uma pergunta (aula 8)

Caso de uso: **Fazer pergunta**. Quem desenha: o dono do card Conversar pela tela, na prática 2, sem IA.

## A pergunta dando certo (vem pronto)

1. O **Usuário** digita a pergunta na tela (**:pagina.html**, app/pagina.html) e envia.
2. A tela pede `POST /sessoes/{id}/perguntas` às rotas (**:rotas**, app/pergunta/rotas.py).
3. As rotas chamam `perguntar(id, texto)` no **:ServicoPergunta** (app/pergunta/servico_pergunta.py).
4. O serviço pede `buscar_sessao(id)` ao **:RepositorioConversa** (app/pergunta/repositorio.py), que devolve a sessão.
5. O serviço pede `buscar(texto)` à **:BuscaPalavraChave** (app/pergunta/busca.py).
6. A busca pede `trechos_disponiveis()` ao repositório, que devolve os trechos; a busca devolve até 3 trechos ao serviço.
7. O serviço pede `citar(trechos)` ao módulo **citacao** (app/pergunta/citacao.py), que devolve as citações.
8. O serviço pede `registrar(...)` ao repositório: sessão, pergunta, resposta e citações.
9. O serviço devolve a resposta às rotas, as rotas devolvem 201 à tela, e a tela mostra a resposta e as fontes ao Usuário.

## A parte de vocês

1. Um participante para cada objeto em negrito: `actor` para o Usuário, `participant` para os outros.
2. Uma seta para cada frase: "pede" ou "chama" é seta cheia (`->>`); "devolve" é tracejada (`-->>`).
3. Os `alt`: leiam as regras do slide "O que o código precisa respeitar", uma a uma. A regra muda o que acontece numa pergunta? Se muda, um `alt` no ponto do texto onde ela acontece.

Ver o desenho: copie o bloco abaixo em https://mermaid.live, ou abra este arquivo no GitHub depois do push.

```mermaid
sequenceDiagram
    actor U as Usuário
    participant T as pagina.html
    participant R as rotas
    participant SP as ServicoPergunta
    participant RC as RepositorioConversa
    participant BPC as BuscaPalavraChave
    participant C as citacao

    U->>T: Digita a pergunta e envia
        T-->>U:Envia uma saudação
    T->>R: POST/sessoes/{id}/perguntas
    R->>SP: perguntar(id, texto)

    SP->>RC: buscar_sessao(id)
    RC-->>SP: Devolve a sessão

    alt Sessão não existe
        SP-->>R: Sessão não encontrada
        R-->>T: 404 Not Found
    else Sessão existe
        alt Sessão sem mensagem há mais de 30 minutos
            SP->>RC: Criar nova sessão
            RC-->>SP: Devolve a nova sessão e saudação
        end

        SP->>BPC: buscar(texto)
        BPC->>RC: trechos_disponiveis()
        RC-->>BPC: Devolve os trechos
        BPC->>BPC: Ordena por quantidade de palavras coincidentes
        BPC-->>SP: Devolve até 3 trechos

        alt Foram encontrados trechos
            SP->>C: citar(trechos)
            C-->>SP: Devolve documento e trecho de cada citação
        else Nenhum trecho encontrado
            SP->>SP: Gera resposta "não encontrei"
        end

        SP->>RC: registrar(sessão, pergunta, resposta, citações)
        Note over RC: Grava pergunta e resposta em ordem
        RC-->>SP: Confirma o registro

        SP-->>R: Devolve resposta e citações
        R-->>T: 201 Created
        T-->>U: Exibe resposta e fontes
    end
```
