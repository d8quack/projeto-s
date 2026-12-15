# GDD Técnico — Mecânicas e Sistemas (Projeto S) — v1.0

## 1. Núcleo de Tempo, Rotina e Progressão (Estilo Persona)
- **Sistema de Calendário e Períodos do Dia:** Progressão baseada em calendário anual dividido em estações, dias da semana e datas limite (*deadlines*) para eventos principais ou avaliações da universidade. Cada dia é dividido em 4 períodos: **Manhã, Tarde, Noite e Madrugada**. Cada atividade relevante consome 1 período, avançando o relógio até a virada do dia.
- **Sistema de Energia / Stamina Diária:** Barra de energia do protagonista consumida por atividades físicas, trabalho e incursões em dungeons; restaurada ao dormir na virada do dia ou por meio de itens/descanso.
- **Atributos Sociais (Carisma, Intelecto, Coragem, Técnica e Força):** Cinco atributos que desbloqueiam opções de diálogo, rotas, eventos e melhoram o desempenho em provas/questionários acadêmicos:
  - *Carisma:* Aplica multiplicador positivo no ganho de afinidade com NPCs e facilita negociações.
  - *Intelecto:* Aumenta notas em avaliações da universidade e desbloqueia análises táticas/fraquezas em combate.
  - *Coragem:* Permite enfrentar situações arriscadas, explorar áreas restritas e assumir posturas ousadas em diálogos.
  - *Técnica:* Melhora destreza manual, desbloqueia receitas de criação (*crafting*) e habilita trabalhos práticos.
  - *Força:* Libera atividades físicas pesadas, empregos braçais e concede bônus passivos em interações físicas.
- **Atividades Cotidianas (Trabalho, Treino, Estudo, Descanso):** Ações realizadas durante os períodos livres para evoluir o personagem e gerenciar a rotina: estudar (sobe Intelecto), treinar (sobe Força/Técnica), trabalhar (gera dinheiro), criar itens, descansar (recupera energia) ou passar tempo com um NPC para reduzir estados negativos (como raiva/irritação) e aumentar afinidade.
- **Sistema de Avaliações Acadêmicas (Provas e Questionários):** Eventos agendados no calendário da universidade em que o jogador responde perguntas e tem seu desempenho ponderado pelo nível de *Intelecto*. Notas altas concedem dinheiro, bônus de Carisma e desbloqueiam interações exclusivas com NPCs acadêmicos.
- **Sistema de Economia e Dinheiro:** Moeda única obtida por meio de trabalhos de meio período, recompensas de exploração/dungeons, bolsas por boas notas e venda de itens. Utilizada para comprar equipamentos, consumíveis, materiais de criação, presentes para NPCs e pagar custos de atividades/transporte.

## 2. Sistema de Relacionamentos e Social Links (Confidants)
- **Medidor de Afinidade e Ranks (0 a 50+):** Barra de progressão individual por NPC que representa o nível de proximidade e libera eventos específicos ao atingir determinados limiares. Para NPCs recrutáveis na party, subir de rank desbloqueia manobras combinadas de combate em dupla ou trio.
- **Segredo das Dungeons (Conhecimento Compartimentado):** Apenas NPCs aliados ligados ao núcleo de combate sabem da existência das dungeons. NPCs comuns desconhecem esse mundo e interagem exclusivamente dentro do contexto cotidiano e acadêmico.
- **Sistema de Humor / Temperamento de NPCs:** Estado emocional temporário de cada NPC (*Feliz, Neutro, Irritado, Com Raiva*). Escolhas ruins ou presentes odiados degradam o humor; quando um NPC está *Com Raiva*, eventos de evolução de rank ficam bloqueados até que o jogador o acalme gastando tempo livre ou entregando presentes favoritos.
- **Gatilhos de Eventos e Requisitos (Horário, Local, Atributo Social):** Cada evento de evolução de rank exige o cumprimento simultâneo de condições: pontuação mínima de afinidade, período/dia específico da semana, localização correta no mapa, ausência de estado emocional negativo (raiva) e nível mínimo em um atributo social.
- **Sistema de Presentes e Preferências de NPCs:** Cada NPC possui uma tabela de afinidade com itens categorizada em 5 níveis: *Ama*, *Gosta*, *Neutro*, *Não Gosta* e *Odeia*. Presentear altera tanto os pontos de afinidade quanto o humor/temperamento imediato do personagem.
- **Bônus Passivos e Ativos de Relacionamento (Benefícios no Combate/Exploração):** Além dos ataques combinados, avançar no vínculo com NPCs concede vantagens permanentes conforme o perfil de cada um (ex: descontos em lojas, fabricação de itens exclusivos, revelação de mapas de dungeons ou suporte passivo fora de combate).
- **Sistema de Mensagens / Celular (Convites e Dicas):** Interface de smartphone in-game onde NPCs enviam convites para encontros (permitindo viagem rápida direta até o evento), notificam disponibilidade no dia e fornecem dicas sobre rotinas, itens favoritos ou alertas de *deadlines*.

