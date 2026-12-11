# Lacunas de dados

O EXPVIDA contém apenas mortalidade (SIM), população (POPSVS), CADMUN, algumas bases socioeconômicas e equipes do CNES. Para a pergunta central (atendimentos, internações, perfil de doenças) faltam:

1. **SIH/SUS** (internações por CID, idade, município de residência, 2008-2025). É a lacuna principal: sem ela não se testa aumento de internações, bronquiolite, asma, saúde mental ou diabetes infantil. Obtenção: FTP do DATASUS ou PySUS (o projeto já estuda o PySUS).
2. **SIVEP-Gripe / SRAG** (vírus respiratórios por semana epidemiológica): necessário para sazonalidade do VSR e para a hipótese da dívida de imunidade.
3. **SINASC** (prematuridade, baixo peso, pré-natal, tipo de parto). Existe uma especificação (ESPECIFICACAO_SINASC_IDADE_ZERO), mas nenhum arquivo SINASC foi encontrado.
4. **SI-PNI / cobertura vacinal** por município e ano, para testar queda vacinal contra mortes por doenças infecciosas.
5. **SIA/SUS, SISAB e e-SUS APS** (produção ambulatorial, saúde mental ambulatorial, puericultura). Tem mudanças de sistema (e-SUS) que quebram séries.
6. **SINAN** (violência, agravos notificáveis), **SISVAN** (estado nutricional) e **PeNSE** (saúde do adolescente).
7. **INEP e CadÚnico agregado** (frequência escolar, vulnerabilidade).
8. **INMET, INPE (queimadas), qualidade do ar (PM2.5)**: para a linha ambiental. Não foram buscados nem baixados nesta rodada.
9. **Idade em faixas finas no arquivo de causas**: CAUSAS_MUNICIPIO só tem 0, 1-14 e 15-29; não separa 1-4, 5-9, 10-14, 15-19 por causa, nem neonatal precoce, tardio e pós-neonatal.
10. **Série anual**: o EXPVIDA usa janelas de 5, 2 e 3 anos. Não há, nesta investigação, uma série anual externa validada que possa ser atribuída a Calazans et al. A antiga referência a arquivos `CALAZANS_*` foi identificada como erro de procedência; consultar `AVISO_ESTRUTURA_CALAZANS_INVALIDADA.md`.
11. **Denominadores**: avaliar o salto metodológico do POPSVS em 2022 (Censo 2022).

Motivo de não obter agora: esta sessão não tinha shell no notebook para rodar downloads do DATASUS, e o acesso externo da área de análise não foi usado para baixar dados em massa, conforme a instrução de não fazer downloads massivos sem necessidade.
