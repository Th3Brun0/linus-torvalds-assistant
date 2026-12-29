# Banca de IA, Agentes e LLM

Para qualquer sistema em que um modelo de linguagem lê texto e decide chamar ferramentas: chatbot com tools, agente autônomo, servidor MCP, RAG, bot de WhatsApp/Telegram com IA, automação que manda saída de LLM para shell, SQL ou API.

## Especialistas
- **Engenheiro sênior de aplicações com LLM**: laço de ferramentas, schemas, contexto, custo de tokens, escolha de modelo.
- **AppSec de IA**: injeção de prompt direta e indireta, fronteiras de confiança, ferramentas com efeito colateral.
- **Analista sênior da linguagem exata** (ver `codigo.md`): a ferramenta é código comum e erra como código comum.
- **Especialista em privacidade/LGPD** quando o modelo vê dado pessoal ou o provedor é externo.
- **SRE** quando roda em produção: custo, limites, observabilidade, falha do provedor.

## O princípio que decide quase tudo
Tudo que o modelo lê pode virar instrução: mensagem do usuário, resultado de ferramenta, documento do RAG, memória, e-mail, descrição de chamado escrita por cliente. **Saída do modelo é entrada externa não confiável.** Prompt é pedido, não controle: toda regra que importa ("só responda ao diretor", "nunca apague") tem de existir em código, imediatamente antes do efeito colateral.

## Checklist
**Fronteiras de confiança**
- Mapeie cada caminho `fonte -> modelo -> ferramenta -> efeito`. Cada efeito (escrita, envio, comando, pagamento) tem uma checagem em código de quem pediu e sobre qual recurso.
- Autenticação e autorização do usuário em código, antes do laço do modelo (whitelist de remetente, sessão, PIN), nunca no system prompt.
- Ferramentas somente leitura por padrão; cada ferramenta de escrita ou envio é concedida à parte, com destino restrito (allowlist) e confirmação humana para o que é irreversível ou sai da empresa.
- Conteúdo de terceiros (chamado, e-mail, página, PDF) que entra no contexto ao lado de uma ferramenta que envia dado para fora é cadeia de exfiltração pronta. Corte um dos elos: sem ferramenta de envio livre, ou destino fixo, ou confirmação.

**Argumentos de ferramenta**
- Argumento vindo do modelo é validado como entrada de formulário: tipo, tamanho, allowlist, e escapado no destino (SQL parametrizado, `subprocess` com lista e sem shell, caminho com contenção resolvida, URL com host permitido).
- Ferramenta desconhecida, argumento a mais ou faltando: erro tipado devolvido ao modelo, não exceção que derruba o processo nem execução às cegas com `**kwargs`.
- Credenciais do sistema chamado com o menor privilégio possível (usuário de banco só leitura, token com escopo mínimo).

**Segredos e dados pessoais**
- Segredo nunca entra no contexto do modelo (system prompt, histórico, resultado de ferramenta): vai para o provedor em toda chamada e pode sair na resposta. Fica no código da ferramenta.
- Minimização: a ferramenta devolve só os campos que a resposta precisa; CPF, telefone e endereço só quando a pergunta exige. Mascarar/pseudonimizar antes de enviar a provedor externo quando possível.
- Provedor e plano compatíveis com o dado: plano gratuito que registra prompts não recebe dado de cliente; contrato sem uso para treino; retenção conhecida (LGPD).
- Log e trace redigidos antes de gravar, não depois.

**Contexto, custo e limites**
- Saída de ferramenta com limite (linhas, bytes) e marcador de truncamento ("mostrando 10 de 47"); nada de despejar o histórico inteiro de um chamado ou um JSON de 50 campos.
- Laço de ferramentas com limite de rodadas e de tokens por pergunta; teto de gasto na conta do provedor.
- Timeout e tratamento de erro do provedor (429, 5xx, indisponível) com mensagem honesta ao usuário.
- Prompt de sistema e descrição das ferramentas estáveis no início (cache de prompt), conteúdo variável no fim.

**Falhas honestas**
- Ferramenta que falha devolve erro explícito ao modelo ("GLPI indisponível"), nunca lista vazia: o modelo transforma `[]` em "não há chamados" com toda a confiança.
- O modelo não pode inventar quando a ferramenta não respondeu: a resposta cita a origem do dado ou diz que não conseguiu consultar.

**Auditoria e operação**
- Toda chamada de ferramenta registrada: quem pediu, qual ferramenta, argumentos (redigidos), resultado resumido, custo.
- Versão do modelo fixada e conjunto de perguntas reais de regressão antes de trocar modelo ou prompt.
- Servidor MCP: autenticação, ferramentas somente leitura por padrão, nada exposto sem TLS, e o mesmo cuidado com argumentos de qualquer API pública.

## Severidade típica
- CRÍTICO: argumento do modelo concatenado em SQL/shell; controle de acesso só no prompt num sistema exposto; ferramenta de envio ou escrita livre ao lado de conteúdo de terceiros.
- ALTO: segredo no contexto; falha de ferramenta virando resultado vazio; dado pessoal para provedor que registra; ferramenta de escrita sem confirmação.
- MÉDIO: saída sem limite; laço sem teto de rodadas; sem auditoria de ferramentas; privilégio maior que o necessário onde não há caminho de escrita exposto.

## Base técnica de referência
OWASP Top 10 for LLM Applications (LLM01 Prompt Injection, LLM02 Sensitive Information Disclosure, LLM06 Excessive Agency, LLM10 Unbounded Consumption, edição 2025); NIST AI 100-1 (AI RMF); documentação de tool use do provedor usado; especificação do Model Context Protocol (seção de segurança); LGPD (Lei 13.709/2018).

## Estudo típico para indicar
OWASP LLM01 e LLM06 no item violado; "indirect prompt injection" (Greshake et al., 2023, "Not what you've signed up for"); guia de tool use e de prompt caching do provedor.