## 3. Exploração, Party e Navegação
- **Mapa Global com Locais Selecionáveis:** Mapa macro com macro-regiões navegáveis (Universidade, Dormitório, Distrito Comercial, Zonas de Dungeon, etc.). Ao selecionar uma região, abre-se um submenu com os estabelecimentos e sub-locais disponíveis naquele período do dia.
- **Ambientes Ilustrados e Pontos de Interesse (Hotspots):** Cada local é apresentado como uma cena ilustrada em primeira pessoa com elementos clicáveis (*hotspots*) para interagir com NPCs presentes, examinar objetos, acessar lojas, iniciar atividades ou transitar entre salas.
- **Rotina Dinâmica de NPCs por Horário/Dia da Semana:** Agenda programada para cada NPC que define em qual sub-local ele se encontra com base no dia da semana, período do dia e estação do ano atual.
- **Gestão de Party e Formação Pré-Combate:** Menu para selecionar quais NPCs recrutados (que sabem sobre as dungeons) acompanham o protagonista e definir suas posições padrão nas 3 linhas de combate antes de entrar em zonas de perigo.
- **Sistema de Dungeons / Zonas de Perigo (Exploração por Salas ou Nós):** Estrutura de exploração baseada em salas interconectadas para o *gameloop* de combate. A dificuldade escala conforme a profundidade. Possui salas de *checkpoint* que permitem recuperar HP/SP/Estamina, salvar progresso, sair da dungeon com os espólios ou teletransportar-se entre checkpoints já descobertos.
- **Encontros com Inimigos e Emboscadas (Vantagem Inicial):**
  - *Diferença de Nível:* Se o jogador estiver muito acima do nível dos inimigos da sala, eles evitam o confronto direto, garantindo vantagem de emboscada caso o jogador decida atacar.
  - *Medidor de Barulho (0 a 4):* Aumenta quando o jogador avança para a próxima sala sem derrotar os inimigos presentes e sofre um ataque surpresa pelas costas. Ao atingir o nível 4, todos os inimigos da área entram em alerta máximo e emboscam o jogador automaticamente no início de qualquer batalha (exceto se o nível do jogador for muito superior).

## 4. Sistema de Combate por Turnos (Híbrido Persona + Expedition 33)
- **Atributos de Combate:** Sete atributos numéricos que regem todos os cálculos de batalha, evolução de nível, equipamentos e buffs/debuffs:
  - *Ataque Físico (ATQ):* Define o dano base de golpes físicos (*Contundente* e *Perfurante*).
  - *Ataque Elemental (MAG):* Define o dano base de habilidades elementais e potência de curas.
  - *Defesa Física (DEF):* Reduz o dano recebido de ataques físicos.
  - *Resistência Elemental (RES):* Reduz o dano recebido de ataques elementais.
  - *Agilidade (AGI):* Determina a ordem na fila de iniciativa e influencia a chance de fuga.
  - *Precisão / Acerto (PRE):* Define a taxa base de acerto dos golpes, modificada pela linha de posicionamento e buffs.
  - *Sorte / Crítico (SOR):* Define a chance de acerto crítico (dano multiplicado) e taxa de obtenção de itens (*drops*).
