# Redes, segurança, LGPD e estatísticas do sistema (S3_20)

Base técnica para o relatório do card, levantada a partir do código do projeto. As partes
conceituais e a reflexão estão listadas no fim, em "Para o aluno escrever".

## Mecanismos de comunicação da aplicação

| Componente | Como se comunica | Observação de segurança |
|---|---|---|
| Programa de terminal (`inventario.py`) | local: entrada pelo teclado (`input`), saída no terminal, arquivo `dados/inventario.json` no disco | não abre porta de rede; o risco está no acesso ao arquivo (permissões do sistema operacional) |
| API REST (Sprint 3) | HTTP sobre TCP: o cliente abre uma conexão TCP com o servidor da API e envia requisições `GET`/`POST`/`PUT`/`DELETE` com corpo JSON | sem TLS o tráfego (inclusive nomes de responsáveis) trafega em texto claro; em produção usar HTTPS |
| Interface web (Sprint 3) | o navegador chama a API com `fetch` (HTTP/TCP) | mesma origem ou CORS restrito à origem da interface |

A API usa TCP porque cada requisição precisa chegar inteira e na ordem; perder um pedaço de um
cadastro corromperia o dado.

## Controle de acesso pelo princípio do menor privilégio

Autenticação responde "quem é você?" (login, senha, token); autorização responde "o que você pode
fazer?" (papel × operação). Hoje o sistema não tem nenhuma das duas: quem executa o programa ou
alcança a API pode tudo. Proposta: cada pessoa recebe só o papel de que precisa.

| Operação | Leitor (auditoria) | Analista de segurança | Administrador de inventário |
|---|---|---|---|
| Consultar/listar ativos | ✓ | ✓ | ✓ |
| Ver vulnerabilidades | ✓ | ✓ | ✓ |
| Cadastrar/atualizar vulnerabilidade | — | ✓ | ✓ |
| Cadastrar/atualizar ativo | — | — | ✓ |
| Excluir ativo (apaga as vulnerabilidades junto) | — | — | ✓ |
| Ver estatísticas | ✓ | ✓ | ✓ |

Na API isso seria: autenticação por token em cada requisição, papel guardado junto ao usuário e
verificação do papel antes de cada operação de escrita, respondendo `401 Unauthorized` (sem
autenticação) ou `403 Forbidden` (autenticado sem permissão).

## Dados pessoais e LGPD (Lei 13.709/2018)

| Dado no sistema | Pessoal? | Motivo |
|---|---|---|
| `responsavel` (nome de uma pessoa) | sim | identifica pessoa natural (art. 5º, I) |
| `setor` | indireto | combinado com o nome ajuda a identificar a pessoa |
| `endereco_ip` do servidor | em geral não | IP de servidor da empresa, não de pessoa; IP de notebook pessoal seria |
| Vulnerabilidades, tipo, firmware | não | dados técnicos |

Pontos aplicáveis:

- **Base legal**: legítimo interesse ou execução de contrato de trabalho (art. 7º), para gestão de
  segurança dos ativos da organização.
- **Minimização** (art. 6º, III): guardar só o nome do responsável; não guardar CPF, telefone ou
  e-mail pessoal se não forem necessários.
- **Segurança** (art. 46): o arquivo `dados/inventario.json` e o banco da API devem ter acesso
  restrito; a lista de vulnerabilidades por ativo é informação sensível para a empresa, porque
  mostra a um atacante por onde entrar.
- **Retenção e eliminação** (art. 16): ao excluir um ativo, o nome do responsável sai junto
  (`excluir_ativo`); ao trocar o responsável, o nome antigo é sobrescrito.
- **Direitos do titular** (art. 18): o responsável pode pedir acesso ou correção do seu nome — a
  busca por nome e a atualização do menu atendem isso.

## Estatísticas descritivas dos dados

`estatisticas.py`, sobre o inventário de exemplo (`python -m exemplos.demo_estatisticas`,
evidência em `docs/evidencias/s3-20-estatisticas.txt`):

| Medida (vulnerabilidades por ativo) | Valor |
|---|---|
| Valores | 2, 2, 1, 0 |
| Média | 1,25 |
| Mediana | 1,5 |
| Moda | 2 |
| Desvio-padrão (populacional) | 0,829 |
| Amplitude | 2 |

| Severidade | Quantidade | % |
|---|---|---|
| Alta | 3 | 60% |
| Crítica | 1 | 20% |
| Média | 1 | 20% |

O desvio é populacional (`statistics.pstdev`) porque o inventário inteiro é a população analisada,
não uma amostra.

## Para o aluno escrever

O card pede estes itens em texto próprio:

1. Endereços IPv4 (classes/notação CIDR, IP privado como `10.0.0.10`) e a pilha TCP/IP.
2. Comparação TCP × UDP com cenários (ex.: API e transferência de arquivo × DNS, streaming, VoIP).
3. Representação do *three-way handshake* (SYN, SYN-ACK, ACK) — diagrama feito por você.
4. Análise de autenticação e autorização do Trabalho 02 (pode partir da tabela acima, com suas
   palavras).
5. Reflexão sobre sustentabilidade em sistemas computacionais (consumo de energia, descarte de
   equipamentos, eficiência de algoritmos e de armazenamento).
