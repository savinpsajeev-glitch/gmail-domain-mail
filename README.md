# Custom domain email in Gmail

Receive mail at **hello@example.com** and reply from the same address using an existing personal Gmail inbox. For light use, this can cost **$0 per month in additional email fees**. You still need a domain and must pay its renewal fees.

| Direction | Message path |
| --- | --- |
| Receive | Sender → Cloudflare Email Routing → your Gmail inbox |
| Send | Gmail “Send mail as” → Resend SMTP → recipient |

This creates an alias. Anyone with access to the Gmail inbox can see its mail. There is no separate login, shared team inbox or guarantee that your underlying Gmail address stays hidden. Google [documents situations where recipients may see it](https://support.google.com/mail/answer/22370?hl=en). Use a dedicated mailbox if that matters.

## Before changing DNS

Use a domain you control with DNS already hosted on Cloudflare. Save your existing mail records. If the domain already receives mail through Workspace, Microsoft 365 or another provider, **stop before replacing MX records**. Changing those records affects everyone receiving mail at that domain. Plan a migration or use a separate test domain.

Check [Cloudflare Email Routing](https://www.cloudflare.com/developer-platform/products/email-routing/) and [Resend quotas](https://resend.com/docs/knowledge-base/account-quotas-and-limits) first. Resend currently lists 100 transactional emails per UTC day and 3,000 per month on Free. Each To, Cc and Bcc recipient counts separately. For example, one message to five recipients uses five units. Inbound mail in this setup bypasses Resend. Check the provider's acceptable use rules before sending.

## 1. Receive first

1. In the Cloudflare dashboard, select your domain and open **Email Routing**. Add your Gmail address as a [destination](https://developers.cloudflare.com/email-service/configuration/destination-addresses/) and confirm the link in Gmail.
2. Enable routing and review the proposed MX and TXT records. Create one custom address such as hello@example.com and forward it to the verified destination. Leave catch-all off while testing.
3. Send a message from a different mailbox to the new address. Confirm it arrives in Gmail. This must work before Gmail can deliver the alias confirmation.

## 2. Add outbound delivery

In Resend, add the domain that appears after the @ in your From address. For hello@example.com that is example.com. Follow the [domain verification instructions](https://resend.com/docs/dashboard/domains/introduction) and copy the exact DNS values from your own dashboard.

| DNS name in this example | What belongs there |
| --- | --- |
| @ | Cloudflare's incoming MX records and its required TXT records |
| send | Resend's return-path MX and SPF TXT records if using its default return path |
| Selector under _domainkey | Resend's DKIM record at the exact name shown |

Leave Resend inbound receiving off. The return-path MX handles bounces and can coexist with Cloudflare's root MX because the names differ. Never add a second SPF policy at the same name. Keep any existing DMARC policy in place and review authentication before tightening it.

Wait for Resend to verify sending. Create a dedicated sending-only API key scoped to this domain. Save it in a password manager. Treat it like a password and revoke it if exposed.

## 3. Connect Gmail

In Gmail on desktop, open **Settings → See all settings → Accounts and Import → Send mail as → Add another email address**. Enter your name and hello@example.com. For your own alias, leave “Treat as an alias” selected.

| Gmail field | [Resend SMTP setting](https://resend.com/docs/send-with-smtp) |
| --- | --- |
| SMTP server | smtp.resend.com |
| Port | 587 |
| Security | TLS (STARTTLS) |
| Username | resend |
| Password | Your dedicated Resend API key |

Confirm the message forwarded to Gmail. Under **Send mail as**, choose to reply from the same address the message was sent to. Check the From dropdown on first use and set Reply-To to the alias if needed. See [Gmail's instructions](https://support.google.com/mail/answer/22370?hl=en).

## 4. Prove the round trip

**Field test (29 December 2026)** — We confirmed that messages sent to our custom address arrived in Gmail and that outgoing messages sent from Gmail using the custom address reached the recipient. This test covered delivery in both directions on one domain. The automated tests below use synthetic headers and run offline.

- [ ] From another mailbox, send a unique subject to the alias. Confirm it arrives.
- [ ] Reply in Gmail. Check the From address before sending.
- [ ] In the other mailbox, check the visible sender and reply destination. Reply again and confirm the thread returns to Gmail.
- [ ] Inspect the **outbound reply at the recipient**, before any extra forwarding. In Gmail use **Show original**. Look for SPF, DKIM and DMARC results. SPF can pass on the bounce domain. A DMARC pass requires alignment with the visible From domain through SPF or DKIM.

### Optional offline check

Save the recipient's original message outside this repository as reply.eml. With Python 3.10 or newer, run the following from this folder.

    python check_reply.py reply.eml hello@example.com

The script reads only headers and prints no addresses or message content. It checks the From and explicit Reply-To addresses and summarizes the first Authentication-Results header. **Only trust a header added by your receiving provider.** The script cannot verify signatures, detect forged headers, check DNS or prove delivery. Missing results mean you should inspect the provider's original view. Run the synthetic tests with python -m unittest.

## If something breaks

| Symptom | First check |
| --- | --- |
| Gmail confirmation never arrives | Test inbound mail independently, then check the Cloudflare routing log and Gmail spam folder. |
| Resend rejects the sender | Match the exact From domain to the verified domain and the key's permissions. |
| Gmail replies from the personal address | Check the selected From address, reply preference and any explicit Reply-To. |
| Authentication fails | Inspect the receiving provider's results and compare DKIM and return-path records to Resend's dashboard. |
| Delivery stops after several messages | Check the recipient count, quota and Resend delivery log before retrying. |

To roll back, restore the prior receiving service and saved DNS records before removing routes. Test delivery, remove the Gmail alias, revoke the dedicated key and remove only DNS records no longer used.

Never post raw messages, API keys, private DNS exports or screenshots containing account details in issues. This independent guide describes an integration of existing services. It has no affiliation with the providers.
