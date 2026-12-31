# AWS CloudShell · us-east-1

[English](../README.md) · [Português](../README.pt-BR.md)

Run once instead of creating the function manually. Use the unversioned prompt ARN and your reference number. The IAM role must already exist. Use only an unused function name.

Execute uma vez como alternativa ao formulário de criação. Use o ARN do prompt sem versão e o número da referência. O papel IAM precisa existir. Use somente se o nome da função estiver livre.

~~~bash
git clone https://github.com/higorbarbosa/hands-on-bedrock-prompt-governance.git
cd hands-on-bedrock-prompt-governance
export AWS_DEFAULT_REGION=us-east-1 AWS_PAGER=""
read -rp 'Base ARN / ARN base: ' ARN
read -rp 'Reference / Referência: ' V
ACCOUNT_ID=$(aws sts get-caller-identity --query Account --output text)
F=PromptPilot163
zip -jq function.zip code/lambda_function.py
aws lambda create-function --function-name "$F" --role "arn:aws:iam::$ACCOUNT_ID:role/PromptPilot163Lambda" --runtime python3.13 --handler lambda_function.lambda_handler --zip-file fileb://function.zip --timeout 30 --environment "Variables={PROMPT_ARN=$ARN:$V}" --query FunctionName
aws lambda wait function-active-v2 --function-name "$F"
bash code/test.sh
~~~

Change the version twice, first to the candidate and then back to the reference. This replaces the full environment map of this single-variable lab function.

Execute o bloco duas vezes, primeiro com a candidata e depois com a referência. A operação substitui o conjunto completo de variáveis da função de teste, que tem apenas uma variável.

~~~bash
read -rp 'Version / Versão: ' V
aws lambda update-function-configuration --function-name "$F" --environment "Variables={PROMPT_ARN=$ARN:$V}" --query LastUpdateStatus
aws lambda wait function-updated-v2 --function-name "$F"
bash code/test.sh
~~~

Return to **Step 9** in the guide. Volte à **etapa 9** do guia.
