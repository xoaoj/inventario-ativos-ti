# Orientação a objetos (S3_01)

```mermaid
classDiagram
    class Ativo {
        <<abstract>>
        +id: int
        +nome: str
        +responsavel: str
        +setor: str
        +descricao: str
        +vulnerabilidades: list~Vulnerabilidade~
        +tipo()* TipoAtivo
        +extras() dict
        +exibir_detalhes() str
    }
    class Notebook { +sistema_operacional: str }
    class Servidor { +endereco_ip: str }
    class Roteador { +versao_firmware: str }
    class AtivoGenerico { +categoria: TipoAtivo }
    class Vulnerabilidade { +id +descricao +categoria +severidade +status }
    Ativo <|-- Notebook
    Ativo <|-- Servidor
    Ativo <|-- Roteador
    Ativo <|-- AtivoGenerico
    Ativo *-- Vulnerabilidade : composição
```

| Conceito | Onde |
|---|---|
| Abstração | `modelos.Ativo` é `ABC` com a propriedade abstrata `tipo`; `Ativo(...)` lança `TypeError` |
| Herança | `Notebook`, `Servidor`, `Roteador` e `AtivoGenerico` herdam os campos e métodos de `Ativo` |
| Sobrescrita + `super()` | cada subclasse redefine `exibir_detalhes()` chamando `super().exibir_detalhes()` e acrescentando seu campo |
| Polimorfismo | `acoes_ativo.listar_ativos` e `imprimir_ativo` chamam `exibir_detalhes()` sem saber a classe |
| `isinstance()` | `acoes_ativo.resumo_por_classe` conta os ativos por classe |
| Composição | `Ativo` **tem** uma lista de `Vulnerabilidade`; excluir o ativo exclui as vulnerabilidades |
| Fábrica | `modelos.criar_ativo(tipo, ...)` escolhe a subclasse pelo `TipoAtivo` |

**Herança × composição.** Herança expressa "é um": um servidor é um ativo e pode ser usado onde se
espera um `Ativo`. Composição expressa "tem um": um ativo tem vulnerabilidades, que não são ativos
e não existem sem ele. Trocar o tipo de um ativo (menu Atualizar) cria um objeto de outra classe
(`converter_tipo`) e reaproveita a mesma lista de vulnerabilidades, que vem por composição.

## Persistência em JSON

`dados/inventario.json` guarda uma lista de ativos; o campo `tipo` diz qual subclasse recriar e as
vulnerabilidades ficam aninhadas no ativo, com seus próprios `id`. Se o JSON não existir e houver a
base CSV da Sprint 2 (`dados/ativos.txt`), ela é migrada automaticamente na primeira execução.

Evidência: `python -m exemplos.demo_poo` grava `exemplos/inventario-exemplo.json`, recarrega e
confere classe, dados e ids de cada ativo (`docs/evidencias/s3-01-demo-poo.txt`).
