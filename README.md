<div align="center">

<img src="https://capsule-render.vercel.app/api?type=waving&color=gradient&customColorList=000000,064E3B,CA8A04,10B981&height=240&section=header&text=NEXO%20FINANCE&fontSize=54&fontColor=ffffff&animation=fadeIn&fontAlignY=37&desc=Seu%20dinheiro.%20Suas%20decisões.%20Tudo%20conectado.&descAlignY=58&descAlign=50" width="100%" alt="Banner Nexo Finance"/>

<a href="https://git.io/typing-svg">
  <img src="https://readme-typing-svg.demolab.com?font=Fira+Code&weight=600&size=22&pause=1000&color=34D399&center=true&vCenter=true&width=900&lines=Controle+Financeiro+Simples+e+Inteligente;Contas%2C+Cartões%2C+Faturas+e+Categorias;Assistente+Fin+com+Revisão+Humana;Integração+Apple+Pay+via+Atalhos+do+iPhone" alt="Apresentação animada do Nexo Finance"/>
</a>

<br>

<a href="https://app.nexxofin.com.br/demo">
  <img src="https://img.shields.io/badge/Acessar_Demonstração-111827?style=for-the-badge&logo=vercel&logoColor=34D399&labelColor=020617" alt="Demonstração"/>
</a>
<a href="docs/integrations/apple-pay.md">
  <img src="https://img.shields.io/badge/Integração_Apple_Pay-111827?style=for-the-badge&logo=apple&logoColor=34D399&labelColor=020617" alt="Apple Pay"/>
</a>
<a href="docs/SECURITY_AND_LGPD.md">
  <img src="https://img.shields.io/badge/Segurança_e_LGPD-111827?style=for-the-badge&logo=shield&logoColor=34D399&labelColor=020617" alt="Segurança e LGPD"/>
</a>

<br><br>

<img src="https://img.shields.io/github/stars/Cesare221/NEXO_Finance?style=for-the-badge&logo=github&color=059669&labelColor=020617&label=ESTRELAS" alt="Estrelas do repositório"/>
<img src="https://img.shields.io/github/forks/Cesare221/NEXO_Finance?style=for-the-badge&logo=github&color=047857&labelColor=020617&label=FORKS" alt="Forks do repositório"/>
<img src="https://img.shields.io/github/issues/Cesare221/NEXO_Finance?style=for-the-badge&logo=github&color=065F46&labelColor=020617&label=ISSUES" alt="Issues do repositório"/>

</div>

---

## ✦ Sobre o Nexo Finance

O **Nexo Finance** é uma plataforma de gestão financeira pessoal desenvolvida para centralizar contas, cartões de crédito, faturas, movimentações e análises em um ambiente único, seguro e responsivo.

O sistema combina controle manual preciso, um assistente conversacional com **revisão humana antes de salvar** (**Fin**) e importação automatizada via **Apple Pay (Atalhos do iPhone)**.

---

## ✦ Funcionalidades principais

| Módulo | O que oferece |
| :--- | :--- |
| **Dashboard financeiro** | Saldo consolidado, receitas, despesas, resultado do período, comparativos e gráficos por categoria. |
| **Contas e movimentações** | Cadastro de receitas, despesas, transferências, recorrências e filtros por período, tipo, categoria e origem. |
| **Cartões de crédito e faturas** | Compras no crédito lançadas na fatura do ciclo sem reduzir o saldo da conta antes do pagamento da fatura. |
| **Categorias** | Estrutura hierárquica personalizada para organizar entradas e saídas. |
| **Assistente Fin (IA)** | Interpretação de mensagens em linguagem natural gerando propostas revisáveis antes de persistir no livro financeiro. |
| **Apple Pay (Atalhos iOS)** | Ingestão idempotente de compras por aproximação em BRL com token de escopo único, regras por estabelecimento e histórico de sincronização. |
| **Modo Demonstração** | Ambiente isolado (`/demo`) com dados fictícios e zero chamadas à API real. |

---

## ✦ Stack e arquitetura

```text
NEXO_finance/
├── apps/
│   ├── web/        # Next.js 15, React 19, TypeScript, Recharts, Playwright
│   └── api/        # FastAPI, SQLAlchemy 2, Alembic, Pydantic, PostgreSQL, Redis
├── docs/           # Documentação técnica, LGPD, backup/restore e integrações
└── scripts/        # Drills de restauração e verificações de prontidão
```

- **Frontend (`apps/web`)**: Next.js 15 (App Router), React 19, TypeScript, Recharts, Sentry, PWA e proxies autenticados via cookies `HttpOnly`.
- **Backend (`apps/api`)**: FastAPI, SQLAlchemy, Alembic, PostgreSQL, Redis (rate limiting em produção), Argon2/bcrypt e TOTP (2FA).

---

## ✦ Segurança e LGPD

- Autenticação com access/refresh tokens (`HttpOnly`), rotação de sessão, verificação de e-mail e **MFA (2FA)**.
- Credenciais de integração (Apple Pay) armazenadas exclusivamente como hash **SHA-256**, sem acesso à conta do usuário.
- Exportação completa dos dados do usuário (`/auth/me/export`) sem vazar hashes ou segredos, e exclusão definitiva de conta em cascata.
- Sanitização de variáveis locais em eventos de erro (Sentry).

---

## ✦ Executando localmente

### Pré-requisitos

- **Node.js** 22+
- **Python** 3.13+ e **uv**
- **PostgreSQL** e **Redis** (opcional em desenvolvimento)

### 1. Clonar o repositório

```bash
git clone https://github.com/Cesare221/NEXO_Finance.git
cd NEXO_Finance
```

### 2. Backend (`apps/api`)

```powershell
cd apps/api
uv sync --extra dev
copy .env.example .env
uv run alembic upgrade head
uv run uvicorn app.main:app --reload --port 8000
```

### 3. Frontend (`apps/web`)

```powershell
cd apps/web
npm install
npm run dev
```

Acesse `http://localhost:3000` (ou `http://localhost:3000/demo` para o modo demonstração).

### 4. Testes e validação

```powershell
# Backend (apps/api)
.\.venv\Scripts\python.exe -m pytest -q

# Frontend (apps/web)
npx tsc --noEmit
npm test
node tests/demo.mjs
npm run build
```

---

## ✦ Documentação adicional

- [Integração Apple Pay](docs/integrations/apple-pay.md)
- [Segurança e LGPD](docs/SECURITY_AND_LGPD.md)
- [Backup e Restore](docs/BACKUP_AND_RESTORE.md)
- [Retenção de Dados](docs/DATA_RETENTION.md)
- [Modo Demonstração](apps/web/DEMO.md)

---

## ✦ Autor e licença

Desenvolvido por **Cesar Delmondes** ([@Cesare221](https://github.com/Cesare221)).

Este projeto é de propriedade de **Cesar Delmondes**. O código não pode ser copiado, distribuído ou comercializado sem autorização prévia, salvo quando uma licença específica for adicionada ao repositório.

<div align="center">

<img src="https://capsule-render.vercel.app/api?type=waving&color=gradient&customColorList=020617,0F172A,064E3B,059669,10B981&height=120&section=footer" width="100%" alt="Rodapé Nexo Finance"/>

</div>