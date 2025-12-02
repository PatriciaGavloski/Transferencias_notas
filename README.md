Automação de Extração, Processamento e Envio de XMLs Fiscais para API Dootax

Este projeto implementa uma automação completa para extração, armazenamento e envio de arquivos XML de Notas Fiscais Eletrônicas (NF-e) para a API da Dootax, garantindo eficiência, segurança e rastreabilidade no processo fiscal.
O sistema conecta-se a um banco Oracle, busca notas com ICMS Difal e ICMS Retido conforme regras específicas de cada empresa, salva os XMLs localmente e realiza o envio automático, mantendo logs completos de auditoria.

🚀 Objetivo do Sistema

Automatizar o processo de integração fiscal, eliminando procedimentos manuais e assegurando:

Processamento seguro e eficiente

Evita duplicidade de envio

Rastreabilidade completa do fluxo

Compatibilidade com múltiplas empresas e regras fiscais diversas

⚙️ Principais Funcionalidades
✔ 1. Conexão ao Banco Oracle

Utiliza Oracle Instant Client para estabelecer conexão e realizar consultas SQL de alto desempenho, com tratamento de exceções e reconexão segura.

✔ 2. Identificação de Empresas Habilitadas

O sistema consulta empresas configuradas para utilizar a plataforma Dootax, retornando:

Alias Dootax

Token de autenticação

URL de envio

Código de empresa e revenda

Somente empresas habilitadas são processadas.

✔ 3. Busca de Notas Fiscais (Difal e ICMS Retido)

São executadas consultas distintas para:

🔹 ICMS Difal

Notas com valores de ICMS Partilhado (UF destino).

🔹 ICMS Retido

Notas com valores de ICMS retido.

As regras variam conforme:

Empresa

Revenda

UF do cliente

Tipo da transação

Última data de processamento

Isso garante que apenas notas válidas e dentro das regras fiscais sejam coletadas.

✔ 4. Controle de Última Execução

O arquivo execution_log.json registra o último horário em que o sistema foi executado.

As consultas ao banco usam este timestamp para impedir reprocessamento.

✔ 5. Geração de Arquivos XML

Para cada nota retornada:

O XML é extraído do banco

O conteúdo é salvo em arquivo com o padrão:

EMPRESA_REVENDA_NUMERONOTA.xml


Os arquivos são armazenados em um diretório configurado

✔ 6. Envio Automático para a API Dootax

O sistema:

Lê cada XML

Converte em Base64

Monta o payload JSON

Envia via POST

Registra os arquivos enviados em sent_files.log

A automação garante que nenhum arquivo seja reenviado.

✔ 7. Logs e Rastreamento Completo

O sistema utiliza três camadas de log:

Log	Função
execution_log.json	Controla o timestamp da última execução
sent_files.log	Armazena os nomes dos arquivos enviados
daily_log.json (template)	Previsto para auditorias diárias

Esses logs garantem rastreabilidade completa e documentação detalhada do fluxo.

✔ 8. Limpeza Automática do Diretório

Após o envio de todos os arquivos, o diretório onde os XMLs são armazenados é completamente limpo, evitando acúmulo e garantindo organização.

✔ 9. Fluxo Principal

O fluxo completo executado pela função main():

Conecta ao banco Oracle

Lê o último horário de execução

Busca empresas habilitadas

Para cada empresa:

Busca notas Difal

Gera XMLs

Envia para API

Busca notas ICMS

Gera XMLs

Envia para API

Atualiza o horário de execução

Limpa o diretório

Fecha a conexão

🧩 Arquitetura Geral
Oracle Database
       ↓
Busca de Notas (ICMS & DIFAL)
       ↓
Geração de XMLs
       ↓
Envio para API Dootax
       ↓
Registro de Logs (execução e enviados)
       ↓
Limpeza do Diretório

🛠️ Tecnologias Utilizadas

Python 3.10+

OracleDB (oracledb)

Requests

JSON

Base64

Manipulação de arquivos (os)

📦 Resultados e Benefícios

Reduz tempo operacional

Remove processos manuais repetitivos

Minimiza erros humanos

Garantia de rastreabilidade via logs

Sistema modular, escalável e de fácil manutenção



Paralelização por empresa