- **Ordem de Turnos e Iniciativa (Baseada em Agilidade):** Fila dinâmica de turnos calculada no início da rodada somando a Agilidade base de cada combatente (aliados e inimigos) aos bônus concedidos pelos itens equipados, ordenando do maior para o menor valor.
- **Sistema de Linha (Posicionamento Tático):** Formação dividida em 3 linhas:
  - *Linha de Frente:* Concede bônus de Precisão (acerto) aos aliados posicionados nela, mas atrai o foco prioritário dos ataques inimigos.
  - *Linha do Meio:* Posição neutra, sem bônus ou penalidades.
  - *Linha Defensiva (Retaguarda):* Aplica penalidade na chance de acerto do personagem, mas torna-o o último alvo na prioridade de ataque inimiga.
- **Sistema de Fraquezas Elementais e Físicas:** Sistema de vantagens elementais inspirado em *Persona* e *Pokémon* composto por 6 elementos mágicos e 2 tipos físicos independentes:
  - *Ciclo Elemental:* **Gelo** vence **Fogo** → **Energia** vence **Gelo** → **Morte** vence **Energia** → **Mente** vence **Morte** → **Ar** vence **Mente** → **Fogo** vence **Ar**.
  - *Tipos Físicos:* **Contundente** e **Perfurante** operam fora do ciclo elemental, aplicando fraqueza ou resistência conforme a anatomia/armadura específica de cada inimigo.
- **Mecânica de Turno Extra / "One More" (Ao acertar fraqueza):** Atingir uma fraqueza elemental ou física derruba/desestabiliza o alvo e concede 1 ação extra imediata ao atacante (limitada a 1 turno extra por personagem na mesma rodada). A regra vale tanto para a party quanto para os inimigos.
- **Quick Time Events (QTE) Ofensivos (Aumentar dano de habilidades):** Ao executar habilidades especiais ou ataques combinados, um indicador visual cronometrado aparece na tela. Pressionar o comando no momento exato amplifica o dano ou aplica o efeito secundário da habilidade.
- **Defesa Ativa em Tempo Real — Bloqueio e Esquiva:** Durante a animação de ataque do inimigo, o jogador pode reagir em tempo real conforme o tipo de golpe:
  - *Bloqueio:* Segurar o botão de defesa reduz o dano recebido em **50%**.
  - *Esquiva:* Pressionar o comando dentro de uma janela de sucesso de **350 ms** evita completamente o dano do ataque.
- **Defesa Ativa em Tempo Real — Parry / Aparar:** Comando de alto risco com janela de sucesso curta de **180 ms** no impacto do golpe inimigo. Sucesso anula 100% do dano e executa um contra-ataque imediato (ou recupera SP); falha resulta em dano integral.
- **Sistema de Recursos de Batalha (HP, SP):** **HP** representa os pontos de vida (zerar nocauteia o personagem); **SP** representa os pontos de energia especial gastos para conjurar habilidades elementais, buffs e curas.
- **Estados Alterados e Buffs/Debuffs:** Efeitos temporários com duração de **1 ou 3 rodadas**, aplicáveis a alvo único ou em área (toda a party / todos os inimigos), modificando **ATQ, MAG, DEF, RES, AGI ou PRE**.
- **Party Attack (Ataque Coordenado de Grupo):** Quando todos os inimigos ativos em combate estiverem derrubados/desestabilizados (*downed*) após sofrerem acertos em suas fraquezas, a party recebe a opção de executar um **Party Attack** imediato. O golpe atinge todos os inimigos com acerto garantido, escala com o poder ofensivo combinado dos membros vivos + a média de Rank de relacionamento dos aliados presentes e utiliza um **QTE Ofensivo** para amplificar o dano final. Após o ataque, os inimigos que sobreviverem se recuperam do estado derrubado.
- **Condições de Vitória, Derrota e Fuga (Sem Rollback):**
  - *Bloqueio de Rollback:* O retrocesso de histórico do Ren'Py (`renpy.block_rollback()`) é desativado durante todo o combate, na resolução de fuga e na sequência de derrota para evitar trapaças em QTEs e resultados aleatórios.
  - *Vitória:* Derrotar todos os inimigos ativos (concede XP, dinheiro e drops).
  - *Derrota:* HP do protagonista chegar a zero (mesmo que aliados ainda estejam de pé). O grupo é expulso da dungeon, o jogador perde uma fração do dinheiro e dos recursos coletados na incursão, e o calendário avança automaticamente para o dia seguinte com energia reduzida.
  - *Fuga:* Comando de retirada com porcentagem de sucesso calculada pela diferença média de Agilidade entre a party e os inimigos (aumenta o medidor de barulho na dungeon).

