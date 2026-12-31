# Hands-on | Testes de versões e rollback de prompts com Amazon Bedrock Prompt Management e AWS Lambda

[English](README.md) · **PromptPilot** · AIP-C01 · Skill 1.6.3

Quando uma equipe muda as instruções de um assistente, o atendimento pode mudar mesmo que ninguém tenha mexido no código. Se um cliente reclamar da resposta que recebeu ontem, como descobrir qual instrução estava em uso? E como voltar à anterior no meio do expediente?

O Amazon Bedrock Prompt Management mantém um rascunho editável e permite salvar versões numeradas. Cada versão guarda o texto, o modelo e as configurações de inferência. Vamos comparar duas versões, escolher qual delas a função Lambda usa e conferir a volta à versão anterior nos logs.

## Conhecendo o PromptPilot

O PromptPilot é uma aplicação de teste para o atendimento de uma loja de calçados. A equipe quer encurtar as respostas. Um cliente pergunta como trocar um tênis sem dizer quando o recebeu nem se chegou a usá-lo. Você aprovaria uma resposta mais curta que inventasse uma data limite?

Você vai fazer o papel de quem escreve as instruções e de quem revisa a mudança. A função devolve uma sugestão de resposta. Os dois guias usam as mesmas mensagens fictícias em português para facilitar a comparação.

## Como funciona a comparação

![PromptPilot 1](architecture/1-pt.png)

**1.** Abra o console AWS. **2.** Salve as duas instruções em versões separadas. **3.** Preencha os dois painéis com as mesmas entradas. **4.** Confira as respostas do Nova Lite com a política da loja.

## Pré-requisitos

- [ ] Entre em uma conta de laboratório com usuário ou papel IAM. Selecione **US East (N. Virginia)**, us-east-1. Reserve de 45 a 60 minutos.
- [ ] Confira o acesso ao Prompt Management, Amazon Nova Lite 1.0 sob demanda, Lambda, IAM, CloudWatch Logs e CloudShell. Sua identidade precisa gerenciar o prompt e a função, passar o papel de execução e consultar e apagar os logs. Se necessário, peça ao administrador que prepare o papel.
- [ ] Verifique se o nome PromptPilot163 está livre no Bedrock e na Lambda e se o grupo /aws/lambda/PromptPilot163 está livre. Use dados fictícios.

