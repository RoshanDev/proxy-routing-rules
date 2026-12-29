import json
import re
from pathlib import Path
import build

build.main()
desktop = json.loads(Path("clash/routes.json").read_text())
qx = Path("quantumult-x/services.list").read_text().splitlines()
sr = Path("shadowrocket/standard.conf").read_text().splitlines()
assert len(qx) == len(desktop["rules"]) > 150
assert not any(line.startswith("final,") for line in qx)
assert sr[-1] == "FINAL,Taiwan02"
for rule, mobile in zip(desktop["rules"], qx, strict=True):
    kind, value, group, *extra = rule.split(",")
    alias = "REJECT" if group == "REJECT" else next(
        key for key, (node, regex) in build.NODES.items()
        if desktop["groups"][group] == node and re.search(regex, node))
    assert mobile == f"{build.QX[kind]}, {value}, {'reject' if alias == 'REJECT' else alias}"
    assert ",".join([kind, value, alias, *extra]) in sr
print(len(qx), "routes checked across three clients")