## 5. Progressão de Personagem, Equipamentos e Itens
- **Sistema de Nível, Experiência (XP) e Distribuição de Atributos:** Progressão exclusiva para combate. Derrotar inimigos concede XP base; ao subir de nível, o jogador recebe **1 ponto de atributo** para distribuir manualmente entre os atributos de combate (HP/SP, ATQ, MAG, DEF, RES, AGI, PRE, SOR).
- **Desbloqueio de Habilidades:** Novas técnicas de combate são aprendidas ao atingir determinados níveis de personagem ou ao alcançar marcos de rank no relacionamento com NPCs aliados.
- **Inventário e Categorias de Itens:** Mochila dividida em 5 abas:
  - *Consumíveis:* Poções de HP, poções de SP, itens de buff/debuff e bombas de dano elemental.
  - *Equipamentos:* Armas, trajes/armaduras e acessórios com modificadores de status.
  - *Materiais:* Componentes coletados em dungeons ou comprados para uso em criação.
  - *Presentes:* Itens dedicados a melhorar afinidade e humor dos NPCs.
  - *Itens-Chave:* Objetos de missão, passes de acesso e receitas de criação.
- **Sistema de Equipamentos (Armas, Armaduras, Acessórios):** Cada membro da party possui slots para **Arma** (define ATQ/MAG base e tipo físico/elemental), **Armadura/Traje** (define DEF/RES e resistências) e **Acessório** (concede bônus de AGI, PRE, SOR ou imunidades).
- **Sistema de Crafting / Criação de Itens:** Bancada ou menu acessível em locais específicos (como o dormitório ou oficina da universidade) onde o jogador combina materiais e receitas para produzir consumíveis avançados, bombas elementais e acessórios, com chance de sucesso/qualidade escalando pelo atributo social *Técnica*.
- **Sistema de Lojas e Comércio:** Estabelecimentos especializados espalhados pelo mapa (loja de armas corpo a corpo, armas à distância, armaduras, farmácia/consumíveis e loja de presentes), com estoque que se atualiza conforme o avanço no calendário.

## 6. Sistemas Específicos de Conteúdo Adulto / Trainer (Isolados)
- **Medidores de Estado Específicos (Corrupção, Submissão, Desejo, Confiança, Relação, Exibicionismo):** Seis eixos comportamentais individuais por NPC que variam de valores negativos a positivos conforme as escolhas e eventos do jogador:
  - *Corrupção:* Disposição do NPC para cruzar limites morais e aceitar práticas ousadas.
  - *Submissão:* Dinâmica de poder entre o NPC e o jogador (valores positivos tornam o NPC submisso; valores negativos colocam o jogador na posição submissa).
  - *Desejo:* Atração física e interesse romântico/sexual direto pelo protagonista.
  - *Confiança:* Segurança emocional do NPC para se abrir e aceitar propostas íntimas sem resistência.
  - *Relação:* Afeição geral e vínculo pessoal construído ao longo da convivência.
  - *Exibicionismo:* Tolerância e gosto do NPC por usar trajes reveladores ou participar de interações em locais públicos.
