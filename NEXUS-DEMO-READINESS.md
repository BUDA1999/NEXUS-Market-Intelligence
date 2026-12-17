# NEXUS — preparação segura para demo e feed validado

**Estado: estudo e protótipo isolado.** O painel atual continua manual/Paper. Esta nota e `nexus_demo_boundary.py` não ligam um broker, não lêem credenciais, não fazem pedidos de rede nem enviam ordens. Nada aqui desativa nem substitui Paper Trading.

## O que a revisão encontrou

- O último commit adiciona ao painel uma consulta Twelve Data para taxas EUR/USD e XAU/USD somente de leitura. A resposta usada contém taxa e timestamp; não é um livro bid/ask. **Não usar esse número para abrir/fechar posições ou tratá-lo como preço executável.** A documentação atual da Twelve Data lista endpoints de quote, mas disponibilidade/campos, cobertura, cotações de metais, limites, direitos de uso e custos dependem do endpoint/plano e ainda precisam de validação própria: [documentação de market data](https://twelvedata.com/docs/market-data).
- A documentação oficial OANDA v20 publica um ambiente `fxTrade Practice` REST e um host de streaming próprios. O endpoint de preços descreve níveis `bids`/`asks`, `instrument`, `status` e `time`; isto é um candidato tecnicamente mais alinhado a bid/ask para Forex do que a taxa simples existente. A lista real de instrumentos e a elegibilidade da conta precisam ser confirmadas no ambiente selecionado. A OANDA informa que a disponibilidade v20 depende da divisão; a página de introdução exclui OANDA Global Markets e OANDA TMS Brokers S.A. do acesso descrito.
- A API OANDA exige autenticação; a documentação descreve token pessoal como credencial sensível com acesso a subcontas. Embora esta alteração não peça nem use token algum, o futuro desenho deve guardar uma credencial de prática fora do repositório, prender a configuração a hosts de prática exatos e recusar destinos live por defeito.
- Alpaca Paper é uma opção de simulador documentada, mas a documentação do produto consultada descreve ações/ETFs/opções/cripto e dados IEX; não a tratamos como adaptação para Forex/XAU/USD. Não foi feita conta nem chamada à API.

## Fontes oficiais consultadas

- [OANDA — introdução v20](https://developer.oanda.com/rest-live-v20/introduction/)
- [OANDA — ambientes e limites de API](https://developer.oanda.com/rest-live-v20/development-guide/)
- [OANDA — preços atuais e formato bid/ask](https://developer.oanda.com/rest-live-v20/pricing-ep/)
- [OANDA — autenticação e tokens](https://developer.oanda.com/rest-live-v20/authentication/)
- [Alpaca — Paper Trading e limitações da simulação](https://docs.alpaca.markets/us/docs/paper-trading)
- [Twelve Data — documentação](https://twelvedata.com/docs)

## Protótipo desta atualização

`nexus_demo_boundary.py` só contém uma fronteira de configuração e um parser puro para um objeto de preço OANDA Practice. O host REST é fixo ao ambiente Practice e a função de seleção exige que broker e modo `practice` sejam indicados explicitamente. O parser verifica símbolo/instrumento, `tradeable`, bid/ask finitos e ordenados, timestamp com fuso, idade máxima de 30 segundos e timestamps futuros. É testável com fixture; não executa HTTP, não contém SDK nem método de ordem, e **não está ligado ao painel, à base de dados ou ao grafo IA**. Nenhum instrumento é declarado suportado no broker apenas porque o parser consegue ler um nome.

A confirmação do utilizador ainda será necessária para escolher OANDA ou outra corretora, decidir conta demo, confirmar país/jurisdição e rever eventuais custos/termos antes de qualquer acesso externo. Esta atualização não presume que a localização do perfil determina residência ou elegibilidade. Não ligar qualquer conta live. Não reutilizar token live num cliente demo.

## Portas necessárias antes de integrar

1. Jadilsom confirma país de residência/jurisdição, corretora escolhida, que é conta demo/practice, instrumentos pretendidos (EUR/USD e/ou XAU/USD) e aceita os limites/custos do fornecedor.
2. Confirmar por documentação da conta demo o instrumento, tipo de contrato, símbolo, moeda de conta, preço de saída/entrada, unidades/tamanho mínimo, margem, conversão, sessões, limites e funcionamento de bid/ask. Não assumir que XAU/USD é spot ou que tem contrato idêntico entre corretores.
3. Validar preços com horário de origem, fuso, estado tradeable, bid <= ask, idade/latência, spread máximo escolhido e falhas/limites de API. Desligar novas ações se o dado estiver ausente/velho, sem fallback para preço Paper ou taxa mid.
4. Só após aprovação explícita, criar um adaptador isolado com endpoint Practice fixo, sem caminho live, sem guardar segredos no GitHub e com credencial inserida localmente pelo utilizador. Usar mock em testes; nunca chamar ordem durante instalação/testes.
5. Manter o grafo TradingAgents original como componente separado e sem execução. A análise deve receber dados validados e produzir apenas proposta estruturada; os controlos NEXUS independentes validam resposta, símbolo, lado, invalidação e risco antes de qualquer revisão humana. IA não pode escrever em SQLite nem chamar endpoint de ordens.
6. Definir e testar as semânticas de Paper versus demo da corretora, persistência, bloqueio diário, retentativas/idempotência, limites de risco, auditoria e procedimento de desligar antes de qualquer execução demo.
7. Fazer teste de compatibilidade real no Realme C33/Android 13/Termux ARM64/Python 3.14.8. Os testes Linux não demonstram compatibilidade do aparelho nem da SDK.

## Próxima escolha pendente

Para avançar além deste protótipo sem adivinhar, Jadilsom precisa confirmar **país de residência/jurisdição e corretora/conta demo preferidas** (ou pedir uma comparação de opções para um país específico). Até lá, nenhuma credencial, endpoint externo, pedido de preços ou ordem será ativado.
