  const groups = new Set(Object.keys(data.groups));
  const available = new Set((config.proxies || []).map(p => p.name));
  const keep = (config["proxy-groups"] || []).filter(g => !groups.has(g.name));
  for (const [name, node] of Object.entries(data.groups)) {
    keep.push({name, type: "select", proxies: available.has(node) ? [node, "REJECT"] : ["REJECT"]});
  }
  config["proxy-groups"] = keep;
  const old = (config.rules || []).filter(rule => {
    const fields = rule.split(",");
    if (fields.at(-1) === "no-resolve") fields.pop();
    return !groups.has(fields.at(-1)) && !data.rules.includes(rule);
  });
  const priority = r => r.startsWith("PROCESS-") || r === "AND,((NETWORK,UDP),(DST-PORT,443)),REJECT";
  const first = old.findIndex(r => !priority(r));
  old.splice(first < 0 ? old.length : first, 0, ...data.rules);
  config.rules = old;
  return config;
