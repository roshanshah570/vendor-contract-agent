# Set up the Gmail version

You'll copy one script into a Google Sheet. There's nothing to install. Use a computer, not a phone.

## Before you start

- A Gmail account. Work accounts may need an administrator's permission.
- A Gemini key. Read [Privacy](#privacy) first if you'll use it with real contracts.

## 1. Get a Gemini key

1. Go to [aistudio.google.com/apikey](https://aistudio.google.com/apikey) and sign in.
2. Create an API key and copy it. Treat it like a password.

## 2. Add the script to a Google Sheet

1. Go to [sheets.new](https://sheets.new) to create a blank Sheet. Name it `Contract Agent`.
2. In the Sheet's menu, choose **Extensions > Apps Script**. A code editor opens.
3. Delete everything in the editor.
4. Open [Code.gs](../gmail/Code.gs), click the **Copy raw file** button at the top right of the code, and paste it into the editor.
5. Click the **Save** icon.
6. Go back to the Sheet's tab and refresh the page. After a few seconds, a **Contract Agent** menu appears next to **Help**.

## 3. Turn it on

1. Choose **Contract Agent > 1. Turn on**.
2. Google asks for permission. Choose your account.
3. You'll probably see **"Google hasn't verified this app."** This appears because the script is your own private copy and hasn't been through Google's review. If you pasted the code from this project yourself, click **Advanced**, then the **Go to…** link.
4. Allow the permissions. See [what each one is for](#permissions).
5. If nothing happens next, choose **1. Turn on** again.
6. Paste your Gemini key and click **OK**.

## 4. Test it

1. Send yourself this email:

   > **Subject:** BrightDesk renewal notice
   >
   > Your BrightDesk Enterprise plan (50 seats) renews automatically on March 1, 2027 at $10,000 per year. Our records show 5 active seats. Please give 60 days' notice to cancel.

2. In the Sheet, choose **Contract Agent > 2. Check inbox now**. This also checks matching emails from the last 30 days, 10 at a time.
3. Refresh Gmail. The email should be labeled `Contract: Needs review`, and the Sheet should show $9,000 in possible savings.
4. In Gmail, add the label `Contract: Approved` to that email.
5. Choose **2. Check inbox now** again. A reply should appear in the email thread and in your Drafts.

If all five steps worked, you're done. It now checks about once an hour, even with your computer off.

## Everyday use

| Label | What it means |
|---|---|
| `Contract: Needs review` | Worth a look: large savings, unknown usage, or a warning |
| `Contract: Low priority` | Logged, nothing needed |
| `Contract: Approved` | **You add this one** to ask for a draft |
| `Contract: Draft ready` | A reply is waiting in Drafts |

- **Know your real usage?** Type it in the Sheet's **Seats used** column. The savings update, and the label follows at the next check.
- **Not interested in one?** Leave it, or remove the label.
- **Did it miss an email?** Add `Contract: Approved` to it yourself.
- **Before you send a draft,** check the recipient, the numbers and your name.

## Privacy

- Only emails that match the contract search (words such as "renewal", "contract" or "subscription") are sent to Gemini, along with their PDFs. Some personal emails could match, such as a lease or a gym membership.
- **Google's [Gemini API terms](https://ai.google.dev/gemini-api/terms) say not to submit sensitive or confidential information through the free tier.** People may review that content, and Google may use it to improve its products. Rules differ in the UK, EEA and Switzerland. For real contracts, use a key from a project with billing enabled. For testing, use made-up emails like the one above.
- SSNs and card numbers in email text are masked first. **Text inside PDFs can't be masked.**
- Your key is saved in your private script settings, not in the Sheet.
- Anyone you share the Sheet with can see the contract details in it.

### Permissions

| Google asks to | Why |
|---|---|
| Read, compose, send and delete your Gmail | To find contracts, add labels and save drafts. Google bundles these together. The script contains no code to send or delete email. |
| See and edit your spreadsheets | To write to the Contracts sheet |
| Connect to an external service | To call Gemini |
| Run when you're not present | For the hourly check |
| See your email address | To tell your messages from the vendor's |

## Fix a problem

| Problem | Try this |
|---|---|
| No **Contract Agent** menu | Refresh the Sheet and wait 10 seconds. If it's still missing, check that you saved the script. |
| "This app is blocked" | Your account or administrator doesn't allow it. Ask your administrator, or try a personal account. |
| "Gemini rejected the key" | Choose **Contract Agent > Change Gemini key** and paste it again without spaces. |
| "Gemini usage limit reached" | Wait. It tries again at the next check. |
| "Model was not found" | In the script, change the name after `MODEL =` to a current one from [Google's model list](https://ai.google.dev/gemini-api/docs/models). |
| "New contracts found: 0" | Each email is checked only once. Also make sure the email is in your inbox, is less than 30 days old, and mentions a word such as "renewal". |
| No draft after approving | Run **2. Check inbox now** and look for an error message. |

## Turn it off

Choose **Contract Agent > Turn off**. To remove it completely, delete the Sheet, then remove its access at [myaccount.google.com/connections](https://myaccount.google.com/connections).
