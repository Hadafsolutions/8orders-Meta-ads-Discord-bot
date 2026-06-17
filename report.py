"""
Daily Meta Ads summary → Discord webhook.
Required env vars:
  META_ACCESS_TOKEN   — long-lived system user or user token
  META_AD_ACCOUNT_ID  — e.g. act_123456789
  DISCORD_WEBHOOK_URL — Discord channel webhook URL
"""

import os
import sys
import json
import urllib.request
import urllib.parse
from datetime import datetime, timezone

META_API_VERSION = "v19.0"
GRAPH_BASE = f"https://graph.facebook.com/{META_API_VERSION}"


def meta_get(path: str, params: dict) -> dict:
    url = f"{GRAPH_BASE}/{path}?{urllib.parse.urlencode(params)}"
    with urllib.request.urlopen(url, timeout=30) as resp:
        return json.loads(resp.read())


def fetch_insights(account_id: str, token: str) -> dict:
    fields = ",".join([
        "spend",
        "impressions",
        "reach",
        "clicks",
        "ctr",
        "actions",
        "action_values",
        "cost_per_action_type",
    ])
    data = meta_get(
        f"{account_id}/insights",
        {
            "access_token": token,
            "fields": fields,
            "date_preset": "yesterday",
            "level": "account",
        },
    )
    if not data.get("data"):
        return {}
    return data["data"][0]


def _action_value(actions: list, action_type: str) -> float:
    for a in actions or []:
        if a.get("action_type") == action_type:
            return float(a.get("value", 0))
    return 0.0


def build_discord_payload(ins: dict, account_id: str) -> dict:
    if not ins:
        return {"content": "📊 **Meta Ads Daily** — لا توجد بيانات لليوم السابق."}

    spend = float(ins.get("spend", 0))
    impressions = int(ins.get("impressions", 0))
    reach = int(ins.get("reach", 0))
    clicks = int(ins.get("clicks", 0))
    ctr = float(ins.get("ctr", 0))

    actions = ins.get("actions", [])
    action_values = ins.get("action_values", [])

    purchases = _action_value(actions, "omni_purchase") or _action_value(actions, "purchase")
    purchase_value = _action_value(action_values, "omni_purchase") or _action_value(action_values, "purchase")
    leads = _action_value(actions, "lead")

    roas = purchase_value / spend if spend > 0 else 0

    yesterday = datetime.now(timezone.utc).strftime("%Y-%m-%d")

    lines = [
        f"📊 **Meta Ads Daily Summary — {yesterday}**",
        f"Account: `{account_id}`",
        "```",
        f"💰 Spend        ${spend:,.2f}",
        f"👁️ Impressions  {impressions:,}",
        f"📣 Reach        {reach:,}",
        f"🖱️ Clicks       {clicks:,}",
        f"📈 CTR          {ctr:.2f}%",
    ]

    if purchases:
        lines.append(f"🛒 Purchases    {purchases:,.0f}")
    if purchase_value:
        lines.append(f"💵 Revenue      ${purchase_value:,.2f}")
    if roas:
        lines.append(f"📊 ROAS         {roas:.2f}x")
    if leads:
        lines.append(f"📋 Leads        {leads:,.0f}")

    lines.append("```")
    lines.append("_8orders · Meta Ads Bot_")

    return {"content": "\n".join(lines)}


def send_to_discord(webhook_url: str, payload: dict) -> None:
    body = json.dumps(payload).encode("utf-8")
    req = urllib.request.Request(
        webhook_url,
        data=body,
        headers={
            "Content-Type": "application/json",
            "User-Agent": "8orders-meta-ads-bot/1.0",
        },
        method="POST",
    )
    with urllib.request.urlopen(req, timeout=15) as resp:
        if resp.status not in (200, 204):
            raise RuntimeError(f"Discord returned {resp.status}")


def main() -> None:
    token = os.environ.get("META_ACCESS_TOKEN", "")
    account_id = os.environ.get("META_AD_ACCOUNT_ID", "")
    webhook = os.environ.get("DISCORD_WEBHOOK_URL", "")

    missing = [k for k, v in {
        "META_ACCESS_TOKEN": token,
        "META_AD_ACCOUNT_ID": account_id,
        "DISCORD_WEBHOOK_URL": webhook,
    }.items() if not v]

    if missing:
        print(f"ERROR: missing env vars: {', '.join(missing)}", file=sys.stderr)
        sys.exit(1)

    # normalize account id
    if not account_id.startswith("act_"):
        account_id = f"act_{account_id}"

    print("Fetching Meta Ads insights…")
    insights = fetch_insights(account_id, token)

    print("Building Discord payload…")
    payload = build_discord_payload(insights, account_id)

    print("Sending to Discord…")
    send_to_discord(webhook, payload)
    print("Done ✓")


if __name__ == "__main__":
    main()
