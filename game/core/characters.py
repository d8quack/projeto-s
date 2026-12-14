init -1 python:
    class NPCData(object):
        def __init__(
            self,
            id_npc,
            nome,
            titulo="",
            afinidade_inicial=0,
            rank_max=5,
            periodos_disponiveis=None,
            local_padrao="praca_central"
        ):
            self.id = id_npc
            self.nome = nome
            self.titulo = titulo
            self.afinidade = afinidade_inicial
            self.rank = 0
            self.rank_max = rank_max
            self.desbloqueado = True
            self.periodos_disponiveis = periodos_disponiveis or ["Manhã", "Tarde", "Noite"]
            self.local_padrao = local_padrao
            self.eventos_vistos = set()
            self.variaveis = {}

            # Pontos necessários para subir cada rank (Rank 1 ao 5)
            self.limiares_rank = [20, 50, 90, 140, 200]

        def adicionar_afinidade(self, pontos):
            self.afinidade = max(0, self.afinidade + pontos)

        def pode_subir_rank(self):
            if self.rank >= self.rank_max:
                return False
            proximo_limiar = self.limiares_rank[self.rank]
            return self.afinidade >= proximo_limiar

        def subir_rank(self):
            if self.pode_subir_rank():
                self.rank += 1
                return True
            return False

        def esta_disponivel(self, periodo_atual):
            return self.desbloqueado and (periodo_atual in self.periodos_disponiveis)

        def registrar_evento(self, id_evento):
            self.eventos_vistos.add(id_evento)

        def ja_viu_evento(self, id_evento):
            return id_evento in self.eventos_vistos


    class CharacterRegistry(object):
        def __init__(self):
            self.npcs = {}
            self._inicializar_npcs_base()

        def _inicializar_npcs_base(self):
            # Cadastre os personagens neutros aqui; detalhes narrativos ficam nos eventos
            self.registrar(NPCData(
                id_npc="npc_01",
                nome="Personagem A",
                titulo="Aliada Inicial",
                periodos_disponiveis=["Manhã", "Tarde"],
                local_padrao="distrito_comercial"
            ))
            self.registrar(NPCData(
                id_npc="npc_02",
                nome="Personagem B",
                titulo="Informante",
                periodos_disponiveis=["Noite", "Madrugada"],
                local_padrao="beco_noturno"
            ))

        def registrar(self, npc):
            self.npcs[npc.id] = npc

        def get(self, id_npc):
            return self.npcs.get(id_npc)

        def listar_disponiveis_no_local(self, local_id, periodo_atual):
            return [
                npc for npc in self.npcs.values()
                if npc.local_padrao == local_id and npc.esta_disponivel(periodo_atual)
            ]


# Instância padrão serializável pelo Ren'Py
default npcs = CharacterRegistry()


# Label ponte: o sistema chama esta label neutra e redireciona para eventsPrivate
label interagir_npc(id_npc):
    python:
        npc_atual = npcs.get(id_npc)

    if npc_atual is None:
        "Personagem não encontrado."
        return

    if npc_atual.pode_subir_rank():
        $ proximo_rank = npc_atual.rank + 1
        $ label_evento = "evento_{}_rank_{}".format(id_npc, proximo_rank)

        if renpy.has_label(label_evento):
            call expression label_evento from _call_evento_rank
            $ npc_atual.subir_rank()
            $ npc_atual.registrar_evento(label_evento)
            $ game_state.avancar_periodo(1)
            return

    # Interação comum caso ainda não tenha afinidade suficiente para subir de rank
    "[npc_atual.nome]" "Conversa rápida concluída. (+10 Afinidade)"
    $ npc_atual.adicionar_afinidade(10)
    $ game_state.avancar_periodo(1)
    return