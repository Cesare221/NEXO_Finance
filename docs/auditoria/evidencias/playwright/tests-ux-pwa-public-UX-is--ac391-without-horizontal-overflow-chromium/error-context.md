# Instructions

- Following Playwright test failed.
- Explain why, be concise, respect Playwright best practices.
- Provide a snippet of code with the fix, if possible.

# Test info

- Name: tests\ux-pwa.spec.mjs >> public UX is usable on desktop and mobile without horizontal overflow
- Location: tests\ux-pwa.spec.mjs:43:1

# Error details

```
Test timeout of 30000ms exceeded.
```

# Page snapshot

```yaml
- generic [active] [ref=f2e1]:
  - main [ref=f2e2]:
    - generic [ref=f2e3]:
      - heading "Você está sem conexão" [level=1] [ref=f2e12]
      - paragraph [ref=f2e13]: O Nexo continua instalado. Reconecte-se para atualizar saldos e movimentações.
      - link "Tentar novamente" [ref=f2e14] [cursor=pointer]:
        - /url: /dashboard
  - alert [ref=f2e15]
```