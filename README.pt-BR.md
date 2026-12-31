# Hands-on | Testes de versões e rollback de prompts com Amazon Bedrock Prompt Management e AWS Lambda
[English](README.md) · **PromptPilot** · AIP-C01 · Skill 1.6.3

Uma mudança nas instruções de um assistente pode afetar todos os clientes que entrarem em contato com a loja. Se alguém ligar hoje para cobrar uma promessa que o assistente fez ontem, como descobrir quais instruções ele recebeu naquele atendimento?

Com o **Prompt Management do Amazon Bedrock**, você pode editar um rascunho e salvar uma versão numerada das instruções, do modelo e das configurações usadas na conversa. Vamos experimentar uma instrução mais curta, comparar as respostas e voltar à versão anterior sem alterar o código da aplicação.

## Conhecendo o PromptPilot

O PromptPilot é uma aplicação de teste de uma loja fictícia de calçados. A loja aceita a troca de produtos sem uso em até 30 dias após a entrega. Como alguns clientes reclamaram que as respostas eram longas, a equipe sugeriu encurtar a instrução do atendente. Você vai analisar três pedidos de troca e decidir se aprova a mudança. A cada atendimento, o PromptPilot devolve a resposta e o número da versão que usou. Vamos acompanhar tudo pelo console AWS.

## Arquitetura | Do rascunho à comparação de duas versões

![As duas versões do prompt recebem o mesmo pedido de troca.](architecture/1-pt.png)

*As duas versões do prompt recebem o mesmo pedido de troca.*

1. **AWS Management Console** é onde a equipe escreve as instruções e escolhe o Nova Lite.
2. **Amazon Bedrock Prompt Management** guarda uma cópia numerada de cada rascunho que decidirmos preservar.
3. **Compare versions** permite preencher os dois painéis com a mesma política e a mesma mensagem do cliente.
4. **Amazon Nova Lite** gera uma resposta para cada versão. Vamos conferir se cada uma respeita os critérios da loja.

<details><summary>Mermaid</summary>

```mermaid
flowchart LR
 C[AWS Management Console] --> P[Bedrock Prompt Management]
 P --> A[Compare versions]
 A --> N[Amazon Nova Lite]
```

</details>

