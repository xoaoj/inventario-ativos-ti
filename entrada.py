"""Leitura de dados digitados no terminal, com validação e nova tentativa em caso de erro."""

from enum import Enum

from modelos import Severidade, StatusVulnerabilidade, TipoAtivo, Vulnerabilidade


def ler_nao_vazio(mensagem: str) -> str:
    """Lê um texto obrigatório; repete a pergunta enquanto vier em branco."""
    while True:
        texto = input(f"  {mensagem}: ").strip()
        if texto:
            return texto
        print("  ✗ Esse campo não pode ficar em branco.")


def ler_opcional(mensagem: str, atual: str) -> str:
    """Lê um texto opcional; em branco mantém o valor atual."""
    texto = input(f"  {mensagem} [{atual or '—'}]: ").strip()
    return texto if texto else atual


def _fora_do_intervalo(valor: int, minimo: int | None, maximo: int | None) -> bool:
    abaixo = minimo is not None and valor < minimo
    acima = maximo is not None and valor > maximo
    return abaixo or acima


def _descrever_intervalo(minimo: int | None, maximo: int | None) -> str:
    if minimo is not None and maximo is not None:
        return f"entre {minimo} e {maximo}"
    if minimo is not None:
        return f"maior ou igual a {minimo}"
    return f"menor ou igual a {maximo}"


def ler_int(mensagem: str, minimo: int | None = None, maximo: int | None = None) -> int:
    """Lê um inteiro, opcionalmente limitado a [minimo, maximo]."""
    while True:
        texto = input(f"  {mensagem}: ").strip()
        try:
            valor = int(texto)
        except ValueError:
            print("  ✗ Digite um número inteiro válido.")
            continue
        if _fora_do_intervalo(valor, minimo, maximo):
            print(f"  ✗ Digite um número {_descrever_intervalo(minimo, maximo)}.")
            continue
        return valor


def confirmar(mensagem: str) -> bool:
    """Pergunta sim/não; só 's' confirma."""
    resposta = input(f"  {mensagem} (s/n): ").strip().lower()
    return resposta == "s"


def _escolher_opcao(titulo: str, opcoes: list[Enum]) -> Enum:
    # a posição na lista basta para escolher; código inteiro próprio só é exigido
    # para o tipo de ativo (requisito R2)
    print(f"  {titulo}:")
    for posicao, opcao in enumerate(opcoes, start=1):
        print(f"    [{posicao}] {opcao.rotulo()}")
    escolha = ler_int("Escolha", minimo=1, maximo=len(opcoes))
    return opcoes[escolha - 1]


def ler_tipo_ativo() -> TipoAtivo:
    """Mostra os tipos com seu código inteiro e lê um código válido."""
    print("  Tipo de ativo:")
    for tipo in TipoAtivo:
        print(f"    [{tipo.value}] {tipo.rotulo()}")
    while True:
        codigo = ler_int("Código do tipo")
        try:
            return TipoAtivo.por_codigo(codigo)
        except ValueError:
            print("  ✗ Não existe tipo com esse código.")


def ler_severidade() -> Severidade:
    """Lê a severidade de uma vulnerabilidade."""
    return _escolher_opcao("Severidade", list(Severidade))


def ler_status_vulnerabilidade() -> StatusVulnerabilidade:
    """Lê o status de tratamento de uma vulnerabilidade."""
    return _escolher_opcao("Status de tratamento", list(StatusVulnerabilidade))


def ler_vulnerabilidade() -> Vulnerabilidade:
    """Lê todos os campos de uma vulnerabilidade."""
    return Vulnerabilidade(
        descricao=ler_nao_vazio("Descrição da vulnerabilidade"),
        categoria=ler_nao_vazio("Categoria (ex.: falha de configuração, senha fraca)"),
        severidade=ler_severidade(),
        status=ler_status_vulnerabilidade(),
    )
