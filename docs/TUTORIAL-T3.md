# Como usar o AI Engineering Team no T3 Code

## 1. Peça a instalação

Abra uma conversa no T3 Code e envie:

```text
Baixa https://github.com/Lucaskjkk/multi_agents_skills/raw/main/dist/ai-engineering-team.zip, lê o que tem dentro e instala a pasta ai-engineering-team nas minhas skills. No Claude é ~/.claude/skills, no Codex é ~/.agents/skills. Não muda mais nada. Me avisa quando terminar.
```

## 2. Reinicie a sessão

Quando o agente avisar que terminou, aperte `Ctrl+K` (`Cmd+K` no Mac) e escolha **Restart agent session**.

## 3. Chame o time

Digite `/`, escolha `ai-engineering-team` e diga o que você quer:

```text
/ai-engineering-team Cria um sistema de agendamento para a minha barbearia.
```

O time divide o trabalho entre os agentes necessários e pede sua aprovação antes das etapas importantes. Se quiser só o planejamento, peça "só planeja". Se quiser que ele execute sem parar nessas etapas, peça "modo autônomo". Ações arriscadas, como publicar em produção ou apagar dados, sempre pedem aprovação.

Antes de entregar, o revisor bugbot do próprio time procura bugs no código alterado. Ele já vem na skill e não precisa de outro serviço. Para rodar só essa revisão, peça: `/ai-engineering-team roda o bugbot nas mudanças desta branch`.

### Consumo de tokens

O time limita quantos agentes abre. Para tarefas pequenas ele trabalha sozinho, e no padrão abre no máximo 4 agentes. Você pode escolher no pedido:

- "modo econômico": um agente só, sem subagentes.
- "time completo": até 12 agentes, para projetos grandes.

Se precisar passar do limite, ele pergunta antes.

O plano e o relatório final ficam na pasta `project-context` do seu projeto.

Se o comando não aparecer no `/`, digite `$ai-engineering-team` ou abra uma conversa nova.
