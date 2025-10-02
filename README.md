# Case de Engenharia de Dados - Solução para BEES

Este projeto implementa um pipeline de dados que consome informações da API Open Brewery DB, processa os dados seguindo a arquitetura Medallion e os armazena em um Data Lake simulado.

## Arquitetura e Design Choices

A solução foi construída utilizando uma abordagem simplificada e robusta, focada na reprodutibilidade e na clareza do código.

-   **Containerização com Docker:** Para garantir que o ambiente seja 100% reprodutível e isolado, toda a aplicação (Python, Java e PySpark) roda dentro de um único contêiner Docker. Isso cumpre o requisito de containerização e facilita a execução em qualquer máquina.
-   **Orquestração Simplificada:** A orquestração é gerenciada por um script `main.py`. Este script controla o fluxo de execução (ingestão -> processamento), garante a limpeza do ambiente antes de cada execução (idempotência) e implementa uma lógica de retentativas para lidar com falhas, cumprindo os requisitos de orquestração de forma pragmática.
-   **Processamento com PySpark:** A transformação dos dados é feita com PySpark, a ferramenta ideal para processamento em larga escala e uma das preferidas no desafio.

## Estrutura de Pastas (Data Lake)

O pipeline gera os dados na pasta `datalake/`, seguindo a arquitetura Medallion:
-   **`datalake/bronze`**: Armazena os dados brutos da API em formato JSON.
-   **`datalake/silver`**: Armazena os dados limpos e transformados em formato Parquet, particionados por `state`.
-   **`datalake/gold`**: Armazena a camada analítica agregada, com a contagem de cervejarias por tipo e estado.

## Como Executar o Projeto

**Pré-requisitos:**
* Docker Desktop instalado e rodando.

**Passos:**

1.  **Construa a Imagem Docker:**
    No terminal, na raiz do projeto, execute o comando abaixo. Ele vai ler o `Dockerfile` e montar o ambiente.
    ```bash
    docker build -t bees-solution-2 .
    ```

2.  **Execute o Pipeline:**
    Este comando inicia o contêiner. Ele irá rodar o pipeline e mapear a pasta `datalake` de dentro do contêiner para a sua máquina local.
    ```bash
    docker run --rm -v "$(pwd)/datalake:/app/datalake" bees-solution-2
    ```
    Ao final da execução, os dados estarão na sua pasta `datalake` local.

## Monitoramento e Alertas

A estratégia de monitoramento para esta arquitetura seria:
-   **Logs do Contêiner:** A saída do `docker run` já serve como um log detalhado. Em produção, esses logs seriam centralizados em uma ferramenta como AWS CloudWatch, Azure Monitor ou ELK Stack.
-   **Alertas:** O bloco `except` no `main.py` é o ponto ideal para emitir alertas. Em caso de falha após todas as retentativas, uma função seria chamada para enviar uma notificação para um canal do Slack ou um e-mail para a equipe de dados.
-   **Qualidade de Dados:** Validações (ex: checagem de nulos, contagem de linhas) seriam adicionadas no script `src/processing.py`. Se uma validação falhar, ela levantaria uma exceção, que seria capturada pelo orquestrador `main.py` e acionaria um alerta.



### Nota sobre a Escolha da Ferramenta de Processamento (Pandas vs. PySpark)

Minha abordagem inicial para este desafio foi utilizar PySpark para a camada de processamento, conforme sugerido como preferencial no case. No entanto, durante a configuração do ambiente Docker local, encontrei alguns desafios de incompatibilidade entre as versões do Spark, da JVM e a arquitetura da minha máquina, que estavam impedindo a execução estável do pipeline.

Diante disso, tomei a decisão técnica de migrar a lógica para uma stack puramente Python com a biblioteca Pandas, por ser uma abordagem mais robusta e direta para este cenário. Minha decisão se baseou nos seguintes pontos:

1.  **Adequação à Escala:** A volumetria de dados consumida da API não justificava a complexidade de um motor de processamento distribuído. Para este volume, o Pandas é extremamente performático.
2.  **Eficiência e Simplicidade:** A solução com Pandas se mostrou mais leve e direta, eliminando o overhead de inicialização da Spark Session e da JVM. Isso resultou em um ambiente Docker mais simples e uma execução mais rápida.
3.  **Foco na Lógica de Negócio:** Mudar a ferramenta me permitiu focar 100% em entregar um pipeline funcional que cumpre todos os requisitos lógicos do desafio — arquitetura Medallion, particionamento e agregação — sem ser bloqueado por um problema de infraestrutura local.

Apesar da troca, fiz questão de implementar manualmente a lógica de particionamento por `state` no script de processamento, demonstrando o mesmo conceito de otimização de leitura que seria usado no Spark.