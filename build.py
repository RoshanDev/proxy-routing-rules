"""Build client files using only reviewed public inputs. Python 3.10+."""
import ipaddress
import json
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parent
RAW = "https://raw.githubusercontent.com/RoshanDev/proxy-routing-rules/main/"
NODES = {
    "PH01": ("🇵🇭 菲律宾 01", "(?:^| )(?:菲律宾|菲律賓) *01$"),
    "US01": ("🇺🇲 美国 01", "(?:^| )(?:美国|美國) *01$"),
    "Taiwan02": ("🇨🇳 台湾 02", "(?:^| )(?:台湾|台灣) *02$"),
}
GROUPS = {"Claude": "🤖 Claude", "ChatGPT": "🤖 ChatGPT", "Gemini": "🤖 Gemini",
          "Cursor": "🤖 Cursor", "GitHub": "🐙 GitHub", "PayPal": "💳 PayPal",
          "Meta": "🌐 Meta", "Muse": "🎧 Muse", "WhatsApp": "💬 WhatsApp"}
QX = {"DOMAIN": "host", "DOMAIN-SUFFIX": "host-suffix", "DOMAIN-KEYWORD": "host-keyword",
      "IP-CIDR": "ip-cidr", "IP-CIDR6": "ip6-cidr", "IP-ASN": "ip-asn"}


def write(name, lines):
    path = ROOT / name
    path.parent.mkdir(exist_ok=True)
    path.write_text("\n".join(lines) + "\n", encoding="utf-8")


def read_rules(service):
    rows = (ROOT / "rules" / (service + ".list")).read_text().splitlines()
    if not rows:
        raise ValueError(service)
    for row in rows:
        kind, value = row.split(",")
        if kind not in QX:
            raise ValueError(kind)
        if kind.startswith("IP-CIDR"):
            net = ipaddress.ip_network(value)
            if not net.is_global or net.version != (6 if kind.endswith("6") else 4):
                raise ValueError(row)
        elif kind == "IP-ASN":
            if not value.isdecimal():
                raise ValueError(row)
        elif not re.fullmatch(r"[a-z0-9-]+(?:[.][a-z0-9-]+)*", value) or value.endswith((".local", ".internal", ".lan")):
            raise ValueError(row)
        yield kind, value


def main():
    pins = json.loads((ROOT / "routes.json").read_text())
    if pins.keys() != GROUPS.keys() or not set(pins.values()) <= NODES.keys():
        raise ValueError("Check route groups and node aliases")
    groups = {GROUPS[k]: NODES[v][0] for k, v in pins.items()}
    desktop, qx, sr = [], [], []
    seen = set()
    for service, target in {"Reject": "REJECT", **pins}.items():
        for kind, value in read_rules(service):
            if (kind, value) in seen:
                raise ValueError("Duplicate rule " + value)
            seen.add((kind, value))
            tail = ",no-resolve" if kind.startswith("IP-") else ""
            desktop.append(f"{kind},{value},{GROUPS.get(service, target)}{tail}")
            qx.append(f"{QX[kind]}, {value}, {'reject' if service == 'Reject' else target}")
            sr.append(f"{kind},{value},{target}{tail}")
    data = json.dumps(dict(groups=groups, rules=desktop), ensure_ascii=False, indent=2)
    write("clash/routes.json", [data])
    write("clash/Script.js", ["function main(config) {", "  const data = " + data + ";",
                              (ROOT / "apply.js").read_text().rstrip(), "}"])
    write("quantumult-x/services.list", qx)
    policy = [f"static = {key}, reject, server-tag-regex={regex}" for key, (_, regex) in NODES.items()]
    resource = RAW + "quantumult-x/services.list, tag=ServiceRoutes, update-interval=86400, inserted-resource=true, enabled=true"
    write("quantumult-x/policy.txt", policy)
    write("quantumult-x/standard.conf", [
        "[general]", "fallback_udp_policy = reject", "udp_drop_list = 443",
        "[dns]", "no-ipv6", "[policy]", *policy, "[server_remote]", "[server_local]",
        "[filter_remote]", resource, "[filter_local]", "geoip, cn, direct", "final, Taiwan02",
        "[rewrite_remote]", "[rewrite_local]", "[task_local]", "[http_backend]", "[mitm]"])
    write("shadowrocket/standard.conf", [
        "[General]", "ipv6 = false", "dns-server = https://1.1.1.1/dns-query, https://8.8.8.8/dns-query",
        "[Proxy Group]", *(f"{k} = select,REJECT,policy-regex-filter={v[1]}" for k,v in NODES.items()),
        "[Rule]", "AND,((PROTOCOL,UDP),(DST-PORT,443)),REJECT", *sr,
        "GEOIP,CN,DIRECT", "FINAL,Taiwan02"])


if __name__ == "__main__":
    main()
