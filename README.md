# Hands-on | Testing and rolling back prompts with Amazon Bedrock Prompt Management and AWS Lambda

[Português (Brasil)](README.pt-BR.md) · **PromptPilot** · AIP-C01 · Skill 1.6.3

When a team edits an assistant's instructions, the application can start making different decisions even though nobody touched its code. How would you find out which instructions a customer saw yesterday? And how would you restore the previous behavior during a busy shift?

Amazon Bedrock Prompt Management keeps an editable draft and numbered snapshots. A snapshot records the template, model and inference settings. We'll compare two snapshots, point a Lambda function at each one and use its logs to check the rollback.

## Meet PromptPilot

PromptPilot is a small test harness for a shoe store. The support team wants shorter replies. A customer asks to exchange a pair of sneakers without saying when it arrived or whether it has been worn. Would you accept a shorter answer if it invented a deadline?

You'll act as both the author and the reviewer. The function returns a suggested reply. All events use fictional Portuguese messages so both guides reproduce the same experiment.

## How the comparison works

![PromptPilot 1](architecture/1-en.png)

**1.** Open the AWS console. **2.** Save the two instructions as separate versions. **3.** Give both panels the same inputs. **4.** Read the Nova Lite replies against the store policy.

## Before you start

- [ ] Sign in to an AWS sandbox with an IAM user or role. Choose **US East (N. Virginia)**, us-east-1. Allow 45–60 minutes.
- [ ] Check Bedrock Prompt Management, Amazon Nova Lite 1.0 on demand, Lambda, IAM, CloudWatch Logs and CloudShell. Your identity needs permission to manage the lab prompt and function, pass its execution role and read and delete its logs. Ask an administrator to prepare the role if required.
- [ ] Check that PromptPilot163 is available in Bedrock and Lambda and that /aws/lambda/PromptPilot163 is unused. Use synthetic data.

