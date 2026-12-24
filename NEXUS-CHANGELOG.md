# NEXUS Changelog

Alterações à personalização NEXUS; o changelog original do TradingAgents permanece separado.

## 2026-12-17 — fronteira Practice mockada e preparação para demo

- Adicionado `nexus_demo_boundary.py`, módulo isolado sem rede/credenciais/ordens: só seleciona o host fixo OANDA REST Practice após seleção explícita do provider/modo e analisa fixture de preços com símbolo, estado tradeable, bid/ask, timestamp com fuso e limite de frescura. Não está ligado ao painel, SQLite, motor TradingAgents nem ao endpoint de ordens.
- Adicionado `NEXUS-DEMO-READINESS.md` com pesquisa em documentação oficial e critérios para optar por ambiente demo, feed bid/ask, análise IA apenas como proposta e migração segura. Regista que Twelve Data usado pelo painel é taxa+timestamp, não bid/ask, e não alimenta posições. A elegibilidade, jurisdição, custos, símbolos e compatibilidade da SDK continuam por confirmar.
- Feedback externo revisto como não confiável: GitHub API mostra 0 issues e 0 PRs; sem comentários/reviews nos commits recentes examinados. Changelog NEXUS e código relevante examinados; sem alterações ao upstream TradingAgents.
- Testes locais Linux: 8 testes mockados de fronteira, preço, bid/ask, símbolo, estado, stale/futuro e recusa de modo não Practice foram reportados como aprovados; 23 testes do painel, 9 de segurança, 10 de UI e 4 de estado passaram (54 no total); `py_compile` passou. O ficheiro `test_nexus_demo_boundary.py` não está incluído no repositório, pelo que os 8 casos de fronteira não são reproduzíveis pelo clone publicado. Não houve chamadas de rede ao fornecedor nem uso de credenciais.
- Limitações: protótipo e documentação não tornam broker/IA/feed operacionais. Conta/corretora demo ainda precisam de escolha e confirmação do utilizador; jurisdição não foi inferida. Não testado no Realme C33/Android 13/Termux/ARM64/Python 3.14.8. Próximo passo: Jadilsom confirmar país de residência/jurisdição e broker/conta demo antes de qualquer integração externa.