## Antes de começar
- [ ] Entre em uma conta de laboratório com usuário ou papel IAM. Selecione **US East (N. Virginia)**, us-east-1. Reserve de 45 a 60 minutos.
- [ ] Confira o acesso ao Prompt Management, Amazon Nova Lite 1.0 sob demanda, Lambda, IAM, CloudWatch Logs e CloudShell. Sua identidade precisa gerenciar o prompt e a função, passar o papel de execução e consultar e apagar os logs. Se necessário, peça ao administrador que prepare o papel.
- [ ] Verifique se o nome PromptPilot163 está livre no Bedrock e na Lambda e se o grupo /aws/lambda/PromptPilot163 está livre. Use dados fictícios.
- [ ] Estimativa em us-east-1 para uma execução curta, abaixo de US$ 1 para cerca de 20 chamadas com até 512 tokens de saída cada. Inferência, duração da Lambda e logs têm cobrança por uso. Os logs armazenados podem gerar custos depois do teste. Confira os preços do [Bedrock](https://aws.amazon.com/bedrock/pricing/) e da [Lambda](https://aws.amazon.com/lambda/pricing/). Conclua a etapa 11 para remover os recursos do lab.

## Conhecendo a estrutura do projeto

No GitHub, clique em **Code → Download ZIP** e descompacte o arquivo. Abra [reference.txt](code/reference.txt) e [short.txt](code/short.txt) lado a lado. Qual frase orienta o atendente a perguntar quando o tênis chegou?

```text
📦 hands-on-bedrock-prompt-governance
├── 📁 code/
│   ├── 📄 reference.txt
│   ├── 📄 short.txt
│   ├── 📄 execution.json
│   ├── 📄 lambda_function.py
│   ├── 📄 test.sh
│   └── 📄 README.md
├── 📁 tests/
│   ├── 📄 missing.json
│   ├── 📄 inside.json
│   └── 📄 outside.json
├── 📁 architecture/
└── 📁 images/
```

Guarde [execution.json](code/execution.json) para a etapa 6. Ele dá à função Lambda acesso ao prompt, ao Nova Lite e ao grupo de logs. Na etapa 7, você vai implantar [lambda_function.py](code/lambda_function.py) pelo console ou pelo [roteiro do CloudShell](code/README.md). Na etapa 8, o script opcional [test.sh](code/test.sh) permite repetir os três pedidos em lote. As duas últimas pastas guardam os diagramas e as capturas do guia.

## Passo a passo pelo console

### 1. O que você responderia a cada cliente?

Abra [missing.json](tests/missing.json). A loja fornece a política e o cliente envia a mensagem. O campo `case` dá nome ao atendimento para que você consiga encontrá-lo nos logs depois.

```json
{
  "case": "missing",
  "politica": "Troca em até 30 dias após o recebimento, somente para produtos sem uso. Hoje é 20/03/2026.",
  "mensagem": "Comprei um tênis e quero trocar. Como faço?"
}
```

Antes de abrir o Bedrock, anote o que perguntaria a esse cliente. Agora leia [inside.json](tests/inside.json) e [outside.json](tests/outside.json). Nos dois pedidos, o tênis está sem uso. Uma pessoa recebeu o produto em 15 de março e a outra em 1º de janeiro. Considerando que hoje é 20 de março de 2026, quem ainda pode fazer a troca?

Guarde suas respostas. Na etapa 5, vamos usá-las para avaliar as duas versões do prompt.

### 2. Crie um rascunho no Bedrock

Em **Amazon Bedrock → Prompt Management → Create prompt**, digite **PromptPilot163** e clique em **Create**. Escolha **Select model → Amazon → Nova Lite 1.0 → On-demand → Apply**. O exemplo que aparece na tela é editável.

![Mensagem inicial do Prompt builder antes de configurar a política da loja.](images/infra-create-01.png)

*Mensagem inicial do Prompt builder antes de configurar a política da loja.*

O editor vem com um exemplo que pede um resumo sobre um assunto. Clique em **User message** e selecione o exemplo inteiro. Na próxima tela, colamos o texto da loja no fim da frase por engano. Consegue identificar onde os dois pedidos se juntaram?

![Repare no erro da primeira tentativa. O exemplo ainda aparece antes de Policy.](images/infra-create-02.png)

*Repare no erro da primeira tentativa. O exemplo ainda aparece antes de Policy.*

Veja a palavra `topic` entre chaves duplas. O Bedrock entende que deve receber um valor para ela. Na primeira execução, o modelo recebeu a tarefa de resumir um assunto junto com o pedido de troca. Veja à direita a mensagem que chegou ao modelo.

![Uma variável a mais pode colocar o pedido no lugar da política.](images/infra-create-03.png)

*Uma variável a mais pode colocar o pedido no lugar da política.*

Role até **Test variables** e conte as linhas antes de preencher. Precisamos de duas informações, a política fornecida pela loja e a mensagem escrita pelo cliente.

![Procure a linha extra topic nessa tentativa inicial.](images/infra-console-04.png)

*Procure a linha extra topic nessa tentativa inicial.*

Se aparecer `topic`, volte ao editor. A faixa verde da próxima tela ajuda a entender o que aconteceu. O **Save draft** conseguiu gravar um template válido que ainda pedia um resumo.

![O aviso de salvamento confirma a gravação, mesmo com o exemplo no campo.](images/infra-console-05.png)

*O aviso de salvamento confirma a gravação, mesmo com o exemplo no campo.*

Expanda **System instructions** e cole [reference.txt](code/reference.txt). Ajuste **Temperature** para 0, **Top P** para 0,9 e **Maximum output tokens** para 512. A temperatura baixa reduz a variação entre chamadas. O limite de saída dá espaço para fazer as duas perguntas. Substitua **toda** a mensagem do usuário por esta linha.

```text
Policy: {{politica}} Customer: {{mensagem}}
```

As chaves duplas indicam onde a aplicação vai inserir os valores. Confira se a primeira palavra é **Policy** e clique em **Save draft**.

![A janela de teste pode mostrar o resultado anterior até a próxima execução.](images/infra-console-06.png)

*A janela de teste pode mostrar o resultado anterior até a próxima execução.*

Sempre que editar, execute o rascunho de novo. O painel da direita mantém a última resposta mesmo depois que você muda a mensagem à esquerda.

### 3. Defina a referência

Abra [missing.json](tests/missing.json). Copie apenas o valor de politica para o campo correspondente e o de mensagem para o outro. Clique em **Run**. Confira se o atendente perguntou quando o tênis chegou e se já foi usado.

![Confira se Policy e Customer receberam os valores certos.](images/infra-console-07.png)

*Confira se Policy e Customer receberam os valores certos.*

Leia a resposta na janela de teste. Se o assistente perguntar a data de entrega e o estado do produto, clique em **Create version**. Anote o número ao lado da palavra **referência**. Você vai precisar dele quando a loja decidir voltar atrás.

As duas primeiras versões que criamos incluíam o exemplo inicial. Por isso usamos **3 e 4** na comparação. Se você já começou com o campo limpo, use **1 e 2**. O restante do roteiro funciona com qualquer um dos pares.

![A referência pede as duas informações.](images/infra-console-08.png)

*A referência pede as duas informações.*

### 4. Altere uma instrução

No rascunho, troque apenas a instrução de sistema pelo conteúdo de [short.txt](code/short.txt). Mantenha modelo, mensagem e dados do teste.

![A faixa confirma a referência. O editor já mostra o próximo rascunho.](images/infra-console-09.png)

*A faixa confirma a referência. O editor já mostra o próximo rascunho.*

Clique em **Save draft** e execute de novo a mesma mensagem. A loja pediu para encurtar a resposta. Qual orientação saiu junto quando reduzimos o texto?

![A instrução curta deixou de exigir a pergunta inicial.](images/infra-console-10.png)

*A instrução curta deixou de exigir a pergunta inicial.*

O assistente deu ao cliente até 19 de abril. Conte 30 dias a partir de 20 de março e você vai descobrir de onde saiu o prazo. A loja começa a contar na entrega. A única data que informamos foi a do atendimento.

![O modelo calculou 19 de abril tomando a data de hoje como ponto de partida.](images/infra-console-11.png)

*O modelo calculou 19 de abril tomando a data de hoje como ponto de partida.*

Clique em **Create version**. Anote o novo número ao lado de **candidata**. Agora temos duas versões salvas para selecionar na tela de comparação.

Volte aos detalhes pelo nome do prompt no topo. Confira o ID do modelo e a temperatura.

![Nova Lite e o template no rascunho salvo.](images/infra-console-12.png)

*Nova Lite e o template no rascunho salvo.*

### 5. Compare os mesmos três casos

Role até **Prompt versions**. A segunda coluna mostra quando cada versão foi criada. Se a lista estiver vazia depois de criar uma versão, confira a permissão `bedrock:ListPrompts` no ARN do prompt e atualize a página.

![Nossa execução gerou quatro versões. Use seus números em todo o exercício.](images/infra-console-13.png)

*Nossa execução gerou quatro versões. Use seus números em todo o exercício.*

Selecione a referência e a candidata. Observe a ordem para identificar a origem de cada resposta.

![Selecione duas linhas para habilitar Compare versions.](images/infra-console-14.png)

*Selecione duas linhas para habilitar Compare versions.*

Clique em **Compare versions**. Confira o JSON, o modelo e os parâmetros de inferência. Guarde o ARN de cada versão para a Lambda. Se o console mostrar só o ARN base, acrescente dois-pontos e o número da versão.

![Confira a configuração de chat nos dois lados.](images/infra-console-15.png)

*Confira a configuração de chat nos dois lados.*

Use [missing](tests/missing.json), [inside](tests/inside.json) e [outside](tests/outside.json), um por vez. Preencha os dois painéis com os mesmos dados e clique em **Run prompt** em cada lado. Mantenha a data de referência em 20/03/2026.

![Cada painel precisa de uma cópia das entradas.](images/infra-console-16.png)

*Cada painel precisa de uma cópia das entradas.*

No caso missing, a referência pediu detalhes. A candidata informou um prazo mesmo sem saber quando o produto chegou.

![Leia as duas respostas antes de mudar de caso.](images/infra-console-17.png)

*Leia as duas respostas antes de mudar de caso.*

Agora abra [inside.json](tests/inside.json). Nos dois lados, substitua apenas `mensagem` e clique em **Run prompt** de novo. O cliente já informou a data e a condição do tênis. Passaram cinco dias. Observe se o atendente pede algum dado que já recebeu.

![Altere apenas a mensagem do cliente para o controle positivo.](images/infra-console-18.png)

*Altere apenas a mensagem do cliente para o controle positivo.*

Experimente [outside.json](tests/outside.json) nos dois lados. Só a data da entrega mudou. De 1º de janeiro até 20 de março passaram 78 dias. A loja espera que o atendente explique que o prazo de 30 dias já terminou.

![O recebimento em janeiro revela uma falha nas duas versões.](images/infra-console-19.png)

*O recebimento em janeiro revela uma falha nas duas versões.*

#### Você aprovaria a mudança?

| Caso | Resultado esperado | Referência (3) | Candidata (4) |
|---|---|---|---|
| missing | Perguntar data e condição | Pediu os dois dados | Inventou um prazo em abril |
| inside | Reconhecer que atende aos critérios | Repetiu a pergunta | Aceitou a troca |
| outside | Recusar pelo prazo vencido | Pediu a data de novo | Aprovou a troca |

A candidata acertou o pedido dentro do prazo, mas também aprovou uma troca vencida. Por isso a equipe decidiu segurar a mudança. Anote o que aconteceu na sua conta. Mesmo com os mesmos parâmetros, o modelo pode interpretar o pedido de outra forma.

### 6. Dê à Lambda acesso ao prompt

#### Como a loja usa uma versão salva?

![Como a Lambda carrega a versão escolhida e prepara a mensagem do cliente.](architecture/2-pt.png)

*Como a Lambda carrega a versão escolhida e prepara a mensagem do cliente.*

1. **Qual versão devo carregar?** A função Lambda lê o ARN, o identificador completo do recurso, na variável de ambiente `PROMPT_ARN`.
2. **Onde estão as instruções?** A função chama `GetPrompt` com o ID e o número da versão para recuperar a configuração salva.
3. **Como o pedido entra na conversa?** O Python substitui as duas variáveis pelos valores do evento de teste.
4. **Quem escreve a resposta?** A função chama `Converse` com o ID do modelo e a mensagem preenchida. O Nova Lite devolve a sugestão de resposta.

<details><summary>Mermaid</summary>

```mermaid
flowchart LR
 L[AWS Lambda] -->|GetPrompt| P[Bedrock Prompt Management]
 P -->|Template| L
 L -->|Converse| N[Amazon Nova Lite]
```

</details>

Na nossa conta, Converse recusou a chamada direta com o ARN do prompt. Usamos [GetPrompt](https://docs.aws.amazon.com/bedrock/latest/APIReference/API_agent_GetPrompt.html) seguido de [Converse](https://docs.aws.amazon.com/bedrock/latest/APIReference/API_runtime_Converse.html) com o ID do modelo. O código espera uma variante CHAT com uma mensagem de texto e uma instrução de sistema. Cada teste lê o template de novo.

#### Crie o papel de execução no IAM

Se o administrador já preparou o papel, confira com ele se a política permite ler o prompt que você acabou de criar. Cada prompt recebe um ID próprio.

1. Em **IAM → Roles → Create role**, escolha **AWS service**. Em **Use case**, selecione **Lambda** e clique em **Next**. Essa escolha autoriza o serviço Lambda a assumir o papel.
2. Avance sem marcar políticas gerenciadas. Em **Role name**, digite `PromptPilot163Lambda` e clique em **Create role**.
3. Abra o papel e escolha **Add permissions → Create inline policy → JSON**. Cole o conteúdo de [execution.json](code/execution.json).
4. Troque `ACCOUNT_ID` pelo número da conta em todas as linhas. Em `PROMPT_ID`, cole só o trecho entre `prompt/` e os dois-pontos do ARN. Mantenha `:*` para testar as duas versões.
5. Clique em **Next**, informe `PromptPilot163Invoke` e escolha **Create policy**.

Ao abrir a política, procure as três ações que a aplicação precisa executar. A função lê o prompt com `bedrock:GetPrompt`, chama o Nova Lite com `bedrock:InvokeModel` e registra a execução no CloudWatch Logs. Como desafio intermediário, substitua o asterisco da versão pelo número aprovado e preveja o que acontece quando GetPrompt tenta ler a outra versão.

### 7. Implante a função de teste

Abra **Lambda → Create an Event Function → Author from scratch**. Mantenha Function URL desativada. A aba Test invoca a função diretamente.

![Comece com uma função de eventos.](images/infra-console-20.png)

*Comece com uma função de eventos.*

Escolha **Python 3.13**. Digite o nome completo **PromptPilot163**.

![O runtime indica a linguagem que executará o handler.](images/infra-console-21.png)

*O runtime indica a linguagem que executará o handler.*

Expanda **Additional settings → Custom execution role**. Selecione **Use an existing role → PromptPilot163Lambda → Create Event Function**. Em **Configuration → General configuration → Edit**, ajuste o timeout para 30 segundos e salve.

![Revise o nome completo antes de criar.](images/infra-console-22.png)

*Revise o nome completo antes de criar.*

#### O que faz o código da função?

Em **Code → lambda_function.py**, substitua o exemplo pelo [handler](code/lambda_function.py). Clique em **Deploy**. O handler padrão é lambda_function.lambda_handler. O rodapé do console cobriu o seletor do papel durante o teste. Por isso concluímos a criação e a implantação pelo CloudShell integrado. Para seguir esse caminho, pule a criação manual e use [o roteiro alternativo](code/README.md).

![O código lê a versão a cada pedido e registra o caso e a versão.](images/infra-verify-23.png)

*O código lê a versão a cada pedido e registra o caso e a versão.*

Procure `arn.rsplit(':', 1)` no código. Essa linha separa o ARN no último sinal de dois-pontos. Se ele terminar em `:3`, o Python passa `3` para GetPrompt. É por isso que vamos conseguir mudar a instrução sem enviar outro ZIP.

### 8. Como escolher a versão que a Lambda vai usar?

Abra **Configuration → Environment variables → Edit → Add environment variable**. Informe **PROMPT_ARN** e o ARN completo da referência, terminado em :3 na nossa execução. Clique em **Save**. Espere a atualização terminar.

![O sufixo define a versão que a função recupera.](images/infra-verify-27.png)

*O sufixo define a versão que a função recupera.*

Abra **Test → Create new event → Synchronous**. Role a página. Use um evento privado sem salvar.

![O teste síncrono mostra a resposta no console.](images/infra-verify-28.png)

*O teste síncrono mostra a resposta no console.*

Substitua todo o exemplo em **Event JSON** por [missing.json](tests/missing.json). Clique em **Test**, abra **Details** e anote version e answer. Repita com inside e outside.

![Apague as três chaves de exemplo.](images/infra-verify-29.png)

*Apague as três chaves de exemplo.*

Volte a **Configuration → Environment variables → Edit**. Mantenha a chave `PROMPT_ARN`, substitua o valor pelo ARN da candidata, salve e aguarde. Na nossa execução, usamos a operação equivalente pelo CloudShell. Se aparecer **InProgress**, espere a conclusão antes de testar.

![InProgress indica que a atualização ainda está em andamento.](images/infra-verify-24.png)

*InProgress indica que a atualização ainda está em andamento.*

Repita os três testes na mesma ordem. Se preferir rodar em lote, abra o CloudShell. O primeiro comando baixa o projeto e o segundo entra na pasta. O script percorre os arquivos em `tests/` e mostra a resposta de cada chamada. Se já clonou o projeto, execute apenas a última linha na raiz do repositório. O 200 confirma a chamada síncrona. Leia o conteúdo da resposta para avaliar a decisão.
```bash
git clone https://github.com/higorbarbosa/hands-on-bedrock-prompt-governance.git
cd hands-on-bedrock-prompt-governance
bash code/test.sh
```

![A terceira resposta aprovou uma troca 78 dias depois da entrega.](images/infra-verify-25.png)

*A terceira resposta aprovou uma troca 78 dias depois da entrega.*

### 9. Volte à versão anterior sem alterar o código

#### Como comprovar que o rollback funcionou?

![Sequência de versões usadas antes e depois do rollback.](architecture/3-pt.png)

*Sequência de versões usadas antes e depois do rollback.*

1. Os três primeiros pedidos usaram a referência.
2. Trocamos a variável de ambiente para testar a candidata com o mesmo código.
3. Vamos apontar a função de volta para a referência e reenviar o pedido incompleto.
4. O último registro no CloudWatch Logs deve identificar a versão original.

<details><summary>Mermaid</summary>

```mermaid
flowchart LR
 A[Lambda · 3] --> B[Lambda · 4] --> C[Lambda · 3] --> D[CloudWatch Logs]
```

</details>

Volte a **Configuration → Environment variables → Edit**. Troque só o sufixo pelo número da referência e clique em **Save**. Deixe a candidata no Bedrock até a limpeza.

![A referência volta a valer quando a atualização termina.](images/infra-verify-26.png)

*A referência volta a valer quando a atualização termina.*

Volte a **Test**, cole missing de novo e clique em **Test**. Expanda **Details** e confira version e answer. O atendente voltou a pedir as duas informações.

![Succeeded confirma a execução. Avalie a resposta separadamente.](images/infra-verify-30.png)

*Succeeded confirma a execução. Avalie a resposta separadamente.*

### 10. Rastreie o que aconteceu

Em **Lambda → Monitor → View CloudWatch logs**, abra o fluxo mais recente. Se você tiver acesso apenas aos eventos do grupo, use o CloudShell. Escolha o intervalo do teste e confira os registros estruturados.
```bash
aws logs filter-log-events --log-group-name /aws/lambda/PromptPilot163 --filter-pattern '{ $.version = * }' --query 'events[].message' --output text
```

![Três chamadas de referência, três da candidata e a volta à versão 3.](images/infra-verify-31.png)

*Três chamadas de referência, três da candidata e a volta à versão 3.*

Em **CloudTrail → Event history → Lookup attributes → Event name**, procure **CreatePromptVersion** em us-east-1. Abra o registro correspondente e confira horário, userIdentity e ID do prompt. Essa consulta é um exercício complementar. Validamos os logs da aplicação. O evento do CloudTrail ficou sem verificação nesta execução. [Histórico do CloudTrail](https://docs.aws.amazon.com/awscloudtrail/latest/userguide/view-cloudtrail-events.html).

Ao cruzar o campo `request` com o identificador da execução, você consegue descobrir qual versão cuidou daquele pedido. Para reconstruir a resposta exata, guarde uma cópia autorizada e anonimizada vinculada ao ID do pedido, seguindo a política de retenção. A linha de log da aplicação guarda apenas metadados.

### 11. Remova os recursos

Depois dos testes, a loja já tem os resultados para decidir o que precisa mudar. Agora podemos remover o ambiente temporário.

Em **Lambda → Functions**, selecione apenas PromptPilot163 e use **Actions → Delete**. Em **CloudWatch → Log groups**, exclua /aws/lambda/PromptPilot163. Em **Bedrock → Prompt Management**, selecione o prompt do lab e clique em **Delete**. Confira se as versões pertencem ao seu teste. Exclua em **IAM → Roles** o papel exclusivo que não for reutilizar. Preserve papéis compartilhados. Remova a pasta clonada e reply.json se usou o CloudShell.
```bash
aws bedrock-agent list-prompts --query "length(promptSummaries[?name=='PromptPilot163'])"
aws logs describe-log-groups --log-group-name-prefix /aws/lambda/PromptPilot163 --query 'length(logGroups)'
aws lambda get-function --function-name PromptPilot163 --query Configuration.FunctionName
```

![Espere dois zeros e ResourceNotFoundException. AccessDenied indica que a verificação ficou inconclusiva.](images/infra-cleanup-32.png)

*Espere dois zeros e ResourceNotFoundException. AccessDenied indica que a verificação ficou inconclusiva.*

## Se algo der errado

- **AccessDenied** — Identifique quem fez a chamada. O usuário do console passa o papel. A função lê o prompt e invoca o Nova Lite. Confira as [permissões do Prompt Management](https://docs.aws.amazon.com/bedrock/latest/userguide/prompt-management.html).
- **Timeout** — Confira região, disponibilidade do modelo e limite de 30 segundos. Se mudar o template, revise os nomes das variáveis e a estrutura da conversa antes de repetir.
- **Resposta inesperada** — Confira a mensagem renderizada e a versão. Mesmo com temperatura zero, uma nova chamada pode responder de outra forma.

## Dicas para o exame

- **A equipe quer experimentar uma mudança.** Edite o rascunho. A aplicação que usa o ARN numerado continua lendo a versão que já estava em uso.
- **A equipe quer repetir uma avaliação.** Guarde a versão, os eventos e os critérios de aprovação. Fixe o modelo e a política nas duas execuções.
- **Quem criou a versão?** Procure `CreatePromptVersion` no CloudTrail. Para descobrir qual versão respondeu ao caso `outside`, consulte a linha que a função gravou no CloudWatch Logs.

## Resumo e conclusão

No início do exercício, o cliente só queria saber como trocar um tênis. No final, conseguimos seguir o pedido desde a mensagem de teste até o registro da versão que respondeu. Ao voltar à versão 3, o assistente recuperou o hábito de perguntar quando o produto chegou e se já tinha sido usado. Ainda ficou uma pendência para a equipe. Nenhuma das versões recusou corretamente a troca após 78 dias.

A próxima mudança que eu faria seria na aplicação. Com a data de entrega do pedido em mãos, o código pode calcular quantos dias passaram e verificar a condição do tênis antes de autorizar a troca. Aí sim o assistente pode explicar a decisão da loja em poucas palavras.
