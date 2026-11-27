"""Testes unitários do modelo de domínio, escritos com unittest."""
# os nomes dos testes descrevem cada caso; docstring repetiria o nome
# pylint: disable=missing-function-docstring,missing-class-docstring


import unittest

from modelos import (
    Ativo,
    AtivoGenerico,
    Inventario,
    Notebook,
    Roteador,
    Servidor,
    Severidade,
    StatusVulnerabilidade,
    TipoAtivo,
    Vulnerabilidade,
    converter_tipo,
    criar_ativo,
)


def nova_vulnerabilidade(descricao: str = "Porta aberta") -> Vulnerabilidade:
    return Vulnerabilidade(descricao, "rede", Severidade.ALTA, StatusVulnerabilidade.ABERTA)


def novo_servidor(id_: int = 1, nome: str = "srv01") -> Servidor:
    return Servidor(id=id_, nome=nome, responsavel="Ana", setor="TI", endereco_ip="10.0.0.1")


class TestHierarquia(unittest.TestCase):
    def test_ativo_e_abstrato(self):
        with self.assertRaises(TypeError):
            # pylint: disable-next=abstract-class-instantiated
            Ativo(id=1, nome="x", responsavel="y", setor="z")

    def test_fabrica_escolhe_a_subclasse_pelo_tipo(self):
        esperado = {
            TipoAtivo.NOTEBOOK: Notebook,
            TipoAtivo.SERVIDOR: Servidor,
            TipoAtivo.ROTEADOR: Roteador,
            TipoAtivo.BANCO_DE_DADOS: AtivoGenerico,
        }
        for tipo, classe in esperado.items():
            with self.subTest(tipo=tipo):
                ativo = criar_ativo(tipo, id=1, nome="a", responsavel="b", setor="c")
                self.assertIsInstance(ativo, classe)
                self.assertIs(ativo.tipo, tipo)

    def test_subclasse_sobrescreve_exibir_detalhes_reaproveitando_a_base(self):
        texto = novo_servidor().exibir_detalhes()
        self.assertIn("Nome........: srv01", texto)  # parte vinda de super()
        self.assertIn("IP..........: 10.0.0.1", texto)  # parte da subclasse

    def test_converter_tipo_mantem_id_e_vulnerabilidades(self):
        servidor = novo_servidor()
        servidor.vulnerabilidades.append(nova_vulnerabilidade())
        notebook = converter_tipo(servidor, TipoAtivo.NOTEBOOK, sistema_operacional="Linux")
        self.assertIsInstance(notebook, Notebook)
        self.assertEqual(notebook.id, servidor.id)
        self.assertIs(notebook.vulnerabilidades, servidor.vulnerabilidades)


class TestInventario(unittest.TestCase):
    def setUp(self):
        self.inventario = Inventario()
        self.inventario.adicionar(novo_servidor())

    def test_id_duplicado_e_rejeitado(self):
        with self.assertRaises(ValueError):
            self.inventario.adicionar(novo_servidor(id_=1, nome="outro"))

    def test_nome_duplicado_e_rejeitado(self):
        with self.assertRaises(ValueError):
            self.inventario.adicionar(novo_servidor(id_=2, nome="SRV01"))

    def test_busca_por_nome_ignora_maiusculas(self):
        self.assertEqual(self.inventario.buscar_por_nome("SRV01").id, 1)

    def test_remover_limpa_os_dois_indices(self):
        removido = self.inventario.remover(1)
        self.assertEqual(removido.nome, "srv01")
        self.assertIsNone(self.inventario.buscar_por_id(1))
        self.assertIsNone(self.inventario.buscar_por_nome("srv01"))

    def test_remover_inexistente_devolve_none(self):
        self.assertIsNone(self.inventario.remover(99))

    def test_vulnerabilidades_recebem_ids_sequenciais_entre_ativos(self):
        segundo = novo_servidor(id_=2, nome="srv02")
        segundo.vulnerabilidades = [nova_vulnerabilidade("a"), nova_vulnerabilidade("b")]
        self.inventario.adicionar(segundo)
        terceira = nova_vulnerabilidade("c")
        self.inventario.registrar_vulnerabilidade(self.inventario.buscar_por_id(1), terceira)
        self.assertEqual([v.id for v in segundo.vulnerabilidades], [1, 2])
        self.assertEqual(terceira.id, 3)


if __name__ == "__main__":
    unittest.main()
