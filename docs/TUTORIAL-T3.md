# Como usar o AI Engineering Team no T3 Code

## 1. Peça a instalação

Abra uma conversa no T3 Code e envie:

```text
Baixa https://github.com/Lucaskjkk/multi_agents_skills/raw/main/dist/ai-engineering-team.zip, lê o que tem dentro e instala a pasta ai-engineering-team nas minhas skills. No Claude é ~/.claude/skills, no Codex é ~/.agents/skills. Não muda mais nada. Me avisa quando terminar.
```

## 2. Reinicie a sessão

Quando o agente avisar que terminou, aperte `Ctrl+K` (`Cmd+K` no Mac) e escolha **Restart agent session**. No celular, abra uma conversa nova.

## 3. Chame o time

Digite `/`, escolha `ai-engineering-team` e diga o que você quer:

```text
/ai-engineering-team Cria um sistema de agendamento para a minha barbearia.
```

Sem você pedir, a skill monta o time na barra lateral só com os agentes de que aquele pedido precisa. Um pedido de backend não abre o agente de frontend, e o contrário também vale. O time pede sua aprovação antes das etapas importantes. Se quiser só o planejamento, peça "só planeja". Se quiser que ele execute sem parar nessas etapas, peça "modo autônomo". Ações arriscadas, como publicar em produção ou apagar dados, sempre pedem aprovação.

Antes de entregar, o revisor bugbot do próprio time procura bugs no código alterado. Ele já vem na skill e não precisa de outro serviço. Para rodar só essa revisão, peça: `/ai-engineering-team roda o bugbot nas mudanças desta branch`.

### Time organizado em grupo

Ative **Settings → Labs → Thread groups** uma vez. Depois disso, cada chamada da skill cria o grupo sozinha. A lista de conversas mostra o gerente e, embaixo, só os especialistas daquele pedido, no computador e no celular. Exemplo de um pedido que precisa de interface e de servidor:

```text
Meu projeto
  🧭 Gerente de projeto
  Backend
  Frontend
  Bugbot
```

Fale com o gerente. Ele distribui o trabalho e traz o resultado. Os especialistas aparecem assim que o time é escolhido e ficam parados até receberem a tarefa. Você pode abrir a conversa de qualquer especialista para acompanhar. Para parar tudo, peça ao gerente para parar o time. No modo econômico, o grupo ainda aparece, e o gerente faz o trabalho.

### No celular

A skill fica instalada no computador ou servidor que roda o T3 Code. Esse computador precisa estar ligado. No celular, use os mesmos passos. Para receber avisos quando o time terminar ou precisar de você, ative as notificações do T3 Code.

### Consumo de tokens

O time limita quantos agentes abre. Para tarefas pequenas ele trabalha sozinho, e no padrão abre no máximo 4 agentes. Você pode escolher no pedido:

- "modo econômico": um agente só, sem subagentes.
- "time completo": até 12 agentes, para projetos grandes.

Se precisar passar do limite, ele pergunta antes.

O plano e o relatório final ficam na pasta `project-context` do seu projeto.

Se o comando não aparecer no `/`, digite `$ai-engineering-team` ou abra uma conversa nova.