- **Variações de Interação e Escolhas de Rota:** Ramificações narrativas e desfechos de eventos determinados pela combinação dos 6 medidores específicos (ex: rota romântica de alta confiança vs. rota de dominação/corrupção).
- **Sistema de Desbloqueio de Cenas / Galeria (Replay):** Menu extra acessível fora da campanha principal que cataloga e permite reproduzir todas as cenas +18 já desbloqueadas pelo jogador, organizadas por personagem.
- **Sistema de Trajes / Customização Visual de NPCs:** Sistema de guarda-roupa que permite alterar a vestimenta exibida nos sprites e cenas de cada NPC; trajes mais ousados exigem um nível mínimo no medidor de *Exibicionismo* para serem aceitos.

## 7. Interface (UI), Experiência do Jogador (UX) e Ferramentas
- **HUD de Exploração (Relógio, Período, Energia, Dinheiro, Atalhos):** Barra superior discreta exibindo Data, Dia da Semana, Estação, Período Atual, Dinheiro e nível de Energia/Barulho (quando em dungeon), acompanhada de botões rápidos para o Mapa e Celular.
- **Menu Principal / Celular (Status, Inventário, Party, Relacionamentos, Mapa, Salvar):** Interface centralizada no formato de smartphone com aplicativos para checar atributos sociais e de combate, gerenciar inventário/equipamentos/formação de party, consultar ranks, humor e preferências de NPCs, ler mensagens e salvar/carregar o jogo.
- **HUD de Combate (Barras de HP/SP, Fila de Turnos, Indicadores Visuais de Parry/QTE):** Interface tática mostrando a ordem de iniciativa no topo, posição das 3 linhas de combate, barras de HP/SP da party, ícones de fraquezas já descobertas nos inimigos e anéis/barras de sincronia visual para os comandos de QTE, Esquiva e Parry.
- **Sistema de Notificações e Feedback Visual (Subida de Rank, Ganho de Atributo):** Pop-ups não intrusivos no canto da tela indicando ganhos de pontos sociais, alterações nos medidores de estado e humor, itens obtidos, mudança de nível de barulho e alertas de desbloqueio de eventos.
- **Cheat Menu / Painel de Modificação (Opcional):** Interface ativável pelo jogador (via atalho ou opção nas configurações) que permite editar livremente variáveis da sessão atual: adicionar dinheiro, restaurar HP/SP/Energia, alterar dia/período, modificar atributos sociais e de combate, ajustar afinidade, humor e os 6 medidores de estado de qualquer NPC, além de desbloquear todas as cenas da galeria para testes ou livre exploração.
- **Sistema de Save/Load e Persistência Global (Galeria / New Game+):** Gerenciamento de slots de salvamento manuais e auto-save (ao virar o dia ou entrar em checkpoints de dungeon), além de dados persistentes (`persistent` do Ren'Py) para manter a Galeria de Cenas desbloqueada entre diferentes saves.


## **Categorias de Personagens (Arquitetura de Dados):** 
 - Todos os personagens do jogo pertencem a uma de 4 categorias distintas, definindo quais módulos de atributos e interfaces ficam ativos para cada um:
  1. **Protagonista (Player):** Possui ficha completa de combate (HP/SP, 7 atributos, equipamentos e habilidades) e gerencia os atributos globais da sessão (5 Atributos Sociais, Energia, Dinheiro e Inventário).
  2. **Aliados Recrutáveis (Combat + Romance):** Personagens que integram a party nas dungeons e conhecem o segredo desse mundo. Possuem todos os módulos ativos: Combate, Social Link (desbloqueando manobras combinadas) e os 6 Medidores +18/Trainer com sistema de trajes.
  3. **NPCs Amáveis / Romanceáveis (Social + Romance):** Personagens fora do núcleo de combate que não podem ser recrutados para a party. Possuem Social Link (Rank, Humor, Presentes, Bônus Passivos) e os 6 Medidores +18/Trainer com customização de trajes, mas não possuem atributos de combate.
  4. **NPCs Amigáveis / Platônicos (Apenas Social):** Personagens secundários de apoio (lojistas, colegas, professores, informantes). Possuem apenas o módulo de Social Link (Rank, Afinidade, Humor, Presentes e Bônus Passivos), sem atributos de combate e sem os 6 Medidores +18/Trainer.