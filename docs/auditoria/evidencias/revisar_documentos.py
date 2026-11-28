"""Ajustes editoriais e da revisão independente, restritos à documentação."""
import re
import subprocess
import sys
from pathlib import Path

E=Path(__file__).resolve().parent
A=E.parent
generator=E/"gerar_backlog.py"
s=generator.read_text(encoding="utf-8")
changes={
"Cadastro/verificação/login, criação/edição, transferência, fatura e proposta exercitados por comportamento; testes negativos entre2 usuários; falha/concorrência/expiração incluídas; relatório distingue skipped e passed.":
"Na fase 1, exercitar jornadas web existentes de cadastro/verificação/login, criação, fatura e proposta, e contratos API de transferência; adicionar E2E web de edição junto de AUD-017 e de transferências/parcelas/recorrências junto de AUD-018. Incluir testes negativos entre 2 usuários, falha/concorrência/expiração; relatório distingue skipped e passed.",
"Em390x844, campos de acesso e primeira métrica relevante aparecem sem longa rolagem; revisão em768 e1440 sem regressão; zoom200% e teclado preservados.":
"Em 390x844, primeiro campo de acesso e primeira métrica relevante ficam visíveis no viewport inicial, sem rolagem, respeitadas mensagens de segurança; revisão em 768 e 1440 sem regressão; zoom 200% e teclado preservados.",
'"AUD-024","Expirados há1/29 dias':
'"Validação da política de retenção de AUD-024, antecipada à fase 1","Expirados há1/29 dias',
}
for old,new in changes.items():
    if old in s: s=s.replace(old,new)
    elif new not in s: raise ValueError("Trecho de revisão não localizado")
generator.write_text(s,encoding="utf-8")
subprocess.run([sys.executable,str(generator)],check=True)
p=A/"ROADMAP_EVOLUCAO.md"
s=p.read_text(encoding="utf-8")
s=s.replace("AUD-015 corrige cutoff de retenção junto da revisão de direitos, sem antecipar expurgos reais.","Antecipar de AUD-024 a validação do prazo de retenção necessária a AUD-015; os demais entregáveis operacionais de AUD-024 permanecem na fase 2. AUD-015 corrige o cutoff sem antecipar expurgos reais.")
s=s.replace("build e jornadas essenciais passam;", "build, jornadas web existentes e contratos API de transferência passam; E2E web de edição entra com AUD-017 e de transferências/parcelas/recorrências com AUD-018;")
p.write_text(s,encoding="utf-8")

def editorial(s):
    # Não separa identificadores AUD, versões, hashes, nomes de arquivos ou URLs.
    s=s.replace("a 8afd2d9611a86977357c713d06fcbc4f91c2ecf", "a8afd2d9611a86977357c713d06fcbc4f91c2ecf")
    protected=[]
    def keep(m):
        protected.append(m.group(0))
        return f"PROTECTEDCONTENT{len(protected)-1}TOKEN"
    s=re.sub(r"`[^`\n]+`|https?://[^\s)]+",keep,s)
    words="Os|os|teve|e|de|em|Em|a|há|por|com|dos|às|até|entre|somente|fase|Fase|Top|ASVS|zoom|vinculados|fatura|total|receita|série|dia|fronteira|parcela|cria|gera|retorna|script|JWT|React|TypeScript|Recharts|Fernet"
    s=re.sub(r"\b("+words+r")(?=\d)",r"\1 ",s)
    s=re.sub(r"(?<=\d)(?=(?:tarefas|horas|dias|casos|usuários|arquivos|linhas|sucesso|sucessos|falhas|testes|pacotes|entradas|larguras|meses|min|kB|px)\b)"," ",s)
    s=s.replace("Next.js15", "Next.js 15").replace("@sentry/nextjs10", "@sentry/nextjs 10")
    s=s.replace("certifi2026", "certifi 2026").replace("filelock3", "filelock 3").replace("PyJWT2", "PyJWT 2")
    s=s.replace("e-mail2026", "e-mail 2026").replace("grava2026", "grava 2026").replace("apresenta2026", "apresenta 2026")
    s=s.replace("coluna239", "coluna 239").replace("schema239", "schema 239")
    s=s.replace("asserts", "asserções")
    s=re.sub(r"(?<=\d)(?=(?:pass|fail|usuários|testes)\b)"," ",s)
    s=re.sub(r"(\*\*[^\n]*?:\*\*)(?=\S)",r"\1 ",s)
    for i,value in enumerate(protected): s=s.replace(f"PROTECTEDCONTENT{i}TOKEN",value)
    return s

for p in list(A.glob("*.md"))+[E/"README.md"]:
    p.write_text(editorial(p.read_text(encoding="utf-8")),encoding="utf-8")
print("REVIEW_EDITS_APPLIED")