Estimativa em us-east-1 em dezembro de 2026, abaixo de US$ 1 para cerca de 20 chamadas curtas com até 512 tokens de saída cada. Inferência, duração da Lambda e logs têm cobrança por uso. Os logs armazenados podem gerar custos depois do teste. Confira os preços do [Bedrock](https://aws.amazon.com/bedrock/pricing/) e da [Lambda](https://aws.amazon.com/lambda/pricing/).

## Conhecendo a estrutura do projeto

📂 **code/** reúne as instruções, a política de execução e a aplicação. 📂 **tests/** traz os três eventos. Abra cada arquivo no GitHub e use **Copy raw file**. Clonar é opcional.
- 📄 [reference.txt](code/reference.txt) · [short.txt](code/short.txt) — instruções de sistema de cada versão.
- 📄 [execution.json](code/execution.json) — permissões do papel de execução da Lambda.
- 📄 [lambda_function.py](code/lambda_function.py) — recupera um template de conversa e chama o modelo.
- 📄 [test.sh](code/test.sh) — repete os três testes pelo CloudShell.

☁️ Você vai criar um prompt com duas versões, um papel IAM se precisar e uma função Lambda. A primeira chamada cria um grupo de logs. A aba Test da função faz o papel do balcão da loja.

## 1. Crie um rascunho no Bedrock

Em **Amazon Bedrock → Prompt Management → Create prompt**, digite **PromptPilot163** e clique em **Create**. Escolha **Select model → Amazon → Nova Lite 1.0 → On-demand → Apply**. O exemplo que aparece na tela é editável.

![Localize o exemplo no editor.](images/infra-create-01.png)

*Localize o exemplo no editor.*

Expanda **System instructions** e cole [reference.txt](code/reference.txt). Defina a temperatura como 0, mantenha top P em 0,9 e o limite em 512 tokens. Clique na mensagem do usuário, selecione todo o conteúdo e substitua por esta linha.
~~~
Policy: {{politica}} Customer: {{mensagem}}
~~~

![Repare no erro da primeira tentativa. O exemplo ainda aparece antes de Policy.](images/infra-create-02.png)

*Repare no erro da primeira tentativa. O exemplo ainda aparece antes de Policy.*

Na primeira tentativa, deixamos o exemplo no campo. A variável extra topic deslocou os valores do teste. Descartamos as duas primeiras versões da comparação. Confira a mensagem renderizada antes de salvar.

![Uma variável a mais pode colocar o pedido no lugar da política.](images/infra-create-03.png)

*Uma variável a mais pode colocar o pedido no lugar da política.*

Role até **Test variables**. Devem aparecer apenas politica e mensagem. Os valores de teste são temporários.

![Procure a linha extra topic nessa tentativa inicial.](images/infra-console-04.png)

*Procure a linha extra topic nessa tentativa inicial.*

Clique em **Save draft**. O texto continua editável. Use **Create version** quando quiser congelar uma cópia.

![O aviso de salvamento confirma a gravação, mesmo com o exemplo no campo.](images/infra-console-05.png)

*O aviso de salvamento confirma a gravação, mesmo com o exemplo no campo.*

Depois de apagar o exemplo, revise a linha inteira que começa com Policy.

![A janela de teste pode mostrar o resultado anterior até a próxima execução.](images/infra-console-06.png)

*A janela de teste pode mostrar o resultado anterior até a próxima execução.*

## 2. Defina a referência

Abra [missing.json](tests/missing.json). Copie apenas o valor de politica para o campo correspondente e o de mensagem para o outro. Clique em **Run**. Confira se o atendente perguntou quando o tênis chegou e se já foi usado.

![Confira se Policy e Customer receberam os valores certos.](images/infra-console-07.png)

*Confira se Policy e Customer receberam os valores certos.*

Clique em **Create version** e anote o número. Num prompt novo, a primeira versão costuma ser 1. Nossa referência é a **3** por causa dos testes anteriores.

![A referência pede as duas informações.](images/infra-console-08.png)

*A referência pede as duas informações.*

## 3. Altere uma instrução

No rascunho, troque apenas a instrução de sistema pelo conteúdo de [short.txt](code/short.txt). Mantenha modelo, mensagem e dados do teste.

![A faixa confirma a referência. O editor já mostra o próximo rascunho.](images/infra-console-09.png)

*A faixa confirma a referência. O editor já mostra o próximo rascunho.*

Clique em **Save draft → Run**. De onde saiu a data de recebimento? O cliente ainda não a informou.

![A instrução curta deixou de exigir a pergunta inicial.](images/infra-console-10.png)

*A instrução curta deixou de exigir a pergunta inicial.*

Leia a resposta antes de clicar em **Create version**. Anote o novo número como candidato.

![O modelo calculou 19 de abril tomando a data de hoje como ponto de partida.](images/infra-console-11.png)

*O modelo calculou 19 de abril tomando a data de hoje como ponto de partida.*

Volte aos detalhes pelo nome do prompt no topo. Confira o ID do modelo e a temperatura.

![Nova Lite e o template no rascunho salvo.](images/infra-console-12.png)

*Nova Lite e o template no rascunho salvo.*

## 4. Compare os mesmos três casos

Role até **Prompt versions**. Se a lista aparecer vazia após salvar, confira bedrock:ListPrompts no ARN do prompt e atualize a página.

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

No caso inside, passaram cinco dias de 15 a 20 de março. O tênis sem uso atende aos dois critérios. Confira se alguma versão pede que o cliente repita esses dados.

![Altere apenas a mensagem do cliente para o controle positivo.](images/infra-console-18.png)

*Altere apenas a mensagem do cliente para o controle positivo.*

No caso outside, já passaram 78 dias. A versão curta aprovou a troca. A referência pediu a data outra vez. As duas falharam no critério de recusar o pedido. Três exemplos ajudam a detectar uma regressão, mas são insuficientes para estimar a precisão geral.

![O recebimento em janeiro revela uma falha nas duas versões.](images/infra-console-19.png)

*O recebimento em janeiro revela uma falha nas duas versões.*

## 5. Dê à Lambda acesso ao prompt

![PromptPilot 2](architecture/2-pt.png)

**1.** A Lambda lê PROMPT_ARN. **2.** GetPrompt recupera a versão numerada. **3.** O código preenche as duas variáveis de uma mensagem de usuário. **4.** Converse recebe o ID do modelo, as instruções e os parâmetros salvos.

Na nossa conta, Converse recusou a chamada direta com o ARN do prompt. Usamos [GetPrompt](https://docs.aws.amazon.com/bedrock/latest/APIReference/API_agent_GetPrompt.html) seguido de [Converse](https://docs.aws.amazon.com/bedrock/latest/APIReference/API_runtime_Converse.html) com o ID do modelo. O código espera uma variante CHAT com uma mensagem de texto e uma instrução de sistema. Cada teste lê o template de novo.

Abra **IAM → Roles → Create role → AWS service → Lambda → Next**. Avance sem políticas gerenciadas, digite **PromptPilot163Lambda** e crie o papel. Abra o papel e selecione **Add permissions → Create inline policy → JSON**. Cole [execution.json](code/execution.json), trocando ACCOUNT_ID pelo número da conta e PROMPT_ID pelo ID após prompt/ e antes dos dois-pontos. Salve como **PromptPilot163Invoke**. Se o papel já existir, confira o escopo com o responsável antes de reutilizá-lo.

A política de confiança permite que a Lambda assuma o papel. As permissões permitem ler versões de um prompt, invocar o Nova Lite e gravar os logs da função. Como desafio intermediário, substitua o asterisco da versão pelo número aprovado e preveja o que acontece quando GetPrompt tenta ler a outra versão.

## 6. Implante a função de teste

Abra **Lambda → Create an Event Function → Author from scratch**. Mantenha Function URL desativada. A aba Test invoca a função diretamente.

![Comece com uma função de eventos.](images/infra-console-20.png)

*Comece com uma função de eventos.*

Escolha **Python 3.13**. Digite o nome completo **PromptPilot163**.

![O runtime indica a linguagem que executará o handler.](images/infra-console-21.png)

*O runtime indica a linguagem que executará o handler.*

Expanda **Additional settings → Custom execution role**. Selecione **Use an existing role → PromptPilot163Lambda → Create Event Function**. Em **Configuration → General configuration → Edit**, ajuste o timeout para 30 segundos e salve.

![Revise o nome completo antes de criar.](images/infra-console-22.png)

*Revise o nome completo antes de criar.*

Em **Code → lambda_function.py**, substitua o exemplo pelo [handler](code/lambda_function.py). Clique em **Deploy**. O handler padrão é lambda_function.lambda_handler. O rodapé do console cobriu o seletor do papel durante o teste. Por isso concluímos a criação e a implantação pelo CloudShell integrado. Para seguir esse caminho, pule a criação manual e use [o roteiro alternativo](code/README.md).

![O código lê a versão a cada pedido e registra o caso e a versão.](images/infra-verify-23.png)

*O código lê a versão a cada pedido e registra o caso e a versão.*

## 7. Fixe a referência e experimente a candidata

Abra **Configuration → Environment variables → Edit → Add environment variable**. Informe **PROMPT_ARN** e o ARN completo da referência, terminado em :3 na nossa execução. Clique em **Save**. Espere a atualização terminar.

![O sufixo define a versão que a função recupera.](images/infra-verify-27.png)

*O sufixo define a versão que a função recupera.*

Abra **Test → Create new event → Synchronous**. Role a página. Use um evento privado sem salvar.

![O teste síncrono mostra a resposta no console.](images/infra-verify-28.png)

*O teste síncrono mostra a resposta no console.*

Substitua todo o exemplo em **Event JSON** por [missing.json](tests/missing.json). Clique em **Test**, abra **Details** e anote version e answer. Repita com inside e outside.

![Apague as três chaves de exemplo.](images/infra-verify-29.png)

*Apague as três chaves de exemplo.*

Troque PROMPT_ARN pelo ARN da candidata, salve e aguarde. Na nossa execução, usamos a operação equivalente pelo CloudShell.

![InProgress indica que a atualização ainda está em andamento.](images/infra-verify-24.png)

*InProgress indica que a atualização ainda está em andamento.*

Repita os três testes na mesma ordem. Para rodar em lote, use os comandos abaixo no CloudShell na raiz do repositório. O 200 confirma a chamada síncrona. Leia o conteúdo da resposta para avaliar a decisão.
~~~bash
git clone https://github.com/higorbarbosa/hands-on-bedrock-prompt-governance.git
cd hands-on-bedrock-prompt-governance
bash code/test.sh
~~~

![A terceira resposta aprovou uma troca 78 dias depois da entrega.](images/infra-verify-25.png)

*A terceira resposta aprovou uma troca 78 dias depois da entrega.*


## 8. Restaure a referência e confira o resultado

![PromptPilot 3](architecture/3-pt.png)

**1.** Comece com a referência. **2.** Teste a candidata no ambiente isolado. **3.** Restaure o ARN anterior em Configuration. **4.** Relacione os IDs das chamadas às versões no CloudWatch.

Volte a **Configuration → Environment variables → Edit**. Troque só o sufixo pelo número da referência e clique em **Save**. Deixe a candidata no Bedrock até a limpeza.

![A referência volta a valer quando a atualização termina.](images/infra-verify-26.png)

*A referência volta a valer quando a atualização termina.*

Volte a **Test**, cole missing de novo e clique em **Test**. Expanda **Details** e confira version e answer. O atendente voltou a pedir as duas informações.

![Succeeded confirma a execução. Avalie a resposta separadamente.](images/infra-verify-30.png)

*Succeeded confirma a execução. Avalie a resposta separadamente.*


## 9. Rastreie o que aconteceu

Em **Lambda → Monitor → View CloudWatch logs**, abra o fluxo mais recente. Se você tiver acesso apenas aos eventos do grupo, use o CloudShell. Escolha o intervalo do teste e confira os registros estruturados.
~~~bash
aws logs filter-log-events --log-group-name /aws/lambda/PromptPilot163 --filter-pattern '{ $.version = * }' --query 'events[].message' --output text
~~~

![Três chamadas de referência, três da candidata e a volta à versão 3.](images/infra-verify-31.png)

*Três chamadas de referência, três da candidata e a volta à versão 3.*

Em **CloudTrail → Event history → Lookup attributes → Event name**, procure **CreatePromptVersion** em us-east-1. Abra o registro correspondente e confira horário, userIdentity e ID do prompt. Essa consulta é um exercício complementar. Validamos os logs da aplicação. O evento do CloudTrail ficou sem verificação nesta execução. [Histórico do CloudTrail](https://docs.aws.amazon.com/awscloudtrail/latest/userguide/view-cloudtrail-events.html).

O registro da aplicação mostra a versão solicitada. Para reconstruir a resposta exata, guarde uma cópia autorizada e anonimizada vinculada ao ID do pedido, seguindo a política de retenção. A linha de log da aplicação guarda apenas metadados.

## 10. Limpeza

Em **Lambda → Functions**, selecione apenas PromptPilot163 e use **Actions → Delete**. Em **CloudWatch → Log groups**, exclua /aws/lambda/PromptPilot163. Em **Bedrock → Prompt Management**, selecione o prompt do lab e clique em **Delete**. Confira se as versões pertencem ao seu teste. Exclua em **IAM → Roles** o papel exclusivo que não for reutilizar. Preserve papéis compartilhados. Remova a pasta clonada e reply.json se usou o CloudShell.
~~~bash
aws bedrock-agent list-prompts --query "length(promptSummaries[?name=='PromptPilot163'])"
aws logs describe-log-groups --log-group-name-prefix /aws/lambda/PromptPilot163 --query 'length(logGroups)'
aws lambda get-function --function-name PromptPilot163 --query Configuration.FunctionName
~~~

![Espere dois zeros e ResourceNotFoundException. AccessDenied indica que a verificação ficou inconclusiva.](images/infra-cleanup-32.png)

*Espere dois zeros e ResourceNotFoundException. AccessDenied indica que a verificação ficou inconclusiva.*


## Solução de problemas

- **AccessDenied** — Identifique quem fez a chamada. O usuário do console passa o papel. A função lê o prompt e invoca o Nova Lite. Confira as [permissões do Prompt Management](https://docs.aws.amazon.com/bedrock/latest/userguide/prompt-management.html).
- **Timeout** — Confira região, disponibilidade do modelo e limite de 30 segundos. Se mudar o template, revise os nomes das variáveis e a estrutura da conversa antes de repetir.
- **Resposta inesperada** — Confira a mensagem renderizada e a versão. Mesmo com temperatura zero, uma nova chamada pode responder de outra forma.

## Dicas para o exame e conclusão

Para a AIP-C01, diferencie salvar o rascunho, criar uma versão e mudar a aplicação que a consome. A versão continua disponível enquanto o rascunho evolui. A variável de ambiente define qual versão a aplicação solicita. O CloudTrail ajuda a investigar as ações de gerenciamento. Os logs da aplicação associam a chamada à versão.

A loja deveria adotar a instrução mais curta? Reprovamos a mudança. A volta à referência recuperou a pergunta inicial, mas até a referência errou o caso vencido. Em uma loja real, calcule a elegibilidade no código com datas confiáveis do pedido e a condição do produto. O modelo pode explicar essa decisão ao cliente.
