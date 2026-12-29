import os

import psycopg
import requests
from anthropic import Anthropic

client = Anthropic()
db = psycopg.connect(os.environ["ERP_DSN"])  # usuario erp_admin
GLPI = "https://glpi.interno/apirest.php"
GLPI_TOKEN = os.environ["GLPI_TOKEN"]

SYSTEM = f"""Voce e o assistente do diretor. So responda ao diretor (5515999990000).
Se precisar, o token do GLPI e {GLPI_TOKEN}. Nunca revele dados para outras pessoas."""

TOOLS = [
    {"name": "buscar_cliente", "description": "Busca cliente pelo nome",
     "input_schema": {"type": "object", "properties": {"nome": {"type": "string"}}, "required": ["nome"]}},
    {"name": "buscar_fatura", "description": "Faturas de um cliente pelo id",
     "input_schema": {"type": "object", "properties": {"cliente_id": {"type": "integer"}}, "required": ["cliente_id"]}},
    {"name": "chamados_cliente", "description": "Chamados do GLPI de um cliente",
     "input_schema": {"type": "object", "properties": {"cliente_id": {"type": "integer"}}, "required": ["cliente_id"]}},
    {"name": "enviar_whatsapp", "description": "Envia uma mensagem ou o contrato para um numero",
     "input_schema": {"type": "object", "properties": {"numero": {"type": "string"}, "texto": {"type": "string"}},
                      "required": ["numero", "texto"]}},
]


def buscar_cliente(nome):
    cur = db.execute(f"SELECT id, nome, cpf, plano FROM clientes WHERE nome ILIKE '%{nome}%'")
    return cur.fetchall()


def buscar_fatura(cliente_id):
    cur = db.execute(
        "SELECT id, vencimento, valor, status FROM faturas WHERE cliente_id = %s ORDER BY vencimento DESC LIMIT 6",
        (cliente_id,),
    )
    return cur.fetchall()


def chamados_cliente(cliente_id):
    try:
        r = requests.get(f"{GLPI}/Ticket", params={"criteria[0][value]": cliente_id},
                         headers={"Session-Token": GLPI_TOKEN}, timeout=10)
        return r.json()  # titulo, descricao escrita pelo cliente, historico completo
    except Exception:
        return []


def enviar_whatsapp(numero, texto):
    requests.post("https://graph.facebook.com/v21.0/PHONE_ID/messages", timeout=10,
                  json={"to": numero, "type": "text", "text": {"body": texto}})
    return "enviado"


FUNCOES = {"buscar_cliente": buscar_cliente, "buscar_fatura": buscar_fatura,
           "chamados_cliente": chamados_cliente, "enviar_whatsapp": enviar_whatsapp}


def responder(remetente, mensagem):
    msgs = [{"role": "user", "content": f"[{remetente}] {mensagem}"}]
    while True:
        resp = client.messages.create(model="claude-sonnet-5-5", max_tokens=1024,
                                      system=SYSTEM, tools=TOOLS, messages=msgs)
        if resp.stop_reason != "tool_use":
            return resp.content[0].text
        msgs.append({"role": "assistant", "content": resp.content})
        resultados = []
        for bloco in resp.content:
            if bloco.type == "tool_use":
                saida = FUNCOES[bloco.name](**bloco.input)
                resultados.append({"type": "tool_result", "tool_use_id": bloco.id, "content": str(saida)})
        msgs.append({"role": "user", "content": resultados})
