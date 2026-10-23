"""Testes de persistência JSON e da migração do CSV antigo, escritos com pytest."""
# os nomes dos testes descrevem cada caso; docstring repetiria o nome
# pylint: disable=missing-function-docstring,missing-class-docstring


import json

import pytest

import persistencia
from exemplos.dados_exemplo import inventario_exemplo
from modelos import Notebook, Servidor


@pytest.fixture(name="sem_csv_antigo")
def fixture_sem_csv_antigo(tmp_path, monkeypatch):
    """Aponta os arquivos CSV antigos para um lugar onde não existem."""
    monkeypatch.setattr(persistencia, "ARQ_CSV_ATIVOS", tmp_path / "nao-existe.txt")
    monkeypatch.setattr(persistencia, "ARQ_CSV_VULNS", tmp_path / "nao-existe-v.txt")


def test_salvar_e_carregar_preserva_classes_dados_e_ids(tmp_path):
    original = inventario_exemplo()
    arquivo = tmp_path / "inventario.json"

    persistencia.salvar(original, arquivo)
    recarregado = persistencia.carregar(arquivo)

    assert recarregado.ativos.keys() == original.ativos.keys()
    for id_, ativo in original.ativos.items():
        copia = recarregado.ativos[id_]
        assert type(copia) is type(ativo)
        assert persistencia.ativo_para_dict(copia) == persistencia.ativo_para_dict(ativo)


def test_json_tem_campo_tipo_e_vulnerabilidades_aninhadas(tmp_path):
    arquivo = tmp_path / "inventario.json"
    persistencia.salvar(inventario_exemplo(), arquivo)
    servidor = json.loads(arquivo.read_text(encoding="utf-8"))[0]
    assert servidor["tipo"] == "SERVIDOR"
    assert servidor["endereco_ip"] == "10.0.0.10"
    assert [v["id"] for v in servidor["vulnerabilidades"]] == [1, 2]


@pytest.mark.usefixtures("sem_csv_antigo")
def test_sem_arquivos_o_inventario_comeca_vazio(tmp_path):
    assert not persistencia.carregar(tmp_path / "inventario.json").ativos


def test_ativo_invalido_no_json_e_ignorado_com_aviso(tmp_path, capsys):
    arquivo = tmp_path / "inventario.json"
    validos = [persistencia.ativo_para_dict(a) for a in inventario_exemplo().ativos.values()]
    arquivo.write_text(json.dumps(validos + [{"id": 9, "tipo": "IMPRESSORA"}]), encoding="utf-8")

    inventario = persistencia.carregar(arquivo)

    assert len(inventario.ativos) == len(validos)
    assert "Ativo ignorado" in capsys.readouterr().out


def test_migra_a_base_csv_da_sprint_2(tmp_path, monkeypatch):
    ativos_csv = tmp_path / "ativos.txt"
    vulns_csv = tmp_path / "vulnerabilidades.txt"
    ativos_csv.write_text(
        "id;nome;responsavel;setor;tipo;descricao\n"
        "7;srv-antigo;João;TI;2;legado\n"
        "8;nb-antigo;Rita;RH;1;\n",
        encoding="utf-8",
    )
    vulns_csv.write_text(
        "ativo_id;descricao;categoria;severidade;status\n"
        "7;Porta aberta;rede;alta;aberta\n"
        "99;Órfã;rede;baixa;aberta\n",
        encoding="utf-8",
    )
    monkeypatch.setattr(persistencia, "ARQ_CSV_ATIVOS", ativos_csv)
    monkeypatch.setattr(persistencia, "ARQ_CSV_VULNS", vulns_csv)

    inventario = persistencia.carregar(tmp_path / "inventario.json")

    assert isinstance(inventario.buscar_por_id(7), Servidor)
    assert isinstance(inventario.buscar_por_id(8), Notebook)
    assert [v.id for v in inventario.buscar_por_id(7).vulnerabilidades] == [1]
