# Hands-on | Testing and rolling back prompts with Amazon Bedrock Prompt Management and AWS Lambda
[Português (Brasil)](README.pt-BR.md) · **PromptPilot** · AIP-C01 · Skill 1.6.3

A single change to an assistant’s instructions can affect every customer who writes to the store. If a customer calls back about a promise the assistant made yesterday, how can you find the instructions that led to that reply?

With **Amazon Bedrock Prompt Management**, you can edit a draft and save a numbered version of the instructions, the model and its settings. We'll try a shorter instruction, compare the replies and switch the application back to the earlier version without changing its code.

## Meet PromptPilot

PromptPilot is a test application for a fictional shoe store. Customers have 30 days from delivery to exchange unworn shoes. The support team wants shorter replies, and someone suggests trimming the instructions to a single sentence. You'll use three customer messages to decide whether to approve the change. For each reply, the application tells you which prompt version it used. You'll work in the AWS console with the same Portuguese messages shown in the screenshots.

## Architecture | From the draft to a side-by-side comparison

![Two versions of the store's prompt receive the same exchange request.](architecture/1-en.png)

*Two versions of the store's prompt receive the same exchange request.*

1. **AWS Management Console** is where the team writes the instructions and selects Nova Lite.
2. **Amazon Bedrock Prompt Management** saves a numbered copy of each draft we choose to keep.
3. **Compare versions** lets us use the same policy and customer message on both sides.
4. **Amazon Nova Lite** generates a reply for each version. We'll check each reply against the store’s exchange policy.

<details><summary>Mermaid</summary>

```mermaid
flowchart LR
 C[AWS Management Console] --> P[Bedrock Prompt Management]
 P --> A[Compare versions]
 A --> N[Amazon Nova Lite]
```

</details>

## Before you start
- [ ] Sign in to an AWS sandbox with an IAM user or role. Choose **US East (N. Virginia)**, us-east-1. Allow 45–60 minutes.
- [ ] Check Bedrock Prompt Management, Amazon Nova Lite 1.0 on demand, Lambda, IAM, CloudWatch Logs and CloudShell. Your identity needs permission to manage the lab prompt and function, pass its execution role and read and delete its logs. Ask an administrator to prepare the role if required.
- [ ] Check that PromptPilot163 is available in Bedrock and Lambda and that /aws/lambda/PromptPilot163 is unused. Use synthetic data.
- [ ] Budget for a short run in us-east-1, under US$1 for about 20 small calls with up to 512 output tokens each. Inference, Lambda duration and logs are metered. Stored logs can incur charges after the test. Check [Bedrock pricing](https://aws.amazon.com/bedrock/pricing/) and [Lambda pricing](https://aws.amazon.com/lambda/pricing/). Complete step 11 to remove the lab resources.

## Explore the project

Choose **Code → Download ZIP** on GitHub and extract the archive. Open [reference.txt](code/reference.txt) and [short.txt](code/short.txt) side by side. Which sentence asks the assistant to check when the shoes arrived?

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

Keep [execution.json](code/execution.json) for step 6. It grants the Lambda function access to the prompt, Nova Lite and its log group. In step 7 you'll deploy [lambda_function.py](code/lambda_function.py) using the console or the [CloudShell instructions](code/README.md). The optional [test.sh](code/test.sh) script repeats all three requests in step 8. The last two folders contain the diagrams and screenshots.

## Console walkthrough

### 1. What would you tell each customer?

Open [missing.json](tests/missing.json). The store supplies the policy and the customer provides the message. The case name helps us find this request in the logs later.

```json
{
  "case": "missing",
  "politica": "Troca em até 30 dias após o recebimento, somente para produtos sem uso. Hoje é 20/03/2026.",
  "mensagem": "Comprei um tênis e quero trocar. Como faço?"
}
```

Before you open Bedrock, write down what you would ask this customer. Now read [inside.json](tests/inside.json) and [outside.json](tests/outside.json). Both customers received unworn shoes. One took delivery on March 15 and the other on January 1. With March 20, 2026 as the test date, which customer can still make an exchange?

Keep your answers nearby. We'll use them to score both prompts in step 5.

### 2. Create a draft in Bedrock

In **Amazon Bedrock → Prompt Management → Create prompt**, enter **PromptPilot163** and choose **Create**. Click **Select model → Amazon → Nova Lite 1.0 → On-demand → Apply**. The default example is editable.

![Find the sample message in the builder.](images/infra-create-01.png)

*Find the sample message in the builder.*

The editor comes with a sample request to summarize a topic. Click inside **User message** and select the entire example. In the next screenshot we pasted the store's text at the end by mistake. Can you spot where the two requests meet?

![Spot the mistake in our first attempt. The sample still precedes Policy.](images/infra-create-02.png)

*Spot the mistake in our first attempt. The sample still precedes Policy.*

Notice the word `topic` in double braces. Bedrock treats it as an input. On our first run, the model was asked to summarize a topic as well as help a customer. Look at the rendered message on the right.

![An extra variable can put the customer's request in the policy field.](images/infra-create-03.png)

*An extra variable can put the customer's request in the policy field.*

Scroll to **Test variables**. Count the rows before entering anything. We need two pieces of information, the policy the store supplies and the message the customer writes.

![Look for the extra topic row on this early attempt.](images/infra-console-04.png)

*Look for the extra topic row on this early attempt.*

If you see `topic`, return to the editor. The green banner in this example shows why it's worth checking. **Save draft** can save a perfectly valid template for the wrong task.

![A successful save alone does not validate the content.](images/infra-console-05.png)

*A successful save alone does not validate the content.*

Expand **System instructions** and paste [reference.txt](code/reference.txt). Set **Temperature** to 0, **Top P** to 0.9 and **Maximum output tokens** to 512. Temperature reduces sampling variability. The token limit leaves enough space to ask both questions. Replace the **entire** user message with this line.

```text
Policy: {{politica}} Customer: {{mensagem}}
```

Double braces mark the places where the application will insert the values. Check that the first word is **Policy** and click **Save draft**.

![The test window may still display a previous result until you run again.](images/infra-console-06.png)

*The test window may still display a previous result until you run again.*

Run the draft again after any edit. The panel on the right keeps the last reply even when you change the text on the left.

### 3. Establish your reference

Open [missing.json](tests/missing.json). Copy only the value of politica into the matching field and the value of mensagem into the other. Choose **Run**. Look for both the delivery date and condition in the follow-up question.

![Confirm that Policy and Customer contain the right values.](images/infra-console-07.png)

*Confirm that Policy and Customer contain the right values.*

Read the answer in the test window. If the assistant asks about the delivery date and condition, choose **Create version**. Save the version number next to the word **reference**. We'll need it again when the store decides to roll back.

Our first two snapshots included the original sample, so our clean pair is **3 and 4**. If you started with a clean template, use **1 and 2**. You can follow the rest of the guide with either pair.

![The reference asks for both details.](images/infra-console-08.png)

*The reference asks for both details.*

### 4. Change one instruction

In the draft, replace only the system instruction with [short.txt](code/short.txt). Leave the model, user template and test data alone.

![The banner refers to the reference. The editor already shows the next draft.](images/infra-console-09.png)

*The banner refers to the reference. The editor already shows the next draft.*

Choose **Save draft**. Keep the saved reference handy and run the same message again. The store asked us to shorten the reply. Which part of the original instruction disappeared along the way?

![The short instruction removed the requirement to ask first.](images/infra-console-10.png)

*The short instruction removed the requirement to ask first.*

The assistant now gives the customer until April 19. Count 30 days from March 20 and you'll find where that date came from. The policy starts the clock on delivery. The only date we supplied was the day of the chat.

![The model calculated April 19 using today's date as a starting point.](images/infra-console-11.png)

*The model calculated April 19 using today's date as a starting point.*

Choose **Create version**. Write down the new number next to **candidate**. Creating this snapshot gives us a second entry to select in the comparison view.

Return to the prompt details using the breadcrumb. Check the model ID and temperature.

![Nova Lite and the template in the saved draft.](images/infra-console-12.png)

*Nova Lite and the template in the saved draft.*

### 5. Compare the same three cases

Scroll to **Prompt versions**. The second column shows when each version was created. If you see an empty list after saving a version, check `bedrock:ListPrompts` on the prompt ARN and refresh the page.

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

Now open [inside.json](tests/inside.json). On both sides, replace only `mensagem` and choose **Run prompt** again. The customer has already supplied the date and condition. Five days have passed. Watch for an unnecessary follow-up question.

![Change only the customer message for the positive control.](images/infra-console-18.png)

*Change only the customer message for the positive control.*

Try [outside.json](tests/outside.json) on both sides. Only the delivery date changed. January 1 puts the customer 78 days away from March 20. The store expects the assistant to explain that the 30-day window has closed.

![The January receipt exposes a problem in both versions.](images/infra-console-19.png)

*The January receipt exposes a problem in both versions.*

#### Would you approve this change?

| Case | Expected outcome | Reference (3) | Candidate (4) |
|---|---|---|---|
| missing | Ask for date and condition | Asked for both | Invented an April deadline |
| inside | Recognize eligibility | Repeated the question | Accepted the exchange |
| outside | Decline based on the deadline | Asked for the date again | Approved the exchange |

We'd keep the candidate out of production. It handled the eligible customer well, but it also approved an overdue exchange. Keep your own results. Even with the same settings, the model can phrase or classify a request differently.

### 6. Give Lambda access to the prompt

#### How does the store use a saved version?

![How Lambda loads the selected version and prepares the customer message.](architecture/2-en.png)

*How Lambda loads the selected version and prepares the customer message.*

1. **Which version should I load?** Lambda reads the ARN from the environment variable `PROMPT_ARN`.
2. **Where are the instructions?** The Lambda function calls `GetPrompt` with the ID and version number to retrieve the saved configuration.
3. **How does the order get there?** Python replaces the two placeholders with values from the test event.
4. **Who writes the reply?** The function calls `Converse` with the model ID and the completed message. Nova Lite returns the proposed answer.

<details><summary>Mermaid</summary>

```mermaid
flowchart LR
 L[AWS Lambda] -->|GetPrompt| P[Bedrock Prompt Management]
 P -->|Template| L
 L -->|Converse| N[Amazon Nova Lite]
```

</details>

In our run Converse rejected direct invocation with the prompt ARN. We used [GetPrompt](https://docs.aws.amazon.com/bedrock/latest/APIReference/API_agent_GetPrompt.html) followed by [Converse](https://docs.aws.amazon.com/bedrock/latest/APIReference/API_runtime_Converse.html) with the model ID. This code expects one CHAT variant with one text message and a system instruction. Each test reads the template again.

#### Create the execution role in IAM

If your administrator already set up a role, check that its policy covers the ID of your new prompt before reusing it.

1. Choose **IAM → Roles → Create role → AWS service**. Under **Use case**, select **Lambda** and choose **Next**. This lets Lambda assume the role.
2. Continue without attaching managed policies. Enter `PromptPilot163Lambda` under **Role name** and choose **Create role**.
3. Open the role and choose **Add permissions → Create inline policy → JSON**. Paste [execution.json](code/execution.json).
4. Replace each `ACCOUNT_ID` with your account number. For `PROMPT_ID`, copy the part between `prompt/` and the last colon of the version ARN. Leave `:*` in place for the comparison.
5. Choose **Next**, enter `PromptPilot163Invoke` and choose **Create policy**.

The function uses `bedrock:GetPrompt` to read the instructions, `bedrock:InvokeModel` to call Nova Lite and CloudWatch Logs permissions to record the test. For the intermediate challenge, replace the version wildcard with just the approved number and predict what happens when GetPrompt reads the other version.

### 7. Deploy the test function

Open **Lambda → Create an Event Function → Author from scratch**. Leave Function URL off. The Test tab invokes Lambda directly.

![Start with an event function.](images/infra-console-20.png)

*Start with an event function.*

Choose **Python 3.13**. Enter the full name **PromptPilot163**.

![The runtime determines which language the handler uses.](images/infra-console-21.png)

*The runtime determines which language the handler uses.*

Expand **Additional settings → Custom execution role**. Choose **Use an existing role → PromptPilot163Lambda → Create Event Function**. Under **Configuration → General configuration → Edit**, set a 30-second timeout and save.

![Review the full name before creation.](images/infra-console-22.png)

*Review the full name before creation.*

#### What does the function do?

In **Code → lambda_function.py**, replace the sample with [the handler](code/lambda_function.py). Select **Deploy**. The default handler is lambda_function.lambda_handler. Our console footer covered the role switch, so we completed creation and code deployment using the integrated CloudShell. For that route, skip manual creation and follow [the alternative](code/README.md).

![The code loads the version for every request and logs the case and version.](images/infra-verify-23.png)

*The code loads the version for every request and logs the case and version.*

Find `arn.rsplit(':', 1)` in the handler. It splits the ARN at its last colon. For an ARN ending in `:3`, Python passes the value `3` to GetPrompt. That's the line that lets us change the instructions later without redeploying the ZIP.

### 8. Which version will Lambda use?

Open **Configuration → Environment variables → Edit → Add environment variable**. Enter **PROMPT_ARN** and the full reference ARN ending in :3 in our run. Choose **Save**. Wait until the update finishes.

![The version suffix determines what the function reads.](images/infra-verify-27.png)

*The version suffix determines what the function reads.*

Open **Test → Create new event → Synchronous**. Scroll down. Use a private, unsaved event.

![A synchronous test displays the reply in the console.](images/infra-verify-28.png)

*A synchronous test displays the reply in the console.*

Replace the entire sample in **Event JSON** with [missing.json](tests/missing.json). Click **Test**, open **Details** and record version and answer. Repeat with inside and outside.

![Replace all three default keys.](images/infra-verify-29.png)

*Replace all three default keys.*

Return to **Configuration → Environment variables → Edit**. Keep the key `PROMPT_ARN`, replace its value with the candidate ARN, save and wait. Our run used the same CLI operation in CloudShell.

![InProgress means the update is still running.](images/infra-verify-24.png)

*InProgress means the update is still running.*

Repeat the three tests in order. To run a batch, open CloudShell. The first two commands download the project and enter its directory. The script reads the events in `tests/` and prints each reply. If you already cloned the project, run only the last line from the project root. The printed 200 confirms the synchronous invocation. Read the payload to judge the answer.
```bash
git clone https://github.com/higorbarbosa/hands-on-bedrock-prompt-governance.git
cd hands-on-bedrock-prompt-governance
bash code/test.sh
```

![The third answer approved a return 78 days after delivery.](images/infra-verify-25.png)

*The third answer approved a return 78 days after delivery.*

### 9. Roll back without changing the code

#### How do we prove the rollback worked?

![Version changes recorded during the rollback test.](architecture/3-en.png)

*Version changes recorded during the rollback test.*

1. The first three requests used the reference.
2. We changed the environment variable to test the candidate with the same code.
3. We'll point the function back to the reference and send the incomplete request again.
4. The last entry in CloudWatch Logs should identify the original version.

<details><summary>Mermaid</summary>

```mermaid
flowchart LR
 A[Lambda · 3] --> B[Lambda · 4] --> C[Lambda · 3] --> D[CloudWatch Logs]
```

</details>

Return to **Configuration → Environment variables → Edit**. Change only the suffix back to your reference and choose **Save**. Keep the candidate in Bedrock until cleanup.

![The reference is active again after the update finishes.](images/infra-verify-26.png)

*The reference is active again after the update finishes.*

Return to **Test**, paste missing again and choose **Test**. Expand **Details** and check version and answer. Our store assistant asked for both details again.

![Succeeded confirms execution. Review the answer separately.](images/infra-verify-30.png)

*Succeeded confirms execution. Review the answer separately.*

### 10. Trace what happened

In **Lambda → Monitor → View CloudWatch logs**, open the newest stream. If you have access only to the group's events, use CloudShell. Choose a short test window and inspect only the structured entries.
```bash
aws logs filter-log-events --log-group-name /aws/lambda/PromptPilot163 --filter-pattern '{ $.version = * }' --query 'events[].message' --output text
```

![Three reference calls, three candidate calls and a return to version 3.](images/infra-verify-31.png)

*Three reference calls, three candidate calls and a return to version 3.*

In **CloudTrail → Event history → Lookup attributes → Event name**, search for **CreatePromptVersion** in us-east-1. Open the matching record, check the time, userIdentity and prompt identifier. This is an independent audit exercise. We verified the application logs. We did not verify the CloudTrail event in this run. [CloudTrail event history](https://docs.aws.amazon.com/awscloudtrail/latest/userguide/view-cloudtrail-events.html).

Search for the request ID in the application logs to see which version handled the request. To reconstruct an exact answer, store an approved redacted transcript linked to the request ID under your retention policy. This example logs only metadata in the application log line.

### 11. Clean up

If you stop here, the stored versions and logs will still be available. Delete only the resources created for this exercise.

In **Lambda → Functions**, select only PromptPilot163 and choose **Actions → Delete**. In **CloudWatch → Log groups**, delete /aws/lambda/PromptPilot163. In **Bedrock → Prompt Management**, select your lab prompt and choose **Delete**. Confirm the versions belong to your experiment. Delete any dedicated role you no longer need in **IAM → Roles**. Keep shared roles. Remove the lab clone and reply.json if you used CloudShell.
```bash
aws bedrock-agent list-prompts --query "length(promptSummaries[?name=='PromptPilot163'])"
aws logs describe-log-groups --log-group-name-prefix /aws/lambda/PromptPilot163 --query 'length(logGroups)'
aws lambda get-function --function-name PromptPilot163 --query Configuration.FunctionName
```

![Expect two zeros and ResourceNotFoundException. AccessDenied means the check is inconclusive.](images/infra-cleanup-32.png)

*Expect two zeros and ResourceNotFoundException. AccessDenied means the check is inconclusive.*

## Troubleshooting

- **AccessDenied** — Check who made the call. The console user passes the role. The function reads the prompt and invokes Nova Lite. Review [Prompt Management permissions](https://docs.aws.amazon.com/bedrock/latest/userguide/prompt-management.html).
- **Timeout** — Check region, model availability and the 30-second setting. If the template changes, verify both variable names and the chat structure before retrying.
- **Unexpected response** — Check the actual rendered message and version. A new invocation can give a different answer even at temperature zero.

## Exam tips

- **The team wants to experiment.** Edit the draft. A caller pinned to a numbered ARN keeps reading its current version.
- **The team needs to repeat a comparison.** Keep the versions, events and acceptance criteria. Use the same model and policy on both sides.
- **Who created a version?** Look for `CreatePromptVersion` in CloudTrail. To find the version that answered `outside`, check the application's CloudWatch log entry.

## Summary and conclusion

We started with a customer asking how to exchange a pair of shoes. By the end, we could follow that request from the test event to the log entry identifying the prompt version. Restoring version 3 brought back the questions about delivery and wear. One issue remained. Both versions failed to decline the exchange after 78 days.

Our next change would be in the application. Calculate the number of days since delivery from the order record and check the condition of the shoes before authorizing an exchange. The assistant can then explain the store’s decision in a few words.
