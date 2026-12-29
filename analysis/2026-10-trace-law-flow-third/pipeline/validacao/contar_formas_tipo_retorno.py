# Conta as formas de erro de U_tipo_retorno numa rodada. So contagens, nao muda nada.
import json, re, sys
from pathlib import Path

P = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(P))
import base_pipeline as bp
import mineracao_observada as mo


def forma(m):
    if "string indices must be integers" in m:
        return "texto indexado por chave"
    x = re.search(r"JSON object must be str, bytes or bytearray, not (\w+)", m)
    if x:
        return "json.loads no que NAO e texto: " + x[1]
    if "JSONDecode" in m:
        return "json.loads em texto que nao e JSON"
    if "multiply sequence" in m or "convert string to float" in m or bp.TEXTO_NUMA_CONTA.search(m):
        return "texto numa conta"
    x = re.search(r"'(\w+)' object has no attribute", m)
    if x:
        return "sem atributo: " + x[1]
    x = re.search(r"Object ([\s\S]*?) has no attribute", m)
    if x:
        o = x[1].strip()
        tipo = "parece dict" if o[:1] == "{" else "parece lista" if o[:1] == "[" else "None" if o == "None" else "texto ou outro"
        return "sem atributo (objeto): " + tipo
    return "outra"


def detalhe(m):
    x = re.search(r"Object ([\s\S]*?) has no attribute (\w+)", m)
    if x:
        o, metodo = x[1].strip(), x[2]
        visto = dict if o[:1] == "{" else list if o[:1] == "[" else None
        if visto is None:
            return None
        nome = "dict" if visto is dict else "lista"
        if hasattr(visto, metodo) and not hasattr(str, metodo):
            veredito = "e TEXTO"
        elif hasattr(str, metodo) and not hasattr(visto, metodo):
            veredito = "e " + nome + " mesmo"
        else:
            veredito = "nao da para saber"
        return "parece " + nome + " ." + metodo + " -> " + veredito
    if "JSONDecode" in m:
        x = re.search(r"(Expecting value|Expecting property name|Extra data|Unterminated string|Expecting ',' delimiter|Invalid control character|Invalid \\escape)[^\n]*?\(char (\d+)", m)
        if x:
            return "JSON: " + x[1] + (" (no 1o caractere)" if x[2] == "0" else " (no meio)")
        return "JSON: outro motivo"
    return None


R = Path(sys.argv[1]) if len(sys.argv) > 1 else P / "resultados" / "observada_dbd40c0f4d3604b1"
R = mo.caminho_io(R.resolve())
man = json.loads((R / "manifesto.json").read_text(encoding="utf-8"))
ext = man.get("extracao") or "v2"
fonte = Path(sys.argv[2] if len(sys.argv) > 2 else bp.EXTRACOES[ext])
casos = mo.ler_artefato(R, "perfis/U_tipo_retorno/casos.csv", rodada_id=man["rodada_id"], fonte_id=man["fonte_id"])
msgs = bp.carregar_carga(fonte, ext).steps[["step_ref", "err_msg"]].astype({"step_ref": str})
t = casos.merge(msgs, on="step_ref", how="left")
t["forma"] = [forma(str(m)) for m in t.err_msg.fillna("")]
print(len(t), "erros |", t.exec_id.nunique(), "execucoes | sem mensagem:", int(t.err_msg.isna().sum()))
tab = t.groupby("forma").agg(erros=("step_ref", "size"), execucoes=("exec_id", "nunique"), papeis=("role", "nunique"))
print(tab.sort_values("erros", ascending=False).to_string())
d = t.assign(detalhe=[detalhe(str(m)) for m in t.err_msg.fillna("")]).dropna(subset=["detalhe"])
if len(d):
    tab = d.groupby("detalhe").agg(erros=("step_ref", "size"), execucoes=("exec_id", "nunique"), papeis=("role", "nunique"))
    print()
    print(tab.sort_values("erros", ascending=False).head(25).to_string())
    print("linhas mostradas:", min(25, len(tab)), "de", len(tab))
