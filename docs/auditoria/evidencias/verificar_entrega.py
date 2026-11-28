"""Verificação somente leitura do produto; grava resultados na pasta de evidências."""
import hashlib
import json
import re
import subprocess
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
AUDIT = ROOT / "docs/auditoria"
E = AUDIT / "evidencias"
baseline = json.loads((E / "baseline.json").read_text(encoding="utf-8-sig"))
changed, missing = [], []
for path, oldhash in baseline["sha256"].items():
    file = ROOT / path
    if not file.exists():
        missing.append(path)
    elif hashlib.sha256(file.read_bytes()).hexdigest() != oldhash:
        changed.append(path)
files = subprocess.check_output(["git", "ls-files", "--cached", "--others", "--exclude-standard"], cwd=ROOT, text=True).splitlines()
outside = sorted(p for p in set(files) if p not in baseline["sha256"] and not p.startswith("docs/auditoria/"))
head = subprocess.check_output(["git", "rev-parse", "HEAD"], cwd=ROOT, text=True).strip()
preservation = dict(revision_initial=baseline["revision"], revision_final=head,
    baseline_files=len(baseline["sha256"]), changed_preexisting=changed, missing_preexisting=missing,
    new_outside_audit=outside, scope="Versionados e não ignorados; caches ignorados de ferramentas não são considerados fontes.",
    passed=not(changed or missing or outside) and head == baseline["revision"])
(E / "preservacao-final.json").write_text(json.dumps(preservation,ensure_ascii=False,indent=2),encoding="utf-8")
names=["AUDITORIA_GERAL.md","ANALISE_CONCORRENTES.md","MELHORIAS_RECOMENDADAS.md","BACKLOG_PRIORIZADO.md","ROADMAP_EVOLUCAO.md"]
tasks=json.loads((E/"backlog.json").read_text(encoding="utf-8"))
known={x["id"] for x in tasks}
bad_links, bad_ids=[],[]
for name in names:
    data=(AUDIT/name).read_text(encoding="utf-8")
    for target in re.findall(r"\]\(([^)]+)\)",data):
        if not target.startswith(("https://","http://","#")):
            target=target.split("#")[0]
            if not (AUDIT/target).exists(): bad_links.append([name,target])
    bad_ids.extend([name,x] for x in set(re.findall(r"AUD-\d{3}",data))-known)
validation={"required_files":names,"task_count":len(tasks),"priorities":dict(sorted(Counter(x["prioridade"] for x in tasks).items())),
    "types":dict(Counter(x["tipo"] for x in tasks)),"invalid_links":bad_links,"invalid_task_ids":bad_ids,
    "all_fields_populated":all(all(v for v in x.values()) for x in tasks)}
(E/"validacao-documentos.json").write_text(json.dumps(validation,ensure_ascii=False,indent=2),encoding="utf-8")
print(json.dumps({"preservation":preservation,"documents":validation},ensure_ascii=False))