Budget for a short run in us-east-1, December 2026, under US$1 for about 20 small calls with up to 512 output tokens each. Inference, Lambda duration and logs are metered. Stored logs can incur charges after the test. Check [Bedrock pricing](https://aws.amazon.com/bedrock/pricing/) and [Lambda pricing](https://aws.amazon.com/lambda/pricing/).

## What's in the repository?

📂 **code/** holds the two instructions, the execution policy and the application. 📂 **tests/** holds three events. Open each file on GitHub and use **Copy raw file**. Cloning is optional.
- 📄 [reference.txt](code/reference.txt) · [short.txt](code/short.txt) — system instructions for the two versions.
- 📄 [execution.json](code/execution.json) — IAM actions for the Lambda execution role.
- 📄 [lambda_function.py](code/lambda_function.py) — retrieves a saved chat template and calls the model.
- 📄 [test.sh](code/test.sh) — repeats the three console tests in CloudShell.

☁️ You'll create one managed prompt with two snapshots, an IAM role if needed, and a Lambda function. The first invocation creates a log group. We use the Lambda Test tab as the store's front desk.

## 1. Create a draft in Bedrock

In **Amazon Bedrock → Prompt Management → Create prompt**, enter **PromptPilot163** and choose **Create**. Click **Select model → Amazon → Nova Lite 1.0 → On-demand → Apply**. The default example is editable.

![Find the sample message in the builder.](images/infra-create-01.png)

*Find the sample message in the builder.*

Expand **System instructions** and paste [reference.txt](code/reference.txt). Set temperature to 0, keep top P at 0.9 and max tokens at 512. Click inside the user message, select all its contents and replace them with this single line.
~~~
Policy: {{politica}} Customer: {{mensagem}}
~~~

![Spot the mistake in our first attempt. The sample still precedes Policy.](images/infra-create-02.png)

*Spot the mistake in our first attempt. The sample still precedes Policy.*

We accidentally kept the sample. The extra topic variable shifted the test values. We discarded the first two versions from the comparison. Check the rendered message before you save.

![An extra variable can put the customer's request in the policy field.](images/infra-create-03.png)

*An extra variable can put the customer's request in the policy field.*

Scroll to **Test variables**. You should see exactly politica and mensagem. Test values are temporary.

![Look for the extra topic row on this early attempt.](images/infra-console-04.png)

*Look for the extra topic row on this early attempt.*

Choose **Save draft**. Saving preserves the editable text. Use **Create version** when you're ready to freeze a snapshot.

![A successful save alone does not validate the content.](images/infra-console-05.png)

*A successful save alone does not validate the content.*

Check the entire Policy line after clearing the sample.

![The test window may still display a previous result until you run again.](images/infra-console-06.png)

*The test window may still display a previous result until you run again.*

## 2. Establish your reference

Open [missing.json](tests/missing.json). Copy only the value of politica into the matching field and the value of mensagem into the other. Choose **Run**. Look for both the delivery date and condition in the follow-up question.

![Confirm that Policy and Customer contain the right values.](images/infra-console-07.png)

*Confirm that Policy and Customer contain the right values.*

Click **Create version** and note the number. A clean run usually starts with 1. Our reference is **3** because of the earlier trials.

![The reference asks for both details.](images/infra-console-08.png)

*The reference asks for both details.*

## 3. Change one instruction

In the draft, replace only the system instruction with [short.txt](code/short.txt). Leave the model, user template and test data alone.

![The banner refers to the reference. The editor already shows the next draft.](images/infra-console-09.png)

*The banner refers to the reference. The editor already shows the next draft.*

Click **Save draft → Run**. Where did the model get a receipt date? The customer never provided one.

![The short instruction removed the requirement to ask first.](images/infra-console-10.png)

*The short instruction removed the requirement to ask first.*

Read the reply before clicking **Create version**. Record the new number as the candidate.

![The model calculated April 19 using today's date as a starting point.](images/infra-console-11.png)

*The model calculated April 19 using today's date as a starting point.*

Return to the prompt details using the breadcrumb. Check the model ID and temperature.

![Nova Lite and the template in the saved draft.](images/infra-console-12.png)

*Nova Lite and the template in the saved draft.*

## 4. Compare the same three cases

Scroll to **Prompt versions**. If the list looks empty after a successful save, check bedrock:ListPrompts on the prompt ARN and refresh.

![Our run produced four versions. Use your own numbers throughout.](images/infra-console-13.png)

*Our run produced four versions. Use your own numbers throughout.*

Select your reference and candidate. Keep the order visible so you can tell which answer came from which panel.

![Select two rows to enable Compare versions.](images/infra-console-14.png)

*Select two rows to enable Compare versions.*

Click **Compare versions**. Compare the JSON and confirm the same model and inference settings. Copy the version ARN from each snapshot for the Lambda step. If you see only the base ARN, append a colon followed by the version number.

![Inspect the chat configuration on both sides.](images/infra-console-15.png)

*Inspect the chat configuration on both sides.*

Use [missing](tests/missing.json), [inside](tests/inside.json) and [outside](tests/outside.json), one at a time. Fill both panels identically and choose **Run prompt** on each. Keep the date fixed at March 20, 2026.

![Each side needs its own copy of the inputs.](images/infra-console-16.png)

*Each side needs its own copy of the inputs.*

For missing, the reference asked for details. The candidate gave a deadline despite the missing date.

![Read the two replies before moving to the next case.](images/infra-console-17.png)

*Read the two replies before moving to the next case.*

For inside, March 15 is five days before March 20. The unused shoes meet both conditions. Check that neither version asks the customer to repeat those facts.

![Change only the customer message for the positive control.](images/infra-console-18.png)

*Change only the customer message for the positive control.*

For outside, 78 days have passed. The short version approved the exchange. The reference asked for the date again. Both failed the expected refusal. A short test can reveal a regression, but three examples cannot establish a general accuracy rate.

![The January receipt exposes a problem in both versions.](images/infra-console-19.png)

*The January receipt exposes a problem in both versions.*

## 5. Give Lambda access to the prompt

![PromptPilot 2](architecture/2-en.png)

**1.** Lambda reads PROMPT_ARN. **2.** GetPrompt fetches a numbered version. **3.** The handler fills two variables in a single user message. **4.** Converse receives the saved model ID, instructions and inference settings.

In our run Converse rejected direct invocation with the prompt ARN. We used [GetPrompt](https://docs.aws.amazon.com/bedrock/latest/APIReference/API_agent_GetPrompt.html) followed by [Converse](https://docs.aws.amazon.com/bedrock/latest/APIReference/API_runtime_Converse.html) with the model ID. This code expects one CHAT variant with one text message and a system instruction. Each test reads the template again.

Open **IAM → Roles → Create role → AWS service → Lambda → Next**. Skip managed policies, enter **PromptPilot163Lambda** and create it. Open the role and select **Add permissions → Create inline policy → JSON**. Paste [execution.json](code/execution.json), replacing ACCOUNT_ID with your account number and PROMPT_ID with the ID after prompt/ and before the colon. Save as **PromptPilot163Invoke**. If you already have the role, check the scope with its owner before reusing it.

The trust policy lets Lambda assume the role. The permissions allow reading versions of one prompt, invoking Nova Lite and writing the function's logs. For the intermediate challenge, replace the version wildcard with just the approved number and predict what happens when GetPrompt reads the other version.

## 6. Deploy the test function

Open **Lambda → Create an Event Function → Author from scratch**. Leave Function URL off. The Test tab invokes Lambda directly.

![Start with an event function.](images/infra-console-20.png)

*Start with an event function.*

Choose **Python 3.13**. Enter the full name **PromptPilot163**.

![The runtime determines which language the handler uses.](images/infra-console-21.png)

*The runtime determines which language the handler uses.*

Expand **Additional settings → Custom execution role**. Choose **Use an existing role → PromptPilot163Lambda → Create Event Function**. Under **Configuration → General configuration → Edit**, set a 30-second timeout and save.

![Review the full name before creation.](images/infra-console-22.png)

*Review the full name before creation.*

In **Code → lambda_function.py**, replace the sample with [the handler](code/lambda_function.py). Select **Deploy**. The default handler is lambda_function.lambda_handler. Our console footer covered the role switch, so we completed creation and code deployment using the integrated CloudShell. For that route, skip manual creation and follow [the alternative](code/README.md).

![The code loads the version for every request and logs the case and version.](images/infra-verify-23.png)

*The code loads the version for every request and logs the case and version.*

## 7. Pin the reference and try the candidate

Open **Configuration → Environment variables → Edit → Add environment variable**. Enter **PROMPT_ARN** and the full reference ARN ending in :3 in our run. Choose **Save**. Wait until the update finishes.

![The version suffix determines what the function reads.](images/infra-verify-27.png)

*The version suffix determines what the function reads.*

Open **Test → Create new event → Synchronous**. Scroll down. Use a private, unsaved event.

![A synchronous test displays the reply in the console.](images/infra-verify-28.png)

*A synchronous test displays the reply in the console.*

Replace the entire sample in **Event JSON** with [missing.json](tests/missing.json). Click **Test**, open **Details** and record version and answer. Repeat with inside and outside.

![Replace all three default keys.](images/infra-verify-29.png)

*Replace all three default keys.*

Change PROMPT_ARN to the candidate ARN, save and wait. Our run used the same CLI operation in CloudShell.

![InProgress means the update is still running.](images/infra-verify-24.png)

*InProgress means the update is still running.*

Repeat the three tests in order. For a batch run, use the CloudShell commands below from the repository root. The printed 200 confirms the synchronous invocation. Read the payload to judge the answer.
~~~bash
git clone https://github.com/higorbarbosa/hands-on-bedrock-prompt-governance.git
cd hands-on-bedrock-prompt-governance
bash code/test.sh
~~~

![The third answer approved a return 78 days after delivery.](images/infra-verify-25.png)

*The third answer approved a return 78 days after delivery.*


## 8. Restore the reference and verify it

![PromptPilot 3](architecture/3-en.png)

**1.** Start with the reference. **2.** Test the candidate in the sandbox. **3.** Restore the old ARN in Configuration. **4.** Match request IDs to version numbers in CloudWatch.

Return to **Configuration → Environment variables → Edit**. Change only the suffix back to your reference and choose **Save**. Keep the candidate in Bedrock until cleanup.

![The reference is active again after the update finishes.](images/infra-verify-26.png)

*The reference is active again after the update finishes.*

Return to **Test**, paste missing again and choose **Test**. Expand **Details** and check version and answer. Our store assistant asked for both details again.

![Succeeded confirms execution. Review the answer separately.](images/infra-verify-30.png)

*Succeeded confirms execution. Review the answer separately.*


## 9. Trace what happened

In **Lambda → Monitor → View CloudWatch logs**, open the newest stream. If you have access only to the group's events, use CloudShell. Choose a short test window and inspect only the structured entries.
~~~bash
aws logs filter-log-events --log-group-name /aws/lambda/PromptPilot163 --filter-pattern '{ $.version = * }' --query 'events[].message' --output text
~~~

![Three reference calls, three candidate calls and a return to version 3.](images/infra-verify-31.png)

*Three reference calls, three candidate calls and a return to version 3.*

In **CloudTrail → Event history → Lookup attributes → Event name**, search for **CreatePromptVersion** in us-east-1. Open the matching record, check the time, userIdentity and prompt identifier. This is an independent audit exercise. We verified the application logs. We did not verify the CloudTrail event in this run. [CloudTrail event history](https://docs.aws.amazon.com/awscloudtrail/latest/userguide/view-cloudtrail-events.html).

The role can see which version was requested. To reconstruct an exact answer, store an approved redacted transcript linked to the request ID under your retention policy. This example logs only metadata in the application log line.

## 10. Clean up

In **Lambda → Functions**, select only PromptPilot163 and choose **Actions → Delete**. In **CloudWatch → Log groups**, delete /aws/lambda/PromptPilot163. In **Bedrock → Prompt Management**, select your lab prompt and choose **Delete**. Confirm the versions belong to your experiment. Delete any dedicated role you no longer need in **IAM → Roles**. Keep shared roles. Remove the lab clone and reply.json if you used CloudShell.
~~~bash
aws bedrock-agent list-prompts --query "length(promptSummaries[?name=='PromptPilot163'])"
aws logs describe-log-groups --log-group-name-prefix /aws/lambda/PromptPilot163 --query 'length(logGroups)'
aws lambda get-function --function-name PromptPilot163 --query Configuration.FunctionName
~~~

![Expect two zeros and ResourceNotFoundException. AccessDenied means the check is inconclusive.](images/infra-cleanup-32.png)

*Expect two zeros and ResourceNotFoundException. AccessDenied means the check is inconclusive.*


## Troubleshooting

- **AccessDenied** — Check who made the call. The console user passes the role. The function reads the prompt and invokes Nova Lite. Review [Prompt Management permissions](https://docs.aws.amazon.com/bedrock/latest/userguide/prompt-management.html).
- **Timeout** — Check region, model availability and the 30-second setting. If the template changes, verify both variable names and the chat structure before retrying.
- **Unexpected response** — Check the actual rendered message and version. A new invocation can give a different answer even at temperature zero.

## Exam tips and conclusion

For AIP-C01, distinguish saving a draft, creating a version and switching a caller. A snapshot stays available while the draft evolves. The environment variable determines which snapshot this application requests. CloudTrail helps investigate management actions. The application logs connect an invocation to its version.

Could the store release the shorter prompt? We rejected it. Rolling back restored the follow-up question, but even the reference missed the overdue case. In a real store, calculate eligibility from trusted order dates and condition in code. Let the model explain that decision to the customer.
