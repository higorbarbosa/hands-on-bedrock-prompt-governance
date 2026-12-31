import boto3, os, json

def lambda_handler(event, context):
    arn = os.environ['PROMPT_ARN']
    resource, version = arn.rsplit(':', 1)
    prompt = boto3.client('bedrock-agent').get_prompt(
        promptIdentifier=resource.split('/')[-1], promptVersion=version)
    variant = prompt['variants'][0]
    chat = variant['templateConfiguration']['chat']
    template = chat['messages'][0]['content'][0]['text']
    import re
    text = re.sub(r'{{(politica|mensagem)}}', lambda match: event[match[1]], template)
    response = boto3.client('bedrock-runtime').converse(
        modelId=variant['modelId'], system=chat['system'],
        messages=[{'role':'user','content':[{'text':text}]}],
        inferenceConfig=variant['inferenceConfiguration']['text'])
    print(json.dumps({'case': event['case'], 'version': version, 'request': context.aws_request_id}))
    return {'version': version, 'answer': response['output']['message']['content'][0]['text']}
